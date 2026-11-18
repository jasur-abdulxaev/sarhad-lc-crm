"""Read-only responsive UI smoke check against the isolated training environment."""
import json
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

fixture = json.loads(Path('.local/training-credentials.json').read_text())
assert '_training_' in fixture['database']
base = 'http://127.0.0.1:8001'
with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 1000})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(base + '/login/')
    page.get_by_label('Login').fill('training-admin')
    page.get_by_label('Parol', exact=True).fill(fixture['accounts']['training-admin']['password'])
    page.get_by_role('button', name='Kirish', exact=True).click()
    for width, height in [(1440, 1000), (390, 844)]:
        page.set_viewport_size({'width': width, 'height': height})
        for name, path in [('courses', '/center/courses/'), ('course-form', '/center/courses/new/'),
                           ('groups', '/center/groups/'), ('students', '/center/students/'),
                           ('billing', '/billing/'), ('reports', '/reports/'), ('coins', '/coins/'),
                           ('lessons', '/center/lessons/'), ('dashboard', '/')]:
            response = page.goto(base + path)
            assert response.status == 200, (name, response.status)
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), (name, width, 'overflow')
            if name == 'course-form':
                expect(page.get_by_label('Foydalanish holati')).to_be_visible()
                expect(page.get_by_text('Kurs — ta’lim yo‘nalishi', exact=True)).to_be_visible()
                assert page.locator('textarea').bounding_box()['height'] < 150
            if name in ('courses', 'course-form', 'dashboard', 'reports'):
                page.screenshot(path=f'.local/p7-ui-{name}-{width}.png', full_page=True)
        if width == 390:
            page.get_by_label('Menyuni ochish').click()
            expect(page.locator('.mobile-drawer').get_by_role('link', name='Kurslar', exact=True)).to_be_visible()
    assert not errors, errors
    browser.close()
print('PASS: 9 pages at desktop1440/mobile390; no viewport overflow; course status/help; mobile menu; no page errors. Read-only, no academic/financial writes.')
