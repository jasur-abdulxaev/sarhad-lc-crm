"""Synthetic teacher preview: desktop/mobile, attendance, coin and denial checks."""
import json
import uuid
from pathlib import Path
from playwright.sync_api import expect, sync_playwright
f = json.loads(Path('.local/teacher-preview.json').read_text())
assert '_training_' in f['database']
base = 'http://127.0.0.1:8001'
with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 1000})
    page.goto(base + '/login/')
    page.get_by_label('Login').fill('preview-teacher')
    page.get_by_label('Parol', exact=True).fill(f['accounts']['preview-teacher']['password'])
    page.get_by_role('button', name='Kirish', exact=True).click()
    for width, height in [(1440, 1000), (390, 844)]:
        page.set_viewport_size({'width': width, 'height': height})
        for name, path in [('dashboard', '/'), ('profile', '/profile/'), ('groups', '/center/teaching/groups/'),
                           ('group', f"/center/teaching/groups/{f['own']['group']}/"),
                           ('today', f"/center/lessons/{f['own']['lessons'][1]}/"),
                           ('coins', f"/coins/groups/{f['own']['group']}/")]:
            assert page.goto(base + path).status == 200
            text = page.locator('main').inner_text()
            for private in ['PRIVATE-DEMO-CONTACT', 'PRIVATE-DEMO-NOTES', 'To‘lovlar', 'Hisobot va maosh']:
                assert private not in text, private
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (name, width)
            page.screenshot(path=f'.local/teacher-preview-{name}-{width}.png', full_page=True)
    page.goto(base + f"/center/lessons/{f['own']['lessons'][1]}/")
    page.locator('select').first.select_option('present')
    page.get_by_role('button', name='Saqlash', exact=True).click()
    expect(page.locator('select').first).to_have_value('present')
    for lesson in [f['own']['lessons'][0], f['own']['lessons'][2]]:
        page.goto(base + f'/center/lessons/{lesson}/')
        expect(page.locator('select').first).to_be_disabled()
        assert page.get_by_role('button', name='Saqlash', exact=True).count() == 0
    page.goto(base + f"/coins/groups/{f['own']['group']}/")
    page.get_by_label('O‘quvchi', exact=True).select_option(f['own']['students'][0])
    page.get_by_label('Coin miqdori', exact=True).fill('5')
    page.get_by_label('Sabab', exact=True).fill('Sun’iy teacher kabinet sinovi ' + uuid.uuid4().hex[:6])
    page.get_by_role('button', name='Coin berish', exact=True).click()
    assert page.goto(base + '/coins/history/').status == 200
    assert 'Sun’iy teacher kabinet sinovi' in page.locator('main').inner_text()
    for path, code in [('/billing/', 403), ('/reports/', 403), ('/reports/export.csv', 403), ('/staff/', 403),
                       (f"/center/teaching/groups/{f['foreign']['group']}/", 404),
                       (f"/center/teaching/students/{f['foreign']['students'][0]}/", 404),
                       (f"/center/lessons/{f['foreign']['lessons'][1]}/", 404)]:
        assert page.goto(base + path).status == code, path
    browser.close()
print('PASS: teacher6 pages desktop/mobile; own today attendance save, yesterday/tomorrow read-only; coin5+history; finance/staff403, foreign objects404; no overflow/private values. Synthetic training only.')
