"""Four independent pilot rooms. Kestrel port 5188, 3 s questions and 2 s reveals."""
from contextlib import ExitStack
import os
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

from live import Client
from pilot import ANSWERS

OUT = Path("artifacts/stakes")
EXPECTED = ["Lika poäng", "gå om", "nå delad seger", "krympa"]


def room(browser, stack):
    tv = browser.new_page(viewport={"width": 1280, "height": 720})
    tv.goto("http://127.0.0.1:5188/")
    tv.get_by_role("button", name="Skapa spel").click()
    tv.locator(".qr").wait_for()
    code = tv.locator("h1").inner_text()
    players = []
    for name in ("Ada", "Bo"):
        client = Client(stack, "ws://127.0.0.1:5188/show")
        client.me = client.call("Join", code, name, "★")["state"]["me"]
        players.append(client)
    return tv, *players


def verify(browser, stack):
    rooms = [room(browser, stack) for _ in EXPECTED]
    for tv, _, _ in rooms:
        tv.locator("#start").click()
    for i, answer in enumerate(ANSWERS):
        for gap, (tv, a, b) in enumerate(rooms):
            phase = "picture" if i < 5 else "closest" if i < 11 else "final"
            task = a.wait(phase, lambda s: s["number"] == i + 1)
            b.wait(phase, lambda s: s["number"] == i + 1)
            for player in (a, b):
                player.send({"type": 6})
            if i < gap:
                assert a.call("Submit", task["questionId"], answer)
            if i == 11:
                expect(tv.locator(".stakes")).to_contain_text(EXPECTED[gap])
                expect(tv.locator(".award")).to_have_count(0)
                tv.screenshot(path=OUT / f"gap-{gap}.png")
                assert b.call("Submit", task["questionId"], answer)
    for gap, (tv, _, _) in enumerate(rooms):
        expect(tv.locator(".award")).to_have_count(2)
        assert sorted(tv.locator(".award").all_text_contents()) == ["+0", "+200"]
        tv.screenshot(path=OUT / f"award-{gap}.png")
    for gap, (tv, _, _) in enumerate(rooms):
        expect(tv.locator("h1")).to_have_text("Delad seger!" if gap == 2 else "Kvällens vinnare")
        assert sorted(tv.locator("h2").all_text_contents()) == [
            "★ " + name for name in (["Bo"], ["Bo"], ["Ada", "Bo"], ["Ada"])[gap]]
        expect(tv.locator(".award, .stakes")).to_have_count(0)
        print(gap * 100, tv.locator("h2").all_text_contents())


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw, ExitStack() as stack:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        verify(browser, stack)
        browser.close()
