"""Play all 76 rounds through the UI. Clock jumps are confined to Studio77.Stage."""
import json
import os
import subprocess
from pathlib import Path
from time import monotonic
from playwright.sync_api import sync_playwright, expect
from first_act import click
from skew import SKEW
from outage import disconnect
import feedback

url = "http://127.0.0.1:5294"
out = Path("artifacts/all-rounds")
out.mkdir(parents=True, exist_ok=True)
plan = json.loads(Path("shows/kvall.json").read_text())
errors = []
probe = os.getenv("FEEDBACK") in ("1", "delay")
delayed = os.getenv("FEEDBACK") == "delay"
mixed = os.getenv("MIXED") == "1"
outages = os.getenv("OUTAGES") == "1"


def play(server, pw):
    chromium = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    left = pw.webkit.launch() if mixed else chromium
    right = pw.firefox.launch() if mixed else chromium
    print("Engines", [(b.browser_type.name, b.version) for b in (chromium, left, right)])
    tv = chromium.new_page(viewport={"width": 1280, "height": 720})
    a = left.new_page(viewport={"width": 390, "height": 844}, has_touch=mixed, is_mobile=mixed)
    b = right.new_page(viewport={"width": 320, "height": 568}, has_touch=mixed)
    pages = [tv, a, b]

    def answer(phone, label):
        if mixed:
            phone.get_by_role("button", name=label, exact=True).tap()
        else:
            click(phone, label)

    for page in pages:
        page.set_default_timeout(15000 if mixed else 7000)
        if probe:
            feedback.install(page, delayed)
        if outages:
            page.add_init_script("""window.WebSocket = class extends WebSocket {
                constructor(...args) { super(...args); window.gameSocket = this; }
            };""")
        page.add_init_script("window.shiftMs = 0;" + SKEW.replace("OFFSET_MS", "window.shiftMs"))
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    tv.goto(url)
    click(tv, "Spela hela kvällen")
    tv.locator(".qr").wait_for()
    code = tv.locator("main h1").inner_text()
    for phone, name in [(a, "Ada"), (b, "Bo")]:
        phone.goto(url + "/?rum=" + code)
        phone.get_by_label("Ditt namn").fill(name)
        click(phone, "Gå med")
        phone.get_by_text("Du är med!").wait_for()

    def jump(target):
        nonlocal skipped
        delta = target - int(monotonic() - started) - skipped + 1
        assert delta > 0, (target, skipped)
        for page in pages:
            page.evaluate("seconds => window.shiftMs += seconds * 1000", delta)
        print(delta, file=server.stdin, flush=True)
        assert server.stdout.readline().strip() == "advanced"
        skipped += delta

    if probe:
        for page in pages:
            page.evaluate("beginFrames()")
    for act, prefix in enumerate(("first", "second", "third", "fourth"), 1):
        questions = json.loads(Path(f"src/Studio77.Server/Episodes/{prefix}-act.json").read_text())
        timing = [s for s in plan[act-1]["segments"] for _ in range(s["rounds"])]
        click(tv, "Starta showen" if act == 1 else f"Starta akt {act}")
        started, skipped, elapsed = monotonic(), 0, 0
        if act == 1:
            tv.get_by_text("Först ut · Fem sekunder", exact=True).wait_for()
            jump(5)
        for n, (item, segment) in enumerate(zip(questions, timing, strict=True), 1):
            kind, key = segment["id"], item["answer"]
            expect(tv.locator(".cue small")).to_have_text(f"FRÅGA {n} / {len(questions)}")
            if kind == "five":
                expect(tv.locator(".memory")).to_have_text(item["memory"])
                jump(elapsed + (10 if n == 1 else 5))
            expect(tv.locator("section h2")).to_have_text(item["prompt"])
            for phone in (a, b):
                if kind == "closest":
                    phone.get_by_label("Din gissning").fill(str(key if phone == a else key + 1))
                    answer(phone, "Lås svar")
                elif kind == "room":
                    answer(phone, "Ada")
                else:
                    if kind == "risk" and phone == a:
                        answer(phone, "Dubbel")
                    pick = key if phone == a or kind == "majority" else (key+1) % len(item["options"])
                    answer(phone, item["options"][pick])
                phone.locator(".locked").wait_for()
            if outages and kind == "risk" and n == 1:
                disconnect(a, 10)
                expect(a.locator(".locked")).to_contain_text("Dubbel")
                expect(a.locator(".locked")).to_contain_text(item["options"][key])
                expect(tv.locator(".player")).to_have_count(2)
            if kind == "intro":
                tv.wait_for_function("n => performance.getEntriesByType('resource').filter(r=>r.name.includes('/intro/')).length >= n", arg=n)
            drop_tv = outages and act == 4 and n == 2
            if drop_tv:
                tv.context.set_offline(True)
                tv.evaluate("window.gameSocket.close()")
                expect(tv.locator("header small")).to_contain_text("ANSLUTER")
            jump(elapsed + segment["answerSeconds"] + (5 if act == 1 and n == 1 else 0))
            if drop_tv:
                a.locator(".solution").wait_for()
                reset = monotonic()
                tv.context.set_offline(False)
                expect(tv.locator("header small")).to_contain_text("DIREKT")
                tv.locator(".solution").wait_for()
                print("TV back at reveal", round(monotonic() - reset, 3))
                assert monotonic() - reset < 5
            expected = "Ada" if kind == "room" else str(key) if kind == "closest" else item["options"][key]
            for page in pages:
                expect(page.locator(".solution")).to_have_text(expected)
            aside = {(2, 13): ("bulle", "Vilken bulle?"), (3, 3): ("klipp", "det här klipper vi bort.")}.get((act, n))
            if aside:
                clip, line = aside
                expect(tv.locator("#monitor video")).to_have_attribute("src", clip + ".webm")
                expect(tv.locator("#monitor .subtitle")).to_have_text(line)
                for phone in (a, b):
                    expect(phone.locator("#monitor")).to_have_count(0)
                tv.screenshot(path=out / f"{clip}.png")
                print("Rune", clip, line)
            if n == 1 or n == len(questions):
                tv.screenshot(path=out / f"{act}-{n}.png")
            print(act, n, kind, expected)
            elapsed += segment["answerSeconds"] + segment["revealSeconds"]
            jump(elapsed)
        if act < 4:
            tv.locator("#next-act").wait_for()
            expect(tv.locator("section .interval ~ h2")).to_have_css("animation-duration", "0.46s")
            if outages and act == 3:
                b.context.set_offline(True)
                b.evaluate("window.gameSocket.close()")
                expect(b.locator("header small")).to_contain_text("ANSLUTER")
                expect(tv.locator("#next-act")).to_be_disabled()
                reset = monotonic()
                b.context.set_offline(False)
                expect(b.locator("header small")).to_contain_text("DIREKT")
                expect(tv.locator("#next-act")).to_be_enabled()
                print("Pause reconnected", round(monotonic() - reset, 3))
                assert monotonic() - reset < 5
                expect(b.locator(".act-label")).to_have_text("AKT 3 / 4")
                print("Pause protected")
        assert elapsed == 900
    for page in pages:
        expect(page.locator(".winner")).to_contain_text("Ada")
        expect(page.locator(".player strong")).to_have_text(["9500", "1000"])
    assert not errors, errors
    if probe:
        feedback.summarize(pages, delayed)
    print("ALL 76 OK")


with subprocess.Popen(["dotnet", "tests/Studio77.Stage/bin/Release/net10.0/Studio77.Stage.dll",
                       "--urls", url], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as host:
    try:
        assert host.stdout.readline().strip() == "ready"
        with sync_playwright() as pw:
            play(host, pw)
    finally:
        host.terminate()
