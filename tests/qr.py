"""Measure QR readability in full TV frames. A camera test is still required."""
import io
import os

from PIL import Image
from playwright.sync_api import sync_playwright
from zxingcpp import read_barcode

BASE = "http://127.0.0.1:5188/"


def inspect(tv, width, height):
    tv.set_viewport_size({"width": width, "height": height})
    tv.wait_for_timeout(300)
    code = tv.locator("h1").inner_text()
    rect = tv.locator(".qr").bounding_box()
    frame = Image.open(io.BytesIO(tv.screenshot()))
    checks = []
    for scale in [1, .5, .375, .25]:
        scan = read_barcode(frame.resize((round(width * scale), round(height * scale))))
        checks.append(bool(scan and scan.text == BASE + "?rum=" + code))
    visible = tv.locator("#start").evaluate("b => b.getBoundingClientRect().bottom <= innerHeight")
    print(width, height, round(rect["width"]), checks, visible)
    return checks[0] and checks[1] and visible


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    tv = browser.new_page()
    tv.goto(BASE)
    tv.get_by_role("button", name="Skapa spel").click()
    tv.locator(".qr").wait_for()
    results = [inspect(tv, w, h) for w, h in [(960, 540), (1280, 720), (1366, 768), (1920, 1080)]]
    browser.close()
    assert all(results)
