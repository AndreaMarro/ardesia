import {grantTestAccess} from './grant-test-access.mjs';
// Real mobile free-bench regression. No scientific model, account or ledger fixture is changed.
// ASTRA_CHROME=/path/to/chromium ASTRA_RESULTS=/tmp/usability node tests/browser-resource-usability.mjs
import assert from 'node:assert/strict';
import {spawn, spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {once} from 'node:events';
import fs from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {chromium} from 'playwright';

const root = fileURLToPath(new URL('../', import.meta.url));
const storage = await fs.mkdtemp(path.join(tmpdir(), 'cric-resource-usability-'));
const evidence = path.resolve(process.env.ASTRA_RESULTS || path.join(root, 'var/arch/browser/resource-usability'));
await fs.mkdir(evidence, {recursive:true});
const env = {...process.env, ASTRA_DATA:storage, ASTRA_HOSTED:'0', PYTHONDONTWRITEBYTECODE:'1'};
const boot = 'from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
const service = spawn('python3', ['-uc', boot], {cwd:root,env,stdio:['ignore','pipe','pipe']});
const serverLog = [];
service.stderr.on('data', chunk => serverLog.push(String(chunk)));
const report = {status:'RUNNING',checks:[],measurements:[],errors:[],startedAt:new Date().toISOString()};
report.testSourceSha256 = createHash('sha256').update(await fs.readFile(fileURLToPath(import.meta.url))).digest('hex');
const revision = spawnSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'});
report.head = revision.status === 0 ? revision.stdout.trim() : null;
let browser, url;

async function fingerprints() {
  const files = ['multidiscipline/frontend.py','multidiscipline/resource_frontend.py','multidiscipline/static/risorse.css',
    'static/js/banchi/banco.js','static/js/banchi/aula.js','static/js/banchi/tavola.js','static/banchi.css'];
  for (const file of await fs.readdir(path.join(root,'multidiscipline/static/js')))
    if (file.startsWith('risorse') && file.endsWith('.js')) files.push('multidiscipline/static/js/'+file);
  return Object.fromEntries(await Promise.all(files.sort().map(async file =>
    [file,createHash('sha256').update(await fs.readFile(path.join(root,file))).digest('hex')])));
}

async function check(label, run) {
  try { await run(); report.checks.push({label,status:'PASS'}); }
  catch (error) { report.checks.push({label,status:'FAIL',message:error.message}); }
}

async function open(page, id, guided=false) {
  await page.goto(url+'/#'+(guided?'banco/':'strumento/')+id);
  await page.locator('[data-bench="'+id+'"] '+(guided?'[data-predict]':'[data-controls]')).waitFor({state:'visible'});
  await page.evaluate(() => document.fonts.ready);
}

async function diagram(page) {
  await page.getByRole('button',{name:'Tavola 2D',exact:true}).click();
  await page.locator('[data-drawing]:not([hidden]) svg text').first().waitFor();
  await page.locator('[data-view="diagram"][aria-pressed="true"]').waitFor();
}

async function measure(page, id, width) {
  const data = await page.evaluate(({id}) => {
    const room = document.querySelector('[data-bench="'+id+'"]');
    const stage = room.querySelector('.bench-stage');
    const parameter = room.querySelector(id === 'LAB3D-04' ? '[name="r"]' : '[data-controls] input[type="range"]');
    const time = room.querySelector('.bench-time'), views = room.querySelector('.bench-views');
    const instant = room.querySelector('[data-instant]');
    const box = el => {const r=el.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height,top:r.top,bottom:r.bottom};};
    const visible = el => !!el && el.getClientRects().length > 0;
    const texts = [...room.querySelectorAll('[data-drawing] svg text')].filter(visible).map(el => {
      const m=el.getScreenCTM();return {text:el.textContent,font:Number.parseFloat(getComputedStyle(el).fontSize),effective:Number.parseFloat(getComputedStyle(el).fontSize)*Math.hypot(m.a,m.b)};
    });
    const label = instant.labels[0], walker=document.createTreeWalker(label,NodeFilter.SHOW_TEXT);
    const captionRects=[];
    for(let node=walker.nextNode();node;node=walker.nextNode()) {
      if(!node.textContent.trim() || node.parentElement.closest('input,select,button')) continue;
      const range=document.createRange();range.selectNodeContents(node);
      for(const r of range.getClientRects()) if(r.width && r.height) captionRects.push({text:node.textContent,top:r.top,bottom:r.bottom});
    }
    let scroller=room.querySelector('[data-drawing] svg')?.parentElement;
    while(scroller && scroller !== room && !(scroller.scrollWidth > scroller.clientWidth+1 && /^(auto|scroll)$/.test(getComputedStyle(scroller).overflowX))) scroller=scroller.parentElement;
    if(scroller === room) scroller=null;
    return {stage:box(stage),parameter:box(parameter),parameterGap:box(parameter).top-box(stage).bottom,
      time:visible(time)?box(time):null,views:box(views),
      timeAndViewsInInstrument:stage.closest('.bench-instrument')===time.closest('.bench-instrument') && stage.closest('.bench-instrument')===views.closest('.bench-instrument'),
      captionRects,captionLines:new Set(captionRects.map(r=>Math.round(r.top))).size,
      captionText:label.textContent.replace(/\s+/g,' ').trim(),instantCount:label.querySelectorAll('input').length,
      texts,minimumEffectiveFont:Math.min(...texts.map(t=>t.effective)),
      counter:room.querySelector('[data-count]').textContent,
      horizontalOverflow:document.documentElement.scrollWidth-innerWidth,
      scroller:scroller?{tabIndex:scroller.tabIndex,role:scroller.getAttribute('role'),name:scroller.getAttribute('aria-label'),scrollWidth:scroller.scrollWidth,clientWidth:scroller.clientWidth}:null};
  },{id});
  report.measurements.push({id,width,...data});
  return data;
}

