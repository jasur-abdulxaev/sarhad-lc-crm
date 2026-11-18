"""Targeted read-only UX regressions; invalid POSTs must not write data."""

import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from playwright.sync_api import sync_playwright, expect

training = json.loads(Path(".local/training-credentials.json").read_text())
preview = json.loads(Path(".local/teacher-preview.json").read_text())
bench = json.loads(Path(".local/bench-credentials.json").read_text())
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 390, "height": 844})
    base = "http://127.0.0.1:8001"
    page.goto(base + "/login/")
    page.get_by_label("Login").fill("training-admin")
    page.get_by_label("Parol", exact=True).fill(training["accounts"]["training-admin"]["password"])
    page.get_by_role("button", name="Kirish", exact=True).click()
    page.goto(base + "/center/courses/")
    page.locator("main tbody td a").first.click()
    price = int(re.sub(r"\D", "", page.locator("dl dd").first.inner_text()))
    page.get_by_role("link", name="Guruh yaratish", exact=True).click()
    course = parse_qs(urlsplit(page.url).query)["course"][0]
    expect(page.locator("#id_course")).to_have_value(course)
    expect(page.locator("#id_monthly_price")).to_have_value(str(price))
    page.goto(base + f"/center/groups/{preview['own']['group']}/?tab=schedule")
    page.get_by_role("link", name="Jadval tuzish", exact=True).click()
    expect(page.locator("#id_group_id")).to_have_value(preview["own"]["group"])
    page.goto(base + "/center/courses/new/")
    token = page.locator("main [name=csrfmiddlewaretoken]").input_value()
    invalid = page.request.post(
        base + "/center/courses/new/",
        form={"csrfmiddlewaretoken": token, "name": "", "monthly_price": "-1", "is_active": "True"},
    )
    assert invalid.status == 400 and "Ma’lumot saqlanmadi" in invalid.text()
    csrf = page.request.post(base + "/center/courses/new/", form={"name": "must-not-be-created"})
    assert csrf.status == 403 and "Sahifani qayta oching" in csrf.text()
    assert "CSRF cookie" not in csrf.text()
    page.goto(base + "/profile/")
    page.set_viewport_size({"width": 320, "height": 780})
    page.locator("h1").evaluate('e=>e.textContent="X".repeat(180)')
    page.locator(".account-name strong").evaluate('e=>e.textContent="X".repeat(150)')
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "long-name overflow"
    stage = browser.new_page(ignore_https_errors=True, viewport={"width": 1440, "height": 1000})
    base = "https://127.0.0.1:8443"
    stage.goto(base + "/login/")
    stage.get_by_label("Login").fill("bench-admin")
    stage.get_by_label("Parol", exact=True).fill(bench["accounts"]["bench-admin"]["password"])
    stage.get_by_role("button", name="Kirish", exact=True).click()
    stage.goto(base + "/billing/?q=Synthetic&page=2&invoices=2&payments=2")
    href = (
        stage.get_by_role("navigation", name="To‘lov sahifalari")
        .get_by_role("link", name="Keyingi \u2192")
        .get_attribute("href")
    )
    assert parse_qs(urlsplit(href).query) == {
        "q": ["Synthetic"],
        "page": ["2"],
        "invoices": ["2"],
        "payments": ["3"],
    }
    stage.screenshot(path=".local/critical-billing-1440.png", full_page=True)
    stage.set_viewport_size({"width": 390, "height": 844})
    assert stage.evaluate("document.documentElement.scrollWidth <= innerWidth")
    stage.screenshot(path=".local/critical-billing-390.png", full_page=True)
    stage.goto(base + "/reports/?student_page=2&group_page=2")
    href = (
        stage.get_by_role("navigation", name="O‘quvchilar sahifalari")
        .get_by_role("link", name="Keyingi \u2192")
        .get_attribute("href")
    )
    assert parse_qs(urlsplit(href).query)["group_page"] == ["2"]
    assert parse_qs(urlsplit(href).query)["student_page"] == ["3"]
    stage.set_viewport_size({"width": 320, "height": 780})
    stage.locator(".report-metrics p").evaluate_all('els=>els.forEach(e=>e.textContent="9999999999999 so‘m")')
    assert stage.evaluate("document.documentElement.scrollWidth <= innerWidth"), "amount overflow"
    browser.close()
print(
    "PASS: course/price->group and group->schedule prefill; invalid form400 summary; CSRF403 recovery; pagination preserves independent filters; long-name/amount320px stress; billing1440/390 no viewport overflow. No successful data writes."
)
