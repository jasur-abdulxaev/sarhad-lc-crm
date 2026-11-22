"""Consistent local backup -> NEW database -> integrity/hash/login/migration drill.

Never restores into, drops, or truncates the configured source database.
Archives, manifests and reports stay under ignored .local/backups.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def environment():
    env = os.environ.copy()
    for line in (ROOT / '.env').read_text(encoding='utf-8').splitlines():
        if re.match(r'^[A-Z_]+=', line):
            key, value = line.split('=', 1)
            env[key] = value
    for key in ('PGDATABASE', 'PGUSER'):
        if not re.fullmatch(r'[a-zA-Z_][a-zA-Z0-9_]{0,40}', env.get(key, '')):
            raise RuntimeError('Safe local PGDATABASE/PGUSER identifiers are required.')
    return env


def run(args, *, env):
    result = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True, encoding='utf-8', timeout=180)
    if result.returncode:
        # Avoid forwarding driver/config errors or database content into logs.
        raise RuntimeError('Restore drill command failed: ' + args[0] + ' (details kept private)')
    return result.stdout


def main():
    env = environment()
    source = env['PGDATABASE']
    suffix = uuid.uuid4().hex[:12]
    target = source + '_restore_' + suffix
    if target == source or not re.fullmatch(re.escape(source) + r'_restore_[0-9a-f]{12}', target):
        raise RuntimeError('Unsafe restore target refused.')
    dest = ROOT / '.local' / 'backups'
    dest.mkdir(parents=True, exist_ok=True)
    stem = 'restore-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + suffix
    archive = dest / (stem + '.dump')
    container_archive = '/tmp/' + stem + '.dump'
    docker = ['docker', 'compose', 'exec', '-T', 'db']
    start = time.monotonic()
    worker = subprocess.Popen(['docker', 'compose', 'run', '--rm', '-T', '--interactive', 'runner',
        'python', 'scripts/backup_snapshot_worker.py'], cwd=ROOT, env=env,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding='utf-8')
    try:
        exported = json.loads(worker.stdout.readline())
        snapshot, expected = exported['snapshot'], exported['expected']
        run(docker + ['pg_dump', '-U', env['PGUSER'], '-d', source, '-Fc', '--snapshot', snapshot, '-f', container_archive], env=env)
    finally:
        worker.communicate(input='\n', timeout=30)
    run(['docker', 'compose', 'cp', 'db:' + container_archive, str(archive)], env=env)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix('.manifest.json').write_text(json.dumps({'source_fingerprint': expected,
        'sha256': digest, 'bytes': archive.stat().st_size}, indent=2), encoding='utf-8')
    restore_start = time.monotonic()
    run(docker + ['createdb', '-U', env['PGUSER'], '-T', 'template0', target], env=env)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
        raise RuntimeError('Backup hash mismatch; restore refused.')
    run(docker + ['pg_restore', '-U', env['PGUSER'], '-d', target, '--exit-on-error', '--no-owner', '--no-privileges', container_archive], env=env)
    runner = ['docker', 'compose', 'run', '--rm', '-T', '-e', 'PGDATABASE=' + target,
        '-e', 'SARHAD_ISOLATED_DB_KIND=', 'runner', 'python', 'manage.py']
    actual = json.loads(run(runner + ['verify_integrity', '--json'], env=env))
    if actual != expected:
        raise RuntimeError('Restored database fingerprints differ; source database preserved.')
    run(runner + ['migrate', '--check'], env=env)
    # Read-only Django checks; actual login intentionally writes only to the NEW database.
    run(runner + ['shell', '-c', "exec(open('scripts/verify_restored_login.py', encoding='utf-8').read())"], env=env)
    report = {'source_preserved': True, 'target_database': target, 'archive': archive.name, 'sha256': digest,
        'integrity': 'pass', 'table_fingerprints': len(expected['tables']), 'migrations': 'pass',
        'login': 'pass', 'restore_seconds': round(time.monotonic() - restore_start, 3),
        'total_seconds': round(time.monotonic() - start, 3)}
    path = dest / (stem + '.result.json')
    path.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report))


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print('Restore drill FAILED (' + type(exc).__name__ + '); source database was not restored over.', file=sys.stderr)
        raise SystemExit(1)
