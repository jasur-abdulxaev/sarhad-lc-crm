"""Training-only guardian contacts: required fields, enrollment and teacher scope."""
import json
import secrets
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

f = json.loads(Path('.local/training-credentials.json').read_text())
t = json.loads(Path('.local/teacher-preview.json').read_text())
assert f['database'] == t['database'] and '_training_' in f['database']
base = 'http://127.0.0.1:8001'
suffix = secrets.token_hex(4)
name = 'Guardian contact student ' + suffix
guardian = 'Guardian Demo ' + suffix
phone = '+999 000 000 004'
with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    admin = browser.new_page(viewport={'width': 390, 'height': 844})

    def login(page, username, password):
        page.goto(base + '/login/')
        page.get_by_label('Login', exact=True).fill(username)
        page.get_by_label('Parol', exact=True).fill(password)
        page.get_by_role('button', name='Kirish', exact=True).click()

    login(admin, 'training-admin', f['accounts']['training-admin']['password'])
    admin.goto(base + '/center/students/new/')
    for field in ['parent_contact', 'parent_contact_name']:
        expect(admin.locator(f'[name={field}]')).to_have_attribute('required', '')
    token = admin.locator('main [name=csrfmiddlewaretoken]').input_value()
    invalid = admin.request.post(base + '/center/students/new/', form={'csrfmiddlewaretoken': token,
        'internal_code':'MISSING-' + suffix, 'full_name':name, 'status':'active'})
    assert invalid.status == 400
    admin.locator('[name=internal_code]').fill('GUARD-' + suffix)
    admin.locator('[name=full_name]').fill(name)
    admin.locator('[name=phone]').fill('PRIVATE-STUDENT-PHONE')
    admin.locator('[name=notes]').fill('PRIVATE-STUDENT-NOTES')
    admin.locator('[name=parent_contact_name]').fill(guardian)
    admin.locator('[name=parent_contact]').fill(phone)
    admin.get_by_role('button',name='Saqlash',exact=True).click()
    student_id = admin.url.rstrip('/').split('/')[-1]
    expect(admin.get_by_text(guardian, exact=True)).to_be_visible()
    admin.goto(base + f"/center/groups/{t['own']['group']}/enrollments/add/?student={student_id}")
    admin.get_by_role('button',name='Saqlash',exact=True).click()
    assert '/enrollments/add/' not in admin.url
    context = browser.new_context(viewport={'width':390, 'height':844})
    teacher = context.new_page()
    login(teacher, 'preview-teacher', t['accounts']['preview-teacher']['password'])
    for path in [f'/center/teaching/students/{student_id}/', f"/center/teaching/groups/{t['own']['group']}/"]:
        assert teacher.goto(base + path).status == 200
        if '/groups/' in path:
            teacher.locator('#student-' + student_id + ' .parent-contact summary').click()
        expect(teacher.get_by_text(guardian, exact=True)).to_be_visible()
        contact = teacher.locator('#student-' + student_id) if '/groups/' in path else teacher.locator('main')
        expect(contact.get_by_text(phone, exact=True)).to_be_visible()
        assert teacher.locator('a[href^="tel:"]').count() == 0
        text = teacher.locator('main').inner_text()
        assert 'PRIVATE-STUDENT-PHONE' not in text and 'PRIVATE-STUDENT-NOTES' not in text
        for width in [320, 390, 1440]:
            teacher.set_viewport_size({'width':width, 'height':900})
            assert teacher.evaluate('document.documentElement.scrollWidth <= innerWidth')
        teacher.screenshot(path='.local/guardian-teacher-' + ('student' if 'students/' in path else 'group') + '.png', full_page=True)
    for path, code in [(f"/center/teaching/students/{t['foreign']['students'][0]}/", 404), ('/billing/', 403), ('/reports/', 403)]:
        response = teacher.goto(base + path)
        assert response.status == code
        assert guardian not in teacher.content() and phone not in teacher.content()
    browser.close()
print('PASS: guardian name/phone required; enrollment; own teacher sees plain contacts/no call button; own phone/notes hidden; foreign404/finance403;320/390/1440 no overflow. Synthetic training data only.')
