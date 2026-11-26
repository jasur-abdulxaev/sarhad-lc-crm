"""Isolated Docker-only Gunicorn/HTTPS benchmark. Never prints session tokens."""
import http.cookiejar
import json
import os
import re
import signal
import ssl
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from django.conf import settings
from django.db.models import Sum
from gunicorn import __version__ as gunicorn_version

from academics.lessons import tashkent_today
from academics.models import AuditEvent, LessonSession, SessionRoster
from gamification.models import CoinEntry, CoinRequest, CoinWallet
from scripts.benchmark_core import measure, parallel, require, require_fresh_benchmark, seed, stats

BASE = 'https://127.0.0.1:8765'


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


class Browser:
    def __init__(self, session):
        jar = http.cookiejar.CookieJar()
        jar.set_cookie(http.cookiejar.Cookie(0, settings.SESSION_COOKIE_NAME, session, None, False,
            '127.0.0.1', False, False, '/', True, True, None, True, None, None, {'HttpOnly': None}))
        # Only the fixed container loopback URL uses this temporary self-signed certificate.
        self.opener = urllib.request.build_opener(NoRedirect(),
            urllib.request.HTTPSHandler(context=ssl._create_unverified_context()),
            urllib.request.HTTPCookieProcessor(jar))
        self.csrf = ''
        self.events = []

    def request(self, path, data=None, csrf=True):
        started = time.perf_counter()
        require(path.startswith('/') and not path.startswith('//'), 'Local absolute path required')
        if data is not None:
            payload = {**data, **({'csrfmiddlewaretoken': self.csrf} if csrf else {})}
            data = urllib.parse.urlencode(payload).encode()
        request = urllib.request.Request(BASE + path, data=data, headers={'Referer': BASE + path})
        try:
            response = self.opener.open(request, timeout=30)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            body = response.read().decode()
            match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', body)
            if match:
                self.csrf = match.group(1)
            self.events.append((request.get_method(), response.code, (time.perf_counter() - started) * 1000))
            return SimpleNamespace(status_code=response.code, headers=response.headers)

    def get(self, path):
        return self.request(path)

    def post(self, path, data, csrf=True):
        return self.request(path, data=data, csrf=csrf)


def wait_ready(server):
    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
    for _ in range(50):
        require(server.poll() is None, 'Gunicorn exited before readiness')
        try:
            with opener.open(BASE + '/health/ready/', timeout=1) as response:
                if response.code == 200:
                    return
        except (OSError, urllib.error.URLError):
            pass
        time.sleep(.2)
    raise RuntimeError('Local Gunicorn readiness timed out')


def workload(fixtures, workers, threads):
    clients = [(Browser(c.cookies[settings.SESSION_COOKIE_NAME].value), g, s, lesson)
               for c, g, s, lesson in fixtures]
    client, group, student, lesson = clients[0]
    path = f'/center/teaching/groups/{group.pk}/'
    second = Browser(fixtures[0][0].cookies[settings.SESSION_COOKIE_NAME].value)
    for browser in (client, second):
        require(browser.get(path).status_code == 200, 'Authenticated journal unavailable')
    mark = dict(action='mark', lesson_id=str(lesson.pk), student_id=str(student.pk), expected_version=1, mark='present')
    statuses = parallel([client, second], lambda c: c.post(path, mark).status_code)
    require(sorted(statuses) == [302, 409], f'Attendance race returned {statuses}')
    require(SessionRoster.objects.get(session=lesson, student=student).mark == 'present', 'Attendance mark mismatch')
    require(AuditEvent.objects.filter(action='attendance.saved', entity_id=lesson.pk).count() == 1,
            'Attendance audit mismatch')
    award = dict(action='coin', student_id=str(student.pk), amount=1, key=str(uuid.uuid4()))
    require(parallel([client, second], lambda c: c.post(path, award).status_code) == [302, 302], 'Coin retry failed')
    require(CoinEntry.objects.count() == CoinRequest.objects.count() == 1, 'Coin retry duplicated a write')
    reads = [v for batch in parallel(clients[:8], measure) for v in batch]
    def write(item):
        item[0].events.clear()
        combined = measure(item, write=True)
        events = item[0].events[1:]  # Exclude the journal warmup.
        posts = [ms for method, _, ms in events if method == 'POST']
        reloads = [ms for method, _, ms in events if method == 'GET']
        require(len(posts) == len(reloads) == 6, 'HTTP timing trace incomplete')
        return combined, posts, reloads
    write_batches = parallel(clients[:8], write)
    writes, posts, reloads = [[v for batch in write_batches for v in batch[index]] for index in range(3)]
    require(client.post(path, dict(award, key=str(uuid.uuid4())), csrf=False).status_code == 403, 'CSRF denial missing')
    require(client.get(f'/center/teaching/groups/{clients[1][1].pk}/').status_code == 404, 'Foreign group denial missing')
    for forbidden in ('/billing/', '/reports/', '/reports/export.csv', '/reports/payroll/'):
        require(client.get(forbidden).status_code == 403, 'Teacher finance denial missing')
    for wallet in CoinWallet.objects.all():
        require(wallet.balance == wallet.entries.aggregate(total=Sum('amount'))['total'], 'Wallet ledger mismatch')
    require(CoinEntry.objects.count() == CoinRequest.objects.count()
            == AuditEvent.objects.filter(action='coin.award').count() == 49, 'Coin ledger/request/audit mismatch')
    require(tashkent_today() == lesson.local_date, 'Run crossed midnight. Repeat in a new benchmark DB.')
    return {'profile': {'students': 384, 'groups': 16, 'teachers': 8, 'parallel_teachers': 8,
                       'lessons': LessonSession.objects.count()},
        'timestamp': datetime.now(ZoneInfo('Asia/Tashkent')).isoformat(),
        'runtime': {'server': 'Gunicorn', 'version': gunicorn_version, 'workers': workers, 'threads': threads,
                    'debug': False, 'transport': 'container loopback HTTPS, temporary self-signed certificate',
                    'login_timing': 'excluded, prepared synthetic test sessions'},
        'journal_get': stats(reads), 'coin_post_and_journal_get': stats(writes),
        'coin_post_only': stats(posts), 'journal_reload_after_coin': stats(reloads),
        'attendance_race': statuses, 'reconciliation': '49 ledger/request/audit rows, all wallet sums match',
        'security': 'real CSRF403, foreign group404, teacher finance/export403'}


def main(*, workers=2, threads=10):
    require_fresh_benchmark()
    require(not settings.DEBUG, 'DEBUG=0 required')
    require(1 <= workers <= 8 and 1 <= threads <= 20 and workers * threads <= 40, 'Unsupported benchmark worker profile')
    fixtures = seed()
    with tempfile.TemporaryDirectory(prefix='sarhad-core-https-') as temp:
        cert, key = str(Path(temp) / 'cert.pem'), str(Path(temp) / 'key.pem')
        subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
            '-subj', '/CN=localhost', '-keyout', key, '-out', cert], check=True,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with open(Path(temp) / 'gunicorn.log', 'w') as log:
            server = subprocess.Popen(['gunicorn', 'config.wsgi:application', '--bind', '127.0.0.1:8765',
                '--workers', str(workers), '--threads', str(threads), '--forwarded-allow-ips=',
                '--certfile', cert, '--keyfile', key],
                stdout=log, stderr=log, start_new_session=True)
            try:
                wait_ready(server)
                result = workload(fixtures, workers, threads)
            finally:
                try:
                    os.killpg(server.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    server.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    os.killpg(server.pid, signal.SIGKILL)
                    server.wait(timeout=5)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
