"""Synthetic teacher group: inline attendance, coin, contacts and mobile layout."""
import json
import uuid
from pathlib import Path
from playwright.sync_api import expect, sync_playwright
f = json.loads(Path('.local/teacher-preview.json').read_text())
assert '_training_' in f['database']
base = 'http://127.0.0.1:8001'
with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width':1440, 'height':1000})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(base + '/login/')
    page.get_by_label('Login', exact=True).fill('preview-teacher')
    page.get_by_label('Parol', exact=True).fill(f['accounts']['preview-teacher']['password'])
    page.get_by_role('button', name='Kirish', exact=True).click()
    url = base + f"/center/teaching/groups/{f['own']['group']}/"
    assert page.goto(url).status == 200
    page.get_by_role('button', name='Barchasi keldi', exact=True).click()
    search = page.get_by_role('searchbox')
    search.fill('no-matching-student-xyz')
    expect(page.get_by_text('Bu ism bilan o‘quvchi topilmadi.', exact=True)).to_be_visible()
    search.fill('')
    row = page.locator('#student-' + f['own']['students'][0])
    row.get_by_role('button', name='Keldi', exact=True).click()
    page.get_by_role('button', name='Davomatni saqlash', exact=True).click()
    expect(row.locator('.teacher-attendance select')).to_have_value('present')
    row.locator('.parent-contact summary').click()
    row.locator('.inline-award summary').click()
    row.get_by_role('button', name='5', exact=True).click()
    expect(row.get_by_label('Coin miqdori', exact=True)).to_have_value('5')
    row.get_by_label('Coin miqdori', exact=True).fill('3')
    reason = 'Inline teacher sinov ' + uuid.uuid4().hex[:6]
    row.get_by_label('Sabab', exact=True).fill(reason)
    for width in [320,390,768,1440]:
        page.set_viewport_size({'width':width,'height':1000})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
        page.screenshot(path=f'.local/teacher-workspace-{width}.png', full_page=True)
    row.get_by_role('button', name='Kechikdi', exact=True).click()
    row.get_by_role('button', name='Coin berish', exact=True).click()
    expect(page.get_by_text('Coin berildi.', exact=True)).to_be_visible()
    assert '/center/teaching/groups/' in page.url
    expect(row.locator('.teacher-attendance select')).to_have_value('late')
    page.get_by_role('button', name='Davomatni saqlash', exact=True).click()
    expect(row.locator('.teacher-attendance select')).to_have_value('late')
    for private in ['PRIVATE-DEMO-CONTACT','PRIVATE-DEMO-NOTES','To‘lovlar','Hisobot va maosh']:
        assert private not in page.locator('main').inner_text()
    assert page.locator('a[href^="tel:"]').count() == 0
    page.goto(base + '/coins/history/')
    expect(page.get_by_text(reason, exact=True)).to_be_visible()
    assert page.goto(base + f"/center/teaching/groups/{f['foreign']['group']}/").status == 404
    assert not errors, errors
    browser.close()
print('PASS: inline attendance and coin3 stay in group; coin history readback; parent contact;4 viewports; no overflow/JS/private fields; foreign404.')
