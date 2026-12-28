"""Published pilot on port 5188. Show__QuestionSeconds=3 Show__RevealSeconds=5."""

import os
import subprocess
from pathlib import Path

from playwright.sync_api import sync_playwright

from direction import BASE, MOBILE

OUTPUT = Path("artifacts/reactions")
# The tie at 6 must not consume the reaction reserved for a later eligible reveal.
GUESSES = {
    1: ("Paris", "Paris"),
    2: ("London", "Dublin"),
    3: ("Stockholm", "Oslo"),
    4: ("Rom", "Pisa"),
    5: ("Boston", "New York"),
    6: (364, 366),
    7: (28, 31),
    11: (23, 25),
}
EXPECTED = {1: "jubel", 7: "vandning", 11: "lika"}
SWITCH = {"jubel": 1.80, "vandning": 1.91, "lika": 2.11}
LINES = {
    "jubel": ("Båda rätt!", "Dubbel konfetti."),
    "vandning": ("Ny ledare!", "Jag blinkade ju bara."),
    "lika": ("Lika nära.", "Jag har mätt."),
}
OBSERVER = """
window.cuts = [];
window.lines = {};
window.scenes = [];
for (const type of ["play", "ended", "error"]) {
    document.addEventListener(type, ({target: media}) => {
        if (!(media instanceof HTMLMediaElement)) return;
        // The start button primes the prize audio while muted.
        if (media.id === "prize" && !media.dataset.played) return;
        const path = new URL(media.currentSrc || media.src).pathname;
        cuts.push([type, path, media.muted || media.volume === 0]);
        if (type === "play" && media.dataset.reaction)
            scenes.push([path, document.querySelector(".cue small")?.textContent.trim(),
                         !!document.querySelector(".solution")]);
    }, true);
}
new MutationObserver(() => {
    const video = document.querySelector("video[data-reaction]");
    const caption = document.querySelector("#monitor .reaction");
    if (!video || !caption) return;
    const history = lines[video.dataset.reaction] ??= [];
    if (history.at(-1)?.[0] !== caption.textContent)
        history.push([caption.textContent, video.currentTime]);
}).observe(document, {subtree: true, childList: true, characterData: true});
"""
CLEAR = """() => !document.querySelector("video[data-reaction], .reaction")"""


def verify_streams():
    for name in LINES:
        streams = subprocess.check_output([
            "ffprobe", "-v", "error", "-rw_timeout", "5000000", "-show_entries",
            "stream=codec_type", "-of", "csv=p=0", BASE + name + ".webm",
        ], text=True, timeout=15).splitlines()
        assert sorted(streams) == ["audio", "video"], (name, streams)


def answer(page, value):
    if isinstance(value, str):
        page.get_by_role("button", name=value, exact=True).click()
    else:
        page.get_by_label("Din gissning").fill(str(value))
        page.get_by_role("button", name="Lås svar").click()
    page.get_by_text("Svar låst", exact=False).wait_for()


def verify_clip(tv, name):
    tv.wait_for_function(
        """name => {
            const v = document.querySelector("#monitor video.cutaway[data-reaction]");
            return v && v.currentSrc.endsWith("/" + name + ".webm") && !v.paused && v.currentTime > .35;
        }""", arg=name, timeout=3300)
    label = tv.locator("#monitor .reaction")
    first, second = LINES[name]
    assert label.is_visible() and label.inner_text().strip() == first, name
    tv.screenshot(path=OUTPUT / f"{name}-first.png")
    tv.get_by_text(second, exact=True).wait_for(timeout=3400)
    assert label.inner_text().strip() == second, name
    assert label.evaluate("""el => {
        const monitor = document.querySelector("#monitor").getBoundingClientRect();
        const video = document.querySelector("video[data-reaction]").getBoundingClientRect();
        const text = el.getBoundingClientRect();
        return video.width > 0 && video.height > 0 && text.top >= video.bottom - .5 &&
            text.bottom <= monitor.bottom + .5 && text.left >= monitor.left - .5 &&
            text.right <= monitor.right + .5 && el.scrollWidth <= el.clientWidth + 1 &&
            el.scrollHeight <= el.clientHeight + 1;
    }"""), name
    tv.screenshot(path=OUTPUT / f"{name}.png")
    changes = tv.evaluate("name => window.lines[name]", name)
    print(name, changes, flush=True)
    assert [entry[0] for entry in changes] == [first, second]
    assert changes[0][1] <= .1 and abs(changes[1][1] - SWITCH[name]) <= .1, changes
    playing = tv.locator("#monitor").bounding_box()
    tv.wait_for_function(CLEAR, timeout=3600)
    still = tv.locator("#monitor").bounding_box()
    assert all(abs(playing[key] - still[key]) <= 1 for key in ("width", "height")), (playing, still)


def run(browser):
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
    for i in range(1, 13):
        for page in [tv, a, b]:
            page.get_by_text(f"FRÅGA {i} / 12", exact=True).wait_for(timeout=10000)
            page.wait_for_function(CLEAR, timeout=500)
        if i in (6, 8):
            tv.locator("#sound").click()
            tv.locator(f'#sound[aria-pressed="{str(i == 6).lower()}"]').wait_for()
        if i in GUESSES:
            for page, value in zip([a, b], GUESSES[i]):
                answer(page, value)
        tv.locator(".solution").wait_for()
        if i in EXPECTED:
            verify_clip(tv, EXPECTED[i])
        else:
            assert tv.evaluate(CLEAR), i
        for mobile in [a, b]:
            mobile.locator(".solution").wait_for()
            assert mobile.evaluate(CLEAR) and not mobile.evaluate("window.mobileMedia")

    tv.get_by_text("Kvällens vinnare").wait_for()
    assert tv.evaluate(CLEAR)
    assert tv.locator(".player strong").all_text_contents() == ["600", "500"]
    tv.wait_for_function("cuts.some(([e,f]) => e==='ended' && f==='/tack.webm')", timeout=16000)
    scenes = tv.evaluate("window.scenes")
    assert scenes == [[f"/{name}.webm", f"FRÅGA {i} / 12", True]
                      for i, name in EXPECTED.items()], scenes
    cuts = tv.evaluate("window.cuts")
    expected = [["play", "/rune.webm", False]]
    for file in ("jubel.webm", "bulle.webm", "vandning.webm", "klipp.webm",
                 "lika.webm", "pris.mp3", "tack.webm"):
        for event in ("play", "ended"):
            expected.append([event, "/" + file, file == "vandning.webm"])
    # The accelerated first question can interrupt the four-second greeting.
    assert [e for e in cuts if e[:2] != ["ended", "/rune.webm"]] == expected, cuts
    for mobile in (a, b):
        assert not mobile.evaluate("window.mobileMedia")
    assert not errors, errors
    print("Three two-part captions, mute, unmute, fixed clips and prize sequence OK.", cuts)


if __name__ == "__main__":
    verify_streams()
    OUTPUT.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        run(browser)
        browser.close()
