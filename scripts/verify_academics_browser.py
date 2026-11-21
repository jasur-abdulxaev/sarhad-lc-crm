"""Synthetic P2 admin onboarding and teacher privacy verification in a local Edge browser."""
import json
import secrets
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from playwright.sync_api import expect, sync_playwright

BASE = 'http://127.0.0.1:8000'
credentials = json.loads(Path('.local/demo-credentials.json').read_text())
suffix = secrets.token_hex(4)
today = datetime.now(ZoneInfo('Asia/Tashkent')).date().isoformat()
errors = []


def sign_in(page, name):
    page.goto(BASE + '/login/')
    page.locator('[name=username]').fill(name)
    page.locator('[name=password]').fill(credentials[name])
    page.get_by_role('button', name='Kirish', exact=True).click()


def save(page):
    page.get_by_role('button', name='Saqlash', exact=True).click()


with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    context = browser.new_context(viewport={'width': 1440, 'height': 1000})
    admin = context.new_page()
    admin.on('pageerror', lambda error: errors.append(str(error)))
    sign_in(admin, 'demo-admin')

    admin.goto(BASE + '/center/courses/new/')
    admin.locator('[name=name]').fill('Browser Course ' + suffix)
    admin.locator('[name=monthly_price]').fill('573701')
    save(admin)
    expect(admin.get_by_role('heading', name='Browser Course ' + suffix)).to_be_visible()

    admin.goto(BASE + '/center/rooms/new/')
    admin.locator('[name=name]').fill('Browser Room ' + suffix)
    admin.locator('[name=capacity]').fill('12')
    save(admin)
    expect(admin.get_by_role('heading', name='Browser Room ' + suffix)).to_be_visible()

    admin.goto(BASE + '/center/students/new/')
    admin.locator('[name=internal_code]').fill('B' + suffix.upper())
    admin.locator('[name=full_name]').fill('Browser Student ' + suffix)
    admin.locator('[name=phone]').fill('PRIVATE-PHONE-' + suffix)
    admin.locator('[name=parent_contact]').fill('+999000000003')
    admin.locator('[name=parent_contact_name]').fill('Guardian Demo')
    admin.locator('[name=notes]').fill('PRIVATE-NOTES-' + suffix)
    save(admin)
    expect(admin.get_by_role('heading', name='Browser Student ' + suffix, exact=True)).to_be_visible()
    student_id = admin.url.rstrip('/').split('/')[-1]

    admin.goto(BASE + '/center/groups/new/')
    admin.locator('[name=name]').fill('Browser Group ' + suffix)
    admin.locator('[name=course]').select_option(label='Browser Course ' + suffix)
    admin.locator('[name=capacity]').fill('12')
    admin.locator('[name=start_date]').fill(today)
    admin.locator('[name=monthly_price]').fill('543701')
    admin.locator('[name=status]').select_option('active')
    save(admin)
    expect(admin.locator('.field-planned_weekdays .field-errors')).to_contain_text('Kamida bitta dars kunini tanlang.')
    admin.get_by_label('Seshanba', exact=True).check()
    admin.get_by_label('Payshanba', exact=True).check()
    save(admin)
    expect(admin.get_by_role('heading', name='Browser Group ' + suffix)).to_be_visible()
    group_url = admin.url
    group_id = group_url.rstrip('/').split('/')[-1]
    admin.goto(BASE + f'/center/schedules/new/?group={group_id}')
    expect(admin.get_by_label('Seshanba', exact=True)).to_be_checked()
    expect(admin.get_by_label('Payshanba', exact=True)).to_be_checked()
    expect(admin.get_by_label('Dushanba', exact=True)).not_to_be_checked()
    admin.goto(group_url)

    admin.get_by_role('link', name='O‘qituvchi tanlash', exact=True).click()
    admin.locator('[name=teacher]').select_option(label='demo-teacher')
    admin.locator('[name=start_date]').fill(today)
    save(admin)
    admin.get_by_role('link', name='O‘quvchi qo‘shish', exact=True).click()
    admin.locator('[name=student]').select_option(label=f'Browser Student {suffix} (B{suffix.upper()})')
    admin.locator('[name=join_date]').fill(today)
    admin.locator('[name=price_override]').fill('513701')
    save(admin)
    expect(admin.get_by_role('link', name=f'Browser Student {suffix}', exact=True)).to_be_visible()
    admin.reload()
    expect(admin.get_by_role('link', name=f'Browser Student {suffix}', exact=True)).to_be_visible()
    admin.screenshot(path='.local/p2-admin-group-desktop.png', full_page=True)

    mobile_context = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    teacher = mobile_context.new_page()
    teacher.on('pageerror', lambda error: errors.append(str(error)))
    sign_in(teacher, 'demo-teacher')
    teacher.goto(BASE + '/center/teaching/groups/')
    teacher.get_by_role('link', name='Browser Group ' + suffix, exact=False).click()
    expect(teacher.get_by_role('link', name='Browser Student ' + suffix, exact=True)).to_be_visible()
    assert teacher.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
    teacher.screenshot(path='.local/p2-teacher-group-mobile.png', full_page=True)
    teacher.get_by_role('link', name='Browser Student ' + suffix, exact=True).click()
    expect(teacher.get_by_role('heading', name='Browser Student ' + suffix, exact=True)).to_be_visible()
    html = teacher.content()
    for forbidden in ['PRIVATE-PHONE', 'PRIVATE-NOTES', '573701', '543701', '513701']:
        assert forbidden not in html, forbidden
    assert teacher.goto(BASE + f'/center/students/{student_id}/').status == 403

    admin.goto(group_url + 'archive/')
    admin.locator('[name=reason]').fill('Synthetic browser test completed')
    save(admin)
    expect(admin.get_by_text('Arxivlangan', exact=True)).to_be_visible()
    assert teacher.goto(BASE + f'/center/teaching/groups/{group_id}/').status == 404
    assert not errors, errors
    browser.close()
Path('.local/p2-browser-evidence.json').write_text(json.dumps({
    'group_id': group_id, 'student_id': student_id, 'result': 'PASS',
    'flow': 'admin course/room/student/group/assignment/enrollment; teacher mobile safe projection; archive revokes scope',
}), encoding='utf-8')
print('PASS: P2 admin onboarding -> teacher mobile -> privacy/direct URL denial -> archive/history retained.')
