"""Simulate the Azure origin. No network or billable resources needed."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
html = (root / "prelude/index.html").read_text()
studio = html.split('id="action" href="')[1].split('"')[0]
start = 'https://simlindahl.github.io/studio77/'
assets = {'':root/'prelude/index.html','vila.webp':root/'labs/vila.webp','kontroll.webm':root/'prelude/kontroll.webm'}
assets.update({name:root/"media"/name for name in ("orkester.mp3","publik.mp3")})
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
    def click(p, selector):
        p.locator(selector).evaluate("el => el.click()")
    def fits(p):
        return p.evaluate('document.documentElement.scrollWidth <= innerWidth && document.documentElement.scrollHeight <= innerHeight')
    def press_sequence(p):
        return p.evaluate('pattern.slice()')
    for w,h in [(1920,1080),(1280,720),(1024,768),(768,1024),(390,844),(320,568),(844,390),(568,320)]:
        p,s,v,e=setup(w,h)
        p.screenshot(path=out/f'{w}.png')
        print(w,h,p.evaluate('[document.body.scrollWidth,document.body.scrollHeight]'))
        assert fits(p), (w,h,'home')
        click(p,'#preview')
        p.screenshot(path=out/f'sound-{w}.png')
        assert fits(p), (w,h,'sound')
        click(p,'#mute')
        assert p.locator('video').evaluate('v => v.muted')
        click(p,'#repeat')
        p.clock.run_for(800)
        p.screenshot(path=out/f'watch-{w}.png')
        assert p.locator('.lit').count()==1
        key_y=p.locator('#keys').bounding_box()['y']
        p.clock.run_for(1700)
        assert not s and fits(p), (w,h,'game')
        assert abs(p.locator('#keys').bounding_box()['y']-key_y)<1
        press(p,s)
        p.screenshot(path=out/f'play-{w}.png')
        assert fits(p), (w,h,'waiting')
        s[0].abort()
        p.wait_for_function("document.querySelector('#status').textContent==='INGEN SIGNAL'",polling=20)
        assert not e and p.locator('#console').is_hidden()
        p.close()
    p,s,v,e=setup()
    click(p,'#preview')
    click(p,'#repeat')
    seq=press_sequence(p)
    p.keyboard.press(str(seq[0]+1))
    assert p.evaluate('cursor')==0
    p.clock.run_for(2400)
    p.keyboard.press(str((seq[0]+1)%3+1))
    assert p.evaluate('mode')=='retry'
    p.clock.run_for(3600)
    assert press_sequence(p)==seq
    click(p,'#repeat')
    p.clock.run_for(2400)
    assert press_sequence(p)==seq
    for size in range(2,7):
        seq=press_sequence(p)
        assert len(seq)==size and p.evaluate('mode')=='play'
        for key in seq:
            p.keyboard.press(str(key+1))
        assert p.evaluate('mode')=='won'
        click(p,'#repeat')
        p.clock.run_for(6500)
    assert len(press_sequence(p))==2 and not s and not e
    print('5 levels, reset, replay, keyboard and isolation OK')
    p.close()
    for delay,reduce in [(350,False),(53000,False),(53000,True)]:
        p,s,v,e=setup(reduced=reduce)
        press(p,s)
        p.clock.run_for(delay)
        assert p.url==start and not e and len(s)==1
        if delay>3000:
            p.screenshot(path=out/f'wait-{reduce}.png')
            assert v and p.locator('#console').is_visible()
            assert p.locator('video').evaluate('el => getComputedStyle(el).visibility') == ('hidden' if reduce else 'visible')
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
    # Run the real decoder and media clock once, independent of the mocked startup clock.
    p=browser.new_page(viewport=dict(width=1280,height=720))
    def local_asset(route):
        path=assets.get(route.request.url.removeprefix(start))
        if path:
            route.fulfill(path=path)
        else:
            route.abort()
    p.route('**/*',local_asset)
    p.goto(start)
    p.evaluate('''window.flashes = []
    new MutationObserver(() => {
        const key = document.querySelector('.lit')
        if (key) flashes.push(key.textContent)
    }).observe(document.querySelector('#keys'), {attributes:true,subtree:true})''')
    p.locator('#preview').click()
    for i,words in enumerate(['Ljudprov','Sjuttiosju','Hörde','Inte jag','Nu är','Härma']):
        p.wait_for_function('t => document.querySelector("video").currentTime >= t',arg=2*i+.8,timeout=5000)
        assert words in p.locator('#words').inner_text(), (words,p.locator('#words').inner_text())
        assert p.locator('video').evaluate('v => v.videoWidth === 640 && v.videoHeight === 360 && !v.muted && !v.paused')
        p.screenshot(path=out/f'cue-{i}.png')
    p.wait_for_function('document.querySelector("video").ended',timeout=4000)
    assert p.evaluate('flashes.slice(0,2)') == ['1','2']
    assert p.locator('#level').inner_text()=='NIVÅ 1 / 5'
    p.close()
    print('Rune: 12s playback, six captions and automatic handover OK')
    browser.close()
    print('Direct and no-JS OK')
