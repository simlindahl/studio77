"""One disposable lobby, HTTPS invite and WSS. Only run on an empty test server."""
from io import BytesIO
import os
from time import monotonic
from urllib.parse import urlparse
from PIL import Image
from playwright.sync_api import sync_playwright, expect
from zxingcpp import read_barcode

base = os.environ.get("STUDIO_TEST_URL", "https://localhost:5288").rstrip("/")
url = urlparse(base)
assert url.scheme == "https" and not url.path and not url.query and not url.fragment
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    tv, mobile = [browser.new_page(viewport={"width": w, "height": h},
        ignore_https_errors=url.hostname == "localhost") for w, h in ((1280, 720), (390, 844))]
    sockets = []
    for page in (tv, mobile):
        page.set_default_timeout(60000)
        page.on("websocket", lambda socket: sockets.append(socket.url.split("?")[0]))
    start = monotonic()
    tv.goto(base)
    tv.get_by_role("button", name="Spela hela kvällen").click()
    tv.locator(".qr").wait_for()
    code = tv.locator("main h1").inner_text()
    qr = read_barcode(Image.open(BytesIO(tv.screenshot())))
    assert qr and qr.text == base + "/?rum=" + code
    mobile.goto(qr.text)
    mobile.get_by_label("Ditt namn").fill("Test")
    mobile.get_by_role("button", name="Gå med", exact=True).click()
    expect(tv.locator("#attendance")).to_contain_text("1/16", timeout=15000)
    assert sockets == [f"wss://{url.netloc}/show"] * 2, sockets
    print("HTTPS QR + two WSS connections, automated seconds", round(monotonic()-start, 3))
    browser.close()
