"""Simulate the Azure origin. No network or billable resources needed."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
html = (root / "prelude/index.html").read_text()
studio = html.split('id="action" href="')[1].split('"')[0]
start = 'https://simlindahl.github.io/studio77/'
assets = {'':root/'prelude/index.html','vila.webp':root/'labs/vila.webp','rune.webm':root/'media/rune.webm'}
out = root/'artifacts/prelude'
out.mkdir(parents=True, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    def setup(width=1280, height=720, reduced=False, js=True):
        page = browser.new_page(viewport=dict(width=width,height=height),java_script_enabled=js,
            reduced_motion='reduce' if reduced else 'no-preference')
        signals, videos, errors = [], [], []
        page.on('pageerror', lambda e: errors.append(str(e)))
        def serve(route):
            url = route.request.url
            if url.startswith(start) and url[len(start):] in assets:
                if url.endswith('.webm'):
                    videos.append(url)
                route.fulfill(path=assets[url[len(start):]])
            elif url.startswith(studio+'01.svg?signal='):
                signals.append(route)
            elif url == studio:
                route.fulfill(content_type='text/html',body='<title>Lobby</title>')
            else:
                errors.append(url)
                route.abort()
        page.route('**/*',serve)
        page.clock.install()
        page.goto(start)
        page.clock.pause_at(page.evaluate("Date.now()")+1000)
        assert not signals and not videos
        return page, signals, videos, errors
    def press(p, signals):
        number = len(signals)
        with p.expect_request('**/01.svg?signal=*'):
            p.locator('#action').evaluate('el => el.click()')
        for _ in range(100):
            if len(signals)>number: break
            p.wait_for_timeout(10)
        assert len(signals)==number+1
    def ready(route):
        route.fulfill(path=root/'src/Studio77.Client/wwwroot/01.svg',content_type='image/svg+xml')
    for w,h in [(1920,1080),(1280,720),(1024,768),(768,1024),(390,844),(320,568),(844,390),(568,320)]:
        p,s,v,e=setup(w,h)
        p.screenshot(path=out/f'{w}.png')
        print(w,h,p.evaluate('[document.body.scrollWidth,document.body.scrollHeight]'))
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert p.evaluate('document.documentElement.scrollHeight <= innerHeight')
        press(p,s)
        for i in range(6):
            p.evaluate('n => cue(n)',i)
            assert p.evaluate('document.documentElement.scrollWidth <= innerWidth && document.documentElement.scrollHeight <= innerHeight'), (w,h,i)
        s[0].abort()
        p.wait_for_function("document.querySelector('#status').textContent==='INGEN SIGNAL'",polling=20)
        assert not e
        p.close()
    for delay,reduce in [(350,False),(53000,False),(53000,True)]:
        p,s,v,e=setup(reduced=reduce)
        press(p,s)
        p.clock.run_for(delay)
        assert p.url==start and not e and len(s)==1
        if delay>3000:
            p.screenshot(path=out/f'wait-{reduce}.png')
            assert bool(v)!=reduce
        ready(s[0])
        if delay>3000 and not reduce:
            p.wait_for_function("document.querySelector('#count').textContent==='3'",polling=20)
            p.screenshot(path=out/'count.png')
            for n in ('2','1'):
                p.clock.run_for(1000)
                assert p.locator('#count').inner_text()==n
            p.clock.run_for(1000)
        p.wait_for_url(studio,timeout=4000)
        assert not e
        print('ready',delay,reduce)
        p.close()
    for failure in ('offline','invalid','timeout'):
        p,s,v,e=setup(390,844)
        press(p,s)
        if failure=='offline': s[0].abort()
        if failure=='invalid': s[0].fulfill(status=503,body='not ready')
        if failure=='timeout':
            p.clock.run_for(90000)
            ready(s[0])
        p.wait_for_function("document.querySelector('#status').textContent==='INGEN SIGNAL'",polling=20)
        p.screenshot(path=out/'error.png')
        assert p.url==start
        press(p,s)
        ready(s[1])
        p.wait_for_url(studio,timeout=4000)
        assert not e
        p.close()
        print('retry',failure)
    for js in (False,True):
        p,s,v,e=setup(js=js)
        if js: press(p,s)
        p.locator('#action').evaluate('el=>el.click()')
        p.wait_for_url(studio,timeout=4000)
        if js: s[0].abort()
        assert not e
        p.close()
    browser.close()
    print('Direct and no-JS OK')
