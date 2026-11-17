"""Read-only internal page audit of the isolated training app, using admin and teacher roles."""

import json
from collections import deque
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

base = "http://127.0.0.1:8001"
admin = json.loads(Path(".local/training-credentials.json").read_text())
teacher = json.loads(Path(".local/teacher-preview.json").read_text())
results = []
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    for user, password in [
        ("training-owner", admin["accounts"]["training-owner"]["password"]),
        ("training-admin", admin["accounts"]["training-admin"]["password"]),
        ("preview-teacher", teacher["accounts"]["preview-teacher"]["password"]),
    ]:
        context = browser.new_context(viewport={"width": 390, "height": 844})
        page = context.new_page()
        page.goto(base + "/login/")
        page.get_by_label("Login").fill(user)
        page.get_by_label("Parol", exact=True).fill(password)
        page.get_by_role("button", name="Kirish", exact=True).click()
        queue = deque([("/", 0)])
        seen = set()
        problems = []
        while queue and len(seen) < 110:
            path, depth = queue.popleft()
            if path in seen:
                continue
            seen.add(path)
            response = page.goto(base + path)
            if response.status >= 400:
                problems.append({"path": path, "status": response.status})
                continue
            if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
                problems.append({"path": path, "issue": "viewport overflow"})
            missing = page.locator(
                "main input:not([type=hidden]):not([type=submit]),main select,main textarea"
            ).evaluate_all(
                "els=>els.filter(e=>!e.labels.length&&!e.getAttribute('aria-label')&&!e.getAttribute('aria-labelledby')).map(e=>e.name)"
            )
            if missing:
                problems.append({"path": path, "unlabelled": missing})
            if depth < 3:
                for link in page.locator("main a[href],aside a[href]").evaluate_all(
                    'els=>els.map(e=>e.getAttribute("href"))'
                ):
                    if (
                        link
                        and link.startswith("/")
                        and not link.startswith("//")
                        and not any(x in link for x in ["export.csv", "/health/", "logout"])
                    ):
                        normalized = urlsplit(link).path
                        if normalized not in seen:
                            queue.append((normalized, depth + 1))
        results.append({"role": user, "pages": len(seen), "problems": problems})
        context.close()
    browser.close()
Path(".local/critical-ui-audit.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
print(json.dumps(results))
raise SystemExit(1 if any(result["problems"] for result in results) else 0)
