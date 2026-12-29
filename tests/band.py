"""Exercise the host's score with real media in Chromium, served offline by Playwright."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
origin = "http://localhost/"
html = """<!doctype html>
<main><section class="intro">
    <button id="create">Skapa spel</button><button class="ghost">Gå med på mobilen</button>
</section></main>
<button id="start">Starta showen</button>
<p id="attendance">0/2 anslutna</p>
<audio id="prize" src="pris.mp3"></audio><div id="monitor"></div>
<script src="studio.js"></script>"""

# Observe actual buffers and gain automation without replacing the audio clock.
trace = """
window.tracks = [];
window.gains = [];
const start = AudioBufferSourceNode.prototype.start;
AudioBufferSourceNode.prototype.start = function(...args) {
    const track = { duration: this.buffer.duration, loop: this.loop, ended: false };
    this.addEventListener("ended", () => track.ended = true);
    tracks.push(track);
    return start.apply(this, args);
};
const create = AudioContext.prototype.createGain;
AudioContext.prototype.createGain = function(...args) {
    const strip = create.apply(this, args);
    gains.push(strip.gain);
    return strip;
};
"""


def serve(route):
    name = route.request.url.removeprefix(origin)
    if not name:
        return route.fulfill(content_type="text/html", body=html)
    if "/" in name:
        return route.abort()
    folder = root / ("src/Studio77.Client/wwwroot" if name.endswith(".js") else "media")
    route.fulfill(path=folder / name)


def test(page):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.route(origin + "**", serve)
    page.add_init_script(trace)
    page.set_default_timeout(7000)
    page.goto(origin)
    page.click(".ghost")
    assert page.evaluate("!gains.length"), "The mobile invitation must stay quiet"
    page.click("#create")
    page.evaluate("studio.direct('lobby',0,false,null)")
    page.wait_for_function("tracks.length === 2")
    loop, title = sorted(page.evaluate("tracks"), key=lambda item: not item["loop"])
    assert loop["loop"] and abs(loop["duration"] - 32) < .05
    assert not title["loop"] and abs(title["duration"] - 5) < .05
    page.evaluate("document.querySelector('#attendance').textContent = '2/2 anslutna'")
    page.wait_for_function("tracks.length === 3")
    assert abs(page.evaluate("tracks[2].duration") - 3.5) < .05
    page.wait_for_function("tracks.find(t => !t.loop).ended && gains.some(g => g.value > .35 && g.value < .4)")
    page.click("#start")
    page.evaluate("studio.direct('welcome',0,false,null)")
    page.wait_for_function("document.querySelector('video')?.currentTime > .3")
    assert page.evaluate("tracks.length === 4 && gains.at(-1).value < .06"), "Music masks greeting"
    page.wait_for_function("document.querySelector('video')?.ended && gains.at(-1).value > .3")
    page.evaluate("studio.direct('picture',1,false,null)")
    assert page.evaluate("!document.querySelector('#monitor video')"), "Greeting leaked into question"
    page.evaluate("studio.direct('interval',0,false,null)")
    page.wait_for_function("tracks.at(-1).loop")
    page.evaluate("studio.mute(true)")
    assert page.evaluate("gains[0].value === 0")
    page.evaluate("studio.mute(false)")
    assert page.evaluate("gains[0].value === 1 && tracks.at(-1).loop")
    page.evaluate("studio.direct('result',0,false,null)")
    page.wait_for_function("document.querySelector('video')?.src.endsWith('tack.webm')", timeout=14000)
    assert page.evaluate("tracks.at(-1).loop"), "Applause before Rune's sign-off"
    page.wait_for_function("!document.querySelector('video') && !tracks.at(-1).loop")
    assert abs(page.evaluate("tracks.at(-1).duration") - 3.5) < .05
    assert not errors, errors
    print("Band OK: mobile, title, loop, attendance, ducking, interval, mute, closing applause")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        try:
            test(browser.new_page())
        finally:
            browser.close()
