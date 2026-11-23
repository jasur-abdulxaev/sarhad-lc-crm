"""Browser smoke for a loopback server with a disposable synthetic database."""
import json
import os
import re
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


base = os.environ.get('SARHAD_SMOKE_URL', 'http://127.0.0.1:8000')
if not re.fullmatch(r'http://127\.0\.0\.1:[0-9]{1,5}', base):
    raise RuntimeError('A loopback synthetic server is required.')
credentials = json.loads(Path('.local/demo-credentials.json').read_text(encoding='utf-8'))
channel = os.environ.get('SARHAD_BROWSER_CHANNEL')

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel=channel)
    paths = ['/billing/', '/reports/', '/reports/export.csv', '/staff/']
    for role in ('owner', 'admin', 'teacher'):
        context = browser.new_context()
        page = context.new_page()
        page.goto(base + '/login/')
        username = 'demo-' + role
        page.get_by_label('Login', exact=True).fill(username)
        page.get_by_label('Parol', exact=True).fill(credentials[username])
        page.get_by_role('button', name='Kirish', exact=True).click()
        expect(page).to_have_url(base + '/')
        expected = 403 if role == 'teacher' else 200
        for path in paths:
            response = context.request.get(base + path, max_redirects=0)
            assert response.status == expected, (role, path, response.status)
        context.close()
    browser.close()
print('Browser role smoke PASS.')
