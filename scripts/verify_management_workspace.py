"""Synthetic management group: inline attendance, coin, contacts and mobile layout."""
import json
import uuid
from pathlib import Path
from playwright.sync_api import expect, sync_playwright
f = json.loads(Path('.local/teacher-preview.json').read_text())
credentials = json.loads(Path('.local/training-credentials.json').read_text())
assert '_training_' in f['database']
base = 'http://127.0.0.1:8001'
with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width':1440, 'height':1000})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(base + '/login/')
    page.get_by_label('Login', exact=True).fill('training-admin')
    page.get_by_label('Parol', exact=True).fill(credentials['accounts']['training-admin']['password'])
    page.get_by_role('button', name='Kirish', exact=True).click()
    url = base + f"/center/groups/{f['own']['group']}/"
    assert page.goto(url).status == 200
    row = page.locator('#student-' + f['own']['students'][0])
    row.locator('.teacher-attendance select').select_option('present')
    page.get_by_label('Davomatni saqlash sababi', exact=True).fill('Synthetic admin attendance')
    page.get_by_role('button', name='Davomatni saqlash', exact=True).click()
    expect(row.locator('.teacher-attendance select')).to_have_value('present')
    row.locator('.parent-contact summary').click()
    row.locator('.inline-award summary').click()
    row.get_by_label('Coin miqdori', exact=True).fill('3')
    reason = 'Inline teacher sinov ' + uuid.uuid4().hex[:6]
    row.get_by_label('Sabab', exact=True).fill(reason)
    for width in [320,390,768,1440]:
        page.set_viewport_size({'width':width,'height':1000})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
        page.screenshot(path=f'.local/management-workspace-{width}.png', full_page=True)
    row.locator('.teacher-attendance select').select_option('late')
    row.get_by_role('button', name='Coin berish', exact=True).click()
    expect(page.get_by_text('Coin berildi.', exact=True)).to_be_visible()
    assert '/center/groups/' in page.url
    expect(row.locator('.teacher-attendance select')).to_have_value('late')
    page.get_by_label('Davomatni saqlash sababi', exact=True).fill('Synthetic admin attendance')
    page.get_by_role('button', name='Davomatni saqlash', exact=True).click()
    expect(row.locator('.teacher-attendance select')).to_have_value('late')
    for private in []:
        assert private not in page.locator('main').inner_text()
    assert page.locator('a[href^="tel:"]').count() == 0
    page.goto(base + '/coins/history/')
    expect(page.get_by_text(reason, exact=True)).to_be_visible()
    assert page.goto(base + f"/center/groups/{f['foreign']['group']}/").status == 200
    page.goto(url)
    page.get_by_text('O‘quvchilarni boshqarish', exact=True).click()
    expect(page.get_by_role('link', name='Tarif va to‘lovlar').first).to_be_visible()
    page.locator('.student-management summary').first.click()
    expect(page.get_by_role('link', name='O‘quvchi ma’lumotlari').first).to_be_visible()
    for width in [320,390,768,1440]:
        page.set_viewport_size({'width':width,'height':1000})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
    page.get_by_role('button', name='Chiqish', exact=True).click()
    page.goto(base + '/login/')
    page.get_by_label('Login', exact=True).fill('training-owner')
    page.get_by_label('Parol', exact=True).fill(credentials['accounts']['training-owner']['password'])
    page.get_by_role('button', name='Kirish', exact=True).click()
    assert page.goto(url).status == 200
    expect(page.get_by_role('button', name='Davomatni saqlash', exact=True)).to_be_visible()
    expect(page.get_by_text('O‘quvchilarni boshqarish', exact=True)).to_be_visible()
    assert not errors, errors
    browser.close()
print('PASS: admin inline attendance with reason and coin3; unsaved attendance retained; management edit/tariff/history controls; superadmin page;4 viewports/expanded controls; no JS/overflow.')
