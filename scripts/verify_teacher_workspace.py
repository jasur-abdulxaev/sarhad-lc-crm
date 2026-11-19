"""Synthetic monthly teacher register: cell saves, inline coins and date locks."""
import json
from datetime import date
from pathlib import Path
from playwright.sync_api import expect, sync_playwright
f = json.loads(Path('.local/teacher-preview.json').read_text(encoding='utf-8'))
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
    row = page.locator('#student-' + f['own']['students'][0])
    assert row.locator('.register-contact').is_visible()
    assert row.locator('.register-phone').is_visible()
    assert page.locator('.parent-contact summary').count() == 0
    editable = row.locator('.register-mark').first
    button = editable.locator('button')
    old_text = button.inner_text()
    expected = {'Keldi': 'Kelmadi', 'Kelmadi': 'Belgilanmagan'}.get(old_text, 'Keldi')
    button.click()
    expect(page.locator('#register-feedback')).to_have_text('Davomat saqlandi.')
    expect(editable.locator('button')).to_have_text(expected)
    page.reload()
    expect(editable.locator('button')).to_have_text(expected)
    # Other date cells have no writable form.
    assert row.locator('td:not(.register-today) .register-mark').count() == 0
    award = row.locator('.register-award')
    before = int(row.locator('.register-balance').inner_text())
    today_before = int(row.locator('.register-earned').inner_text())
    award.locator('[name=amount]').fill('3')
    assert award.locator('[name=reason]').count() == 0
    award.get_by_role('button', name='+ Coin', exact=True).click()
    expect(page.locator('#register-feedback')).to_have_text('Coin berildi. Bugungi va jami coin yangilandi.')
    expect(row.locator('.register-balance')).to_have_text(str(before + 3))
    expect(row.locator('.register-earned')).to_have_text(str(today_before + 3))
    expect(editable.locator('button')).to_have_text(expected)
    page.get_by_role('searchbox').fill('no-matching-student-xyz')
    expect(row).to_be_hidden()
    page.get_by_role('searchbox').fill('')
    for width in [320,390,768,1440]:
        page.set_viewport_size({'width':width,'height':1000})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
        scroll = page.locator('.register-scroll')
        scroll.evaluate('(el) => el.scrollLeft = 0')
        page.screenshot(path=f'.local/teacher-register-{width}.png', full_page=True)
        award.locator('[name=amount]').scroll_into_view_if_needed()
        scroll.evaluate('(el) => el.scrollLeft = el.scrollWidth')
        expect(award.locator('[name=amount]')).to_be_in_viewport()
    page.goto(url + '?month=2020-01')
    assert page.locator('.register-mark').count() == 0
    assert row.locator('.register-award').is_visible()
    expect(page.get_by_text('Bu oyda dars rejalashtirilmagan. Coin berish jadvalga bog‘liq emas.', exact=True)).to_be_visible()
    page.goto(base + '/coins/history/')
    expect(page.get_by_role('heading', name='Coin tarixi', exact=True)).to_be_visible()
    assert page.goto(base + f"/center/teaching/groups/{f['foreign']['group']}/").status == 404
    page.set_viewport_size({'width': 1100, 'height': 900})
    page.goto(base + '/center/teaching/groups/')
    page.get_by_role('link', name='Jurnal sinovi · Seshanba / Payshanba / Shanba', exact=False).click()
    print('Weekly preview:', page.url)
    page.get_by_role('link', name='Keyingi oy', exact=True).click()
    dates = page.locator('[data-register-date]').evaluate_all(
        '(nodes) => nodes.map(node => node.dataset.registerDate)')
    assert len(dates) >= 12 and dates == sorted(set(dates)), dates
    assert {date.fromisoformat(day).weekday() for day in dates} == {1, 3, 5}
    assert page.locator('.register-mark').count() == 0
    scroll = page.locator('.register-scroll')
    page.get_by_role('button', name='Sanalarni o‘ngga surish').click()
    assert scroll.evaluate('(el) => el.scrollLeft') > 0
    page.get_by_role('button', name='Sanalarni chapga surish').click()
    assert scroll.evaluate('(el) => el.scrollLeft') < 2
    expect(scroll.locator('tbody .register-award button').first).to_be_in_viewport()
    assert not errors, errors
    browser.close()
print('PASS: monthly date register; cell autosave/readback; plain contacts; inline coin3/today/total; past month no lesson/coin available;4 viewports/no page overflow; foreign404.')
