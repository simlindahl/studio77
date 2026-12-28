"""Use the published client and test-only Kestrel clock. Run from repository root."""
from contextlib import ExitStack
from pathlib import Path
import os
import subprocess
from playwright.sync_api import sync_playwright, expect
from first_act import click
from live import Client
from skew import SKEW

url = "http://127.0.0.1:5292"
out = Path("artifacts/third-act")
out.mkdir(parents=True, exist_ok=True)


def advance(seconds):
    for page in [tv, phone]:
        page.evaluate("seconds => window.shiftMs += seconds * 1000", seconds)
    print(seconds, file=server.stdin, flush=True)
    assert server.stdout.readline().strip() == "advanced"


def photo(scene):
    for name, page in [("tv", tv), ("phone", phone)]:
        page.screenshot(path=out / f"{scene}-{name}.png", full_page=True)
        width, height = page.evaluate("[document.documentElement.scrollWidth,document.documentElement.scrollHeight]")
        print(scene, name, width, height)
        assert width <= page.viewport_size["width"]
        if name == "tv" or scene not in ("room", "result"):
            assert height <= page.viewport_size["height"]


with ExitStack() as stack:
    server = stack.enter_context(subprocess.Popen(
        ["dotnet", "tests/Studio77.Stage/bin/Release/net10.0/Studio77.Stage.dll", "--urls", url],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True))
    stack.callback(server.terminate)
    assert server.stdout.readline().strip() == "ready"
    pw = stack.enter_context(sync_playwright())
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    tv, phone = [browser.new_page(viewport={"width": w, "height": h})
                 for w, h in [(1280, 720), (320, 568)]]
    errors = []
    for page in [tv, phone]:
        page.add_init_script("window.shiftMs = 0;" + SKEW.replace("OFFSET_MS", "window.shiftMs"))
        page.set_default_timeout(10000)
        page.on("pageerror", lambda e: errors.append(str(e)))
    tv.goto(url + "/?akt=3")
    click(tv, "Repetera akt 3")
    tv.locator(".qr").wait_for()
    code = tv.locator("main h1").inner_text()
    phone.goto(url + "/?rum=" + code)
    phone.get_by_label("Ditt namn").fill("Ada")
    click(phone, "Gå med")
    phone.get_by_text("Du är med!").wait_for()
    expect(tv.locator("#start")).to_be_disabled()
    clients = []
    for i in range(15):
        client = Client(stack, "ws://127.0.0.1:5292/show")
        client.call("Join", code, f"Studioorkesterns lag {i+1}", "★")
        clients.append(client)
    expect(tv.locator("#attendance")).to_have_text("16/16 anslutna")
    photo("lobby")
    click(tv, "Starta showen")
    expect(phone.locator(".choices button")).to_have_count(3)
    photo("bluff")
    advance(400)
    expect(phone.locator(".choices button")).to_have_count(2)
    phone.locator(".choices button").first.click()
    phone.locator(".locked").wait_for()
    for i, client in enumerate(clients):
        state = client.call("Read")
        assert state["votes"] is None and state["correctAnswer"] is None
        assert client.call("Submit", state["questionId"], int(i >= 7))
    advance(30)
    expect(tv.locator(".solution")).to_have_text("Ingen vinnare")
    expect(tv.locator(".votes strong")).to_have_text(["8", "8"])
    photo("tie")
    phone.evaluate("window.scrollTo(0,document.body.scrollHeight)")
    advance(220)
    expect(phone.locator(".choices button")).to_have_count(16)
    assert phone.evaluate("scrollY === 0")
    assert int(phone.locator(".cue strong").inner_text().split()[0]) <= 30
    photo("room")
    phone.locator(".choices button").last.click()
    phone.locator(".locked").wait_for()
    for client in clients:
        state = client.call("Read")
        assert client.call("Submit", state["questionId"], state["options"].index("Ada"))
    advance(30)
    expect(tv.locator(".solution")).to_have_text("Ada")
    expect(tv.locator(".votes li")).to_have_count(16)
    expect(phone.locator(".votes li")).to_have_count(2)
    expect(phone.locator(".own-score")).to_contain_text("0 totalt")
    photo("votes")
    advance(220)
    expect(tv.locator(".winner")).to_have_count(15)
    photo("result")
    assert not errors, errors
    browser.close()
