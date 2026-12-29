"""Isolated browser regression for pauses and denied audio playback."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

script = Path("src/Studio77.Client/wwwroot/studio.js").resolve()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page = browser.new_page()
    page.route("http://localhost/retur.webm", lambda route: route.fulfill(
        path=Path("media/retur.webm"), content_type="video/webm"))
    page.route("http://localhost/jubel.webm", lambda route: route.fulfill(
        path=Path("media/jubel.webm"), content_type="video/webm"))
    page.set_content("""<base href="http://localhost/">
        <audio id="prize"></audio><div id="monitor"></div>""")
    page.add_script_tag(path=str(script))
    page.evaluate("""() => {
        window.calls = [];
        const play = HTMLMediaElement.prototype.play;
        HTMLMediaElement.prototype.play = function() {
            calls.push(this.muted);
            if (!this.muted) return Promise.reject(new DOMException('Denied','NotAllowedError'));
            return play.call(this);
        };
        studio.direct('reveal',1,false,'jubel');
    }""")
    page.wait_for_function("document.querySelector('video')?.currentTime > .4", timeout=6000)
    assert page.evaluate("calls") == [False, True]
    page.evaluate("document.querySelector('video').pause()")
    page.wait_for_timeout(2000)
    assert page.locator(".reaction").inner_text() == "Båda rätt!"
    page.evaluate("document.querySelector('video').play()")
    page.get_by_text("Dubbel konfetti.",exact=True).wait_for(timeout=3000)
    clock = page.locator("video").evaluate("v=>v.currentTime")
    assert clock >= 1.80
    print("Pause and muted retry OK, punchline visible at", clock)
    page.evaluate("studio.direct('picture',2,false,null)")
    assert page.locator("video, .reaction").count() == 0
    page.evaluate("studio.direct('reveal', 8, true, 'retur', null, 0, 4)")
    page.get_by_text("Du igen?", exact=True).wait_for(timeout=3000)
    page.get_by_text("Välkommen tillbaka!", exact=True).wait_for(timeout=4000)
    assert page.locator("video").evaluate("v => v.muted && v.currentTime >= 1.83")
    page.evaluate("studio.direct('risk', 9, true, null, null, 0, 4)")
    assert page.locator("video, .reaction").count() == 0
    browser.close()