async function scrollWithKeyboard(page) {
  await page.waitForFunction(()=>!!document.querySelector('[data-drawing]').getAttribute('aria-describedby'));
  const descriptionId=await page.locator('[data-drawing]').getAttribute('aria-describedby');
  assert.ok(descriptionId,'scrollable drawing names its reading instruction');
  await page.locator('[id="'+descriptionId+'"]').waitFor({state:'visible'});
  const handle = await page.locator('[data-drawing] svg').evaluateHandle(svg => {
    let el=svg.parentElement;
    while(el && !(el.scrollWidth>el.clientWidth+1 && /^(auto|scroll)$/.test(getComputedStyle(el).overflowX))) el=el.parentElement;
    return el;
  });
  const scroller = handle.asElement();
  assert.ok(scroller,'the diagram has a local horizontal scrolling region');
  assert.ok(await scroller.evaluate(el => el.tabIndex>=0),'the scrolling region is keyboard reachable');
  await scroller.evaluate(el => {el.scrollLeft=0;});
  await scroller.focus();
  await scroller.press('ArrowRight');
  await page.waitForFunction(el => el.scrollLeft>0,scroller,{timeout:3000});
  assert.equal(await page.evaluate(() => scrollX),0,'keyboard pans the diagram without moving the page');
  await scroller.dispose();
}

