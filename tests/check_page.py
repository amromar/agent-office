"""Open the page in Edge and check that every picture is loaded and the office is drawn. Needs: pip install playwright"""
import sys

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto("http://localhost:%s/" % sys.argv[1])
    try:
        page.wait_for_function("S.art && S.art.length && Object.keys(SPR.img).length === S.art.length && boxes.length === S.agents.length", timeout=30000)
        page.locator(".row").first.click()
        page.wait_for_selector(".msg")
    finally:
        page.screenshot(path="page.png")
    assert not errors, errors
    print("office drawn, chat opens")
