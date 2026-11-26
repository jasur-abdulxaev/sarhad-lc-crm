"""HTTPS release smoke. Staging optionally signs in using an isolated synthetic admin."""

import json
import os
import sys
from http.cookiejar import CookieJar
from urllib.error import URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPCookieProcessor, HTTPRedirectHandler, Request, build_opener



class SmokeRedirects(HTTPRedirectHandler):
    def __init__(self, base):
        self.login_url = base + '/login/'
        self.dashboard_url = base + '/'

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not (code == 302 and req.get_method() == 'POST'
                and req.full_url == self.login_url and newurl == self.dashboard_url):
            raise RuntimeError('Unexpected smoke redirect')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def check():
    base = os.environ['SARHAD_SMOKE_URL'].rstrip('/')
    origin = urlsplit(base)
    if (origin.scheme != 'https' or origin.username is not None or origin.path or origin.query
            or origin.fragment or origin.hostname != os.environ['SARHAD_DOMAIN']):
        raise ValueError('Smoke endpoint must match the configured HTTPS origin')
    jar = CookieJar()
    client = build_opener(SmokeRedirects(base), HTTPCookieProcessor(jar))
    for path in ('/healthz/', '/readyz/', '/login/'):
        with client.open(base + path, timeout=15) as response:
            if response.status != 200 or response.url != base + path:
                raise RuntimeError('HTTP smoke was unsuccessful')
            expected = {'/healthz/': 'ok', '/readyz/': 'ready'}.get(path)
            if expected and json.load(response) != {'status': expected}:
                raise RuntimeError('Health response is unexpected')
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
