"""Published smoke episode on port 5188. 15 s questions, 8 s reveals. No server clock changes."""

import json
import math
import os
from datetime import datetime
from time import time

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:5188/"
OFFSETS = (90, -120, 0)
# Change only wall time on each page. Preserve parsing, explicit dates, timers and performance.now.
SKEW = """
(() => {
    const Original = Date;
    const shifted = () => Original.now() + OFFSET_MS;
    window.Date = new Proxy(Original, {
        get(target, key) { return key === "now" ? shifted : Reflect.get(target, key); },
        apply() { return new Original(shifted()).toString(); },
        construct(target, args) { return new Original(...(args.length ? args : [shifted()])); }
    });
})();
"""


def observe_deadlines(tv):
    deadlines = {}

    def record(payload):
        if isinstance(payload, bytes):
            payload = payload.decode()
        for frame in payload.split("\x1e"):
            if not frame:
                continue
            message = json.loads(frame)
            if message.get("target") == "State":
                state = message["arguments"][0]
                if state["deadline"]:
                    key = (state["number"], state["phase"])
                    deadlines[key] = datetime.fromisoformat(
                        state["deadline"].replace("Z", "+00:00")).timestamp()

    tv.on("websocket", lambda socket: socket.on("framereceived", record))
    return deadlines


def sample_at(tv, timestamp):
    delay = timestamp - time()
    assert delay > -.8, ("Missed sample", delay)
    if delay > 0:
        tv.wait_for_timeout(delay * 1000)


def clocks(pages, deadline):
    values = []
    for page, offset in zip(pages, OFFSETS):
        now, date, label = page.evaluate("""() => [
            Date.now(), +new Date(), document.querySelector(".cue strong").textContent]""")
        assert abs(now - date) < 10 and abs(now / 1000 - time() - offset) < .3
        assert label.endswith(" s"), label
        values.append(int(label[:-2]))
    expected = math.ceil(deadline - time())
    opened = pages[0].locator(".shutter.is-open").count()
    print("Seconds", values, "expected", expected, "open cells", opened, flush=True)
    assert max(values) - min(values) <= 1 and all(abs(v - expected) <= 1 for v in values)
    return opened


def check(browser):
    errors = []
    tv = browser.new_page(viewport={"width": 1280, "height": 720})
    a, b = [browser.new_page(viewport={"width": 320, "height": 568}) for _ in range(2)]
    pages = (tv, a, b)
    deadlines = observe_deadlines(tv)
    for page, offset in zip(pages, OFFSETS):
        page.set_default_timeout(12000)
        page.add_init_script(SKEW.replace("OFFSET_MS", str(offset * 1000)))
        page.on("pageerror", lambda error: errors.append(str(error)))
    tv.add_init_script("""window.ticks = [];
        const start = AudioBufferSourceNode.prototype.start;
        AudioBufferSourceNode.prototype.start = function(...args) {
            if (this.buffer.duration < .35) ticks.push(Date.now());
            return start.apply(this, args);
        };""")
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
    for page in pages:
        page.get_by_text("FRÅGA 1 / 3", exact=True).wait_for()
    tv.locator(".shutter").first.wait_for(state="attached")
    end = deadlines[1, "picture"]
    sample_at(tv, end - 13 + .65)
    assert clocks(pages, end) == 3
    a.get_by_role("button", name="Paris", exact=True).click()
    expect(a.locator(".locked")).to_have_text("Svar låst · Paris")
    a.reload()
    expect(a.locator(".locked")).to_have_text("Svar låst · Paris", timeout=5000)
    expect(tv.locator(".player")).to_have_count(2)
    for remaining, cells in [(9, 6), (6, 9), (2, 12)]:
        sample_at(tv, end - remaining + .65)
        assert clocks(pages, end) == cells
        for phone in (a, b):
            assert not phone.locator(".scene").count()

    for page in pages:
        expect(page.locator(".solution")).to_have_text("Paris")
        expect(page.locator(".cue strong")).to_have_text("FACIT")
        expect(page.locator(".up-next")).not_to_be_visible()
    expect(a.locator(".my-answer")).to_have_text("Ditt svar · Paris")
    expect(b.locator(".my-answer")).to_have_text("Inget svar")
    ticks = [end - (t / 1000 - OFFSETS[0]) for t in tv.evaluate("ticks")]
    print("Seconds left at audio ticks", ticks)
    assert len(ticks) == 3 and all(abs(t - s) < .2 for t, s in zip(ticks, [3, 2, 1]))
    reveal_end = deadlines[1, "reveal"]
    for seconds in (5, 3, 1):
        sample_at(tv, reveal_end - seconds + .45)
        for page in pages:
            assert page.locator(".up-next").inner_text(timeout=300) == f"På håret om {seconds} s"
    for page in pages:
        page.get_by_text("FRÅGA 2 / 3", exact=True).wait_for()
        expect(page.locator(".up-next")).not_to_be_visible()
    next_end = deadlines[2, "closest"]
    sample_at(tv, next_end - 13 + .65)
    assert clocks(pages, next_end) == 0
    assert not errors, errors
    print("Clock skew, reconnect, answer, reveal and next question OK")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        check(browser)
        browser.close()