try {
  report.fingerprintsBefore = await fingerprints();
  const [port] = await once(service.stdout,'data');
  url = 'http://127.0.0.1:'+Number(String(port).trim());
  browser = await chromium.launch({...(process.env.ASTRA_CHROME?{executablePath:process.env.ASTRA_CHROME}:{}),args:['--enable-unsafe-swiftshader']});
  report.browser=browser.version();
  const context = await browser.newContext({viewport:{width:390,height:844},reducedMotion:'reduce'});
  const demo=await context.request.post(url+'/api/demo',{headers:{'X-Astra-Request':'1'},data:{}});
  assert.equal(demo.status(),200,'temporary demo account initializes');
  await grantTestAccess(context.request, url, storage);
  const page=await context.newPage();
  page.setDefaultTimeout(15000);
  page.on('pageerror',error=>report.errors.push(error.message));

  for(const [id,width] of [['LAB3D-04',320],['LAB3D-04',390],['LAB3D-01',390]]) {
    await page.setViewportSize({width,height:844});
    await page.goto('about:blank');
    await open(page,id);
    await diagram(page);
    if(await page.locator('.bench-time').isVisible()) await page.locator('.time-options summary').click();
    const m=await measure(page,id,width);
    const label=id+' at '+width+'px';
    await check(label+': radius and scene within a single mobile working area',async()=>{
      // Product threshold agreed before runtime edits: half of the 844px test viewport.
      assert.ok(m.parameterGap>=0 && m.parameterGap<=422,`parameter starts ${m.parameterGap.toFixed(1)}px after scene; maximum 422px`);
      assert.ok(m.parameter.bottom-m.stage.top<=844,'scene and first effective parameter fit in one viewport');
      assert.ok(m.timeAndViewsInInstrument,'time and views belong to the same instrument');
      assert.ok(m.views.bottom<=m.stage.top+1,'view controls precede the scene on mobile');
      if(m.time) assert.ok(m.time.bottom<=m.stage.top+1,'time controls precede the scene on mobile');
    });
    await check(label+': readable diagram text with local keyboard scrolling',async()=>{
      assert.ok(m.texts.length>0,'diagram has measurable labels');
      assert.ok(m.minimumEffectiveFont>=13.9,`minimum effective font ${m.minimumEffectiveFont.toFixed(2)}px; expected at least 14px (0.1px numeric tolerance)`);
      await scrollWithKeyboard(page);
    });
    if(m.time) await check(label+': one complete accessible instant caption',async()=>{
      assert.equal(await page.getByRole('spinbutton',{name:'Istante (s)',exact:true}).count(),1);
      assert.equal(m.captionLines,1,'Istante (s) is rendered on a single caption line');
      assert.equal(m.instantCount,1,'the caption labels one instant input');
    });
    await check(label+': free use has no guided progress or page overflow',async()=>{
      assert.doesNotMatch(m.counter,/\b\d+\s*\/\s*5\b/,'free exploration has no completion fraction');
      assert.ok(m.horizontalOverflow<=1,`document overflows by ${m.horizontalOverflow}px`);
    });
    await page.locator('.bench-stage').scrollIntoViewIfNeeded();
    await page.screenshot({path:path.join(evidence,`resource-usability-${id}-${width}.png`),fullPage:true,animations:'disabled'});
  }

  await page.setViewportSize({width:390,height:844});
  await page.goto('about:blank');
  await open(page,'LAB3D-04');
  await diagram(page);
  await page.locator('.time-options summary').click();
  const radius=page.locator('[name="r"]');
  await radius.fill('2.2');
  await radius.dispatchEvent('input');
  await page.locator('[data-instant]').fill('0.1');
  await page.locator('[data-instant]').press('Tab');
  await check('diagram remains keyboard scrollable after a parameter redraw',async()=>scrollWithKeyboard(page));
  await page.evaluate(()=>{
    window.__usabilityNodes=Object.fromEntries(['[name="r"]','[data-instant]','[data-rate]','[data-view="diagram"]','[data-controls]','[data-readings]'].map(selector=>[selector,document.querySelector(selector)]));
    window.__usabilityValues={r:document.querySelector('[name="r"]').value,t:document.querySelector('[data-instant]').value,rate:document.querySelector('[data-rate]').value};
    window.__usabilityHint=document.getElementById(document.querySelector('[data-drawing]').getAttribute('aria-describedby'));
  });
  async function stable(label,focusSelector) {
    await check(label,async()=>{
      // Let matchMedia, resize and layout observers finish before checking
      // identity/focus; observing the old layout would produce a false PASS.
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
      const state=await page.evaluate(selector=>({
        same:Object.entries(window.__usabilityNodes).every(([key,node])=>node===document.querySelector(key)),
        values:{r:document.querySelector('[name="r"]').value,t:document.querySelector('[data-instant]').value,rate:document.querySelector('[data-rate]').value},
        before:window.__usabilityValues,
        focus:document.activeElement===document.querySelector(selector),
        view:document.querySelector('[data-view="diagram"]').getAttribute('aria-pressed'),
      }),focusSelector);
      assert.ok(state.same,'same input/readings nodes survive relocation');
      assert.deepEqual(state.values,state.before,'parameters, instant and playback rate persist');
      assert.ok(state.focus,'focused control survives relocation');
      assert.equal(state.view,'true','selected diagram view persists');
      const noHorizontalPan=await page.locator('[data-drawing]').evaluate(el=>el.scrollWidth<=el.clientWidth+1);
      if(noHorizontalPan) {
        // A hidden element can still supply an accessible description. Remove
        // the relationship too when panning is unnecessary, so screen readers
        // do not announce a desktop action that no longer applies.
        await page.waitForFunction(()=>window.__usabilityHint?.hidden && !document.querySelector('[data-drawing]').hasAttribute('aria-describedby'));
      }
    });
  }
  async function placedAfterLeavingControls(label,mobile) {
    await check(label,async()=>{
      // Leaving a live input is deliberate. A deferred rearrangement must
      // complete now, rather than merely preserving focus in the old layout.
      await page.locator('[data-next]').focus();
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
      const placement=await page.evaluate(()=>{
        const stage=document.querySelector('.bench-stage');
        const beforeStage=selector=>!!(document.querySelector(selector).compareDocumentPosition(stage)&Node.DOCUMENT_POSITION_FOLLOWING);
        return {viewsBeforeStage:beforeStage('.bench-views'),timeBeforeStage:beforeStage('.bench-time'),
          settingsInInstrument:!!document.querySelector('[data-controls]').closest('.bench-instrument')};
      });
      (report.placements ||= []).push({label,mobile,...placement});
      assert.equal(placement.viewsBeforeStage,mobile,'view controls reach the correct responsive position');
      assert.equal(placement.timeBeforeStage,mobile,'time controls reach the correct responsive position');
      assert.equal(placement.settingsInInstrument,mobile,'parameters return to the correct panel');
    });
  }
  await radius.focus();
  await page.setViewportSize({width:1280,height:844});
  await stable('mobile to desktop keeps nodes, values, view and active input','[name="r"]');
  await placedAfterLeavingControls('desktop placement completes after leaving the live parameter',false);
  await page.screenshot({path:path.join(evidence,'resource-usability-desktop.png'),fullPage:true,animations:'disabled'});
  await radius.focus();
  await page.setViewportSize({width:390,height:844});
  await stable('desktop to mobile keeps nodes, values, view and active input','[name="r"]');
  await placedAfterLeavingControls('mobile placement completes after leaving the live parameter',true);
  await page.getByRole('button',{name:'Concentrazione',exact:true}).click();
  await page.getByRole('dialog',{name:'Scena in concentrazione'}).waitFor();
  await radius.focus();
  await page.setViewportSize({width:1280,height:844});
  await stable('concentration resize to desktop preserves the live controls','[name="r"]');
  await placedAfterLeavingControls('concentration desktop placement completes on leaving controls',false);
  await radius.focus();
  await page.setViewportSize({width:390,height:844});
  await stable('concentration resize to mobile preserves the live controls','[name="r"]');
  await placedAfterLeavingControls('concentration mobile placement completes on leaving controls',true);
  await page.getByRole('dialog',{name:'Scena in concentrazione'}).evaluate(el=>{el.scrollTop=0;});
  await page.screenshot({path:path.join(evidence,'resource-usability-concentration-390.png'),animations:'disabled'});
  await check('concentration Escape restores controls and opener focus',async()=>{
    await page.keyboard.press('Escape');
    await page.getByRole('dialog').waitFor({state:'hidden'});
    assert.ok(await page.locator('[data-focus]').evaluate(el=>el===document.activeElement));
    assert.equal(await radius.inputValue(),'2.2');
    assert.ok(await radius.isVisible());
  });
  await check('resizing an unconfirmed instant preserves the draft without committing the scene',async()=>{
    const instant=page.locator('[data-instant]');
    await instant.focus();
    await page.evaluate(()=>{
      const input=document.querySelector('[data-instant]');
      window.__instantDraft={node:input,changes:0,scrub:document.querySelector('[data-scrub]').value,time:document.querySelector('[data-time]').textContent};
      input.addEventListener('change',()=>window.__instantDraft.changes++);
    });
    await instant.fill('0.15');
    for(const width of [1280,390]) {
      await page.setViewportSize({width,height:844});
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
      const draft=await page.evaluate(()=>({
        same:window.__instantDraft.node===document.querySelector('[data-instant]'),
        focused:document.activeElement===window.__instantDraft.node,
        value:window.__instantDraft.node.value,changes:window.__instantDraft.changes,
        scrub:document.querySelector('[data-scrub]').value,beforeScrub:window.__instantDraft.scrub,
        time:document.querySelector('[data-time]').textContent,beforeTime:window.__instantDraft.time,
      }));
      (report.pendingInstant ||= []).push({width,...draft});
      assert.ok(draft.same && draft.focused,'same pending instant input keeps focus at '+width+'px');
      assert.equal(draft.value,'0.15','unconfirmed text persists at '+width+'px');
      assert.equal(draft.changes,0,'resize emits no premature native change');
      assert.equal(draft.scrub,draft.beforeScrub,'scene clock stays at its committed instant');
      assert.equal(draft.time,draft.beforeTime,'displayed scene time stays unchanged');
    }
    await instant.press('Tab');
    await page.waitForFunction(()=>Number(document.querySelector('[data-scrub]').value)===0.15);
    assert.equal(await page.evaluate(()=>window.__instantDraft.changes),1,'Tab commits the pending instant exactly once');
    assert.equal(Number(await instant.inputValue()),0.15);
  });
  await check('free explanation navigation keeps progress semantics separate',async()=>{
    await page.locator('[data-next]').click();
    assert.doesNotMatch(await page.locator('[data-count]').textContent(),/\b\d+\s*\/\s*5\b/);
    assert.ok(await page.locator('[data-math-count]').isVisible(),'actual explanation-step counter is retained');
  });

  await page.goto('about:blank');
  await open(page,'LAB3D-04',true);
  await check('native guided bench retains prediction and five-phase navigation',async()=>{
    assert.equal(await page.locator('.resource-bench').count(),0);
    assert.ok(await page.locator('[data-predict]').isVisible());
    assert.ok(await page.locator('.lab-path').isVisible());
    assert.equal(await page.locator('[data-phase]').count(),5);
    await page.locator('[data-predict] input[type="radio"]').first().check();
    await page.locator('[data-predict] button').click();
    await page.locator('[data-guide]').waitFor({state:'visible'});
    assert.match(await page.locator('[data-count]').textContent(),/Osserva\s*·\s*2\/5/);
  });
  await check('no browser JavaScript errors',async()=>assert.deepEqual(report.errors,[]));
  report.fingerprintsAfter=await fingerprints();
  await check('runtime files stable throughout the measured browser run',async()=>assert.deepEqual(report.fingerprintsAfter,report.fingerprintsBefore));
  report.status=report.checks.some(c=>c.status==='FAIL')?'FAIL':'PASS';
} catch(error) {
  report.status='ERROR';report.failure=error.stack;
} finally {
  report.completedAt=new Date().toISOString();
  if(browser) await browser.close();
  if(service.exitCode===null && service.signalCode===null) {const ended=once(service,'exit');service.kill();await ended;}
  await fs.rm(storage,{recursive:true,force:true});
  await fs.writeFile(path.join(evidence,'resource-usability-report.json'),JSON.stringify(report,null,2)+'\n');
  await fs.writeFile(path.join(evidence,'resource-usability-server.log'),serverLog.join(''));
}
console.log(JSON.stringify({status:report.status,browser:report.browser,checks:report.checks,failure:report.failure,report:path.join(evidence,'resource-usability-report.json')},null,2));
if(report.status!=='PASS') process.exitCode=1;
