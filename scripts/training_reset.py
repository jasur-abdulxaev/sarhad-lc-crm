"""Build and switch a dedicated local training project to a new synthetic database."""

import json
import os
import re
import secrets
import subprocess
import sys
import uuid

from verify_restore import ROOT


PROJECT = 'sarhad-training'
DATABASE = re.compile(r'sarhad_training_[0-9a-f]{12}')
STATE = ROOT / '.local' / 'o02-training-db.txt'
COMPOSE = ['docker', 'compose', '--project-name', PROJECT, '--file', 'compose.training.yaml']


def run(*args, env=None, input_text=None):
    subprocess.run(args, cwd=ROOT, env=env, check=True, input=input_text, text=True, encoding='utf-8')


def local_docker():
    if os.environ.get('DOCKER_HOST') or os.environ.get('DOCKER_TLS_VERIFY'):
        raise RuntimeError('Docker host overrides are refused for training.')
    endpoint = subprocess.check_output(
        ['docker', 'context', 'inspect', '--format', '{{.Endpoints.docker.Host}}'],
        cwd=ROOT, text=True).strip()
    if not endpoint.startswith(('npipe://', 'unix://')):
        raise RuntimeError('Training reset requires a local Docker engine.')


def main():
    if os.environ.get('ENV') != 'training':
        raise RuntimeError('Training reset requires ENV=training.')
    local_docker()
    STATE.parent.mkdir(exist_ok=True)
    lock = STATE.with_suffix('.lock')
    lock.mkdir()
    try:
        reset()
    finally:
        lock.rmdir()


def reset():
    previous = STATE.read_text(encoding='utf-8').strip() if STATE.exists() else None
    if previous is not None and not DATABASE.fullmatch(previous):
        raise RuntimeError('Previous training database pointer is invalid.')
    target = 'sarhad_training_' + uuid.uuid4().hex[:12]
    env = {**os.environ, 'TRAINING_DATABASE': target, 'DJANGO_SECRET_KEY': secrets.token_urlsafe(48)}
    runner = (*COMPOSE, 'run', '--rm', '-T', '--no-deps', 'web', 'python', 'manage.py')
    run(*COMPOSE, 'up', '-d', '--wait', '--no-recreate', 'db', env=env)
    run(*COMPOSE, 'build', 'web', env=env)
    run(*COMPOSE, 'exec', '-T', 'db', 'createdb', '--maintenance-db=postgres',
        '-U', 'sarhad_training', '-T', 'template0', target, env=env)
    run(*runner, 'migrate', '--noinput', env=env)
    names = ['training-owner', 'training-admin', *(f'training-teacher-{i}' for i in range(1, 5))]
    passwords = {name: secrets.token_urlsafe(24) for name in names}
    run(*runner, 'seed_o02', env=env, input_text=json.dumps(passwords))
    credentials = STATE.parent / (target + '-credentials.json')
    with os.fdopen(os.open(credentials, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), 'w', encoding='utf-8') as stream:
        json.dump({'database': target, 'accounts': {name: {'password': value} for name, value in passwords.items()}}, stream)
    try:
        run(*COMPOSE, 'up', '-d', '--wait', '--no-deps', 'web', env=env)
    except subprocess.CalledProcessError:
        if previous:
            run(*COMPOSE, 'up', '-d', '--wait', '--no-deps', 'web',
                env={**env, 'TRAINING_DATABASE': previous})
        else:
            run(*COMPOSE, 'stop', 'web', env=env)
        raise
    temp = STATE.with_suffix('.new')
    temp.write_text(target + '\n', encoding='utf-8')
    temp.replace(STATE)
    print('Training: http://127.0.0.1:8002/ | Credentials file: ' + str(credentials.relative_to(ROOT)))


if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f'Training reset failed ({type(exc).__name__}). See the command result above.', file=sys.stderr)
        sys.exit(1)
