"""Optional browser test. Run in this directory with Playwright and Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,threading,bench

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
    page=browser.new_page(viewport={'width':680,'height':930})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto(Path('FFT_Dashboard.html').resolve().as_uri())
    page.locator('#predict button').first.click()
    assert '101 BPM' in page.inner_text('#answer')
    with page.expect_download() as download:
        page.click('#csv')
    assert Path(download.value.path()).read_text()==Path('FFT_Default_Trace.csv').read_text()
    for s,expected in [(40,88),(80,101),(120,113)]:
        page.fill('#s1',str(s))
        page.click('#constant')
        assert page.evaluate('plan().sample(45)')==expected
    page.click('#stairs')
    page.set_viewport_size({'width':360,'height':800})
    assert page.evaluate('document.documentElement.scrollWidth')<=360
    page.select_option('#motion',index=2)
    assert '39.2 W' in page.inner_text('#graph')
    page.select_option('#motion',index=0)
    page.locator('summary').first.click()
    for k in ['gap','spike','lag','wave','drift','longer']:
        page.check('#'+k)
    assert page.evaluate('plan().sample(60)')==0
    assert page.evaluate('plan().sample(45)')>105
    for i in range(6):
        page.select_option('#subject',index=i)
        assert page.locator('#graph svg').count()==1
    page.locator('summary').last.click()
    page.fill('#z2','75')
    assert 'ascending' in page.inner_text('#graph')
    with bench.ThreadingHTTPServer(('127.0.0.1',8765),bench.Handler) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        page.goto(bench.URL)
        for i in [8,0,1,2,3,4,5,6,7]:
            page.select_option('#pick',str(i))
            with page.expect_response('**/run',timeout=3000) as response:
                page.click('button:text("Run / restart")')
            assert response.value.ok and bench.trial.mode==i
            if i==8:
                assert bench.trial.seq==[int(l.split(',')[4]) for l in Path('FFT_Default_Trace.csv').read_text().splitlines()[1:]]
        assert page.request.get(bench.URL+'/report.pdf').body().startswith(b'%PDF')
        assert page.request.get(bench.URL+'/log.csv').body().startswith(b'second,')
        server.shutdown()
    browser.close()
    assert not errors,errors
    print('PASS: preview, controls, CSV, nine modes, local HTTP, validation PDF')
