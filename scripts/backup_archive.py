"""Encrypted offsite backups and disposable-target PostgreSQL restore rehearsals."""

import argparse
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import tarfile
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from uuid import uuid4

import psycopg


ARCHIVE = r'sarhad-[0-9]{8}T[0-9]{12}Z-[0-9a-f]{8}\.tar\.age'
REMOTE = r'offsite:[a-z0-9][a-z0-9.-]{2,62}(?:/[A-Za-z0-9_-]+)*'
MEMBERS = ('db.dump', 'fingerprints.json')


def required(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(name + ' is required')
    return value


def run(*args, env=None, stdout=None):
    result = subprocess.run(args, env=env, stdout=stdout or subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=900)
    if result.returncode:
        raise RuntimeError(args[0] + ' failed')
    return result.stdout


def rclone(*args):
    return run('rclone', '--s3-no-check-bucket', *args)


def checksum(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def django(*args, env=None):
    return run(sys.executable, 'manage.py', *args, env=env)


def backup(directory, remote):
    recipient = required('BACKUP_AGE_RECIPIENT')
    if not re.fullmatch(r'age1[0-9a-z]{58,70}', recipient):
        raise RuntimeError('BACKUP_AGE_RECIPIENT must be an age public recipient')
    stem = 'sarhad-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ') + '-' + uuid4().hex[:8]
    dump = directory / MEMBERS[0]
    schema = directory / MEMBERS[1]
    connection = {key: required('PG' + env_key) for key, env_key in
                  (('dbname', 'DATABASE'), ('user', 'USER'), ('password', 'PASSWORD'), ('host', 'HOST'))}
    connection['port'] = os.environ.get('PGPORT', '5432')
    with psycopg.connect(**connection) as exporter:
        exporter.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
        snapshot = exporter.execute('SELECT pg_export_snapshot()').fetchone()[0]
        fingerprint = django('verify_integrity', '--json', '--snapshot', snapshot)
        run('pg_dump', '--format=custom', '--no-owner', '--no-privileges', '--snapshot', snapshot, '--file', str(dump))
        schema.write_bytes(fingerprint)

    bundle = directory / (stem + '.tar')
    with tarfile.open(bundle, 'w') as archive:
        for filename in MEMBERS:
            archive.add(directory / filename, arcname=filename)
    cipher = bundle.with_suffix('.tar.age')
    run('age', '--recipient', recipient, '--output', str(cipher), str(bundle))
    digest_file = cipher.with_suffix('.age.sha256')
    digest_file.write_text(checksum(cipher) + '\n', encoding='ascii')
    rclone('copyto', '--immutable', str(cipher), remote + '/' + cipher.name)
    rclone('copyto', '--immutable', str(digest_file), remote + '/' + digest_file.name)

    if heartbeat := os.environ.get('BACKUP_HEARTBEAT_URL'):
        if not heartbeat.startswith('https://'):
            raise RuntimeError('Backup heartbeat URL must use HTTPS')
        with urlopen(Request(heartbeat, data=b'', method='POST'), timeout=10):
            pass
    return {'backup': 'pass', 'object': cipher.name, 'encrypted_bytes': cipher.stat().st_size}


def restore_target():
    if required('SARHAD_RESTORE_ENV') not in ('test', 'staging'):
        raise RuntimeError('Restore target must be test or staging')
    host = required('RESTORE_PGHOST')
    source_addresses = {result[4][0] for result in socket.getaddrinfo(required('PGHOST'), None)}
    restore_addresses = {result[4][0] for result in socket.getaddrinfo(host, None)}
    if source_addresses & restore_addresses:
        raise RuntimeError('Restore and source hosts must differ')
    target = 'sarhad_restore_' + uuid4().hex[:12]
    env = {**os.environ, 'PGHOST': host, 'PGPORT': os.environ.get('RESTORE_PGPORT', '5432'),
           'PGDATABASE': target, 'PGUSER': required('RESTORE_PGUSER'), 'PGPASSWORD': required('RESTORE_PGPASSWORD'),
           'DJANGO_DEBUG': '1', 'DJANGO_ALLOWED_HOSTS': 'testserver', 'SARHAD_ISOLATED_DB_KIND': '',
           'SARHAD_OWNER_MFA': '0', 'SARHAD_OWNER_MFA_KEYS': '{}'}
    return target, env


def download(directory, remote, name):
    if name is None:
        objects = rclone('lsf', '--files-only', remote).decode().splitlines()
        candidates = sorted(entry.removesuffix('.sha256') for entry in objects
                            if re.fullmatch(ARCHIVE + r'\.sha256', entry))
        if not candidates:
            raise RuntimeError('No complete backup objects found')
        name = candidates[-1]
    if not re.fullmatch(ARCHIVE, name):
        raise RuntimeError('Backup object name is invalid')
    cipher = directory / name
    marker = directory / (name + '.sha256')
    rclone('copyto', remote + '/' + name, str(cipher))
    rclone('copyto', remote + '/' + marker.name, str(marker))
    expected = marker.read_text(encoding='ascii').strip()
    if not re.fullmatch(r'[0-9a-f]{64}', expected) or checksum(cipher) != expected:
        raise RuntimeError('Encrypted backup checksum mismatch')
    bundle = directory / 'restore.tar'
    run('age', '--decrypt', '--identity', required('RESTORE_AGE_IDENTITY_FILE'), '--output', str(bundle), str(cipher))
    with tarfile.open(bundle) as archive:
        members = archive.getmembers()
        if [member.name for member in members] != list(MEMBERS) or not all(member.isfile() for member in members):
            raise RuntimeError('Unexpected backup bundle contents')
        archive.extractall(directory, filter='data')
    return name


def restore(directory, remote, name):
    target, env = restore_target()
    required('SARHAD_DRILL_USERNAME')
    required('SARHAD_DRILL_PASSWORD')
    started = time.monotonic()
    name = download(directory, remote, name)
    run('createdb', '--maintenance-db=postgres', '-T', 'template0', target, env=env)
    run('pg_restore', '--dbname', target, '--no-owner', '--no-privileges', '--exit-on-error',
        str(directory / MEMBERS[0]), env=env)
    expected = json.loads((directory / MEMBERS[1]).read_bytes())
    actual = json.loads(django('verify_integrity', '--json', env=env))
    if actual != expected:
        raise RuntimeError('Restored fingerprints do not match')
    django('migrate', '--check', env=env)
    django('shell', '-c', "exec(open('scripts/verify_drill_login.py', encoding='utf-8').read())", env=env)
    return {'restore': 'pass', 'object': name, 'target': target, 'fingerprints': len(actual['tables']),
            'migrations': 'pass', 'login': 'pass', 'readiness': 'pass',
            'elapsed_seconds': round(time.monotonic() - started, 3)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=('backup', 'restore'))
    parser.add_argument('--object', help='Optional timestamped object to restore.')
    args = parser.parse_args()
    remote = required('BACKUP_REMOTE')
    if not re.fullmatch(REMOTE, remote):
        raise RuntimeError('BACKUP_REMOTE must identify the configured offsite bucket or prefix')
    os.umask(0o077)
    with tempfile.TemporaryDirectory(prefix='sarhad-backup-', dir=os.environ.get('BACKUP_SCRATCH', '/scratch')) as tmp:
        directory = Path(tmp)
        result = backup(directory, remote) if args.mode == 'backup' else restore(directory, remote, args.object)
    print(json.dumps(result))


if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError, psycopg.Error) as exc:
        detail = ' (' + str(exc) + ')' if type(exc) is RuntimeError else ''
        print('Backup/restore failed: ' + type(exc).__name__ + detail, file=sys.stderr)
        sys.exit(1)
