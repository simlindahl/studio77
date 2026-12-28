"""Run with the published smoke episode, 8 s questions and 3 s reveals on port 5188."""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5188/"
OUT = Path("artifacts/controls")

# Pause inbound delivery only. The real server still processes the first answer.
GATE = """
const queue = [];
window.holdReplies = false;
window.releaseReplies = () => {
    window.holdReplies = false;
    for (const [socket, data] of queue.splice(0))
        socket.dispatchEvent(new MessageEvent('message', {data}));
};
window.WebSocket = class extends WebSocket {
    constructor(...args) {
        super(...args);
        this.addEventListener('message', event => {
            if (window.holdReplies) {
                event.stopImmediatePropagation();
                queue.push([this, event.data]);
            }
        });
    }
};
"""


def exercise(browser):
    OUT.mkdir(exist_ok=True, parents=True)
    tv = browser.new_page()
    mobile = browser.new_page(viewport={"width": 320, "height": 568})
    other = browser.new_page()
    mobile.add_init_script(GATE)
    tv.goto(BASE)
    tv.get_by_role("button", name="Skapa spel").click()
    tv.locator(".qr").wait_for()
    invite = BASE + "?rum=" + tv.locator("h1").inner_text()
    for page, name in [(mobile, "Ada"), (other, "Bo")]:
        page.goto(invite)
        page.get_by_label("Ditt namn").fill(name)
        page.get_by_role("button", name="Gå med", exact=True).click()
        page.get_by_text("Du är med!").wait_for()
    tv.locator("#start").click()
    city = mobile.get_by_role("button", name="Paris")
    city.wait_for()
    heights = []
    for width, height in [(568, 320), (390, 844), (320, 568)]:
        mobile.set_viewport_size({"width": width, "height": height})
        mobile.wait_for_timeout(150)
        mobile.screenshot(path=OUT / f"choices-{width}.png")
        sizes = mobile.locator("section button").evaluate_all(
            "bs => bs.map(b => [b.offsetHeight, b.getBoundingClientRect().bottom])")
        print(width, sizes)
        assert len(sizes) == 4
        heights.extend(h for h, _ in sizes)
        assert max(y for _, y in sizes) <= height
    mobile.evaluate("window.holdReplies = true")
    city.click()
    mobile.wait_for_timeout(600)
    mobile.screenshot(path=OUT / "sending.png")
    assert not mobile.get_by_text("Svar låst", exact=False).count()
    assert not mobile.locator("section button:enabled").count()
    pending = mobile.locator('section [role="status"]').all_text_contents()
    print("Pending", pending)
    mobile.evaluate("releaseReplies()")
    mobile.get_by_text("Svar låst · Paris").wait_for(timeout=2000)
    mobile.screenshot(path=OUT / "locked.png")
    mobile.reload()
    mobile.get_by_text("Svar låst · Paris").wait_for(timeout=5000)
    mobile.locator(".solution").wait_for()
    mobile.screenshot(path=OUT / "reveal.png", full_page=True)
    print("Receipt restored")
    assert pending and min(heights) >= 48


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        exercise(browser)
        browser.close()
