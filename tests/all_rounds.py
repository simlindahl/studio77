"""Play all 76 rounds through the UI. Clock jumps are confined to Studio77.Stage."""
import json
import os
import subprocess
from pathlib import Path
from time import monotonic
from playwright.sync_api import sync_playwright, expect
from first_act import click
from skew import SKEW

url = "http://127.0.0.1:5294"
out = Path("artifacts/all-rounds")
out.mkdir(parents=True, exist_ok=True)
plan = json.loads(Path("shows/kvall.json").read_text())
errors = []


def play(server, browser):
    tv, a, b = pages = [browser.new_page(viewport={"width": w, "height": h})
                        for w, h in [(1280, 720), (390, 844), (320, 568)]]
    for page in pages:
        page.set_default_timeout(7000)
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
                    click(phone, "Lås svar")
                elif kind == "room":
                    click(phone, "Ada")
                else:
                    if kind == "risk" and phone == a:
                        click(phone, "Dubbel")
                    pick = key if phone == a or kind == "majority" else (key+1) % len(item["options"])
                    click(phone, item["options"][pick])
                phone.locator(".locked").wait_for()
            if kind == "intro":
                tv.wait_for_function("n => performance.getEntriesByType('resource').filter(r=>r.name.includes('/intro/')).length >= n", arg=n)
            jump(elapsed + segment["answerSeconds"] + (5 if act == 1 and n == 1 else 0))
            expected = "Ada" if kind == "room" else str(key) if kind == "closest" else item["options"][key]
            for page in pages:
                expect(page.locator(".solution")).to_have_text(expected)
            if n == 1 or n == len(questions):
                tv.screenshot(path=out / f"{act}-{n}.png")
            print(act, n, kind, expected)
            elapsed += segment["answerSeconds"] + segment["revealSeconds"]
            jump(elapsed)
        if act < 4:
            tv.locator("#next-act").wait_for()
        assert elapsed == 900
    for page in pages:
        expect(page.locator(".winner")).to_contain_text("Ada")
        expect(page.locator(".player strong")).to_have_text(["9500", "1000"])
    assert not errors, errors
    print("ALL 76 OK")


with subprocess.Popen(["dotnet", "tests/Studio77.Stage/bin/Release/net10.0/Studio77.Stage.dll",
                       "--urls", url], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as host:
    try:
        assert host.stdout.readline().strip() == "ready"
        with sync_playwright() as pw:
            play(host, pw.chromium.launch(executable_path=os.getenv("CHROMIUM")))
    finally:
        host.terminate()
