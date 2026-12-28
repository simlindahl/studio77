"""Capture rendered pilot states for isolated CSS testing on localhost."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

base = "http://127.0.0.1:5188/"
folder = Path("artifacts/layout")
folder.mkdir(exist_ok=True, parents=True)


def save(page, name):
    markup = page.locator("#app").evaluate("""app => {
        const copy = app.cloneNode(true);
        copy.querySelectorAll('input').forEach((input,i)=>input.setAttribute('value',app.querySelectorAll('input')[i].value));
        copy.querySelectorAll('video').forEach(v=>v.removeAttribute('autoplay'));
        return copy.outerHTML;
    }""")
    (folder / f"{name}.html").write_text(
        f'<!doctype html><meta charset="utf-8"><base href="{base}"><body>{markup}</body>',
        encoding="utf-8")


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    tv, a, b = [browser.new_page() for _ in range(3)]
    tv.goto(base)
    tv.get_by_text("● DIREKT").wait_for()
    save(tv, "start")
    tv.get_by_text("Skapa spel").click()
    tv.locator(".qr").wait_for()
    code = tv.locator("h1").inner_text()
    for page, name in [(a, "Ada"), (b, "Bo")]:
        page.goto(base + "?rum=" + code)
        page.get_by_label("Ditt namn").fill(name)
        save(page, "join")
        page.get_by_role("button", name="Gå med", exact=True).click()
        page.get_by_text("Du är med!").wait_for()
    tv.locator("#start:enabled").wait_for()
    save(tv, "lobby")
    tv.locator("#start").click()
    a.get_by_text("Paris").wait_for()
    save(a, "choices")
    tv.locator(".solution").wait_for()
    a.locator(".solution").wait_for()
    save(a, "reveal")
    tv.get_by_text("FRÅGA 7 / 12", exact=True).wait_for()
    save(tv, "long")
    a.get_by_label("Din gissning").wait_for()
    save(a, "numeric")
    tv.get_by_text("Delad seger!").wait_for()
    save(tv, "result")
    browser.close()
