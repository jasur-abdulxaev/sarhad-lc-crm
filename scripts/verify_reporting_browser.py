"""Local Edge: individual rates -> accrual -> payout/expense -> snapshot/CSV -> teacher403."""
import csv
import io
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = 'http://127.0.0.1:8000'
fixture = json.loads(Path('.local/p6-demo.json').read_text())
credentials = json.loads(Path('.local/demo-credentials.json').read_text())


def sign_in(page, name):
    page.goto(BASE + '/login/')
    page.locator('[name=username]').fill(name)
    page.locator('[name=password]').fill(credentials[name])
    page.get_by_role('button', name='Kirish', exact=True).click()


def save(page):
    page.get_by_role('button', name='Saqlash', exact=True).click()


with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 1000})
    sign_in(page, 'demo-admin')
    rates = [(fixture['other'], '50', fixture['month'])]
    if fixture['needs_teacher_agreement']:
        rates.insert(0, (fixture['teacher'], '30', '2020-01-01'))
    for teacher, percentage, start in rates:
        page.goto(BASE + '/reports/agreements/new/')
        page.locator('[name=teacher_id]').select_option(teacher)
        page.locator('[name=percentage]').fill(percentage)
        page.locator('[name=start_date]').fill(start)
        page.locator('[name=reason]').fill('Sun’iy individual kelishuv')
        save(page)
        expect(page.get_by_role('heading', name='O‘qituvchi foiz kelishuvlari')).to_be_visible()
    page.goto(BASE + '/reports/?month=' + fixture['month'])
    page.get_by_role('button', name='Maosh hisobini yangilash', exact=True).click()
    expect(page.locator('section.card').filter(has=page.get_by_role('heading', name=fixture['other_name'], exact=True))).to_contain_text('50000')
    page.goto(BASE + '/reports/cash/new/')
    page.locator('[name=kind]').select_option('payout')
    page.locator('[name=teacher_id]').select_option(fixture['other'])
    page.locator('[name=amount]').fill('50000')
    page.locator('[name=category]').fill('Sun’iy maosh')
    page.locator('[name=reason]').fill('Sun’iy real payout')
    save(page)
    expect(page.get_by_role('heading', name='Haqiqiy chiqimlar tarixi')).to_be_visible()
    page.goto(BASE + '/reports/cash/new/')
    page.locator('[name=kind]').select_option('expense')
    page.locator('[name=amount]').fill('10000')
    page.locator('[name=category]').fill('Sun’iy xarajat')
    page.locator('[name=reason]').fill('Sun’iy real expense')
    save(page)
    page.goto(BASE + '/reports/?month=' + fixture['month'])
    page.locator('[name=reason]').fill('Sun’iy yakuniy snapshot')
    page.get_by_role('button', name='Tekshirdim, nusxani saqlash', exact=True).click()
    expect(page.get_by_text('Saqlangan nusxa.', exact=False)).to_be_visible()
    snapshot_id = page.url.split('snapshot=')[1]
    response = page.request.get(BASE + '/reports/export.csv?snapshot=' + snapshot_id)
    assert response.status == 200
    assert 'no-store' in response.headers['cache-control']
    rows = list(csv.reader(io.StringIO(response.text().lstrip('\ufeff'))))
    totals = {row[1]: int(row[2]) for row in rows if row[0] == 'Jami'}
    assert totals['net_cash_movement'] == totals['net_receipts'] - totals['expenses'] - totals['payouts']
    assert totals['payouts'] >= 50000 and totals['expenses'] >= 10000
    page.screenshot(path='.local/p6-report-desktop.png', full_page=True)
    page.set_viewport_size({'width': 390, 'height': 844})
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.screenshot(path='.local/p6-report-mobile.png', full_page=True)
    context = browser.new_context(viewport={'width': 390, 'height': 844})
    teacher = context.new_page()
    sign_in(teacher, 'demo-teacher')
    for path in ['/reports/', '/reports/export.csv?snapshot=' + snapshot_id, '/reports/agreements/']:
        assert teacher.goto(BASE + path).status == 403
    browser.close()
print('P6 Edge: rates -> 2-teacher accrual -> payout/expense -> immutable snapshot/CSV parity -> mobile -> teacher403 PASS')
