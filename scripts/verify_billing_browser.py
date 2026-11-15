"""Local synthetic P4 finance story in Edge."""
import json
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from playwright.sync_api import expect, sync_playwright

BASE = 'http://127.0.0.1:8000'
fixture = json.loads(Path('.local/p4-demo.json').read_text())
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
    page.goto(BASE + f"/billing/enrollments/{fixture['enrollment']}/terms/")
    page.locator('[name=start_month]').fill(fixture['month'])
    page.locator('[name=end_month]').fill(fixture['month'])
    page.locator('[name=monthly_price]').fill('500000')
    page.locator('[name=discount_kind]').select_option('percent')
    page.locator('[name=discount_value]').fill('10')
    page.locator('[name=reason]').fill('Sun’iy demo chegirmasi')
    save(page)
    expect(page.get_by_role('heading', name='Tarif va chegirma tarixi')).to_be_visible()
    page.goto(BASE + '/billing/invoices/new/')
    page.locator('[name=enrollment_id]').select_option(fixture['enrollment'])
    page.locator('[name=month]').fill(fixture['month'])
    save(page)
    expect(page.get_by_role('heading', name='To‘lanadi: 450000 so‘m')).to_be_visible()
    page.get_by_role('button', name='Tekshirdim, invoice chiqarilsin', exact=True).click()
    invoice_url = page.url
    expect(page.get_by_role('heading', name='Qarz: 450000 so‘m')).to_be_visible()
    for amount in ['200000', '250000']:
        page.get_by_role('link', name='To‘lov qabul qilish', exact=True).click()
        page.locator('[name=amount]').fill(amount)
        page.locator('[name=method]').select_option('cash')
        page.locator('[name=received_at]').fill(datetime.now(ZoneInfo('Asia/Tashkent')).strftime('%Y-%m-%dT%H:%M'))
        save(page)
        expect(page.get_by_role('heading', name='To‘lov qaydi', exact=True)).to_be_visible()
        payment_url = page.url
        page.goto(invoice_url)
    expect(page.get_by_role('heading', name='Qarz: 0 so‘m')).to_be_visible()
    page.goto(payment_url + 'refund/')
    page.locator('[name=amount]').fill('50000')
    page.locator('[name=paid_at]').fill(datetime.now(ZoneInfo('Asia/Tashkent')).strftime('%Y-%m-%dT%H:%M'))
    page.locator('[name=reason]').fill('Sun’iy demo refund')
    save(page)
    page.goto(invoice_url)
    expect(page.get_by_role('heading', name='Qarz: 50000 so‘m')).to_be_visible()
    page.goto(BASE + f"/billing/enrollments/{fixture['enrollment']}/freeze/")
    page.locator('[name=start_date]').fill(fixture['month'])
    page.locator('[name=end_date]').fill(str(date.fromisoformat(fixture['month']) + timedelta(days=5)))
    page.locator('[name=reason]').fill('Sun’iy demo muzlatish')
    save(page)
    page.goto(invoice_url + 'reprice/')
    expect(page.get_by_text('Yangi hisob: 225000 so‘m', exact=False)).to_be_visible()
    page.locator('[name=reason]').fill('Muzlatishdan keyingi hisob')
    page.get_by_role('button', name='Tekshirdim, tuzatishni yozish', exact=True).click()
    expect(page.get_by_role('heading', name='Qarz: 0 so‘m')).to_be_visible()
    page.screenshot(path='.local/p4-invoice-desktop.png', full_page=True)
    page.set_viewport_size({'width': 390, 'height': 844})
    page.screenshot(path='.local/p4-invoice-mobile.png', full_page=True)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    mobile = browser.new_context(viewport={'width': 390, 'height': 844})
    teacher = mobile.new_page()
    sign_in(teacher, 'demo-teacher')
    response = teacher.goto(invoice_url)
    assert response.status == 403
    assert '500000' not in teacher.locator('body').inner_text()
    assert '225000' not in teacher.locator('body').inner_text()
    browser.close()
print('P4 Edge: terms -> preview/confirm -> 200k+250k -> refund -> freeze/reprice -> mobile -> teacher403 PASS')
