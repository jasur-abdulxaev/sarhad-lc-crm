"""Synthetic monthly teacher register: cell saves, inline coins and date locks."""
import calendar
import json
from datetime import date
from pathlib import Path
from playwright.sync_api import expect, sync_playwright
f = json.loads(Path('.local/teacher-preview.json').read_text(encoding='utf-8'))
assert '_training_' in f['database']
base = 'http://127.0.0.1:8001'


def expect_today_position(page):
    page.wait_for_function("""() => {
        const scroll = document.querySelector('.register-scroll');
        const today = scroll.querySelector('th.register-today').getBoundingClientRect();
        const pinned = scroll.querySelector('th.register-person').getBoundingClientRect();
        const end = scroll.getBoundingClientRect().left + scroll.clientLeft + scroll.clientWidth;
        const expected = Math.max(pinned.right + today.width / 2,
            Math.min((pinned.right + end) / 2,
                end - today.width / 2));
        return Math.abs(today.left + today.width / 2 - expected) < 2
            || (scroll.scrollLeft < 2 && today.left >= pinned.right - 1 && today.right <= end + 1)
            || (scroll.scrollWidth - scroll.clientWidth - scroll.scrollLeft < 2
                && today.left >= pinned.right - 1 && today.right <= end + 1);
    }""")


