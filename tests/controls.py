"""Published smoke episode on port 5188. Show__Smoke=true, 6 s questions, 3 s reveals."""

import json
import os

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:5188/"


def track(page):
    sent = []

    def observe(payload):
        if isinstance(payload, bytes):
            payload = payload.decode()
        for frame in payload.split("\x1e"):
            if not frame:
                continue
            message = json.loads(frame)
            if message.get("target") == "Submit":
                sent.append(message["arguments"][1])

    page.on("websocket", lambda socket: socket.on("framesent", observe))
    return sent


def fits(page):
    assert page.evaluate("innerWidth === 320 && document.documentElement.scrollWidth <= innerWidth")


def locked(page, answer):
    expect(page.locator(".locked[role=status]")).to_have_text(f"Svar låst · {answer}")
    expect(page.locator(".pending, .choices button, section input")).to_have_count(0)
    fits(page)


def reveal(tv, a, b, correct, left, right):
    for page in (tv, a, b):
        expect(page.locator(".solution")).to_have_text(str(correct), timeout=9000)
    expect(tv.locator(".my-answer")).to_have_count(0)
    for page, answer in ((a, left), (b, right)):
        text = "Inget svar" if answer is None else f"Ditt svar · {answer}"
        expect(page.locator(".my-answer")).to_have_text(text)
        expect(page.locator(".my-answer")).to_be_in_viewport(ratio=1)
        fits(page)
    for page in (tv, a, b):
        values = sorted(page.locator(".award").all_text_contents())
        assert values == ["+0", "+200" if correct == 50 else "+100"], values
    if correct == 100:
        a.screenshot(path="artifacts/award-mobile.png", full_page=True)
    print("Reveal OK", correct, left, right, flush=True)


def check(browser):
    errors = []
    tv = browser.new_page(viewport={"width": 1280, "height": 720})
    a, b = [browser.new_page(viewport={"width": 320, "height": 568}) for _ in range(2)]
    for page in (tv, a, b):
        page.set_default_timeout(12000)
        page.on("pageerror", lambda error: errors.append(str(error)))
    left, right = track(a), track(b)
    tv.goto(BASE)
    tv.get_by_role("button", name="Skapa spel").click()
    tv.locator(".qr").wait_for()
    invite = BASE + "?rum=" + tv.locator("section h1").inner_text()
    for page, name in ((a, "Ada"), (b, "Bo")):
        page.goto(invite)
        page.get_by_label("Ditt namn").fill(name)
        page.get_by_role("button", name="Gå med", exact=True).click()
        page.get_by_text("Du är med!", exact=True).wait_for()

    tv.locator("#start").click()
    choices = a.locator("section .choices button")
    expect(choices).to_have_count(4, timeout=10000)
    heights = choices.evaluate_all("buttons => buttons.map(b => b.getBoundingClientRect().height)")
    assert min(heights) >= 48, heights
    for button in choices.all():
        expect(button).to_be_in_viewport(ratio=1)
    fits(a)
    print("Choice heights", heights, flush=True)
    # Dispatch competing answers within one JavaScript turn, before any server round trip.
    choices.evaluate_all("buttons => { buttons[2].click(); buttons[3].click(); }")
    locked(a, "Paris")
    expect(b.locator(".choices button")).to_have_count(4)
    reveal(tv, a, b, "Paris", "Paris", None)
    assert left == [2] and right == [], (left, right)

    field = a.get_by_label("Din gissning")
    submit = a.get_by_role("button", name="Lås svar", exact=True)
    field.wait_for()
    expect(field).to_have_attribute("inputmode", "numeric")
    expect(submit).to_be_disabled()
    for invalid in ("xyz", "9.4", "2147483648", "-2147483649"):
        field.fill(invalid)
        expect(a.locator("#guess-help")).to_be_visible()
        expect(submit).to_be_disabled()
        field.press("Enter")
        expect(field).to_be_visible()
    field.fill("103")
    field.press("Enter")
    locked(a, 103)
    b.get_by_label("Din gissning").fill("94")
    b.get_by_role("button", name="Lås svar", exact=True).click()
    locked(b, 94)
    reveal(tv, a, b, 100, 103, 94)
    assert left == [2, 103] and right == [94], (left, right)

    expect(field).to_have_value("", timeout=6000)
    field.fill("2147483648")
    a.get_by_role("button", name="Byt tecken").click()
    expect(field).to_have_value("-2147483648")
    field.press("Enter")
    locked(a, -2147483648)
    b.get_by_label("Din gissning").fill("50")
    b.get_by_label("Din gissning").press("Enter")
    locked(b, 50)
    reveal(tv, a, b, 50, -2147483648, 50)
    expect(a.locator(".distance")).to_have_text("Avstånd · 2147483698")
    expect(b.locator(".distance")).to_have_text("Mitt i prick!")
    fits(a)
    assert left == [2, 103, -2147483648] and right == [94, 50], (left, right)
    tv.get_by_text("Delad seger!", exact=True).wait_for()
    expect(tv.locator(".player strong")).to_have_text(["200", "200"])
    assert not errors, errors
    print("Controls OK. Actual Submit values", left, right)


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        check(browser)
        browser.close()
