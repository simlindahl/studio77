"""Run after capture.py. Pass the original Git revision and optionally combined."""
import io
import os
import subprocess
import sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
from zxingcpp import read_barcode

folder = Path("artifacts/layout")
source = "src/Studio77.Client/wwwroot/css/app.css"
baseline = subprocess.check_output(["git","show",f"{sys.argv[1]}:{source}"]).decode()
lobby = Path("labs/lobby.css").read_text()
qr = lobby.index("  main:has(#start) .qr")
code = lobby.index("  main:has(#start) h1")
end = lobby.index("  main:has(#start) section p")
media = lobby.splitlines()[0]
narrow = "@media(max-width:740px){"
short = "@media(max-height:480px) and (orientation:landscape){"
cases = [
    lobby[:qr]+lobby[end:],
    media+lobby[qr:code]+"}",
    media+lobby[code:end]+"}",
    narrow+"fieldset{display:grid;grid-template-columns:repeat(3,1fr)} fieldset button{margin:.12rem 0}}",
    narrow+"main:has(fieldset){padding-block:.65rem} .intro :is(input,button){margin-block:.35rem;padding-block:.55rem}}",
    narrow+".stage:has(.solution) aside{padding:.5rem} .stage:has(.solution) .player{margin-top:.25em;padding-top:.25em}}",
    short+"section:has(.cue):has(button):not(:has(input)) button{display:inline-block;width:47%;margin:.22rem 1%;padding:.55rem .1rem}}",
    short+"main:has(.cue):has(input){padding-block:.35rem} section:has(.cue) :is(input,button){margin-block:.22rem;padding-block:.55rem} section:has(input) .reel{margin-block:.2rem}}",
    "@media(min-width:900px){.stage:has(.cue):not(:has(.slide)){grid-template-columns:2fr 1fr}}"
]
tv = [(1024,600),(1280,720)]
phone = [(320,568),(360,740)]
wide = [(740,360),(741,360)]
groups = [tv,tv,tv,phone,phone,phone,wide,wide,tv]
views = "lobby lobby lobby join join reveal choices numeric long".split()
metrics = """() => {
 const q=s=>document.querySelector(s),box=s=>q(s)?.getBoundingClientRect();
 const spill=document.documentElement.scrollHeight-innerHeight;
 const range=document.createRange();
 if(q('h1'))range.selectNodeContents(q('h1'));
 const v=box('video'),a=box('aside');
 if(v && v.bottom>a.top+1 && v.right>a.left && v.left<a.right)throw Error('overlap');
 if(document.documentElement.scrollWidth>innerWidth)throw Error('horizontal overflow');
 if(q('#start') && (box('#start').bottom>innerHeight || range.getClientRects().length!==1))throw Error('lobby');
 return [v?.height,box('.qr')?.width,range.getBoundingClientRect().width,Math.min(...Array.from(document.querySelectorAll('fieldset button'),x=>x.getBoundingClientRect().width)),spill,spill,spill,Math.max(0,(box('section button')?.bottom||0)-innerHeight),q('h2')?box('h2').height/parseFloat(getComputedStyle(q('h2')).lineHeight):0];
}"""


def measure(page, i, size, css, tag, scene=None):
    scene = scene or views[i]
    width,height = size
    page.set_viewport_size(dict(width=width,height=height))
    markup = (folder/(scene+".html")).read_text()
    page.set_content(markup.replace("<body>", "<style>"+baseline+css+"</style><body>"))
    if scene == 'lobby':
        page.wait_for_function("document.querySelector('video').readyState>=2")
        qr_image = page.locator(".qr").screenshot()
        decoded = read_barcode(Image.open(io.BytesIO(qr_image)))
        assert decoded and decoded.text.endswith("?rum="+page.locator("h1").inner_text())
    page.screenshot(path=folder/f"{tag}-{scene}-{width}.png",full_page=True)
    return round(page.evaluate(metrics)[i],1)


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page = browser.new_page()
    page.route("http://127.0.0.1:5188/**",lambda r:r.fulfill(path=Path("artifacts/show/wwwroot")/r.request.url.split("/")[-1]))
    for i, group in enumerate(groups):
        if len(sys.argv)>2:
            extra = 1920 if group==tv else 390 if group==phone else 812
            group = group+[(extra,{1920:1080,390:844,812:375}[extra])]
            actual = Path(source).read_text()
            assert actual.startswith(baseline)
            candidate = actual[len(baseline):]
        else:
            candidate = cases[i]
        for size in group:
            before = measure(page, i, size, "", "base")
            after = measure(page, i, size, candidate, "combined" if len(sys.argv)>2 else f"new{i+2}")
            print(i+2, size[0], before, after, flush=True)
            assert (after >= before if i < 4 else after <= before), (i+2, size, before, after)
            if i == 3:
                assert after >= 44, size
            if len(sys.argv)>2 and 4 <= i <= 7:
                assert after == 0, (i+2, size, after)
    if len(sys.argv)>2:
        for scene in ["reveal", "lobby", "result"]:
            for size in wide + [(812,375)]:
                measure(page, 5, size, candidate, "combined", scene)
                assert page.evaluate("document.documentElement.scrollHeight <= innerHeight"), (scene, size)
    browser.close()
