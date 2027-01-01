"""Isolated training: group setup end-to-end and responsive workspace checks."""

import json
import secrets
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from playwright.sync_api import expect, sync_playwright

fixture = json.loads(Path(".local/training-credentials.json").read_text())
assert "_training_" in fixture["database"]
base = "http://127.0.0.1:8001"
suffix = secrets.token_hex(4)
today = datetime.now(ZoneInfo("Asia/Tashkent")).date()
teacher_login = "ux-group-" + suffix
student_name = "UX sinov student " + suffix
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(base + "/login/")
    page.get_by_label("Login", exact=True).fill("training-admin")
    page.get_by_label("Parol", exact=True).fill(fixture["accounts"]["training-admin"]["password"])
    page.get_by_role("button", name="Kirish", exact=True).click()

    def save():
        page.get_by_role("button", name="Saqlash", exact=True).click()

    def responsive(state):
        for width in [320, 390, 768, 1440]:
            page.set_viewport_size({"width": width, "height": 900})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (state, width)
            expect(page.get_by_role("navigation", name="Guruh bo‘limlari")).to_be_visible()
            page.screenshot(path=f".local/group-workspace-{state}-{width}.png", full_page=True)
        page.set_viewport_size({"width": 1440, "height": 1000})

    page.goto(base + "/staff/create/")
    page.locator("[name=username]").fill(teacher_login)
    page.locator("[name=first_name]").fill("UX sinov teacher " + suffix)
    page.locator("[name=percentage]").fill("40")
    page.locator("[name=password]").fill(secrets.token_urlsafe(18))
    save()
    page.goto(base + "/center/rooms/new/")
    page.locator("[name=name]").fill("UX sinov xona " + suffix)
    page.locator("[name=capacity]").fill("20")
    save()
    room_id = page.url.rstrip("/").split("/")[-1]
    page.goto(base + "/center/courses/")
    page.locator("main tbody td a").first.click()
    page.get_by_role("link", name="Guruh yaratish", exact=True).click()
    page.locator("[name=name]").fill("UX sinov guruh " + suffix)
    page.locator("[name=capacity]").fill("20")
    page.locator("#id_start_date").press_sequentially(today.strftime("%d%m%Y"))
    expect(page.locator("#id_start_date")).to_have_value(today.strftime("%d.%m.%Y"))
    expect(page.locator("[name=start_date]")).to_have_value(today.isoformat())
    page.locator("[name=status]").select_option("active")
    save()
    group_url = page.url
    expect(page.locator("[data-setup-step=teacher]")).to_be_visible()
    assert page.get_by_role("link", name="Jadval tuzish", exact=True).count() == 0
    expect(page.get_by_role("link", name="Guruhni arxivlash", exact=True)).not_to_be_visible()
    responsive("empty")
    page.get_by_role("link", name="O‘qituvchi tanlash", exact=True).click()
    page.locator("[name=teacher]").select_option(label=teacher_login)
    expect(page.locator("[name=start_date]")).to_have_value(today.isoformat())
    save()
    expect(page.locator("[data-setup-step=students]")).to_be_visible()
    page.get_by_role("link", name="O‘quvchi qo‘shish", exact=True).click()
    page.get_by_role("link", name="+ Yangi o‘quvchi yaratish", exact=True).click()
    page.locator("[name=internal_code]").fill("UX-" + suffix)
    page.locator("[name=full_name]").fill(student_name)
    page.locator("[name=parent_contact_name]").fill("Guardian Demo")
    page.locator("[name=parent_contact]").fill("+999000000003")
    save()
    expect(page.locator("[name=student] option:checked")).to_contain_text(student_name)
    expect(page.locator("[name=join_date]")).to_have_value(today.isoformat())
    save()
    expect(page.locator("[data-setup-step=schedule]")).to_be_visible()
    expect(page.get_by_role("link", name=student_name, exact=True)).to_be_visible()
    page.get_by_role("link", name="Jadval tuzish", exact=True).click()
    page.locator("[name=room_id]").select_option(room_id)
    page.get_by_role('button', name='Toq kunlar (Du, Cho, Ju)', exact=True).click()
    assert page.locator('[name=weekdays]:checked').count() == 3
    page.locator("[name=start_date]").fill(today.isoformat())
    page.locator("[name=end_date]").fill((today + timedelta(days=13)).isoformat())
    page.locator("[name=starts_at]").fill("22:00")
    page.locator("[name=ends_at]").fill("22:45")
    expect(page.locator('.schedule-preview')).to_contain_text('6 ta dars')
    for width in [320, 390, 768, 1440]:
        page.set_viewport_size({'width': width, 'height': 1000})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
        page.screenshot(path=f'.local/weekly-schedule-{width}.png', full_page=True)
    save()
    assert '/lessons' in page.url, page.url
    page.goto(group_url)
    expect(page.locator(".group-ready")).to_be_visible()
    assert page.locator("[data-setup-step]").count() == 0
    responsive("students")
    page.get_by_role("navigation", name="Guruh bo‘limlari").get_by_role(
        "link", name="Jadval va davomat", exact=True
    ).click()
    expect(page.get_by_role("link", name="Davomatni ochish", exact=True).first).to_be_visible()
    responsive("schedule")
    page.get_by_role("navigation", name="Guruh bo‘limlari").get_by_role(
        "link", name="Tarix", exact=True
    ).click()
    expect(page.get_by_role("heading", name="O‘qituvchi biriktirish tarixi", exact=True)).to_be_visible()
    expect(page.get_by_role("link", name=student_name, exact=True)).to_be_visible()
    responsive("history")
    page.get_by_text("Guruh sozlamalari", exact=True).click()
    expect(page.get_by_role("link", name="Guruhni arxivlash", exact=True)).to_be_visible()
    assert not errors, errors
    browser.close()
Path(".local/group-workspace-evidence.json").write_text(
    json.dumps(
        {
            "result": "PASS",
            "group_url": group_url,
            "viewports": [320, 390, 768, 1440],
            "states": ["empty", "students", "schedule", "history"],
        }
    ),
    encoding="utf-8",
)
print(
    "PASS: teacher->new student round-trip->enrollment->schedule; current work/history/settings; localized date preview;4 states x4 viewports; no page errors/overflow. Synthetic training writes only."
)
