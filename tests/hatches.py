"""Published pilot on port 5188, eight-second questions and two-second reveals."""

import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from pilot import CITIES

BASE = "http://127.0.0.1:5188/"
OUTPUT = Path("artifacts/hatches")
PATTERNS = [
    (2, 8, 10, 4, 7, 9, 1, 6, 11, 3, 5, 12),
    (1, 6, 12, 3, 8, 10, 2, 5, 11, 4, 7, 9),
    (3, 5, 11, 1, 7, 10, 4, 6, 9, 2, 8, 12),
    (2, 7, 9, 4, 6, 11, 1, 8, 12, 3, 5, 10),
    (3, 6, 12, 1, 7, 11, 2, 8, 9, 4, 5, 10),
]

# Record transitions independently of screenshot and Playwright timing.
WATCH = """
window.steps = [];
window.leaks = [];
new MutationObserver(() => {
    const cue = document.querySelector(".cue small")?.textContent.trim();
    if (!cue || document.querySelector(".solution")) return;
    if (document.querySelector(".choices") && document.querySelector(".scene, .shutters"))
        leaks.push(cue);
    const cells = [...document.querySelectorAll(".shutter.is-open")].map(c => Number(c.dataset.cell));
    if (cells.length && (steps.at(-1)?.cue !== cue || steps.at(-1)?.count !== cells.length))
        steps.push({cue, count: cells.length, at: performance.now()});
}).observe(document, {subtree:true, childList:true, attributes:true});
"""

GRID = """() => {
    const image = document.querySelector(".scene");
    const box = image.getBoundingClientRect();
    const cells = [...document.querySelectorAll(".shutters .shutter")];
    return cells.map((cell, index) => {
        const grid = cell.offsetParent.getBoundingClientRect();
        const x = box.left + box.width * ((index % 4) + .5) / 4;
        const y = box.top + box.height * (Math.floor(index / 4) + .5) / 3;
        return {id: Number(cell.dataset.cell), label: cell.textContent.trim(),
                open: cell.classList.contains("is-open"),
                opacity: Number(getComputedStyle(cell).opacity),
                centered: Math.abs(grid.left + cell.offsetLeft + cell.offsetWidth / 2 - x) <= 2 &&
                          Math.abs(grid.top + cell.offsetTop + cell.offsetHeight / 2 - y) <= 2};
    });
}"""


def photograph(page, name):
    page.screenshot(path=OUTPUT / f"{name}.png")


def image_ready(page, number):
    page.wait_for_function(
        """file => {
            const img = document.querySelector(".scene");
            return img && img.complete && img.naturalWidth && img.currentSrc.endsWith(file)
                && getComputedStyle(img).clipPath === "none";
        }""", arg=f"/{number:02}.svg", timeout=1400)


def verify_question(tv, mobiles, number, city, pattern):
    cue = f"FRÅGA {number} / 12"
    tv.get_by_text(cue, exact=True).wait_for()
    image_ready(tv, number)
    for page in mobiles:
        page.get_by_role("button", name=city, exact=True).wait_for()
    for quarter in range(4):
        count = (quarter + 1) * 3
        tv.wait_for_function("n => document.querySelectorAll('.shutter.is-open').length === n",
                             arg=count, timeout=3000)
        tv.wait_for_function("""n => [...document.querySelectorAll(".shutter.is-open")]
            .filter(cell => Number(getComputedStyle(cell).opacity) === 0).length === n""",
                             arg=count, timeout=900)
        cells = tv.evaluate(GRID)
        assert [c["id"] for c in cells] == list(range(1, 13)), cells
        assert [c["id"] for c in cells if c["open"]] == sorted(pattern[:count]), cells
        for cell in cells:
            assert cell["centered"], cell
            if not cell["open"]:
                assert int(cell["label"]) == cell["id"] and cell["opacity"] == 1, cell
        for page in mobiles:
            assert page.locator(".scene, .shutters").count() == 0
        photograph(tv, f"{number:02}-{25 * quarter:02}")
    steps = tv.evaluate("cue => steps.filter(step => step.cue === cue)", cue)
    assert [s["count"] for s in steps] == [3, 6, 9, 12], steps
    elapsed = [round(s["at"] - steps[0]["at"]) for s in steps]
    assert all(abs(t - i * 2000) <= 650 for i, t in enumerate(elapsed)), elapsed
    print(city, "opening times in ms", elapsed, flush=True)

    for page in (tv, *mobiles):
        expect(page.locator(".solution")).to_have_text(city, timeout=3500)
        image_ready(page, number)
        assert page.locator(".shutter, .shutters").count() == 0
    photograph(tv, f"{number:02}-reveal")


def check(browser):
    errors = []
    tv = browser.new_page(viewport={"width": 1280, "height": 720})
    mobiles = [browser.new_page(viewport={"width": w, "height": h})
               for w, h in [(320, 568), (390, 844)]]
    for page in (tv, *mobiles):
        page.set_default_timeout(12000)
        page.add_init_script(WATCH)
        page.on("pageerror", lambda error: errors.append(str(error)))
    tv.goto(BASE)
    tv.get_by_role("button", name="Skapa spel").click()
    tv.locator(".qr").wait_for()
    invite = BASE + "?rum=" + tv.locator("section h1").inner_text()
    for page, name in zip(mobiles, ("Ada", "Bo")):
        page.goto(invite)
        page.get_by_label("Ditt namn").fill(name)
        page.get_by_role("button", name="Gå med", exact=True).click()
        page.get_by_text("Du är med!", exact=True).wait_for()
    tv.locator("#start").click()
    for count in (3, 6, 9):
        assert len({frozenset(pattern[:count]) for pattern in PATTERNS}) == 5
    for number, (city, pattern) in enumerate(zip(CITIES, PATTERNS, strict=True), 1):
        verify_question(tv, mobiles, number, city, pattern)

    for page, guess in zip(mobiles, ("365", "360")):
        assert page.evaluate("leaks.length === 0 && steps.length === 0")
        field = page.get_by_label("Din gissning")
        field.fill(guess)
        field.press("Enter")
        expect(page.locator(".locked")).to_contain_text(guess)
    for page, text in zip(mobiles, ("Mitt i prick!", "Avstånd · 5")):
        expect(page.locator(".distance")).to_have_text(text, timeout=10000)
        photograph(page, "exact" if page == mobiles[0] else "distance")
    assert not errors, errors
    print("Five patterns, 20 stages, five reveals and two distance results OK")


if __name__ == "__main__":
    OUTPUT.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        check(browser)
        browser.close()
