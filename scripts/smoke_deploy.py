"""HTTPS release smoke. Staging optionally signs in using an isolated synthetic admin."""

import os
import sys
from http.cookiejar import CookieJar
from urllib.error import URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPCookieProcessor, Request, build_opener


def check():
    base = os.environ['SARHAD_SMOKE_URL'].rstrip('/')
    origin = urlsplit(base)
    if (origin.scheme != 'https' or origin.username is not None or origin.path or origin.query
            or origin.fragment or origin.hostname != os.environ['SARHAD_DOMAIN']):
        raise ValueError('Smoke endpoint must match the configured HTTPS origin')
    jar = CookieJar()
    client = build_opener(HTTPCookieProcessor(jar))
    for path in ('/healthz/', '/readyz/', '/login/'):
        with client.open(base + path, timeout=15) as response:
            if response.status != 200 or response.url != base + path:
                raise RuntimeError('HTTP smoke was unsuccessful')
    if os.environ['SARHAD_DEPLOY_ENV'] == 'staging':
        token = next(cookie.value for cookie in jar if cookie.name == 'csrftoken')
        form = urlencode({'username': os.environ['SARHAD_SMOKE_USERNAME'],
                          'password': os.environ['SARHAD_SMOKE_PASSWORD'], 'csrfmiddlewaretoken': token}).encode()
        with client.open(Request(base + '/login/', data=form, headers={'Referer': base + '/login/'}),
                         timeout=15) as response:
            if response.url != base + '/' or response.status != 200:
                raise RuntimeError('Synthetic staging login failed')
        with client.open(base + '/center/lessons/', timeout=15) as response:
            if response.url != base + '/center/lessons/' or response.status != 200:
                raise RuntimeError('Synthetic staging lesson smoke failed')
    print('HTTPS release smoke PASS')


if __name__ == '__main__':
    try:
        check()
    except (OSError, URLError, RuntimeError, ValueError, KeyError, StopIteration) as exc:
        print('HTTPS release smoke failed: ' + type(exc).__name__, file=sys.stderr)
        sys.exit(1)
