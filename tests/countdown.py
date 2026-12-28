"""Published smoke episode on port 5188, four-second questions and fifteen-second reveals."""

import json
import os
from datetime import datetime
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:5188/"
OUTPUT = Path("artifacts/countdown")
SCENES = (("Paris", "På håret"), ("100", "Minifinal"), ("50", "Prisutdelning"))

# Record every visible change, even while Playwright is capturing a different viewport.
WATCH = """
window.cues = [];
window.faults = [];
new MutationObserver(() => {
    const next = document.querySelector(".up-next");
    if (!next || !next.textContent.trim()) return;
    const label = next.textContent.trim();
    const question = document.querySelector(".cue small")?.textContent.trim();
    const solution = document.querySelector(".solution")?.textContent.trim();
    const rect = next.getBoundingClientRect();
    if (!solution || document.querySelector(".cue strong")?.textContent.trim() !== "FACIT")
        faults.push("timer outside reveal");
    if (rect.left < 0 || rect.top < 0 || rect.right > innerWidth || rect.bottom > innerHeight ||
        !rect.width || !rect.height || next.scrollWidth > next.clientWidth + 1)
        faults.push("timer outside viewport or clipped");
    if (cues.at(-1)?.label !== label || cues.at(-1)?.question !== question)
        cues.push({question, solution, label, at: Date.now()});
}).observe(document, {subtree:true, childList:true, characterData:true, attributes:true});
"""


def deadlines_from(tv):
    deadlines = {}

    def record(payload):
        if isinstance(payload, bytes):
            payload = payload.decode()
        for frame in payload.split("\x1e"):
            if not frame:
                continue
            message = json.loads(frame)
            if message.get("target") != "State":
                continue
            state = message["arguments"][0]
            if state["phase"] == "reveal":
                deadlines[state["number"]] = datetime.fromisoformat(
                    state["deadline"].replace("Z", "+00:00")).timestamp() * 1000

    tv.on("websocket", lambda socket: socket.on("framereceived", record))
    return deadlines


def content(page):
    return page.locator(".solution, .comment, .my-answer, .distance, .award").all_inner_texts()


def run(browser):
    errors = []
    tv = browser.new_page(viewport={"width": 1280, "height": 720})
    a, b = [browser.new_page(viewport={"width": 320, "height": 568}) for _ in range(2)]
    deadlines = deadlines_from(tv)
    for page in (tv, a, b):
        page.set_default_timeout(12000)
        page.add_init_script(WATCH)
        page.on("pageerror", lambda error: errors.append(str(error)))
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
    for number, (answer, title) in enumerate(SCENES, start=1):
        for page in (tv, a, b):
            page.get_by_text(f"FRÅGA {number} / 3", exact=True).wait_for()
            expect(page.locator(".up-next")).not_to_be_visible()
        if number == 1:
            a.get_by_role("button", name=answer, exact=True).click()
        else:
            field = a.get_by_label("Din gissning")
            field.fill(answer)
            field.press("Enter")
        expect(a.locator(".locked")).to_contain_text(answer)
        before = {}
        positions = {}
        for page, view in ((tv, "tv"), (a, "phone"), (b, "unanswered")):
            expect(page.locator(".solution")).to_have_text(answer, timeout=6000)
            expect(page.locator(".cue strong")).to_have_text("FACIT")
            expect(page.locator(".up-next")).not_to_be_visible()
            before[view] = content(page)
            positions[view] = page.locator(".solution").bounding_box()["y"]
            if page != b:
                page.screenshot(path=OUTPUT / f"{number}-{view}-before.png")

        tv.locator(".up-next").wait_for(timeout=12500)
        for page, view in ((tv, "tv"), (a, "phone"), (b, "unanswered")):
            timer = page.locator('.up-next[role="timer"][aria-live="off"]')
            expect(timer).to_be_visible(timeout=1200)
            assert content(page) == before[view], (number, view)
            shift = page.locator(".solution").bounding_box()["y"] - positions[view]
            print(number, view, "vertical shift", shift, flush=True)
            assert abs(shift) <= 1, (number, view, shift)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            if page != b:
                page.screenshot(path=OUTPUT / f"{number}-{view}-countdown.png")
        print(number, title, "reveal content retained", flush=True)

    for page, view in ((tv, "tv"), (a, "phone"), (b, "unanswered")):
        page.get_by_text("Kvällens vinnare", exact=True).wait_for()
        expect(page.locator(".up-next")).not_to_be_visible()
        changes, faults = page.evaluate("[cues, faults]")
        assert not faults, (view, faults)
        # A server transition can arrive just after the deadline. The title alone
        # may remain on screen then, but no stale zero-second countdown.
        for change in changes:
            if " om " not in change["label"]:
                n = int(change["question"].split()[1])
                assert change["label"] == SCENES[n - 1][1] and change["at"] >= deadlines[n] - 5
        changes = [change for change in changes if " om " in change["label"]]
        assert len(changes) == 15, (view, changes)
        errors_ms = []
        for i, change in enumerate(changes):
            number, index = divmod(i, 5)
            answer, title = SCENES[number]
            seconds = 5 - index
            assert change["question"] == f"FRÅGA {number + 1} / 3"
            assert change["solution"] == answer
            assert change["label"] == f"{title} om {seconds} s", change
            drift = change["at"] - (deadlines[number + 1] - seconds * 1000)
            assert -5 <= drift <= 300, (view, change, drift)
            errors_ms.append(round(drift))
        print(view, "15 transitions, delay in ms", errors_ms, flush=True)
    assert not errors, errors


if __name__ == "__main__":
    OUTPUT.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        run(browser)
        browser.close()
