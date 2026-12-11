"""Public-visitor paths on the assembled landing, served by an isolated loopback server."""
import argparse
from datetime import datetime
import hashlib
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import threading
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


def visit(browser, origin, width, engine, javascript, output):
    context=browser.new_context(viewport={"width":width,"height":844},java_script_enabled=javascript,reduced_motion="reduce")
    page=context.new_page()
    page.set_default_timeout(4500)
    errors,requests,flows=[],[],[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.on("request",lambda req: requests.append(req.url))
    page.on("response",lambda resp: errors.append(f"{resp.status} {resp.url}") if resp.status >= 400 else None)
    page.goto(origin)
    if javascript:
        page.evaluate("document.fonts.ready")
    initial_width=page.evaluate("document.documentElement.scrollWidth")
    assert initial_width<=width
    if engine=="chromium" and width==1280 and javascript:
        page.screenshot(path=str(output/'apertura-1280.png'))
    page.locator('.editorial-intro a[href="#diario"]').click()
    assert urlsplit(page.url).fragment=="diario"
    if javascript:
        page.locator('.jb-axis').wait_for()
        assert not page.locator('.quaderno-campione .jb-toolbar').is_visible()
        assert page.locator('.jb-date').inner_text()=='2 dicembre 2026'
        if engine=="chromium" and width in (390,1280):
            page.locator('#diario').evaluate('el=>el.scrollIntoView({block:"start"})')
            page.screenshot(path=str(output/f'diario-{width}.png'))
        page.locator('.jb-track [aria-current=date]').focus()
        page.keyboard.press('ArrowRight')
        assert page.locator('.jb-date').inner_text()=='4 dicembre 2026'
        assert 'Con aiuto' in page.locator('.jb-left').inner_text()
        if engine=="chromium" and width==1280:
            page.locator('.jb-book').screenshot(path=str(output/'diario-4-dicembre.png'))
        assert page.locator('.jb-track [aria-current=date]').evaluate('el=>el===document.activeElement')
        page.locator('.jb-practice>summary').click()
        page.locator('.jb-practice details>summary').click()
        assert '22 mL/s' in page.locator('.jb-practice').inner_text()
        page.locator('.jb-axis button[aria-label="Giorno precedente"]').click()
        assert page.locator('.jb-date').inner_text()=='2 dicembre 2026'
        flows+=['journal_2_4_return_keyboard','original_hint_and_solution']
    else:
        page.locator('.jb-right .jb-practice>summary').click()
        assert '14 mL/s' in page.locator('.jb-right .jb-practice').inner_text()
        flows+=['journal_static_disclosure']
    page.locator('#ripasso>summary').click()
    page.locator('label[for=ripassa-ora]').click()
    assert page.locator('.se-ora').is_visible() and not page.locator('.se-dopo').is_visible()
    page.locator('label[for=ripassa-dopo]').click()
    assert page.locator('.se-dopo').is_visible()
    flows.append('defer_resume_local')
    for radius,flow in [('piccolo','0,0049'),('medio','0,0785'),('grande','1,257')]:
        page.locator('label[for=raggio-'+radius+']').click()
        assert page.locator('.esito-'+radius).is_visible() and flow in page.locator('.esito-'+radius).inner_text()
    flows.append('three_hydraulic_radii')
    if engine=="chromium" and width==1280 and javascript:
        page.locator('#strumenti').evaluate('el=>el.scrollIntoView({block:"start"})')
        page.screenshot(path=str(output/'strumenti-1280.png'))
    page.locator('#esercizi>summary').click()
    for summary in page.locator('#esercizi .risposta-corta>summary').all():
        summary.click()
    assert '2 kPa' in page.locator('#esercizi').inner_text()
    page.locator('#prova-esame>summary').click()
    page.locator('label[for=watt-sessanta]').click()
    page.locator('#prova-esame details>summary').click()
    assert page.locator('.quiz-rivedi').is_visible()
    page.locator('label[for=watt-venti]').click()
    assert page.locator('.quiz-ok').is_visible()
    page.locator('#fonti-notebook>summary').click()
    for summary in page.locator('#fonti-notebook .risposta-corta>summary').all():
        summary.click()
    assert 'quattro volte' in page.locator('#fonti-notebook').inner_text() and 'dispensa C2' in page.locator('#fonti-notebook').inner_text()
    flows+=['hint_and_exercise','quiz_compare_answers','notebook_explanation_source']
    for n in range(1,7):
        sample=page.locator(f'#prova-c{n}')
        sample.locator('>summary').click()
        sample.locator('.sample-answer>summary').click()
        assert sample.locator('.solution-steps li').count()>=3
        assert sample.locator('.solution-steps').is_visible()
        sample.locator('>summary').click()
    flows.append('six_public_course_solutions')
    if javascript:
        box=page.locator('#tema-corso')
        for q,n in [('ottica',1),('zzyy',0),('',6)]:
            box.fill(q)
            assert page.locator('.course-card:visible').count()==n
        page.locator('[data-book-open]').click()
        page.locator('[data-book-next]').click()
        assert page.locator('[data-book-page]:visible a').get_attribute('href').endswith('#page=2')
        page.reload();page.locator('[data-book-page]:visible a').wait_for()
        assert page.locator('[data-book-page]:visible a').get_attribute('href').endswith('#page=2')
        flows+=['catalog_query_and_clear','book_73_after_reload']
    else:
        assert page.locator('[data-book-page]:visible').count()==3
        flows+=['all_three_book_pages_without_js']
    # Native PDF download is an explicit action. Do not follow external contact or source links.
    page.locator('#letture>summary').click()
    with page.expect_download() as downloading:
        page.locator('.download-excerpt').click()
    file=Path(downloading.value.path())
    assert file.read_bytes().startswith(b'%PDF')
    flows.append('download_public_three_page_excerpt')
    assert all(urlsplit(url).netloc==urlsplit(origin).netloc for url in requests)
    assert not any('/api/' in url or 'studente.html' in url for url in requests)
    assert not errors,errors
    result=dict(engine=engine,browser=browser.version,width=width,javascript=javascript,flows=flows,
                origins=sorted({urlsplit(url).hostname for url in requests}),page_errors=errors,page_overflow_px=initial_width-width)
    context.close()
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('site',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--engine',choices=['chromium','firefox','webkit'],default='chromium')
    parser.add_argument('--executable',type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),lambda *a,**k:Quiet(*a,directory=args.site,**k))
    thread=threading.Thread(target=server.serve_forever);thread.start()
    results=[]
    try:
        with sync_playwright() as pw:
            browser=getattr(pw,args.engine).launch(**({'executable_path':str(args.executable)} if args.executable else {}))
            for w in ([320,390,1280] if args.engine=='chromium' else [390]):
                for js in ([True,False] if w==320 or args.engine!='chromium' else [True]):
                    results.append(visit(browser,f'http://127.0.0.1:{server.server_port}/',w,args.engine,js,args.output))
            browser.close()
    finally:
        server.shutdown();thread.join();server.server_close()
    record={'observed':datetime.now(ZoneInfo('Europe/Rome')).isoformat(timespec='seconds'),
            'site_sha256':hashlib.sha256((args.site/'index.html').read_bytes()).hexdigest(),'results':results}
    (args.output/f'{args.engine}.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    print(args.engine,[(r['width'],r['javascript'],len(r['flows'])) for r in results])


if __name__=='__main__':
    main()
