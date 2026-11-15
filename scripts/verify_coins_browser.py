"""Local synthetic P5 award/shop story in Edge."""
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = 'http://127.0.0.1:8000'
fixture = json.loads(Path('.local/p5-demo.json').read_text())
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
    admin = browser.new_page(viewport={'width': 1440, 'height': 1000})
    sign_in(admin, 'demo-admin')
    admin.goto(BASE + '/coins/rewards/new/')
    admin.locator('[name=name]').fill('Demo daftar ' + fixture['suffix'])
    admin.locator('[name=coin_price]').fill('80')
    admin.locator('[name=stock]').fill('1')
    admin.locator('[name=reason]').fill('Sun’iy katalog sinovi')
    save(admin)
    expect(admin.get_by_role('heading', name='Coin va mukofotlar', exact=True)).to_be_visible()
    mobile = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    teacher = mobile.new_page()
    sign_in(teacher, 'demo-teacher')
    teacher.goto(BASE + f"/coins/groups/{fixture['group']}/")
    teacher.locator('[name=student_id]').select_option(fixture['student'])
    teacher.locator('[name=amount]').fill('100')
    teacher.locator('[name=reason]').fill('Sun’iy yutuq, dars bo‘lmagan kun')
    teacher.get_by_role('button', name='Coin berish', exact=True).click()
    expect(teacher.get_by_text('100 coin', exact=False).first).to_be_visible()
    assert all(value not in teacher.locator('body').inner_text() for value in
        ['P5-PRIVATE', '593701', '583701', '573701'])
    assert teacher.evaluate('document.documentElement.scrollWidth <= innerWidth')
    teacher.screenshot(path='.local/p5-teacher-mobile.png', full_page=True)
    admin.goto(BASE + '/coins/redeem/')
    admin.locator('[name=student_id]').select_option(fixture['student'])
    admin.locator('[name=reward_id]').select_option(label='Demo daftar ' + fixture['suffix'])
    admin.locator('[name=quantity]').fill('1')
    admin.locator('[name=reason]').fill('Sun’iy sovg‘a topshirildi')
    save(admin)
    expect(admin.get_by_role('heading', name='Sovg‘a topshirish tarixi', exact=True)).to_be_visible()
    admin.get_by_role('link', name='Sabab bilan bekor qilish', exact=True).first.click()
    admin.locator('[name=reason]').fill('Sun’iy sovg‘a qaytdi')
    save(admin)
    teacher.goto(BASE + f"/coins/groups/{fixture['group']}/")
    expect(teacher.get_by_text('100 coin', exact=False).first).to_be_visible()
    admin.goto(BASE + '/coins/redemptions/')
    expect(admin.get_by_text('Bekor qilingan', exact=True).first).to_be_visible()
    admin.screenshot(path='.local/p5-redemption-desktop.png', full_page=True)
    response = teacher.goto(BASE + '/coins/redeem/')
    assert response.status == 403
    browser.close()
print('P5 Edge: admin catalog -> teacher no-lesson/mobile award -> admin redeem/cancel -> readback/privacy/403 PASS')
