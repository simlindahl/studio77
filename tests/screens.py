"""Local published show with 10-second questions and 3-second reveals."""
import io
import os
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from zxingcpp import read_barcode

base = "http://127.0.0.1:5188/"
folder = Path("artifacts/screens")
folder.mkdir(exist_ok=True, parents=True)
errors = []


def photo(page, name):
    page.screenshot(path=folder / f"{name}.png", full_page=True)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), name


def click(page, label):
    page.get_by_role("button", name=label, exact=True).click()


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    tv, a, b = [browser.new_page(viewport={"width": w, "height": h})
                for w, h in [(1280, 720), (390, 844), (360, 740)]]
    for page in [tv, a, b]:
        page.set_default_timeout(20000)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
        page.on("console", lambda m: print(m.text[:300]) if m.type == "error" else None)
    start = monotonic()
    tv.goto(base)
    tv.get_by_text("● DIREKT").wait_for()
    photo(tv, "start")
    click(tv, "Skapa spel")
    qr = read_barcode(Image.open(io.BytesIO(tv.locator(".qr").screenshot())))
    assert qr and qr.text == base + "?rum=" + tv.locator("h1").inner_text()
    for page, name in [(a, "Ada"), (b, "Bo")]:
        page.goto(qr.text)
        page.get_by_label("Ditt namn").fill(name)
        if page == b:
            click(page, "♥")
            photo(page, "join")
        click(page, "Gå med")
        page.get_by_text("Du är med!").wait_for()
    tv.get_by_text("♥ Bo").wait_for()
    photo(tv, "lobby")
    click(tv, "Starta showen")
    print("Lobby seconds", monotonic() - start)
    tv.wait_for_function("document.querySelector('video')?.currentTime > .5")
    photo(tv, "rune")
    photo(a, "choices")
    click(a, "Paris")
    click(b, "Rom")
    a.get_by_text("Svar låst · Paris").wait_for()
    start = monotonic()
    a.reload()
    a.get_by_text("Svar låst · Paris").wait_for()
    print("Resume seconds", monotonic() - start)
    tv.locator("video").wait_for(state="detached")
    photo(tv, "city")
    tv.get_by_text("Paris", exact=True).wait_for()
    photo(tv, "answer")
    for phase, answers in [("closest", ["94", "103"]), ("final", ["49", "50"])]:
        for page, answer in zip([a, b], answers):
            page.get_by_label("Din gissning").fill(answer)
            click(page, "Lås svar")
            page.get_by_text("Svar låst · " + answer).wait_for()
        photo(tv, phase)
        photo(b, phase + "-mobile")
    for page in [tv, a, b]:
        page.get_by_text("Kvällens vinnare").wait_for()
        assert "Bo" in page.locator("h2").inner_text()
        assert page.locator(".player strong").all_text_contents() == ["300", "100"]
    photo(tv, "result")
    photo(a, "result-mobile")
    assert not errors, errors
    browser.close()
    print("OK")
