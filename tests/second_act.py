"""Exercise the opening of Act 2 against a locally published show."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from first_act import BASE, click

out = Path("artifacts/second-act")
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    tv, a, b = [browser.new_page(viewport={"width": w, "height": h})
                for w, h in [(1280, 720), (390, 844), (320, 568)]]
    errors = []
    for page in [tv, a, b]:
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
        page.add_init_script("""window.tracks = [];
            window.Audio = class extends Audio {
                constructor(...args) {super(...args); tracks.push(this);}
            };""")
    tv.goto(BASE + "?akt=2")
    click(tv, "Repetera akt 2")
    tv.locator(".qr").wait_for()
    code = tv.locator("main h1").inner_text()
    for phone, name in [(a, "Ada"), (b, "Bo")]:
        phone.goto(BASE + "?rum=" + code)
        phone.get_by_label("Ditt namn").fill(name)
        click(phone, "Gå med")
        phone.get_by_text("Du är med!").wait_for()
    click(tv, "Starta showen")
    tv.wait_for_function("tracks.some(t=>t.src.includes('/intro/') && !t.muted && t.currentTime > 1)")
    first = tv.evaluate("tracks[0].src")
    assert tv.request.get(BASE + "intro/2.mp3").status == 404
    assert tv.request.get(first).status == 200
    tv.screenshot(path=out / "intro.png")
    b.screenshot(path=out / "phone.png")
    tv.locator("#sound").click()
    tv.wait_for_function("tracks[0].muted")
    tv.locator("#sound").click()
    tv.wait_for_function("!tracks[0].muted")
    click(tv, "Spela igen")
    tv.wait_for_function("tracks.length === 1 && tracks[0].currentTime < .8 && !tracks[0].paused")
    click(a, "Dragspel")
    click(b, "Banjo")
    tv.wait_for_function("tracks[0].ended", timeout=12000)
    tv.evaluate("""window.seeksAfterEnd = 0;
        tracks[0].addEventListener('seeking', () => seeksAfterEnd++);""")
    print("Intro 1, mute, replay OK")
    tv.locator(".solution").wait_for(timeout=30000)
    for page in [tv, a, b]:
        expect(page.locator(".solution")).to_have_text("Dragspel")
    tv.screenshot(path=out / "facit.png")
    tv.wait_for_timeout(300)
    assert tv.evaluate("tracks[0].ended && seeksAfterEnd === 0"), "Expired intro was rewound"
    assert tv.request.get(first).status == 404
    tv.wait_for_function("first => tracks[0].src !== first && tracks[0].currentTime > .5", arg=first)
    for phone in [a, b]:
        assert phone.evaluate("tracks.length === 0 && !document.querySelector('audio,video')")
    assert not errors, errors
    print("Reveal, intro 2 and quiet phones OK")
    browser.close()
