"""Published smoke show, 6 + 3 seconds. Observe DOM updates, not a physical screen reader."""
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:5188/"
OUT = Path("artifacts/announcements")
NAMES = ["Stjärna", "Spader", "Hjärta", "Sol", "Not", "Ruter"]


def run(browser):
    OUT.mkdir(exist_ok=True, parents=True)
    tv = browser.new_page(viewport={"width": 1280, "height": 720})
    tv.goto(BASE)
    tv.get_by_role("button", name="Skapa spel").click()
    tv.locator(".qr").wait_for()
    invite = BASE + "?rum=" + tv.locator("h1").inner_text()
    devices = [browser.new_page(viewport={"width": 320, "height": 568}) for _ in range(2)]
    for page, name in zip(devices, ("Ada", "Bo")):
        page.goto(invite)
        field = page.get_by_label("Ditt namn")
        field.fill(name)
        page.keyboard.press("Tab")
        for label in NAMES:
            page.keyboard.press("Tab")
            button = page.get_by_role("button", name=label, exact=True)
            expect(button).to_be_focused()
            page.keyboard.press("Space")
            expect(button).to_have_attribute("aria-pressed", "true")
            expect(page.locator("fieldset [aria-pressed=true]")).to_have_count(1)
        page.keyboard.press("Tab")
        expect(page.get_by_role("button", name="Gå med", exact=True)).to_be_focused()
        page.keyboard.press("Enter")
        page.get_by_text("Du är med!", exact=True).wait_for()
    for page in [tv, *devices]:
        page.locator('.announcement[aria-live="polite"][aria-atomic="true"]').evaluate("""el => {
            window.lines = [];
            new MutationObserver(() => lines.push(el.textContent)).observe(
                el, {subtree:true, childList:true, characterData:true});
        }""")
    expect(tv.locator(".subtitle")).to_have_count(0)
    tv.locator("#start").click()
    tv.locator(".subtitle").wait_for()
    tv.screenshot(path=OUT / "opening.png")
    for number, answer in enumerate(("Paris", "100", "50"), 1):
        a = devices[0]
        if number == 1:
            a.get_by_role("button", name=answer, exact=True).press("Enter")
        else:
            field = a.get_by_label("Din gissning")
            field.fill(answer)
            field.press("Enter")
        expect(a.locator(".locked")).to_contain_text(answer)
        for page in [tv, *devices]:
            expect(page.locator(".solution")).to_have_text(answer, timeout=8000)
    for page in [tv, *devices]:
        expect(page.locator("h1")).to_have_text("Kvällens vinnare")
        lines = page.evaluate("lines")
        print(lines)
        assert len(lines) == 7
        for i, answer in enumerate(("Paris", "100", "50")):
            question, reveal = lines[2*i:2*i+2]
            assert question.startswith(f"Fråga {i+1}. ") and question.endswith("poäng.")
            assert "Rätt svar" not in question and "Paris" not in question
            assert reveal == f"Rätt svar på fråga {i+1} är {answer}."
        assert lines[-1] == "Segern går till Ada."


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        run(browser)
        browser.close()
