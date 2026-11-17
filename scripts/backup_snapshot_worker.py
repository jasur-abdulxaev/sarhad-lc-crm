"""Linux runner: hold one exported PostgreSQL snapshot for host pg_dump."""
import json
import os
import subprocess
import sys

import psycopg

with psycopg.connect(dbname=os.environ['PGDATABASE'], user=os.environ['PGUSER'], password=os.environ['PGPASSWORD'],
        host=os.environ['PGHOST'], port=os.environ['PGPORT']) as exporter:
    exporter.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
    snapshot = exporter.execute('SELECT pg_export_snapshot()').fetchone()[0]
    result = subprocess.run([sys.executable, 'manage.py', 'verify_integrity', '--json', '--snapshot', snapshot],
        capture_output=True, text=True, check=True)
    print(json.dumps({'snapshot': snapshot, 'expected': json.loads(result.stdout)}), flush=True)
    sys.stdin.readline()
    exporter.rollback()
