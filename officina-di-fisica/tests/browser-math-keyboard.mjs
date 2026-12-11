import {grantTestAccess} from './grant-test-access.mjs';
// The composed client exposes horizontal formula scroll regions to keyboard users.
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import fs from 'node:fs/promises';
import {once} from 'node:events';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {chromium, firefox, webkit} from 'playwright';

const root = fileURLToPath(new URL('../', import.meta.url));
const evidence = path.resolve(process.env.ASTRA_MATH_RESULTS || path.join(root,'var/arch/browser/math-keyboard'));
const storage = await fs.mkdtemp(path.join(os.tmpdir(),'cric-math-keyboard-'));
const env = {...process.env,ASTRA_DATA:storage,ASTRA_HOSTED:'0',PYTHONDONTWRITEBYTECODE:'1'};
const boot = 'from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
const server = spawn('python3',['-uc',boot],{cwd:root,env,stdio:['ignore','pipe','inherit']});
const engine = process.env.ASTRA_MATH_BROWSER || 'webkit';
const report = { engine, status:'FAIL', checks:[] };
let browser;

async function testFormulas(page, label, width) {
  const formulas = page.locator('main:not([aria-busy]) .math');
  await formulas.first().waitFor();
  await page.waitForFunction(() => document.fonts.status === 'loaded' &&
    document.querySelectorAll('main .math .katex').length > 0);
  const elements = await formulas.evaluateAll(formulae => formulae.map(el => ({
    overflow:el.scrollWidth-el.clientWidth > 1, hidden:!el.getClientRects().length,
  })));
  const scrollable = elements.flatMap((el,i) => el.overflow && !el.hidden ? [i] : []);
  assert.ok(scrollable.length > 0, label + ' has an overflowing formula at ' + width);
  const checks = [];
  for (const index of scrollable) {
    const formula = formulas.nth(index);
    await page.waitForFunction(index => document.querySelectorAll('main .math')[index]?.tabIndex === 0,index);
    assert.equal(await formula.getAttribute('aria-label'),'Formula scorrevole');
    assert.equal(await formula.locator('math').count(),1);
    await page.locator('main').focus();
    for (let i=0;i<50 && !await formula.evaluate(el=>document.activeElement===el);i++) await page.keyboard.press('Tab');
    assert.ok(await formula.evaluate(el=>document.activeElement===el),label + ' formula must receive focus through Tab');
    assert.equal(await formula.evaluate(el=>getComputedStyle(el).outlineStyle),'solid');
    for (let i=0;i<16;i++) await page.keyboard.press('ArrowLeft');
    assert.ok(await formula.evaluate(el=>el.scrollLeft<=1));
    for (let i=0;i<16;i++) await page.keyboard.press('ArrowRight');
    await page.waitForFunction(index => {
      const el = document.querySelectorAll('main .math')[index];
      return el.scrollLeft >= el.scrollWidth-el.clientWidth-1;
    },index);
    checks.push({index,scrollLeft:await formula.evaluate(el=>el.scrollLeft)});
  }
  const fitted = elements.flatMap((el,i) => !el.overflow || el.hidden ? [i] : []);
  for (const index of fitted) assert.equal(await formulas.nth(index).getAttribute('tabindex'),null);
  report.checks.push({label,width,scrollable:checks,fittingWithoutTabStop:fitted.length});
  return scrollable;
}

