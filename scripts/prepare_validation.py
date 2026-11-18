"""Create dedicated synthetic training/benchmark databases, never overwrite one."""
import argparse
import json
import uuid

from verify_restore import ROOT, environment, run

parser = argparse.ArgumentParser()
parser.add_argument('kind', choices=['training', 'bench'])
args = parser.parse_args()
env = environment()
record = ROOT / '.local' / (args.kind + '-target.json')
if record.exists():
    print('Existing isolated target preserved: ' + json.loads(record.read_text())['database'])
    raise SystemExit(0)
target = env['PGDATABASE'] + '_' + args.kind + '_' + uuid.uuid4().hex[:12]
run(['docker', 'compose', 'exec', '-T', 'db', 'createdb', '-U', env['PGUSER'], '-T', 'template0', target], env=env)
runner = ['docker', 'compose', 'run', '--rm', '-T', '-e', 'PGDATABASE=' + target, '-e',
    'SARHAD_ISOLATED_DB_KIND=' + args.kind, 'runner', 'python', 'manage.py']
run(runner + ['migrate', '--noinput'], env=env)
run(runner + ['shell', '-c', "exec(open('scripts/seed_validation.py', encoding='utf-8').read())"], env=env)
record.write_text(json.dumps({'database': target, 'kind': args.kind}), encoding='utf-8')
filename = 'training.env' if args.kind == 'training' else 'stage.env'
(ROOT / '.local' / filename).write_text('PGDATABASE=' + target + '\nDJANGO_ALLOWED_HOSTS=localhost,127.0.0.1\n', encoding='utf-8')
print('Isolated ' + args.kind + ' target ready; credentials remain in ignored .local.')
