"""Only run against the local synthetic demo database."""
import json
from datetime import date, timedelta
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = 'http://127.0.0.1:8000'
credentials = json.loads(Path('.local/demo-credentials.json').read_text())
fixture = json.loads(Path('.local/p3-demo.json').read_text())


def sign_in(page, name):
    page.goto(BASE + '/login/')
    page.locator('[name=username]').fill(name)
    page.locator('[name=password]').fill(credentials[name])
    page.get_by_role('button', name='Kirish', exact=True).click()
    expect(page.get_by_role('heading', name='Salom, Sinov')).to_be_visible()


with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    admin = browser.new_page(viewport={'width': 1440, 'height': 1000})
    sign_in(admin, 'demo-admin')
    admin.goto(BASE + '/center/lessons/new/')
    for name in ['group_id', 'room_id']:
        admin.locator(f'[name={name}]').select_option(fixture[name.removesuffix('_id')])
    admin.locator('[name=local_date]').fill(fixture['today'])
    admin.locator('[name=starts_at]').fill('14:00')
    admin.locator('[name=ends_at]').fill('15:00')
    admin.get_by_role('button', name='Saqlash', exact=True).click()
    expect(admin.locator('select')).to_have_count(1)
    lesson_url = admin.url
    mobile = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    teacher = mobile.new_page()
    sign_in(teacher, 'demo-teacher')
    teacher.goto(lesson_url)
    teacher.locator('select').select_option('present')
    teacher.get_by_role('button', name='Saqlash', exact=True).click()
    expect(teacher.locator('select')).to_have_value('present')
    body = teacher.locator('body').inner_text()
    assert all(secret not in body for secret in ['P3-PRIVATE', '543701', '573701', '513701'])
    assert teacher.evaluate('document.documentElement.scrollWidth <= innerWidth')
    teacher.screenshot(path='.local/p3-attendance-mobile.png', full_page=True)
    admin.reload()
    expect(admin.locator('select')).to_have_value('present')
    response = teacher.goto(BASE + '/center/lessons/new/')
    assert response.status == 403
    tomorrow = date.fromisoformat(fixture['today']) + timedelta(days=1)
    admin.goto(BASE + '/center/schedules/new/')
    for name in ['group_id', 'room_id']:
        admin.locator(f'[name={name}]').select_option(fixture[name.removesuffix('_id')])
    admin.locator(f'[name=weekdays][value="{tomorrow.weekday()}"]').check()
    admin.locator('[name=start_date]').fill(tomorrow.isoformat())
    admin.locator('[name=end_date]').fill((tomorrow + timedelta(days=7)).isoformat())
    admin.locator('[name=starts_at]').fill('16:00')
    admin.locator('[name=ends_at]').fill('17:00')
    admin.get_by_role('button', name='Saqlash', exact=True).click()
    expect(admin.get_by_role('heading', name='Darslar va davomat')).to_be_visible()
    admin.screenshot(path='.local/p3-schedule-desktop.png', full_page=True)
    browser.close()
print('P3 Edge: admin create -> teacher mobile save -> admin readback -> privacy/403 -> weekly schedule PASS')
