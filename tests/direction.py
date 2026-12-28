"""Run against the published pilot on port 5188 with 3 s questions and 5 s reveals."""

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5188/"
OUTPUT = Path("artifacts/direction")

# Observe the real media clock. A muted prize preload on the start click is not a cue.
OBSERVER = """
const log = window.direction = {events: [], faults: [], frames: {}, positions: {}};
const fault = text => { if (!log.faults.includes(text)) log.faults.push(text); };
const path = media => new URL(media.currentSrc || media.src).pathname;
const clocks = new WeakMap();
for (const type of ["play", "timeupdate", "ended", "error"]) {
    document.addEventListener(type, event => {
        const media = event.target;
        if (!(media instanceof HTMLMediaElement) || media.muted) return;
        const file = path(media);
        if (type !== "timeupdate") log.events.push([type, file]);
        if (type === "error") fault("media error " + file);
        if (media.currentTime + 0.05 < clocks.get(media)) fault("restarted " + file);
        clocks.set(media, media.currentTime);
    }, true);
}

function observe() {
    const cue = document.querySelector(".cue small")?.textContent.trim();
    const reveal = !!document.querySelector(".solution");
    const result = !!document.querySelector("aside") && !!document.querySelector("section h1")
        && document.querySelector("section small")?.textContent.includes("PRISUTDELNING");
    if (reveal && (cue === "FRÅGA 5 / 12" || cue === "FRÅGA 9 / 12")) {
        const key = cue + (document.querySelector("video") ? " playing" : " still");
        const top = document.querySelector(".stage aside").getBoundingClientRect().top;
        log.positions[key] = top;
    }
    for (const video of document.querySelectorAll("video")) {
        const v = video.getBoundingClientRect();
        if (!v.width || !v.height || (!cue && !result)) continue;
        const file = path(video);
        if (file === "/rune.webm") {
            if (cue !== "FRÅGA 1 / 12" || reveal) fault("late greeting");
        } else {
            const number = {"/bulle.webm": 5, "/klipp.webm": 9}[file];
            if (!video.matches(".cutaway")) fault("wrong class " + file);
            if (number ? !reveal || cue !== "FRÅGA " + number + " / 12"
                       : file !== "/tack.webm" || !result) fault("wrong scene " + file);
        }
        if (v.left < 0 || v.top < 0 || v.right > innerWidth || v.bottom > innerHeight)
            fault("outside viewport " + file);
        for (const el of document.querySelectorAll(".stage section, .stage aside")) {
            const rect = el.getBoundingClientRect();
            if (v.left < rect.right && v.right > rect.left && v.top < rect.bottom && v.bottom > rect.top)
                fault("overlap " + file + " " + el.tagName);
        }
        if (video.currentTime > 0 && !video.paused)
            log.frames[file] = (log.frames[file] || 0) + 1;
    }
    requestAnimationFrame(observe);
}
requestAnimationFrame(observe);
"""

MOBILE = """
window.mobileMedia = false;
new MutationObserver(records => {
    for (const record of records) for (const node of record.addedNodes)
        if (node.matches?.("video, audio") || node.querySelector?.("video, audio"))
            window.mobileMedia = true;
}).observe(document, {subtree:true, childList:true});
"""


def capture(tv, clip):
    tv.wait_for_function(
        """name => [...document.querySelectorAll("video")].some(v =>
            v.currentSrc.endsWith("/" + name + ".webm") && !v.paused && v.currentTime > .4)""",
        arg=clip, timeout=10000)
    tv.screenshot(path=OUTPUT / f"{clip}.png")
    print(clip, tv.evaluate("window.direction"), flush=True)


def test(browser):
    errors = []
    tv, a, b = [browser.new_page(viewport={"width": w, "height": h})
                for w, h in [(1280, 720), (390, 844), (360, 740)]]
    for page in [tv, a, b]:
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.add_init_script(OBSERVER if page == tv else MOBILE)
    tv.goto(BASE)
    tv.get_by_role("button", name="Skapa spel").click()
    tv.locator(".qr").wait_for()
    invite = BASE + "?rum=" + tv.locator("section h1").inner_text()
    for page, name in [(a, "Ada"), (b, "Bo")]:
        page.goto(invite)
        page.get_by_label("Ditt namn").fill(name)
        page.get_by_role("button", name="Gå med", exact=True).click()
        page.get_by_text("Du är med!").wait_for()

    tv.locator("#start").click()
    tv.get_by_text("FRÅGA 1 / 12", exact=True).wait_for()
    capture(tv, "rune")
    a.get_by_role("button", name="Paris", exact=True).click()
    for number, clip in [(5, "bulle"), (9, "klipp")]:
        tv.get_by_text(f"FRÅGA {number} / 12", exact=True).wait_for(timeout=45000)
        tv.locator(".solution").wait_for()
        capture(tv, clip)
    tv.get_by_text("Kvällens vinnare").wait_for(timeout=40000)
    capture(tv, "tack")
    tv.wait_for_function("direction.events.some(([e,f]) => e==='ended' && f==='/tack.webm')")
    # Trigger another result render after the last clip ended.
    for mobile in (a, b):
        mobile.get_by_text("Kvällens vinnare").wait_for()
        assert not mobile.evaluate("window.mobileMedia")
    b.close()
    tv.get_by_text("Paus", exact=True).wait_for()
    tv.wait_for_timeout(600)  # Allow a wrongly restarted clip to emit its play event.
    log = tv.evaluate("window.direction")
    print(log, flush=True)
    assert not errors and not log["faults"], (errors, log)
    expected = [["play", "/rune.webm"]]
    for file in ("bulle.webm", "klipp.webm", "pris.mp3", "tack.webm"):
        expected.extend([["play", "/" + file], ["ended", "/" + file]])
    assert [e for e in log["events"] if e != ["ended", "/rune.webm"]] == expected
    for number in [5, 9]:
        key = f"FRÅGA {number} / 12"
        assert abs(log["positions"][key + " playing"] - log["positions"][key + " still"]) <= 1
    assert set(log["frames"]) == {"/rune.webm", "/bulle.webm", "/klipp.webm", "/tack.webm"}


if __name__ == "__main__":
    OUTPUT.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        test(browser)
        browser.close()
