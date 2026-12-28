"""Use 6+2 s for screenshots or set FULL_SHOW=1 with default 35+15 s for a ten-minute run."""
import io
import os
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from zxingcpp import read_barcode
from pilot import ANSWERS, CITIES

base = "http://127.0.0.1:5188/"
full = os.getenv("FULL_SHOW") == "1"
folder = Path("artifacts/full" if full else "artifacts/screens")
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
            click(page, "Hjärta")
            photo(page, "join")
        click(page, "Gå med")
        page.get_by_text("Du är med!").wait_for()
    tv.get_by_text("♥ Bo").wait_for()
    photo(tv, "lobby")
    show_start = monotonic()
    click(tv, "Starta showen")
    print("Lobby seconds", monotonic() - start)
    tv.wait_for_function("document.querySelector('video')?.currentTime > .5")
    photo(tv, "rune")
    for i, correct in enumerate(ANSWERS, 1):
        tv.get_by_text(f"FRÅGA {i} / 12", exact=True).wait_for()
        for page, wins in [(a, i % 2), (b, not i % 2)]:
            if i <= len(CITIES):
                city = CITIES[i-1]
                page.get_by_role("button", name=city, exact=True).wait_for()
                if page == a:
                    photo(page, f"{i:02}-choices")
                if wins:
                    click(page, city)
                else:
                    page.locator("section button").nth((correct + 1) % 4).click()
            else:
                page.get_by_label("Din gissning").fill(str(correct if wins else correct + 4))
                click(page, "Lås svar")
            page.get_by_text("Svar låst", exact=False).wait_for()
        if i == 1:
            start = monotonic()
            a.reload()
            a.get_by_text("Svar låst · Paris").wait_for()
            print("Resume seconds", monotonic() - start)
            tv.locator("video").wait_for(state="detached")
        photo(tv, f"{i:02}-question")
        tv.locator(".solution").wait_for(timeout=45000)
        if full:
            deviation = monotonic() - show_start - ((i - 1) * 50 + 35)
            print("Reveal deviation", i, round(deviation, 3))
            assert abs(deviation) < 2
        if i <= len(CITIES):
            assert tv.locator(".scene").evaluate("img => img.naturalWidth > 0")
        photo(tv, f"{i:02}-reveal")
        photo(b, f"{i:02}-mobile")
        print(i, tv.locator(".solution").inner_text())
    for page in [tv, a, b]:
        page.get_by_text("Kvällens vinnare").wait_for()
        assert "Bo" in page.locator("h2").inner_text()
        assert page.locator(".player strong").all_text_contents() == ["700", "600"]
    elapsed = monotonic() - show_start
    print("Elapsed seconds from start", elapsed)
    if full:
        assert abs(elapsed - 600) < 2
    tv.wait_for_function("document.querySelector('#prize')?.currentTime > .4")
    for page in [a, b]:
        assert page.evaluate("!document.querySelector('#prize')?.currentTime")
    photo(tv, "result")
    photo(a, "result-mobile")
    assert not errors, errors
    browser.close()
    print("OK")
