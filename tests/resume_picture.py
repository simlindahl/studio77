"""Published smoke show, 24 s questions, 3 s reveals on port 5188."""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5188/"
OUT = Path("artifacts/resume-picture")


def run(browser):
    OUT.mkdir(exist_ok=True, parents=True)
    tv = browser.new_page(viewport={"width": 1280, "height": 720}, reduced_motion="reduce")
    tv.goto(BASE)
    tv.get_by_role("button", name="Skapa spel").click()
    tv.locator(".qr").wait_for()
    invite = BASE + "?rum=" + tv.locator("h1").inner_text()
    for name in ("Ada", "Bo"):
        phone = browser.new_page()
        phone.goto(invite)
        phone.get_by_label("Ditt namn").fill(name)
        phone.get_by_role("button", name="Gå med", exact=True).click()
        phone.get_by_text("Du är med!").wait_for()
    tv.locator("#start").click()
    slide = tv.locator(".slide")
    cue = tv.locator(".cue strong")
    slide.wait_for()
    initial = slide.screenshot(path=OUT / "opening.png")
    tv.get_by_text("18 s", exact=True).wait_for(timeout=9500)
    before = slide.screenshot(path=OUT / "before.png")
    assert before != initial
    tv.reload()
    slide.wait_for(timeout=5000)
    tv.wait_for_function("document.querySelector('.scene')?.naturalWidth > 0")
    after = slide.screenshot(path=OUT / "after.png")
    remaining = cue.inner_text()
    print("After reload", remaining, "same image", before == after)
    assert 12 < int(remaining.split()[0]) <= 18
    assert before == after
    assert not slide.evaluate("el => el.getAnimations({subtree:true}).length")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        run(browser)
        browser.close()
