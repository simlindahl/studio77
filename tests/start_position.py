"""Hold the first SignalR negotiation during a press on the normal beta start screen."""
import os
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as pw:
    for engine in os.getenv("ENGINES", "chromium").split(","):
        browser = getattr(pw, engine).launch(executable_path=os.getenv("CHROMIUM") if engine == "chromium" else None)
        for width, height in ((320, 568), (390, 844)):
            page = browser.new_page(viewport={"width": width, "height": height})
            held = []
            page.route("**/show/negotiate**", lambda route: held.append(route))
            page.goto("http://127.0.0.1:5188/")
            join = page.get_by_role("button", name="Gå med på mobilen")
            join.wait_for()
            with page.expect_response("**/show/negotiate**"):
                for _ in range(100):
                    if held:
                        break
                    page.wait_for_timeout(20)
                assert held
                before = join.bounding_box()
                page.mouse.move(before["x"] + before["width"]/2, before["y"] + before["height"]/2)
                page.mouse.down()
                held[0].continue_()
            expect(page.locator("#whole-show")).to_be_enabled()
            after = join.bounding_box()
            page.mouse.up()
            print(engine, width, "press", before["y"], "release", after["y"], flush=True)
            # The intentional pressed state moves the button by .12em.
            assert abs(before["y"] - after["y"]) <= 4
            expect(page.get_by_label("Rumskod")).to_be_visible(timeout=2000)
            if width == 320:
                page.unroute("**/show/negotiate**")
                page.evaluate("""sessionStorage.setItem('studio77',
                    JSON.stringify({Code:'123456', Key:'expired'}))""")
                page.reload()
                expect(page.get_by_role("alert")).to_contain_text("Rummet är stängt", timeout=15000)
                expect(page.locator("#whole-show")).to_be_enabled()
                expect(page.locator("#whole-show")).to_be_visible()
            page.close()
        browser.close()
