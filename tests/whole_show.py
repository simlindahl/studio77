"""Use the published client and test-only Kestrel clock. Run from repository root."""
from contextlib import ExitStack
from pathlib import Path
import os
import subprocess
from playwright.sync_api import sync_playwright, expect
from first_act import click
from live import Client
from skew import SKEW

url = "http://127.0.0.1:5293"
out = Path("artifacts/whole-show")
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
        if name == "tv" or (not scene.startswith("pause") and scene != "result"):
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
    tv.goto(url)
    tv.locator("#whole-show").wait_for()
    tv.screenshot(path=out / "start.png", full_page=True)
    click(tv, "Spela hela kvällen")
    tv.locator(".qr").wait_for()
    code = tv.locator("main h1").inner_text()
    phone.goto(url + "/?rum=" + code)
    phone.get_by_label("Ditt namn").fill("Ada")
    click(phone, "Gå med")
    phone.get_by_text("Du är med!").wait_for()
    clients = []
    for i in range(15):
        client = Client(stack, "ws://127.0.0.1:5293/show")
        client.call("Join", code, f"Studioorkesterns lag {i+1}", "★")
        clients.append(client)
    expect(tv.locator("#attendance")).to_have_text("16/16 anslutna")
    photo("lobby")
    click(tv, "Starta showen")
    tv.wait_for_function("document.querySelector('#monitor video')?.currentTime > .5")
    assert tv.locator("#monitor video").is_visible()
    photo("welcome")
    for act in (1, 2, 3):
        advance(900)
        expect(tv.locator("#next-act")).to_have_text(f"Starta akt {act + 1}")
        expect(phone.locator(".player")).to_have_count(16)
        assert not phone.locator("#next-act").count()
        photo(f"pause-{act}")
        click(tv, f"Starta akt {act + 1}")
        expect(tv.locator(".act-label")).to_have_text(f"AKT {act + 1} / 4")
        expect(phone.locator(".choices button")).to_have_count([4, 3, 4][act - 1])
        if act == 1:
            tv.wait_for_function("performance.getEntriesByType('resource').some(r => r.name.includes('/intro/'))")
    photo("risk")
    click(phone, "Dubbel")
    click(phone, "9771")
    expect(phone.locator(".locked")).to_contain_text("Dubbel")
    advance(45)
    expect(tv.locator(".solution")).to_have_text("9177")
    expect(phone.locator(".own-score")).to_contain_text("-100")
    photo("loss")
    advance(15)
    expect(phone.get_by_role("button", name="Säkert", exact=True)).to_have_attribute("aria-pressed", "true")
    advance(240)
    expect(phone.locator(".choices button")).to_have_count(2)
    photo("duel")
    advance(240)
    expect(phone.locator(".choices button")).to_have_count(4)
    photo("last")
    advance(360)
    expect(tv.locator(".winner")).to_have_count(15)
    photo("result")
    assert not errors, errors
    browser.close()
