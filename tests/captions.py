"""Isolated TV director check using the published scripts, CSS, audio and video."""

import os

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:5188/"
HOST = """<!doctype html><meta charset="utf-8">
<link rel="stylesheet" href="/css/app.css">
<div id="app">
<header><strong>STUDIO <b>77</b></strong></header>
<main>
<audio id="prize" preload="auto" src="/pris.mp3"></audio>
<div id="monitor"></div>
<div class="stage">
<section><button id="start">Starta showen</button></section>
<aside><small>STÄLLNING</small><div class="player">Ada</div><div class="player">Bo</div></aside>
</div>
</main></div>
<script src="/studio.js"></script>"""

CLIPS = [
    ("rune", "picture", 1, "God afton!", "Rune här. I färg.", 1.82),
    ("bulle", "reveal", 5, "Bulle?", "Vilken bulle?", 2.17),
    ("klipp", "reveal", 9, "Ja …", "det här klipper vi bort.", 1.25),
    ("tack", "result", 12, "Tack för ikväll.", "Och god natt.", 2.42),
]

WATCH = """
window.captions = [];
window.ended = [];
new MutationObserver(() => {
    const video = document.querySelector("#monitor video");
    const text = document.querySelector("#monitor .subtitle")?.textContent.trim();
    if (!video || !text || captions.at(-1)?.text === text) return;
    captions.push({text, at: video.currentTime, file: new URL(video.src).pathname});
}).observe(document, {subtree:true, childList:true, characterData:true});
document.addEventListener("ended", ({target}) => {
    if (target instanceof HTMLMediaElement) ended.push(new URL(target.currentSrc).pathname);
}, true);
"""


def check_line(page, text):
    line = page.locator("#monitor .subtitle")
    expect(line).to_have_text(text, timeout=1600)
    expect(line).to_be_in_viewport(ratio=1)
    assert line.evaluate("""el => {
        const monitor = el.closest("#monitor").getBoundingClientRect();
        const label = el.getBoundingClientRect();
        const guests = document.querySelector("aside").getBoundingClientRect();
        return label.width > 0 && label.height > 0 && label.bottom <= guests.top &&
            label.top >= monitor.top && label.bottom <= monitor.bottom + .5 &&
            label.left >= monitor.left - .5 && label.right <= monitor.right + .5 &&
            el.scrollWidth <= el.clientWidth + 1 && el.scrollHeight <= el.clientHeight + 1;
    }"""), text
    assert page.locator(".reaction").count() == 0


def run(page, muted):
    page.goto(BASE + "qa-captions")
    page.evaluate("silent => studio.direct('lobby', 0, silent, null)", muted)
    expect(page.locator("#monitor .subtitle")).not_to_be_visible()
    assert page.evaluate("captions.length") == 0
    page.locator("#start").click()
    for name, phase, number, first, second, switch in CLIPS:
        page.evaluate("args => studio.direct(...args)", [phase, number, muted, None])
        path = "/" + name + ".webm"
        page.wait_for_function(
            """file => {
                const v = document.querySelector("#monitor video");
                return v && v.currentSrc.endsWith(file) && !v.paused && v.currentTime >= .2;
            }""", arg=path, timeout=10000)
        video = page.locator("#monitor video")
        assert video.evaluate("v => v.muted || v.volume === 0") == muted, name
        check_line(page, first)
        # Cross the nominal switch in wall time, while keeping playback time frozen.
        page.wait_for_function("t => document.querySelector('#monitor video').currentTime >= t",
                               arg=switch - .45)
        paused = video.evaluate("v => { v.pause(); return v.currentTime; }")
        assert paused < switch, (name, paused)
        page.wait_for_timeout(750)
        assert abs(video.evaluate("v => v.currentTime") - paused) < .05
        check_line(page, first)
        video.evaluate("v => v.play()")
        check_line(page, second)
        history = page.evaluate("file => captions.filter(c => c.file === file)", path)
        assert [c["text"] for c in history] == [first, second], history
        assert history[0]["at"] <= .2 and abs(history[1]["at"] - switch) <= .1, history
        page.wait_for_function("path => ended.includes(path)", arg=path, timeout=5000)
        expect(page.locator("#monitor video, .subtitle")).to_have_count(0)
        print(name, "muted", muted, history, flush=True)

    assert page.evaluate("ended") == [
        "/rune.webm", "/bulle.webm", "/klipp.webm", "/pris.mp3", "/tack.webm"]
    assert page.evaluate("captions.length") == 8


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_default_timeout(6000)
        page.route(BASE + "qa-captions", lambda route: route.fulfill(content_type="text/html", body=HOST))
        page.add_init_script(WATCH)
        for silent in (False, True):
            run(page, silent)
        assert not errors, errors
        browser.close()
