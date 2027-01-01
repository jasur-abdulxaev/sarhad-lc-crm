"""Worker entry point. One Durable Object holds the whole centre: Django plus its SQLite."""
import asyncio
import io
import os
import sys
import traceback
from urllib.parse import unquote, urlsplit

from workers import DurableObject, Response, WorkerEntrypoint

NIGHTLY = '0 20 * * *'  # same text as in wrangler.jsonc
REMINDERS = '0 4-16 * * *'  # every hour from 09:00 to 21:00 in Tashkent
MAX_BODY = 12 * 1024 * 1024
SETTINGS = ('DJANGO_SECRET_KEY', 'DJANGO_ALLOWED_HOSTS', 'DJANGO_CSRF_TRUSTED_ORIGINS', 'DJANGO_DEBUG',
            'SARHAD_OWNER_MFA', 'SARHAD_OWNER_MFA_KEYS', 'TELEGRAM_BOT_TOKEN')


def report(**_):
    """Workers Logs gets the kind of the error and the lines of code, never its text: that may hold a pupil's data (D38)."""
    kind, error, _ = sys.exc_info()
    if error:
        steps = traceback.extract_tb(error.__traceback__)[-12:]
        print('ERROR', kind.__name__, ' < '.join(f'{os.path.basename(s.filename)}:{s.lineno} {s.name}' for s in reversed(steps)))


class SarhadObject(DurableObject):
    def __init__(self, ctx, env):
        super().__init__(ctx, env)
        self.app = None
        self.lock = asyncio.Lock()  # one request at a time: this replaces PostgreSQL row locks

    def start(self):
        if self.app:
            return
        from cloudflare import runtime
        runtime.state, runtime.env = self.ctx, self.env
        for name in SETTINGS:
            value = getattr(self.env, name, None)
            if value is not None:
                os.environ[name] = str(value)
        os.environ.update(SARHAD_DB='durable', DJANGO_SETTINGS_MODULE='config.settings', DJANGO_ALLOW_ASYNC_UNSAFE='1')
        import django
        from django.core.management import call_command
        django.setup()
        from django.core.wsgi import get_wsgi_application
        from django.db import connection
        from django.db.migrations.executor import MigrationExecutor
        executor = MigrationExecutor(connection)
        if executor.migration_plan(executor.loader.graph.leaf_nodes()):
            call_command('migrate', interactive=False, verbosity=0)
        from django.core.signals import got_request_exception
        got_request_exception.connect(report, dispatch_uid='workers-logs')
        self.app = get_wsgi_application()

    async def ready(self):
        """Under the lock. An empty database first gets its copy or its owner."""
        fresh = self.app is None
        self.start()
        if fresh:
            from cloudflare import first_run
            try:
                await first_run.prepare(self.env)
            except BaseException:
                self.app = None  # tried again, and never a half-prepared site
                raise
            from portal import telegram
            telegram.connect()

    async def fetch(self, request):
        body = await request.bytes() if request.body else b''
        if len(body) > MAX_BODY:
            return Response('Fayl juda katta.', status=413)
        async with self.lock:
            await self.ready()
            return self.answer(request, body)

    def answer(self, request, body):
        url = urlsplit(request.url)
        method = request.method
        environ = {
            'REQUEST_METHOD': str(getattr(method, 'value', method)), 'SCRIPT_NAME': '',
            'PATH_INFO': unquote(url.path or '/').encode().decode('latin-1'), 'QUERY_STRING': url.query,
            'SERVER_NAME': url.hostname, 'SERVER_PORT': str(url.port or (443 if url.scheme == 'https' else 80)),
            'SERVER_PROTOCOL': 'HTTP/1.1', 'wsgi.version': (1, 0), 'wsgi.url_scheme': url.scheme,
            'wsgi.input': io.BytesIO(body), 'wsgi.errors': sys.stderr,
            'wsgi.multithread': False, 'wsgi.multiprocess': False, 'wsgi.run_once': False,
        }
        for key, value in request.headers.items():
            name = key.upper().replace('-', '_')
            if name != 'CONTENT_LENGTH':
                environ[name if name == 'CONTENT_TYPE' else 'HTTP_' + name] = value
        environ['CONTENT_LENGTH'] = str(len(body))
        environ['REMOTE_ADDR'] = environ.get('HTTP_CF_CONNECTING_IP', '127.0.0.1')  # set by Cloudflare, not the visitor
        head = {}

        def start_response(status, headers, exc_info=None):
            head.update(status=int(status.split()[0]), headers=headers)

        result = self.app(environ, start_response)
        try:
            content = b''.join(result)
        finally:
            result.close()
        empty = head['status'] in (204, 304)
        return Response(None if empty else content, status=head['status'], headers=head['headers'])

    async def warm(self):
        async with self.lock:
            await self.ready()

    async def nightly(self):
        from cloudflare import nightly
        await nightly.guarded(self.copy, self.tell)

    async def tell(self, text):
        """To the management chats tied in the profile. Never raises: the caller's own error matters more."""
        try:
            async with self.lock:
                await self.ready()
                from portal.alerts import manager_chats
                chats = manager_chats()
            from portal.telegram import _send_from_worker
            for chat in chats:
                await _send_from_worker(chat, text, {})
            print('COPY ALERT', len(chats))
        except Exception:
            report()

    async def copy(self):
        async with self.lock:
            await self.ready()
            from django.core.management import call_command
            from django.utils import timezone

            from cloudflare import backup
            call_command('expire_frozen_coins')
            day, texts = timezone.localdate(), list(backup.parts(backup.export_rows()))
        await backup.save(self.env.BACKUP, day, texts)
        async with self.lock:
            call_command('forget_guests')  # deletes, so only after the copy is safe
            call_command('clearsessions')
            call_command('prune_login_throttles')

    async def remind(self):
        async with self.lock:
            await self.ready()
            from django.core.management import call_command
            call_command('send_reminders')
            from django.utils import timezone

            from cloudflare import backup, nightly
            now = timezone.localtime()
        if now.hour == nightly.CHECK_HOUR:
            await nightly.second_chance(lambda: backup.is_done(self.env.BACKUP, now.date()), self.copy, self.tell)


class Default(WorkerEntrypoint):
    def object(self):
        # A copy is put back into a new, empty object under another name; the old one stays as it was.
        # The hint counts only at the first call, when the place is chosen for good: Eastern Europe is the nearest to Tashkent.
        key = self.env.SARHAD.idFromName(str(getattr(self.env, 'SARHAD_OBJECT', None) or 'centre'))
        return self.env.SARHAD.get(key, locationHint='eeur')

    async def fetch(self, request):
        return await self.object().fetch(request)

    async def scheduled(self, controller, env, ctx):
        if controller.cron == NIGHTLY:
            await self.object().nightly()
        elif controller.cron == REMINDERS:
            await self.object().remind()
        else:
            await self.object().warm()
