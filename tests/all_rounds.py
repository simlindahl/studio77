"""Play all 76 rounds through the UI. Clock jumps are confined to Studio77.Stage."""
import json
import os
import subprocess
from pathlib import Path
from time import monotonic, sleep
from playwright.sync_api import sync_playwright, expect
from first_act import click
from skew import SKEW
from outage import disconnect
import feedback

from contextlib import contextmanager
from urllib.parse import urlparse

year = os.getenv("NEW_YEAR") == "1"
realtime = os.getenv("REALTIME") == "1"
url = "http://127.0.0.1:5294"
if realtime and os.getenv("STUDIO_TEST_URL"):
    url = os.environ["STUDIO_TEST_URL"].rstrip("/")
    target = urlparse(url)
    if (target.scheme != "https" or not target.hostname or target.path or target.username
            or target.password or target.query or target.fragment):
        raise ValueError("Expected the HTTPS origin of a dedicated test server")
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
        page.set_default_timeout(60000 if realtime else 15000 if mixed else 7000)
        if probe:
            feedback.install(page, delayed)
        if outages:
            page.add_init_script("""window.WebSocket = class extends WebSocket {
                constructor(...args) { super(...args); window.gameSocket = this; }
            };""")
        if not realtime:
            page.add_init_script("window.shiftMs = 0;" + SKEW.replace("OFFSET_MS", "window.shiftMs"))
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    if realtime:
        tv.add_init_script("""
        window.completedIntros = [];
        const OriginalAudio = window.Audio;
        window.Audio = class extends OriginalAudio {
            constructor(...args) {
                super(...args);
                this.addEventListener("ended", () => {
                    if (this.currentSrc.includes("/intro/"))
                        completedIntros.push([this.currentSrc, this.currentTime, this.duration, this.muted]);
                });
            }
        };
        """)
    tv.add_init_script("performance.setResourceTimingBufferSize(10000)")
    if year:
        tv.add_init_script("""
        window.cues = {};
        document.addEventListener("playing", e => {
            if (e.target.tagName !== "VIDEO") return;
            const key = e.target.currentSrc.split("/").pop();
            cues[key] = (cues[key] || 0) + 1;
        }, true);
        """)
    tv.goto(url)
    click(tv, "Nyårsspecial 2026" if year else "Spela hela kvällen")
    tv.locator(".qr").wait_for()
    tv.wait_for_function("""() => {
        const idle = document.querySelector('#continuity video');
        return idle?.muted && idle.currentTime > 0;
    }""")
    code = tv.locator("main h1").inner_text()
    for phone, name in [(a, "Ada"), (b, "Bo")]:
        phone.goto(url + "/?rum=" + code)
        phone.get_by_label("Ditt namn").fill(name)
        click(phone, "Gå med")
        phone.get_by_text("Du är med!").wait_for()

    if year:
        for page in pages:
            expect(page.locator("main")).to_have_attribute("data-program", "nyar-2026")
        expect(a.locator("#midnight")).to_have_count(0)

    # Exercise the wide TV layout before starting the game clock.
    if not realtime:
        tv.set_viewport_size({"width": 3840, "height": 2160})
        expect(tv.locator(".player")).to_have_count(2)
        assert tv.evaluate("""() => {
            const screen = document.querySelector('#continuity');
            const video = screen.querySelector('video');
            const row = document.querySelector('.player');
            return video.videoWidth === 1280 && video.videoHeight === 720 &&
                screen.offsetWidth >= 1200 && parseFloat(getComputedStyle(row).fontSize) >= 56 &&
                document.documentElement.scrollWidth <= innerWidth &&
                document.documentElement.scrollHeight <= innerHeight;
        }""")
        tv.set_viewport_size({"width": 1280, "height": 720})

    def advance(target):
        nonlocal skipped
        if realtime:
            sleep(max(0, started + target - monotonic() - 0.5))
            return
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
    timing_faults = []
    for act, prefix in enumerate(("first", "second", "third", "fourth"), 1):
        folder = Path("shows/nyar-2026" if year else "src/Studio77.Server/Episodes")
        questions = json.loads((folder / f"{prefix}-act.json").read_text())
        timing = [s for s in plan[act-1]["segments"] for _ in range(s["rounds"])]
        click(tv, "Starta showen" if act == 1 else f"Starta akt {act}")
        started, skipped, elapsed = monotonic(), 0, 0
        if act == 1:
            tv.get_by_text("Först ut · Fem sekunder", exact=True).wait_for()
            advance(5)
        for n, (item, segment) in enumerate(zip(questions, timing, strict=True), 1):
            kind, key = segment["id"], item["answer"]
            expect(tv.locator(".cue small")).to_have_text(f"FRÅGA {n} / {len(questions)}")
            expect(tv.locator("#continuity")).to_be_visible()
            if kind == "five":
                expect(tv.locator(".memory")).to_have_text(item["memory"])
                advance(elapsed + (10 if n == 1 else 5))
            expect(tv.locator("section h2")).to_have_text(item["prompt"])
            if year and kind == "picture":
                tv.wait_for_function("document.querySelector('.scene')?.naturalWidth > 0")
            if year and realtime:
                tv.wait_for_function("""() => {
                    const v = document.querySelector('#continuity video');
                    return v && !v.error && v.readyState >= 2;
                }""", timeout=5000)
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
                if realtime:
                    tv.wait_for_function("n => completedIntros.length >= n", arg=n, timeout=16000)
                    track, position, duration, muted = tv.evaluate("completedIntros.at(-1)")
                    print("Intro ended", n, round(position, 3), round(duration, 3), muted)
                    assert not muted and duration > 7 and abs(position - duration) < .15
            drop_tv = outages and act == 4 and n == 2
            if drop_tv:
                tv.context.set_offline(True)
                tv.evaluate("window.gameSocket.close()")
                expect(tv.locator("header small")).to_contain_text("ANSLUTER")
            advance(elapsed + segment["answerSeconds"] + (5 if act == 1 and n == 1 else 0))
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
            if realtime:
                drift = monotonic() - started - elapsed - segment["answerSeconds"]
                if act == 1 and n == 1:
                    drift -= 5
                print("Reveal drift", act, n, round(drift, 3))
                if abs(drift) > (5 if drop_tv else 1):
                    timing_faults.append(("reveal", act, n, drift))
            aside = {(2, 13): ("bulle", "Vilken bulle?"), (3, 3): ("klipp", "det här klipper vi bort.")}.get((act, n))
            if aside:
                clip, line = aside
                expect(tv.locator("#monitor video")).to_have_attribute("src", clip + ".webm")
                expect(tv.locator("#monitor .subtitle")).to_have_text(line)
                for phone in (a, b):
                    expect(phone.locator("#monitor, #continuity")).to_have_count(0)
                tv.screenshot(path=out / f"{clip}.png")
                print("Rune", clip, line)
            if n == 1 or n == len(questions):
                tv.screenshot(path=out / f"{act}-{n}.png")
            print(act, n, kind, expected)
            elapsed += segment["answerSeconds"] + segment["revealSeconds"]
            advance(elapsed)
        tv.locator("#next-act" if act < 4 else ".winner").wait_for()
        if realtime:
            duration = monotonic() - started
            print("Act seconds", act, round(duration, 3))
            if abs(duration - 900) > 1:
                timing_faults.append(("act", act, duration))
        if act < 4:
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
            if realtime:
                sleep(15)
        assert elapsed == 900
    for page in pages:
        expect(page.locator(".winner")).to_contain_text("Ada")
        expect(page.locator(".player strong")).to_have_text(["9500", "1000"])
    if realtime:
        intros = tv.evaluate("completedIntros")
        assert len(intros) == len({row[0] for row in intros}) == 6
    if year:
        if realtime:
            tv.wait_for_function("window.cues['slut.webm'] > 0", timeout=25000)
            print("Rune videos", tv.evaluate("window.cues"))
            assert tv.evaluate("window.cues['start.webm'] > 0")
            sleep(5)
        click(tv, "Tolvslaget")
        click(tv, "Starta nedräkning")
        expect(tv.locator("#twelve output")).to_have_text("2027", timeout=14000)
        tv.screenshot(path=out / "midnight.png")
        click(tv, "Stäng")
        expect(tv.locator(".winner")).to_contain_text("Ada")
        print("Countdown OK")
    assert not errors, errors
    assert not timing_faults, timing_faults
    if probe:
        feedback.summarize(pages, delayed)
    print("ALL 76 OK")


@contextmanager
def stage():
    if realtime:
        yield None  # The extracted server is started separately with production timings.
        return
    with subprocess.Popen(["dotnet", "tests/Studio77.Stage/bin/Release/net10.0/Studio77.Stage.dll",
                           "--urls", url], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as host:
        try:
            assert host.stdout.readline().strip() == "ready"
            yield host
        finally:
            host.terminate()


with stage() as host, sync_playwright() as pw:
    play(host, pw)
