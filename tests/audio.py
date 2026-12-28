"""Isolated browser test of the published TV director. Keep real media, clock and audio nodes."""

import os
from playwright.sync_api import sync_playwright

from direction import BASE

# Only the host markup is a fixture. All scripts and media come from the published server.
HOST = """<!doctype html><meta charset="utf-8">
<button id="start">Start</button><audio id="prize" src="/pris.mp3"></audio>
<div id="monitor"></div><script src="/studio.js"></script>"""

TRACE = """
const urls = new WeakMap();
window.audioLog = {decoded: [], nodes: [], media: [], overlap: []};
const read = Response.prototype.arrayBuffer;
Response.prototype.arrayBuffer = async function(...args) {
    const bytes = await read.apply(this, args);
    urls.set(bytes, new URL(this.url).pathname);
    return bytes;
};
const decode = BaseAudioContext.prototype.decodeAudioData;
BaseAudioContext.prototype.decodeAudioData = async function(bytes, ...args) {
    const path = urls.get(bytes);
    const buffer = await decode.call(this, bytes, ...args);
    urls.set(buffer, path);
    audioLog.decoded.push(path);
    return buffer;
};
const start = AudioBufferSourceNode.prototype.start;
AudioBufferSourceNode.prototype.start = function(...args) {
    const node = {file: urls.get(this.buffer), duration: this.buffer.duration,
                  remaining: (window.deadline - Date.now()) / 1000,
                  started: performance.now(), state: this.context.state};
    for (const media of document.querySelectorAll("video,audio")) {
        if (!media.paused && !media.ended && !media.muted)
            audioLog.overlap.push([node.file, media.currentSrc]);
    }
    this.addEventListener("ended", () => node.ended = performance.now());
    start.apply(this, args);
    audioLog.nodes.push(node);
};
for (const type of ["playing", "ended", "error"]) {
    document.addEventListener(type, event => {
        const media = event.target;
        if (!(media instanceof HTMLMediaElement) || media.muted) return;
        const path = new URL(media.currentSrc || media.src).pathname;
        audioLog.media.push([type, path]);
        if (type === "playing" && audioLog.nodes.some(node => !node.ended))
            audioLog.overlap.push(path);
    }, true);
}
"""


def scene(page, phase, number, seconds, reaction=None, *, muted=False, repeat=False):
    page.evaluate("""([phase, n, seconds, reaction, muted, repeat]) => {
        window.deadline = Date.now() + seconds * 1000;
        const args = [phase, n, muted, reaction, new Date(deadline).toISOString(), seconds];
        const ready = studio.direct(...args);
        if (repeat) studio.direct(...args);
        return ready;
    }""", [phase, number, seconds, reaction, muted, repeat])


def files(page):
    return page.evaluate("audioLog.nodes.map(n => n.file)")


def exercise(page):
    page.route(BASE + "qa-audio", lambda route: route.fulfill(content_type="text/html", body=HOST))
    page.add_init_script(TRACE)
    page.goto(BASE + "qa-audio")
    scene(page, "lobby", 0, 0)
    page.wait_for_function("audioLog.decoded.length >= 3", timeout=6000)
    assert sorted(page.evaluate("audioLog.decoded")) == ["/facit.mp3", "/final.mp3", "/tick.mp3"]
    page.locator("#start").click()
    scene(page, "picture", 1, 3)
    page.wait_for_function("audioLog.media.some(([e,f]) => e==='ended' && f==='/rune.webm')")
    assert files(page) == [], "Tick under greeting"

    scene(page, "reveal", 1, 5, "jubel")
    page.wait_for_function("document.querySelector('video[data-reaction]')?.currentTime > .4")
    scene(page, "reveal", 5, 5)
    page.wait_for_function("document.querySelector('video')?.currentTime > .4")
    assert files(page) == [], "Facit under speech"

    scene(page, "reveal", 6, 5, repeat=True)
    page.wait_for_function("audioLog.nodes[0]?.ended")
    assert files(page) == ["/facit.mp3"]
    page.evaluate("studio.mute(true)")
    scene(page, "reveal", 8, 5, muted=True)
    page.wait_for_timeout(250)
    page.evaluate("studio.mute(false)")
    scene(page, "final", 12, 12)
    page.wait_for_timeout(600)
    assert files(page) == ["/facit.mp3"], "Muted cue or short final"

    # Replace a countdown before its first tick. It must not leak into the final.
    scene(page, "closest", 11, 4)
    scene(page, "final", 12, 14, repeat=True)
    page.wait_for_function("audioLog.nodes[4]?.ended", timeout=15500)
    assert files(page) == ["/facit.mp3", "/final.mp3"] + ["/tick.mp3"] * 3
    nodes = page.evaluate("audioLog.nodes")
    assert 0 < nodes[0]["duration"] <= 1.3
    assert abs(nodes[1]["duration"] - 7) <= .05 and nodes[1]["remaining"] >= 13
    assert 6800 <= nodes[1]["ended"] - nodes[1]["started"] <= 7300
    for node, target in zip(nodes[2:], (3, 2, 1)):
        assert 0 < node["duration"] <= .35 and abs(node["remaining"] - target) <= .15, node
    assert all(n["state"] == "running" for n in nodes)

    scene(page, "reveal", 12, 5)
    page.wait_for_function("audioLog.nodes.length === 6")
    page.evaluate("studio.mute(true)")
    page.wait_for_function("audioLog.nodes[5].ended", timeout=450)
    page.evaluate("studio.mute(false)")
    scene(page, "result", 12, 0)
    page.wait_for_function("audioLog.media.some(([e,f]) => e==='ended' && f==='/tack.webm')", timeout=15000)
    log = page.evaluate("audioLog")
    assert not log["overlap"] and len(log["nodes"]) == 6, log
    assert log["media"][-4:] == [
        ["playing", "/pris.mp3"], ["ended", "/pris.mp3"],
        ["playing", "/tack.webm"], ["ended", "/tack.webm"]]
    assert all(event != "error" for event, _ in log["media"])


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_default_timeout(6500)
        try:
            exercise(page)
            assert not errors, errors
        finally:
            print(page.evaluate("window.audioLog"), errors, flush=True)
            browser.close()