with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width':1440, 'height':1000})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(base + '/login/')
    page.get_by_label('Login', exact=True).fill('preview-teacher')
    page.get_by_label('Parol', exact=True).fill(f['accounts']['preview-teacher']['password'])
    page.get_by_role('button', name='Kirish', exact=True).click()
    path = f"/center/teaching/groups/{f['own']['group']}/"
    foreign_path = f"/center/teaching/groups/{f['foreign']['group']}/"
    url = base + path
    sidebar = page.locator('.app-sidebar')
    expect(sidebar.locator(f'a[href="{foreign_path}"]')).to_have_count(0)
    shortcut = sidebar.locator(f'.nav-group-link[href="{path}"]')
    shortcut.click()
    expect(page).to_have_url(url)
    expect(shortcut).to_have_attribute('aria-current', 'page')
    row = page.locator('#student-' + f['own']['students'][0])
    assert row.locator('.register-contact').is_visible()
    assert row.locator('.register-phone').is_visible()
    assert page.locator('.parent-contact summary').count() == 0
    editable = row.locator('.register-mark').first
    assert page.locator(".register-topic, a[href*='/learning/topics/']").count() == 0
    assert page.get_by_text('Yaqin darslar', exact=True).count() == 0
    expect_today_position(page)
    clear = editable.locator('.register-mark-clear')
    status = editable.locator('.register-mark-result .register-status')
    if clear.count():
        status.hover()
        clear.click()
        expect(page.locator('#register-feedback')).to_have_text('Belgi bekor qilindi.')
    for value, label in [('absent', 'Kelmadi'), ('present', 'Keldi')]:
        expect(editable.locator('.register-mark-options button')).to_have_count(2)
        button = editable.locator(f'button[value="{value}"]')
        button.click()
        expect(page.locator('#register-feedback')).to_have_text('Davomat saqlandi.')
        expect(status).to_have_text(label)
        expect(status).to_have_class(f'register-status mark-{value}')
        expect(editable.locator('.register-mark-options button')).to_have_count(0)
        if value == 'absent':
            page.get_by_role('heading', name='Davomat va coin', exact=True).hover()
            expect(clear).to_have_css('opacity', '0')
            status.hover()
            expect(clear).to_have_css('opacity', '1')
            clear.click()
            expect(page.locator('#register-feedback')).to_have_text('Belgi bekor qilindi.')
            expect(editable.locator('button[value="present"]')).to_be_focused()
    page.reload()
    expect(status).to_have_text('Keldi')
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
    expect(status).to_have_text('Keldi')
    page.get_by_role('searchbox').fill('no-matching-student-xyz')
    expect(row).to_be_hidden()
    page.get_by_role('searchbox').fill('')
    for width in [320,390,768,1440]:
        page.set_viewport_size({'width':width,'height':1000})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
        scroll = page.locator('.register-scroll')
        scroll.evaluate('(el) => el.scrollLeft = el.scrollWidth')
        page.reload()
        expect_today_position(page)
        scroll.evaluate('(el) => el.scrollLeft = 0')
        page.get_by_role('button', name='Bugungi darsga', exact=True).click()
        expect_today_position(page)
        status_box = status.bounding_box()
        scroll_box = scroll.bounding_box()
        assert scroll_box['x'] <= status_box['x'] < scroll_box['x'] + scroll_box['width'], width
        status.hover()
        clear.click(trial=True)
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
    page.set_viewport_size({'width': 390, 'height': 844})
    page.get_by_label('Menyuni ochish').click()
    page.locator(f'.mobile-drawer .nav-group-link[href="{path}"]').click()
    expect(page).to_have_url(url)
    assert page.goto(base + foreign_path).status == 404
    page.set_viewport_size({'width': 1100, 'height': 900})
    page.goto(base + '/center/teaching/groups/')
    page.get_by_role('main').get_by_role(
        'link', name='Jurnal sinovi · Seshanba / Payshanba / Shanba', exact=False).click()
    print('Weekly preview:', page.url)
    page.get_by_role('link', name='Keyingi oy', exact=True).click()
    selected_month = page.url.split('?month=')[1]
    weekly_path = page.url.removeprefix(base).split('?')[0]
    groups = page.get_by_role('navigation', name='Mening guruhlarim', exact=True)
    weekly_group = groups.locator('a[aria-current="page"]').inner_text()
    sidebar.locator(f'.nav-group-link[href="{path}?month={selected_month}"]').click()
    expect(page).to_have_url(url + '?month=' + selected_month)
    groups.get_by_role('link', name=weekly_group, exact=True).click()
    expect(page).to_have_url(base + weekly_path + '?month=' + selected_month)
    dates = page.locator('[data-register-date]').evaluate_all(
        '(nodes) => nodes.map(node => node.dataset.registerDate)')
    first_day = date.fromisoformat(selected_month + '-01')
    days = calendar.monthrange(first_day.year, first_day.month)[1]
    assert dates == [first_day.replace(day=number).isoformat() for number in range(1, days + 1)], dates
    lesson_dates = page.locator('[data-register-lesson-day]').evaluate_all(
        '(nodes) => nodes.map(node => node.dataset.registerDate)')
    assert len(lesson_dates) >= 12, lesson_dates
    assert {date.fromisoformat(day).weekday() for day in lesson_dates} == {1, 3, 5}
    assert page.locator('.register-mark').count() == 0
    scroll = page.locator('.register-scroll')
    assert scroll.evaluate('(el) => el.scrollLeft') < 2
    page.get_by_role('button', name='Sanalarni o‘ngga surish').click()
    assert scroll.evaluate('(el) => el.scrollLeft') > 0
    page.get_by_role('button', name='Sanalarni chapga surish').click()
    assert scroll.evaluate('(el) => el.scrollLeft') < 2
    expect(scroll.locator('tbody .register-award button').first).to_be_in_viewport()
    page.get_by_role('link', name='Joriy oy', exact=True).click()
    assert 'month=' not in page.url
    expect_today_position(page)
    touch_context = browser.new_context(storage_state=page.context.storage_state(),
        viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    touch = touch_context.new_page()
    assert touch.goto(url).status == 200
    expect_today_position(touch)
    touch_clear = touch.locator('#student-' + f['own']['students'][0]).locator('.register-mark-clear').first
    expect(touch_clear).to_have_css('opacity', '1')
    touch_clear.tap(trial=True)
    assert not errors, errors
    browser.close()
print('PASS: full calendar, automatic today centering on load and refresh, weekly lesson dates, '
      'scroll, colored attendance/reset, touch reset, coins, 4 viewports, foreign404.')