try {
  assert.ok(['chromium','firefox','webkit'].includes(engine));
  const [port] = await Promise.race([
    once(server.stdout,'data',{signal:AbortSignal.timeout(60000)}),
    once(server,'exit').then(() => { throw Error('Fixture stopped during startup'); }),
  ]);
  const origin = 'http://127.0.0.1:' + Number(String(port).trim());
  browser = await {chromium,firefox,webkit}[engine].launch(engine==='chromium' && process.env.ASTRA_CHROME
    ? {executablePath:process.env.ASTRA_CHROME}:undefined);
  report.browser = browser.version();
  const context = await browser.newContext({viewport:{width:320,height:850},locale:'it-IT',reducedMotion:'reduce'});
  const page = await context.newPage();
  page.setDefaultTimeout(12000);
  await page.goto(origin+'/#corso/C2/lezioni');
  await page.getByRole('link',{name:'Leggi un’anteprima',exact:true}).press('Enter');
  const [sampleIndex] = await testFormulas(page,'C2 anteprima',320);
  await page.setViewportSize({width:390,height:850});
  await testFormulas(page,'C2 anteprima ridimensionata',390);
  await page.setViewportSize({width:1280,height:850});
  await page.waitForFunction(() => [...document.querySelectorAll('main .math')].every(el=>!el.hasAttribute('tabindex')));
  assert.ok(await page.locator('main .math math').count());
  report.checks.push({label:'C2 anteprima allargata',width:1280,addedTabStops:0});
  await page.setViewportSize({width:320,height:850});
  await testFormulas(page,'C2 anteprima ristretta',320);

  await page.setViewportSize({width:1280,height:850});
  const annotated = page.locator('main .math').nth(sampleIndex);
  await page.waitForFunction(index => !document.querySelectorAll('main .math')[index].hasAttribute('tabindex'),sampleIndex);
  const semantics = {role:'region','aria-label':'Formula della fixture','aria-labelledby':'titolo-formula-fixture'};
  await annotated.evaluate((el,attrs) => {
    document.querySelector('main h1').id = attrs['aria-labelledby'];
    for (const [name,value] of Object.entries(attrs)) el.setAttribute(name,value);
  },semantics);
  await page.setViewportSize({width:320,height:850});
  await page.waitForFunction(index => document.querySelectorAll('main .math')[index].tabIndex === 0,sampleIndex);
  for (const [name,value] of Object.entries(semantics)) assert.equal(await annotated.getAttribute(name),value);
  await page.setViewportSize({width:1280,height:850});
  await page.waitForFunction(index => !document.querySelectorAll('main .math')[index].hasAttribute('tabindex'),sampleIndex);
  for (const [name,value] of Object.entries(semantics)) assert.equal(await annotated.getAttribute(name),value);
  report.checks.push({label:'Semantica preesistente conservata',preserved:true});

  const demo = await context.request.post(origin+'/api/demo',{headers:{'X-Astra-Request':'1'},data:{}});
  assert.equal(demo.status(),200);
  await grantTestAccess(context.request, origin, storage);
  await page.setViewportSize({width:320,height:850});
  await page.goto('about:blank');
  await page.goto(origin+'/#materiale/C2-Q056/C6');
  await page.getByRole('button',{name:'Inizia il quesito',exact:true}).press('Enter');
  await page.locator('#response [name=value]').fill('-9999');
  await page.getByRole('button',{name:'Verifica risposta',exact:true}).press('Enter');
  await page.locator('main .feedback .math math').first().waitFor({state:'attached'});
  await testFormulas(page,'C2-Q056 soluzione nel C6',320);
  const start = page.getByRole('button',{name:'Un passaggio alla volta',exact:true});
  await start.press('Enter');
  await page.waitForFunction(() => [...document.querySelectorAll('.feedback .math')]
    .filter(el=>!el.getClientRects().length).every(el=>!el.hasAttribute('tabindex')));
  assert.ok(await page.locator('.feedback .lettura-stato').isVisible());
  report.checks.push({label:'C2-Q056 lettura per passaggi',hiddenFormulasWithoutTabStop:true});

  const native = await browser.newContext({viewport:{width:320,height:850},locale:'it-IT',reducedMotion:'reduce'});
  const nativePage = await native.newPage();
  nativePage.setDefaultTimeout(12000);
  const requests = ['/js/ui.js','/style.css'].map(asset =>
    nativePage.waitForResponse(response => response.url() === origin+asset && response.status() === 200));
  await nativePage.goto(origin+'/index.html#corso/C2/lezioni');
  const [ui,css] = await Promise.all(requests);
  assert.match(await ui.text(),/installFormulaKeyboardFocus\(main\)/);
  assert.match(await css.text(),/\.math:focus-visible/);
  assert.equal(await nativePage.locator('.mast strong').textContent(),'Officina di Fisica');
  await nativePage.getByRole('link',{name:'Leggi un’anteprima',exact:true}).press('Enter');
  await testFormulas(nativePage,'Shell storica ospitata',320);
  report.status = 'PASS';
} catch(error) {
  report.failure = String(error.stack||error).replace(/\nCall log:[\s\S]*?(?=\n\s+at |$)/u,'\n');
  process.exitCode = 1;
} finally {
  await browser?.close();
  if (server.exitCode===null && server.signalCode===null) {
    const closed=once(server,'exit');
    server.kill();
    await closed;
  }
  await fs.rm(storage,{recursive:true,force:true});
  await fs.mkdir(evidence,{recursive:true});
  await fs.writeFile(path.join(evidence,engine+'.json'),JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({fixture:'formula keyboard access',engine,status:report.status}));
}
