"""Use 6+2 s for screenshots or set FULL_SHOW=1 with default 35+15 s for a ten-minute run."""
import io
import os
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from zxingcpp import read_barcode
from pilot import ANSWERS, CITIES

encore = os.getenv("ENCORE") == "1"
names = ("Cia", "Dan") if encore else ("Ada", "Bo")
answers = (1, 3, 0, 2, 1, 84, 18, 125, 27, 42, 90, 777) if encore else ANSWERS
labels = ("Radio", "Kamera", "Skrivmaskin", "Telefon", "Skivspelare") if encore else CITIES

base = os.environ.get("STUDIO_TEST_URL", "http://127.0.0.1:5188/")
full = os.getenv("FULL_SHOW") == "1"
folder = Path("artifacts/encore" if encore else "artifacts/full" if full else "artifacts/screens")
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
        page.add_init_script("""window.mediaLog = [];
            for (const event of ["playing", "ended"]) {
                document.addEventListener(event, e => {
                    if (e.target instanceof HTMLMediaElement && !e.target.muted)
                        mediaLog.push([event, new URL(e.target.currentSrc).pathname]);
                }, true);
            }""")
    start = monotonic()
    tv.goto(base)
    tv.get_by_text("● DIREKT").wait_for()
    photo(tv, "start")
    click(tv, "Spela extranumret" if encore else "Skapa spel")
    qr = read_barcode(Image.open(io.BytesIO(tv.locator(".qr").screenshot())))
    assert qr and qr.text == base + "?rum=" + tv.locator("h1").inner_text()
    for page, name in zip((a, b), names):
        page.goto(qr.text)
        page.get_by_label("Ditt namn").fill(name)
        if page == b:
            click(page, "Hjärta")
            photo(page, "join")
        click(page, "Gå med")
        page.get_by_text("Du är med!").wait_for()
    tv.get_by_text("♥ " + names[1]).wait_for()
    photo(tv, "lobby")
    show_start = monotonic()
    click(tv, "Starta showen")
    print("Began", monotonic())
    print("Lobby seconds", monotonic() - start)
    tv.wait_for_function("document.querySelector('video')?.currentTime > .5")
    opening = os.getenv("WELCOME")
    if full or opening:
        for page in [tv, a, b]:
            page.get_by_text("Först ut · Bit för bit", exact=True).wait_for(timeout=2000)
            assert not page.locator("section button").count()
        photo(a, "welcome")
    photo(tv, "rune")
    if opening == "reload":
        tv.reload()
        tv.wait_for_function("""() => {
            const v = document.querySelector("#monitor video");
            return v && !v.paused && v.currentTime > .6;
        }""", timeout=3500)
        photo(tv, "resumed")
    elif opening == "pause":
        tv.locator("#monitor video").evaluate("v => v.pause()")
    if full or opening:
        tv.get_by_text("FRÅGA 1 / 12", exact=True).wait_for()
        assert not tv.locator("#monitor video, #monitor .subtitle").count()
        elapsed = monotonic() - show_start
        print("First question", elapsed)
        assert 4 <= elapsed < 6
        if opening in ("pause", "reload"):
            assert not errors, errors
            browser.close()
            raise SystemExit(0)
        assert ["ended", "/rune.webm"] in tv.evaluate("mediaLog")
    for i, correct in enumerate(answers, 1):
        tv.get_by_text(f"FRÅGA {i} / 12", exact=True).wait_for()
        for page, wins in [(a, i % 2), (b, not i % 2)]:
            if i <= len(labels):
                option = labels[i-1]
                page.get_by_role("button", name=option, exact=True).wait_for()
                if page == a:
                    photo(page, f"{i:02}-choices")
                if wins:
                    click(page, option)
                else:
                    page.locator("section button").nth((correct + 1) % 4).click()
            else:
                page.get_by_label("Din gissning").fill(str(correct if wins else correct + 4))
                click(page, "Lås svar")
            page.get_by_text("Svar låst", exact=False).wait_for()
        if i == 1:
            start = monotonic()
            assert not a.evaluate("mediaLog.length")
            a.reload()
            a.get_by_text(f"Svar låst · {labels[0]}").wait_for()
            resume = monotonic() - start
            print("Resume seconds", resume)
            assert resume < 5
            tv.locator("video").wait_for(state="detached")
        photo(tv, f"{i:02}-question")
        tv.locator(".solution").wait_for(timeout=45000)
        if full:
            deviation = monotonic() - show_start - ((i - 1) * 50 + 35 + (4 if i == 1 else 0))
            print("Reveal deviation", i, round(deviation, 3))
            assert abs(deviation) < 2
        if i <= len(labels):
            assert tv.locator(".scene").evaluate("img => img.naturalWidth > 0")
        expected = labels[i-1] if i <= len(labels) else str(correct)
        for page in [tv, a, b]:
            page.locator(".solution").wait_for()
            assert page.locator(".solution").inner_text() == expected
            rows = page.locator(".player").evaluate_all("""rows => rows.map(row => [
                row.querySelector("span").innerText.split(" ")[1], row.querySelector(".award").innerText
            ])""")
            award = "+200" if i == 12 else "+100"
            assert len(rows) == 2 and dict(rows) == {names[0]: award if i % 2 else "+0",
                                                     names[1]: "+0" if i % 2 else award}, rows
        photo(tv, f"{i:02}-reveal")
        photo(b, f"{i:02}-mobile")
        print(i, tv.locator(".solution").inner_text())
    for page in [tv, a, b]:
        page.get_by_text("Kvällens vinnare").wait_for()
        assert page.locator("h2").inner_text() == "♥ " + names[1]
        assert page.locator(".player strong").all_text_contents() == ["700", "600"]
    print("Finished", monotonic())
    elapsed = monotonic() - show_start
    print("Elapsed seconds from start", elapsed)
    if full:
        assert abs(elapsed - 600) < 2
    tv.wait_for_function("document.querySelector('#prize')?.currentTime > .4")
    for page in [a, b]:
        assert page.evaluate("!document.querySelector('#prize')?.currentTime")
    photo(tv, "result")
    photo(a, "result-mobile")
    tv.wait_for_function("mediaLog.some(([e,f]) => e==='ended' && f==='/tack.webm')", timeout=16000)
    assert tv.evaluate("mediaLog.slice(-4)") == [
        ["playing", "/pris.mp3"], ["ended", "/pris.mp3"],
        ["playing", "/tack.webm"], ["ended", "/tack.webm"]]
    assert all(not phone.evaluate("mediaLog.length") for phone in (a, b))
    if encore:
        click(tv, "Till starten")
        click(tv, "Skapa spel")
        tv.locator(".qr").wait_for()
        new_qr = read_barcode(Image.open(io.BytesIO(tv.locator(".qr").screenshot())))
        assert new_qr and new_qr.text != qr.text
        assert new_qr.text == base + "?rum=" + tv.locator("h1").inner_text()
        assert tv.locator(".player").count() == 0
    assert not errors, errors
    browser.close()
    print("OK")
