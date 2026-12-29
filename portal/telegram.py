"""Small Telegram Bot API client on the standard library."""
import asyncio
import hashlib
import hmac
import json
import logging
import threading
import time
from urllib.parse import parse_qsl, quote
from urllib.request import Request, urlopen

from django.conf import settings
from django.urls import reverse
from django.utils.crypto import salted_hmac

logger = logging.getLogger(__name__)
LOGIN_AGE = 24 * 60 * 60
PHOTO_BYTES = 5 * 1024 * 1024
WAIT = 3  # seconds for one answer about a photo


def verified_user_id(init_data):
    """Telegram user ID from Mini App initData, or None when Telegram did not sign it."""
    if not settings.TELEGRAM_BOT_TOKEN or not init_data:
        return None
    try:
        fields = dict(parse_qsl(init_data, strict_parsing=True))
        given = fields.pop('hash')
        text = '\n'.join(f'{key}={fields[key]}' for key in sorted(fields))
        secret = hmac.new(b'WebAppData', settings.TELEGRAM_BOT_TOKEN.encode(), hashlib.sha256).digest()
        expected = hmac.new(secret, text.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected.encode(), given.encode()):
            return None
        if time.time() - int(fields['auth_date']) > LOGIN_AGE:
            return None
        return int(json.loads(fields['user'])['id'])
    except (KeyError, TypeError, ValueError):
        return None


def webhook_secret():
    return salted_hmac('telegram-webhook', settings.TELEGRAM_BOT_TOKEN).hexdigest()


def call(method, payload):
    request = Request(f'https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/{method}',
        data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'})
    with urlopen(request, timeout=10) as response:
        return json.load(response)


async def _download(address):
    from workers import fetch
    response = await fetch(address)
    if not response.ok:
        raise OSError('telegram')
    return bytes(await response.bytes())


def _read(path, limit):
    address = f'https://api.telegram.org/{path}'
    if settings.CLOUDFLARE:
        from pyodide.ffi import run_sync
        # The whole site waits for this answer there (one request at a time), so it may not take long.
        data = run_sync(asyncio.wait_for(_download(address), WAIT))
    else:
        with urlopen(address, timeout=WAIT) as response:
            data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError('telegram')
    return data


def profile_photo(user_id, known=None):
    """(mark, file) of the person's current photo; None when it is hidden, absent, already known or Telegram is silent."""
    bot = f'bot{settings.TELEGRAM_BOT_TOKEN}'
    try:
        photos = json.loads(_read(f'{bot}/getUserProfilePhotos?user_id={int(user_id)}&limit=1', PHOTO_BYTES))['result']['photos']
        if not photos:
            return None
        sizes = sorted(photos[0], key=lambda size: size['width'])
        mark = sizes[-1]['file_unique_id'][:64]
        if mark == known:
            return None
        size = next((size for size in sizes if size['width'] >= 256), sizes[-1])
        path = json.loads(_read(f"{bot}/getFile?file_id={quote(size['file_id'])}", PHOTO_BYTES))['result']['file_path']
        return mark, _read(f'file/{bot}/{quote(path)}', PHOTO_BYTES)
    except Exception:  # the address holds the token, so log nothing else
        logger.warning('telegram_photo_failed')
        return None


def _button(text, path, wrap):
    """Telegram takes only HTTPS, so a local site sends no button."""
    origin = next((item for item in settings.CSRF_TRUSTED_ORIGINS if item.startswith('https://') and '*' not in item), None)
    return {'reply_markup': {'inline_keyboard': [[{'text': text, **wrap(origin.rstrip('/') + path)}]]}} if origin else {}


def app_button(text):
    """A button under a message that opens the Mini App."""
    return _button(text, reverse('portal:home'), lambda url: {'web_app': {'url': url}})


def site_button(text, path):
    """The same for a page of the site, in the person's own browser, where staff are signed in."""
    return _button(text, path, lambda url: {'url': url})


def _send(chat_id, text, extra):
    try:
        call('sendMessage', {'chat_id': chat_id, 'text': text, **extra})
    except Exception:  # a blocked bot or Telegram outage must not affect the CRM; the URL holds the token, so log nothing else
        logger.warning('telegram_message_failed')


async def _call_from_worker(method, payload, trouble):
    from workers import fetch
    try:
        response = await fetch(f'https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/{method}', method='POST',
            headers={'Content-Type': 'application/json'}, body=json.dumps(payload))
        if not response.ok:
            logger.warning(trouble)
    except Exception:
        logger.warning(trouble)


async def _send_from_worker(chat_id, text, extra):
    await _call_from_worker('sendMessage', {'chat_id': chat_id, 'text': text, **extra}, 'telegram_message_failed')


def setup_calls(origin):
    """What ties the bot to the site: where Telegram sends messages, and the button that opens the app."""
    return (('setWebhook', {'url': origin + reverse('telegram-webhook'), 'secret_token': webhook_secret(),
                'allowed_updates': ['message']}),
            ('setChatMenuButton', {'menu_button': {'type': 'web_app', 'text': 'Ilova',
                'web_app': {'url': origin + reverse('portal:home')}}}))


def connect():
    """On Cloudflare the site ties the bot to itself at every start: there is no console, and a new token or domain needs nothing else."""
    if settings.TELEGRAM_BOT_TOKEN and settings.CSRF_TRUSTED_ORIGINS:
        from cloudflare import runtime
        for method, payload in setup_calls(settings.CSRF_TRUSTED_ORIGINS[0]):
            runtime.background(_call_from_worker(method, payload, 'telegram_setup_failed'))


def send_and_wait(chat_id, text, **extra):
    """For commands: a background thread would die with the process. A Worker keeps its background tasks."""
    if settings.CLOUDFLARE:
        send(chat_id, text, **extra)
    else:
        _send(chat_id, text, extra)


def send(chat_id, text, **extra):
    # In the background: a teacher marking coins must not wait for Telegram.
    if settings.CLOUDFLARE:
        from cloudflare import runtime
        runtime.background(_send_from_worker(chat_id, text, extra))
        return
    threading.Thread(target=_send, args=(chat_id, text, extra), daemon=True).start()
