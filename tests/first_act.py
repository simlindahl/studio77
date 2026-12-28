"""First round of Act 1 on a published server with default timings (5+5+13+7)."""
import json
import os
from pathlib import Path
from time import monotonic

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/first-act"
BASE = os.environ.get("STUDIO_TEST_URL", "http://127.0.0.1:5188/").rstrip("/") + "/"


def click(page, label):
    page.get_by_role("button", name=label, exact=True).click()


def capture(screens, scene):
    for device, page in screens.items():
        page.screenshot(path=OUT / f"{scene}-{device}.png")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (device, scene)


def check_time(start, expected):
    seconds = monotonic() - start
    print(f"Expected {expected}s, observed {seconds:.2f}s")
    assert expected - 0.6 <= seconds <= expected + 1.0, seconds


def run(browser):
    questions = json.loads((ROOT / "src/Studio77.Server/Episodes/first-act.json").read_text("utf-8-sig"))
    first = questions[0]
    memory, prompt, options = first["memory"], first["prompt"], first["options"]
    assert memory and prompt and len(options) == 4
    correct = first["answer"]
    errors = []
    screens = {}
    for device, w, h in [("tv", 1280, 720), ("ada", 390, 844), ("bo", 320, 568)]:
        page = browser.new_page(viewport={"width": w, "height": h})
        page.set_default_timeout(20000)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
        screens[device] = page
    tv, ada, bo = screens.values()
    tv.goto(BASE + "?akt=1")
    click(tv, "Repetera akt 1")
    tv.locator(".qr").wait_for()
    join = BASE + "?rum=" + tv.locator("h1").inner_text()
    for phone, name in [(ada, "Ada"), (bo, "Bo")]:
        phone.goto(join)
        phone.get_by_label("Ditt namn").fill(name)
        click(phone, "Gå med")
        phone.get_by_text("Du är med!").wait_for()

    click(tv, "Starta showen")
    start = monotonic()
    tv.wait_for_function("document.querySelector('#monitor video')?.currentTime > .5")
    for page in screens.values():
        page.get_by_text("Först ut · Fem sekunder", exact=True).wait_for()
        assert not page.locator(".memory, .choices, .solution, section input").count()
        assert all(text not in page.locator("body").text_content() for text in [memory, prompt])
    capture(screens, "01-welcome")

    tv.locator(".memory").wait_for()
    check_time(start, 5)
    expect(tv.locator(".memory")).to_have_text(memory)
    assert not tv.locator("#monitor video").count()
    for phone in (ada, bo):
        expect(phone.locator("section h2")).to_have_text("Titta på TV:n")
        assert memory not in phone.locator("body").text_content()
    for page in screens.values():
        assert not page.locator(".choices, .solution, section input, section button").count()
        assert prompt not in page.locator("body").text_content()
        assert first["explanation"] not in page.locator("body").text_content()
    capture(screens, "02-memory")

    tv.get_by_text(prompt, exact=True).wait_for()
    check_time(start, 10)
    for page in screens.values():
        page.get_by_text(prompt, exact=True).wait_for()
        assert memory not in page.locator("body").text_content()
        assert not page.locator(".memory, .solution").count()
        assert first["explanation"] not in page.locator("body").text_content()
    for phone in (ada, bo):
        expect(phone.locator(".choices button")).to_have_count(4)
        for index, option in enumerate(options):
            expect(phone.locator(".choices button").nth(index)).to_have_accessible_name(option)
    capture(screens, "03-answer")
    for phone, choice in [(ada, correct), (bo, (correct + 1) % 4)]:
        click(phone, options[choice])
        expect(phone.locator(".locked")).to_have_text("Svar låst · " + options[choice])
    assert not tv.locator(".locked, .solution").count()
    capture(screens, "04-locked")

    tv.locator(".solution").wait_for()
    check_time(start, 23)
    for page in screens.values():
        expect(page.locator(".solution")).to_have_text(options[correct])
        expect(page.locator(".memory")).to_have_text(memory)
        expect(page.locator(".comment")).to_have_text(first["explanation"])
        assert not page.locator(".choices, .locked").count()
    capture(screens, "05-reveal")
    expect(tv.locator(".memory")).to_have_text(questions[1]["memory"], timeout=10000)
    check_time(start, 30)
    for page in screens.values():
        expect(page.locator(".solution")).to_have_count(0)
    if os.getenv("FULL_ACT") == "1":
        for number, item in enumerate(questions[1:], 2):
            tv.get_by_text(f"FRÅGA {number} / 22", exact=True).wait_for()
            if item["kind"] == "Five":
                expect(tv.locator(".memory")).to_have_text(item["memory"])
                assert not ada.locator(".choices button").count()
            tv.get_by_text(item["prompt"], exact=True).wait_for()
            answer = item["answer"]
            if item["kind"] == "Picture":
                tv.wait_for_function("document.querySelector('.scene')?.naturalWidth > 0")
            for phone in (ada, bo):
                if item["kind"] == "Closest":
                    phone.get_by_label("Din gissning").fill(str(answer if phone == ada else answer + 1))
                    click(phone, "Lås svar")
                else:
                    index = answer if phone == ada else (answer + 1) % 4
                    click(phone, item["options"][index])
                phone.locator(".locked").wait_for()
            capture(screens, f"round-{number:02}")
            tv.locator(".solution").wait_for(timeout=45000)
            expected = item["options"][answer] if item["kind"] != "Closest" else str(answer)
            for page in screens.values():
                expect(page.locator(".solution")).to_have_text(expected)
            print("Round", number, expected, round(monotonic() - start, 2))
            capture(screens, f"reveal-{number:02}")
        for page in screens.values():
            page.get_by_text("Kvällens vinnare").wait_for()
            assert page.locator(".player strong").all_text_contents() == ["2200", "0"]
        check_time(start, 900)
        capture(screens, "result")
    assert not errors, errors


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        run(browser)
        browser.close()
