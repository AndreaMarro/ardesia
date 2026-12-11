"""Exercise the additive tools on loopback with real rendering, with and without script."""
from datetime import datetime
import argparse
import hashlib
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import threading
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass


def visit(browser, origin, width, js, output, engine, voices=False):
    ctx = browser.new_context(viewport={"width":width,"height":864}, java_script_enabled=js, reduced_motion="reduce")
    if voices:
        ctx.add_init_script("""Object.defineProperty(window,'speechSynthesis',{value:{
          getVoices:()=>[{localService:false,lang:'it-IT',name:'remote'},{localService:true,lang:'en-US',name:'english'},{localService:true,lang:'it-IT',name:'italiana'}],
          addEventListener(){},speak(p){window.lastVoice=p.voice.name;window.lastText=p.text;},cancel(){window.cancelled=true;}
        }});Object.defineProperty(window,'SpeechSynthesisUtterance',{value:class{constructor(t){this.text=t}}});""")
    page=ctx.new_page()
    seen,errors,checks=[],[],[]
    page.on('request',lambda r:seen.append(r.url))
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response', lambda r:errors.append(str(r.status)) if r.status>=400 else None)
    page.goto(origin)
    if js: page.evaluate("document.fonts.ready")
    nav=page.locator('.mast nav a')
    assert nav.count()==4
    for a in nav.all():
        assert a.evaluate("""el=>{const r=document.createRange();r.selectNodeContents(el);return r.getClientRects().length===1}""")
    checks.append('four_nav_labels_one_line_each')
    if width==390 and js and not voices and engine=='chromium':
        page.screenshot(path=str(output/'navigazione-390.png'))
    page.locator('#onde-3d>summary').click()
    alto=page.locator('.vista-alto')
    lato=page.locator('.vista-lato')
    assert alto.is_visible() and not lato.is_visible()
    page.locator('#onde-alto').focus()
    page.keyboard.press('ArrowRight')
    assert lato.is_visible() and not alto.is_visible()
    page.wait_for_function("document.querySelector('.vista-lato img').naturalWidth===645")
    checks.append('two_authentic_wave_views_keyboard')
    if width==390 and js and not voices and engine=='chromium':
        page.locator('#onde-3d').screenshot(path=str(output/'onde-sezione-390.png'))
    page.locator('#formule-grafici>summary').click()
    assert page.get_by_role('img',name='Come cresce la differenza di pressione con la profondità').is_visible()
    page.locator('#formule-grafici details>summary').click()
    assert '0,20 m, cioè 20 cm' in page.locator('#formule-grafici').inner_text()
    checks.append('accessible_graph_inverse_and_units')
    page.locator('#lettura-guidata>summary').click()
    first=page.locator('#brano-manometro')
    baseline=first.evaluate('el=>parseFloat(getComputedStyle(el).fontSize)')
    page.locator('#lettura-ampia').check()
    assert first.evaluate('el=>parseFloat(getComputedStyle(el).fontSize)')>baseline
    page.locator('.passaggi-lettura summary').click()
    assert 'pressioni applicate' in page.locator('.passaggi-lettura').inner_text()
    checks.append('larger_type_and_second_reading_step')
    if not js:
        assert not page.locator('.ascolto').is_visible()
    elif voices:
        page.locator('[data-voce-leggi]').click()
        assert page.evaluate('window.lastVoice')=='italiana'
        assert page.evaluate('window.lastText')==first.inner_text()
        page.locator('[data-voce-stop]').click()
        assert page.evaluate('window.cancelled') and not page.locator('[data-voce-stop]').is_visible()
        checks.append('stub_selects_local_italian_and_stops')
    elif page.locator('[data-voce-leggi]').is_disabled():
        assert 'indisponibile' in page.locator('[data-voce-stato]').inner_text()
        checks.append('no_local_voice_transcript_remains')
    page.locator('#notebook a[href="#fonti-notebook"]').click()
    if js: assert page.locator('#fonti-notebook').get_attribute('open') is not None
    assert 'Due giornate' in page.locator('#notebook').inner_text()
    checks.append('local_notebook_call_to_action')
    if js:
        page.locator('.jb-practice>summary').click()
        page.locator('.jb-practice details>summary').click()
        assert '3 secondi il volume aumenta di 30 mL' in page.locator('.jb-practice').inner_text()
        checks.append('distinct_volume_balance')
    assert page.evaluate("document.documentElement.scrollWidth")<=width
    assert not errors,errors
    assert all(urlsplit(s).netloc==urlsplit(origin).netloc and '/api/' not in s for s in seen)
    record=dict(width=width,javascript=js,test_double=voices,checks=checks,errors=errors,external_app_requests=0)
    ctx.close()
    return record


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('site',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--engine',choices=['chromium','firefox','webkit'],default='chromium')
    parser.add_argument('--executable')
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),lambda *a,**k:Quiet(*a,directory=args.site,**k))
    thread=threading.Thread(target=server.serve_forever);thread.start()
    try:
        with sync_playwright() as pw:
            browser=getattr(pw,args.engine).launch(**({'executable_path':args.executable} if args.executable else {}))
            profiles=[(320,False,False),(390,True,False),(1280,True,False),(390,True,True)]
            if args.engine!='chromium': profiles=profiles[:2]
            results=[visit(browser,f'http://127.0.0.1:{server.server_port}/',w,js,args.output,args.engine,voices)
                     for w,js,voices in profiles]
            (args.output/f'{args.engine}.json').write_text(json.dumps({
                'observed':datetime.now(ZoneInfo('Europe/Rome')).isoformat(timespec='seconds'),
                'site_sha256':hashlib.sha256((args.site/'index.html').read_bytes()).hexdigest(),
                'engine':args.engine,'version':browser.version,'profiles':results},indent=2)+'\n')
            browser.close()
    finally:
        server.shutdown();thread.join();server.server_close()
    print(args.engine,[(r['width'],r['javascript'],len(r['checks'])) for r in results])


if __name__=='__main__':main()
