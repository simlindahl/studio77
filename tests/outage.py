"""Published smoke show, 18 + 5 s. Drop a real SignalR socket while the mobile is offline."""
import os
from time import monotonic

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:5188/"


def disconnect(phone, seconds):
    phone.context.set_offline(True)
    phone.evaluate("window.gameSocket.close()")
    expect(phone.locator("header small")).to_contain_text("ANSLUTER")
    phone.wait_for_timeout(seconds * 1000)
    start = monotonic()
    phone.context.set_offline(False)
    expect(phone.locator("header small")).to_contain_text("DIREKT", timeout=5000)
    seconds = monotonic() - start
    print("Reconnect", round(seconds, 3), flush=True)
    assert seconds < 5


def run(browser):
    tv = browser.new_page()
    a, b = [browser.new_page(viewport={"width": 320, "height": 568}) for _ in range(2)]
    a.add_init_script("""window.WebSocket = class extends WebSocket {
        constructor(...args) { super(...args); window.gameSocket = this; }
    };""")
    tv.goto(BASE)
    tv.get_by_role("button", name="Skapa spel").click()
    tv.locator(".qr").wait_for()
    invite = BASE + "?rum=" + tv.locator("h1").inner_text()
    for page, name in [(a, "Ada"), (b, "Bo")]:
        page.goto(invite)
        page.get_by_label("Ditt namn").fill(name)
        page.get_by_role("button", name="Gå med", exact=True).click()
        page.get_by_text("Du är med!").wait_for()
    tv.locator("#start").click()
    a.get_by_role("button", name="Paris", exact=True).click()
    expect(a.locator(".locked")).to_have_text("Svar låst · Paris")
    disconnect(a, 10)
    expect(a.locator(".locked")).to_have_text("Svar låst · Paris")
    expect(tv.locator(".player")).to_have_count(2)
    expect(a.locator(".solution")).to_have_text("Paris", timeout=12000)
    disconnect(a, 6)
    expect(a.get_by_label("Din gissning")).to_be_visible()
    expect(a.locator(".locked, .solution")).to_have_count(0)
    expect(tv.locator(".player strong")).to_have_text(["100", "0"])
    expect(tv.locator(".player")).to_have_count(2)
    a.get_by_label("Din gissning").fill("101")
    a.get_by_label("Din gissning").press("Enter")
    expect(a.locator(".locked")).to_have_text("Svar låst · 101")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        run(browser)
        browser.close()
