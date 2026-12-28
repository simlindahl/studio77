"""Measure camera placement on a local show with default timings."""
import os
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

base = "http://127.0.0.1:5188/"
previous = subprocess.check_output([
    "git", "show", sys.argv[1] + ":src/Studio77.Client/wwwroot/css/app.css"
]).decode()
report = """() => {
    const rect = s => document.querySelector(s).getBoundingClientRect();
    const screen = rect('video'), subject = rect('section');
    const overlap = axis => Math.max(0,
        Math.min(screen[axis[1]], subject[axis[1]]) - Math.max(screen[axis[0]], subject[axis[0]]));
    const area = overlap(['left','right']) * overlap(['top','bottom']);
    return [area / (subject.width * subject.height), rect('aside').top, screen.width];
}"""
out = Path("artifacts/direction")
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    tv, a, b = [browser.new_page() for _ in range(3)]
    tv.goto(base)
    tv.get_by_text("Skapa spel").click()
    tv.locator(".qr").wait_for()
    invite = base+"?rum="+tv.locator("section h1").inner_text()
    for page, name in [(a, "Ada"), (b, "Bo")]:
        page.goto(invite)
        page.get_by_label("Ditt namn").fill(name)
        page.get_by_role("button", name="Gå med", exact=True).click()
        page.get_by_text("Du är med!").wait_for()
    tv.locator("#start").click()
    tv.locator(".cue").wait_for()
    tv.wait_for_function("document.querySelector('video')?.currentTime > .1")
    for w,h in [(1280,720),(812,375)]:
        tv.set_viewport_size(dict(width=w,height=h))
        now = tv.evaluate(report)
        assert now[0] == 0
        tv.screenshot(path=out/f"view-{w}.png")
        tv.locator("#sound").click()
        tv.wait_for_function("document.querySelector('video')?.muted")
        tv.locator("#sound").click()
        tv.wait_for_function("document.querySelector('video')?.muted === false")
        old = browser.new_page(viewport=dict(width=w,height=h))
        content = tv.locator("#app").evaluate("""app => {
            const copy = app.cloneNode(true);
            copy.querySelector('#monitor').replaceWith(copy.querySelector('video'));
            copy.querySelector('#sound').remove();
            return copy.outerHTML;
        }""")
        old.set_content(f'<!doctype html><base href="{base}"><style>{previous}</style><body>{content}')
        print(w, "previous / current", old.evaluate(report), now, flush=True)
        old.close()
    tv.set_viewport_size(dict(width=1280,height=720))
    print("Score position", tv.evaluate("""() => {
        const monitor = document.querySelector('#monitor');
        const top = () => document.querySelector('aside').getBoundingClientRect().top;
        const before = top();
        monitor.style.display='none';
        const without = top();
        monitor.style.display='';
        return [before,without,top()];
    }"""))
    browser.close()
