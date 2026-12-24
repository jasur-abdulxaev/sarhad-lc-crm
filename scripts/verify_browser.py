"""Synthetic local browser verification; requires requirements-browser.txt and seed_demo.py."""
import json
import secrets
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = 'http://127.0.0.1:8000'
credentials = json.loads(Path('.local/demo-credentials.json').read_text())
suffix = secrets.token_hex(4)
teacher_login = f'e2e-teacher-{suffix}'
temp_password = secrets.token_urlsafe(24)
new_password = secrets.token_urlsafe(24)
errors = []


def sign_in(page, username, password):
    page.goto(BASE + '/login/')
    page.get_by_label('Login').fill(username)
    page.get_by_label('Parol').fill(password)
    page.get_by_role('button', name='Kirish', exact=True).click()


with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    owner_context = browser.new_context(viewport={'width': 1440, 'height': 1000})
    owner = owner_context.new_page()
    owner.on('pageerror', lambda error: errors.append(str(error)))
    sign_in(owner, 'demo-owner', credentials['demo-owner'])
    expect(owner.get_by_role('heading', name='Salom, Sinov')).to_be_visible()
    owner.get_by_role('link', name='Ro‘yxatni ochish', exact=False).click()
    owner.get_by_role('link', name='+ Xodim yaratish').click()
    owner.get_by_label('Login').fill(teacher_login)
    owner.get_by_label('Ism').fill('Suniy teacher')
    owner.get_by_label('Rol:', exact=True).select_option('TEACHER')
    owner.locator('[name=percentage]').fill('40')
    owner.get_by_label('Vaqtinchalik parol').fill(temp_password)
    owner.get_by_role('button', name='Saqlash').click()
    row = owner.get_by_role('row').filter(has_text=teacher_login)
    expect(row).to_be_visible()
    row.get_by_role('link', name='Holat', exact=True).click()
    state_url = owner.url

    mobile_context = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    teacher = mobile_context.new_page()
    teacher.on('pageerror', lambda error: errors.append(str(error)))
    sign_in(teacher, teacher_login, temp_password)
    expect(teacher).to_have_url(BASE + '/password/')
    teacher.locator('[name=old_password]').fill(temp_password)
    teacher.locator('[name=new_password1]').fill(new_password)
    teacher.locator('[name=new_password2]').fill(new_password)
    teacher.get_by_role('button', name='Saqlash').click()
    expect(teacher.get_by_role('heading', name='Salom, Suniy teacher')).to_be_visible()
    assert teacher.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
    teacher.screenshot(path='.local/teacher-mobile.png', full_page=True)
    response = teacher.goto(BASE + '/staff/')
    assert response.status == 403
    expect(teacher.get_by_role('heading', name='Bu amal uchun ruxsat yo‘q')).to_be_visible()

    owner.goto(state_url)
    owner.get_by_label('Holat').select_option('0')
    owner.get_by_label('Sabab').fill('Suniy browser test')
    owner.get_by_role('button', name='Saqlash').click()
    teacher.goto(BASE)
    expect(teacher).to_have_url(BASE + '/login/?next=/')

    admin_context = browser.new_context()
    admin = admin_context.new_page()
    sign_in(admin, 'demo-admin', credentials['demo-admin'])
    admin.goto(BASE + '/staff/create/')
    assert admin.locator('select[name=role] option').all_text_contents() == ['O‘qituvchi']
    owner.goto(BASE)
    owner.screenshot(path='.local/owner-desktop.png', full_page=True)
    assert not errors, errors
    browser.close()
print('PASS: browser login -> create teacher -> forced password change -> mobile -> 403 -> block/revoke; admin role choices.')
