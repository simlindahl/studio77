"""Run from Studio77 with Stage built and artifacts/show present."""
from contextlib import ExitStack
from pathlib import Path
import json
import os
import re
import subprocess
import sys
import tempfile
from playwright.sync_api import sync_playwright, expect

sys.path.insert(0, "tests")
from live import Client
from first_act import click

out = Path(tempfile.mkdtemp(prefix="interval19-"))
print(out, flush=True)
url = "http://127.0.0.1:5379"
css = Path("src/Studio77.Client/wwwroot/css/interval.css").read_text()
base = Path("artifacts/show/wwwroot/css/app.css").read_text().replace('@import "interval.css";', '')
segments = re.split(r"/\* (\d+) \*/", css)
parts = dict(zip(map(int, segments[1::2]), segments[2::2]))
parts[2] = "section .interval ~ h2 {font-size: 8vw}"
parts[5] = "#next-act {min-height:52px}"
parts[7] = ".party:has(.interval) .player strong {font-variant-numeric:tabular-nums; min-width:3.2em; text-align:right}"
parts[8] = "@keyframes sweep {from {transform:translateY(120px)}} section .interval ~ h2 {animation:sweep 1.6s}"
parts[9] += parts[10].split("{", 1)[1].rsplit("}", 1)[0]
variants = {0: ""}
for i, predecessor in enumerate([0,1,1,3,4,4,6,6,6], 1):
    variants[i] = variants[predecessor] + parts[i]
variants[10] = css
measure = """() => {
 const q=s=>document.querySelector(s), box=s=>q(s)?.getBoundingClientRect(),
 font=s=>parseFloat(getComputedStyle(q(s)).fontSize), h=q("h2"),
 anim=h.getAnimations()[0], before=box("h2").top;
 if(anim){anim.pause(); anim.currentTime=0}
 const start=box("h2").top;
 document.getAnimations().forEach(a=>a.finish());
 return {font:font("h2"), ratio:font("h2")/font("h1"),
 lines:Math.round(box("h2").height / parseFloat(getComputedStyle(h).lineHeight)),
 button:box("#next-act")?.height, label:getComputedStyle(q("h1+p")).color,
 rows:[...document.querySelectorAll(".player")].filter(e=>e.getBoundingClientRect().bottom<=innerHeight).length,
 score:box(".player strong").width, duration:anim?.effect.getTiming().duration||0,
 travel:start-box("h2").top, overflow:document.documentElement.scrollWidth-innerWidth,
 scroll:document.documentElement.scrollHeight-innerHeight,
 collision:box("h2").bottom>box("h2 + *").top}
}"""

with ExitStack() as stack:
    server = stack.enter_context(subprocess.Popen(
        ["dotnet", "tests/Studio77.Stage/bin/Release/net10.0/Studio77.Stage.dll", "--urls", url],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True))
    stack.callback(server.terminate)
    assert server.stdout.readline().strip() == "ready"
    pw = stack.enter_context(sync_playwright())
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    tv, phone, page = [browser.new_page() for _ in range(3)]
    tv.goto(url)
    click(tv, "Spela hela kvällen")
    tv.locator(".qr").wait_for()
    code = tv.locator("main h1").inner_text()
    phone.goto(url + "/?rum=" + code)
    phone.get_by_label("Ditt namn").fill("Ada")
    click(phone, "Gå med")
    phone.get_by_text("Du är med!").wait_for()
    for i in range(15):
        Client(stack, "ws://127.0.0.1:5379/show").call("Join", code, f"Studioorkesterns lag {i+1}", "★")
    expect(tv.locator("#attendance")).to_have_text("16/16 anslutna")
    click(tv, "Starta showen")
    tv.locator(".act-label").wait_for()
    tv.wait_for_timeout(500)
    results = {}
    for act in (1, 2, 3):
        print(900, file=server.stdin, flush=True)
        assert server.stdout.readline().strip() == "advanced"
        expect(tv.locator("#next-act")).to_have_text(f"Starta akt {act+1}")
        phone.get_by_text("Paus", exact=True).wait_for()
        for w,h in [(1280,720),(320,568),(960,540),(1920,1080),(390,844)]:
            host = w > 740
            dom = (tv if host else phone).locator("#app").inner_html()
            page.set_viewport_size(dict(width=w,height=h))
            for reduced in (False,True):
                page.emulate_media(reduced_motion="reduce" if reduced else "no-preference")
                for i in (variants if act==1 and w in (1280,320,960) else [0,10]):
                    page.set_content(f'<style>{variants[i]}\n{base}</style><div id="app">{dom}</div>')
                    page.eval_on_selector('h1','e=>e.classList.add("interval")')
                    r = page.evaluate(measure)
                    results[f"{act}-{w}-{int(reduced)}-{i}"] = r
                    if i in (0,10) and not reduced:
                        page.screenshot(path=out / f"{act}-{w}-{i}.png")
                    if i==10:
                        page.eval_on_selector_all(".player strong",
                            "(scores) => scores.forEach((s,j) => s.textContent = j%2 ? '-600' : '9500')")
                        stress = page.evaluate(measure)
                        results[f"{act}-{w}-{int(reduced)}-stress"] = stress
                        assert not stress["collision"] and not stress["overflow"]
                        assert not host or not stress["scroll"], (act,w,stress)
                        assert not r["collision"] and not r["overflow"]
                        assert not reduced or not r["duration"]
                        assert not host or (r["button"]>=48 and not r["scroll"]), (act,w,r)
        click(tv, f"Starta akt {act+1}")
        expect(phone.locator(".choices button")).to_have_count([4,3,4][act-1])
    assert results["1-1280-0-2"]["lines"] > 1
    assert results["1-320-0-10"]["rows"] > results["1-320-0-0"]["rows"]
    assert results["1-1280-0-10"]["duration"] == 460
    (out/"results.json").write_text(json.dumps(results,indent=2))
