"""Local HTTPS benchmark against the isolated synthetic 1000/50/20 fixture."""
import concurrent.futures
import http.cookiejar
import json
import math
import re
import ssl
import statistics
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

BASE = 'https://127.0.0.1:8443'
fixture = json.loads(Path('.local/bench-credentials.json').read_text())
if '_bench_' not in fixture['database']:
    raise RuntimeError('Isolated benchmark fixture required.')


class Browser:
    def __init__(self, name):
        self.cookies = http.cookiejar.CookieJar()
        # Deliberately self-signed LOCAL test certificate; no trust store changes.
        self.opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl._create_unverified_context()),
            urllib.request.HTTPCookieProcessor(self.cookies))
        self.token = ''
        self.get('/login/')
        self.post('/login/', {'username': name, 'password': fixture['accounts'][name]['password']})

    def request(self, path, data=None):
        request = urllib.request.Request(BASE + path, data=urllib.parse.urlencode(data).encode() if data is not None else None,
            headers={'Referer': BASE + path})
        with self.opener.open(request, timeout=30) as response:
            body = response.read().decode()
            match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', body)
            if match:
                self.token = match.group(1)
            return body, response.headers

    def get(self, path):
        return self.request(path)

    def post(self, path, data, csrf=True):
        return self.request(path, {**data, **({'csrfmiddlewaretoken': self.token} if csrf else {})})


def stats(values):
    ordered = sorted(values)
    return {'samples': len(values), 'p50_ms': round(statistics.median(values), 2),
        'p95_ms': round(ordered[math.ceil(.95 * len(values)) - 1], 2), 'max_ms': round(max(values), 2)}


results = {'profile': {'students': 1000, 'groups': 50, 'teachers': 20, 'parallel_users': 20},
    'runtime': 'local Linux Gunicorn 4 workers x5 threads, DEBUG=0, HTTPS, PostgreSQL18.7', 'reads': {}}
admins = [Browser('bench-admin') for _ in range(20)]
for path in ['/center/students/', '/billing/', '/reports/']:
    admins[0].get(path)
    barrier = threading.Barrier(20)

    def read(index):
        browser = admins[index]
        barrier.wait(timeout=30)
        timings = []
        for _ in range(6):
            started = time.perf_counter()
            browser.get(path)
            timings.append((time.perf_counter() - started) * 1000)
        return timings

    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as pool:
        timings = [value for batch in pool.map(read, range(20)) for value in batch]
    results['reads'][path] = stats(timings)
teachers = [Browser(f'bench-teacher-{index:02}') for index in range(20)]
barrier = threading.Barrier(20)


def write(index):
    browser, group = teachers[index], fixture['groups'][index]
    path = f"/coins/groups/{group['id']}/"
    browser.get(path)
    barrier.wait(timeout=30)
    values = []
    for _ in range(6):
        started = time.perf_counter()
        browser.post(path, {'student_id': group['student'], 'amount': 1, 'reason': 'Synthetic performance run', 'key': uuid.uuid4()})
        values.append((time.perf_counter() - started) * 1000)
    return values


with concurrent.futures.ThreadPoolExecutor(max_workers=20) as pool:
    timings = [value for batch in pool.map(write, range(20)) for value in batch]
results['writes'] = {'coin_award_with_redirect': stats(timings)}
_, headers = admins[0].get('/reports/')
assert 'no-store' in headers['Cache-Control']
assert headers['X-Content-Type-Options'] == 'nosniff'
assert 'max-age=' in headers['Strict-Transport-Security']
sessions = [cookie for cookie in admins[0].cookies if cookie.name == 'sessionid']
assert sessions and sessions[0].secure and sessions[0].has_nonstandard_attr('HttpOnly')
for path in ['/reports/', '/reports/export.csv', '/billing/']:
    try:
        teachers[0].get(path)
        raise RuntimeError('Teacher permission denial missing.')
    except urllib.error.HTTPError as error:
        assert error.code == 403
try:
    teachers[0].post(f"/coins/groups/{fixture['groups'][0]['id']}/", {'amount': 1}, csrf=False)
    raise RuntimeError('CSRF denial missing.')
except urllib.error.HTTPError as error:
    assert error.code == 403
results['security'] = 'secure/HttpOnly session, HSTS/nosniff/no-store, CSRF403, teacher finance/export403 PASS'
results['targets_pass'] = all(row['p95_ms'] < 2000 for row in results['reads'].values()) and all(
    row['p95_ms'] < 1000 for row in results['writes'].values())
Path('.local/p7-performance.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
print(json.dumps(results))
raise SystemExit(0 if results['targets_pass'] else 1)

