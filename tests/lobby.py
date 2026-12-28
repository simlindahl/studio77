"""Run against a fresh published pilot at 127.0.0.1:5188 with screens-requirements.txt."""

import io
import os
import re
from time import monotonic

from PIL import Image
from playwright.sync_api import expect, sync_playwright
from zxingcpp import read_barcode

BASE = "http://127.0.0.1:5188/"


def fits(page, step):
    width, content = page.evaluate("[innerWidth, document.documentElement.scrollWidth]")
    assert width == 320 and content <= width, (step, width, content)


def attendance(tv, count):
    expect(tv.locator("#attendance")).to_contain_text(f"{count}/2")
    expect(tv.locator(".player")).to_have_count(count)
    if count < 2:
        expect(tv.locator("#start")).to_be_disabled()
    else:
        expect(tv.locator("#start")).to_be_enabled()
    print(f"{count}/2, start enabled: {tv.locator('#start').is_enabled()}", flush=True)


def check(browser):
    errors = []
    tv = browser.new_page(viewport={"width": 1280, "height": 720})
    qr, manual = [browser.new_page(viewport={"width": 320, "height": 568}) for _ in range(2)]
    for page in (tv, qr, manual):
        page.set_default_timeout(12000)
        page.on("pageerror", lambda error: errors.append(str(error)))

    start = monotonic()
    tv.goto(BASE)
    tv.get_by_role("button", name="Skapa spel").click()
    expect(tv.locator(".qr")).to_be_in_viewport(ratio=1)
    code = tv.locator("section h1").inner_text().strip()
    assert re.fullmatch(r"[1-9][0-9]{5}", code)
    decoded = read_barcode(Image.open(io.BytesIO(tv.screenshot())))
    assert decoded and decoded.text == BASE + "?rum=" + code
    attendance(tv, 0)

    lost = browser.new_page(viewport={"width": 320, "height": 568})
    lost.goto(decoded.text)
    lost.get_by_label("Ditt namn").fill("Kim")
    lost.get_by_role("button", name="Gå med", exact=True).click()
    attendance(tv, 1)
    expect(tv.locator(".release-seat")).to_have_count(0)
    lost.close()
    release = tv.get_by_role("button", name="Frigör plats för Kim")
    expect(release).to_be_visible()
    tv.screenshot(path="artifacts/lobby-release.png")
    release.click()
    attendance(tv, 0)
    expect(tv.locator("section h1")).to_have_text(code)

    qr.goto(decoded.text)
    qr.get_by_text("● DIREKT", exact=True).wait_for()
    name = qr.get_by_label("Ditt namn")
    expect(qr.get_by_label("Rumskod")).to_have_count(0)
    expect(qr.get_by_text(f"Rum {code}", exact=True)).to_be_visible()
    if not name.evaluate("el => el === document.activeElement"):
        qr.keyboard.press("Tab")
    expect(name).to_be_focused()
    fits(qr, "QR invite")
    name.fill("Ada")
    name.press("Enter")
    qr.get_by_text("Du är med!", exact=True).wait_for()
    fits(qr, "waiting")
    attendance(tv, 1)

    wrong = "999999" if code != "999999" else "888888"
    manual.goto(BASE + "?rum=" + wrong)
    manual.get_by_label("Ditt namn").fill("Bo")
    manual.get_by_role("button", name="Ändra kod").click()
    manual.get_by_label("Rumskod").fill(code)
    expect(manual.get_by_label("Ditt namn")).to_have_value("Bo")
    expect(manual.get_by_role("button", name="Gå med", exact=True)).to_be_enabled()
    fits(manual, "corrected invite")
    manual.goto(BASE)
    manual.get_by_role("button", name="Gå med på mobilen").click()
    manual.get_by_text("● DIREKT", exact=True).wait_for()
    field = manual.get_by_label("Rumskod")
    submit = manual.get_by_role("button", name="Gå med", exact=True)
    expect(field).to_have_attribute("inputmode", "numeric")
    manual.get_by_label("Ditt namn").fill("Bo")
    for invalid in ("12345", "000000", "12X456", "１２３４５６"):
        field.fill(invalid)
        expect(submit).to_be_disabled()
        expect(manual.locator("#code-help")).to_be_visible()
        fits(manual, "invalid code")
    # A syntactically valid code in a room that does not exist on this fresh server.
    field.fill(wrong)
    submit.click()
    expect(manual.get_by_role("alert")).to_be_visible()
    expect(manual.get_by_label("Ditt namn")).to_have_value("Bo")
    fits(manual, "unknown room")
    attendance(tv, 1)
    field.fill(code)
    submit.click()
    manual.get_by_text("Du är med!", exact=True).wait_for()
    attendance(tv, 2)
    for page in (qr, manual):
        expect(page.locator(".player")).to_have_count(2)
        fits(page, "ready")
    expect(tv.locator("aside")).to_contain_text("Ada")
    expect(tv.locator("aside")).to_contain_text("Bo")
    tv.locator("#start").click()
    for page in (tv, qr, manual):
        page.get_by_text("FRÅGA 1 / 12", exact=True).wait_for()
    assert not errors, errors
    print(f"Lobby OK. Automated run including recovery: {monotonic() - start:.2f} s")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        check(browser)
        browser.close()
