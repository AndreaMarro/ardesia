import {grantTestAccess} from './grant-test-access.mjs';
// Real composed reader: responsive index, deliberate choices and retained DOM.
// ASTRA_CHROME=/path/to/chromium node tests/browser-reader-index.mjs
import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { once } from 'node:events';
import fs from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';
import { encodeCase } from '../multidiscipline/static/js/risorse-stato.js';

const root = fileURLToPath(new URL('../', import.meta.url));
const storage = await fs.mkdtemp(path.join(tmpdir(), 'cric-reader-index-'));
const evidence = path.resolve(process.env.ASTRA_RESULTS || path.join(root, 'var/arch/browser/reader-index'));
await fs.mkdir(evidence, {recursive:true});
const env = {...process.env, ASTRA_DATA:storage, ASTRA_HOSTED:'0', PYTHONDONTWRITEBYTECODE:'1'};
const boot = 'from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
const service = spawn('python3', ['-uc', boot], {cwd:root,env,stdio:['ignore','pipe','inherit']});
const report = {startedAt:new Date().toISOString(),status:'RUNNING',checks:[],measurements:[],errors:[],
  scope:'Composed lesson index, viewport changes, focus, manual disclosure and native bench return',
  notChecked:['Physical device', 'Screen reader', 'Pedagogical effectiveness', 'Editorial approval', 'Public HTTPS deployment']};
let browser, page, url, token;

async function fingerprints() {
  const files = ['static/js/app.js','static/js/lettura.js','static/js/preferenze-lettura.js','static/style.css',
    'multidiscipline/frontend.py','multidiscipline/static/js/lettore-indice.js','tests/browser-reader-index.mjs'];
  return Object.fromEntries(await Promise.all(files.map(async file => [file,
    await fs.readFile(path.join(root,file)).then(b=>createHash('sha256').update(b).digest('hex')).catch(e=>{if(e.code==='ENOENT')return null;throw e;})])));
}
function ledger() {
  const code = `import hashlib,json
from server import store
with store.connect() as db:
 names={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
 result={}
 for name in ('reads','readings','attempts','runs','lab_events','discipline_events','discipline_skill_stats','heads','versions'):
  if name not in names: continue
  rows=[tuple(r) for r in db.execute('SELECT * FROM '+name+' ORDER BY rowid')]
  result[name]={'count':len(rows),'sha256':hashlib.sha256(store.encode(rows).encode()).hexdigest()}
 print(json.dumps(result))`;
  const r=spawnSync('python3',['-c',code],{cwd:root,env,encoding:'utf8'});
  assert.equal(r.status,0,r.stderr); return JSON.parse(r.stdout);
}
async function check(label, run) {
  try { await run(); report.checks.push({label,status:'PASS'}); }
  catch(error) { report.checks.push({label,status:'FAIL',message:error.message,stack:error.stack}); }
  console.log(report.checks.at(-1).status+': '+label);
}
const settle = () => page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
async function resize(width) { await page.setViewportSize({width,height:844}); await settle(); }
async function open(width=1280) {
  await page.goto('about:blank');
  await resize(width);
  await page.goto(url+'/#materiale/C2-L008/C2?caso='+token);
  await page.locator('main:not([aria-busy]) .reader [data-lettore]').waitFor();
  await page.evaluate(()=>document.fonts.ready); await settle();
}
const index = () => page.locator('.layout > .index > details');
const summary = () => index().locator(':scope > summary');
async function isOpen() { return index().evaluate(el=>el.open); }
async function measure(label) {
  const value=await page.evaluate(()=>{
    const index=document.querySelector('.layout > .index > details');
    const title=document.querySelector('.reader h1');
    return {width:innerWidth,open:index.open,titleTop:title.getBoundingClientRect().top+scrollY,
      indexHeight:index.getBoundingClientRect().height,overflow:document.documentElement.scrollWidth-innerWidth,
      links:[...index.querySelectorAll('a')].map(a=>({href:a.getAttribute('href'),current:a.getAttribute('aria-current')}))};
  });
  report.measurements.push({label,...value}); return value;
}

try {
  report.head=spawnSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).stdout.trim();
  report.fingerprintsBefore=await fingerprints();
  const [port]=await Promise.race([once(service.stdout,'data'),once(service,'exit').then(([code])=>{throw Error('Server exited: '+code);})]);
  url='http://127.0.0.1:'+Number(String(port).trim());
  browser=await chromium.launch({...(process.env.ASTRA_CHROME?{executablePath:process.env.ASTRA_CHROME}:{}),args:['--enable-unsafe-swiftshader']});
  report.browser=browser.version();
  const context=await browser.newContext({viewport:{width:1280,height:844},locale:'it-IT',reducedMotion:'reduce'});
  const demo=await context.request.post(url+'/api/demo',{headers:{'X-Astra-Request':'1'},data:{}});
  assert.equal(demo.status(),200);
  await grantTestAccess(context.request, url, storage);
  const spec=await (await context.request.get(url+'/api/v1/resource-cases/spec/LAB3D-04')).json();
  const value=structuredClone(spec.initialCase); value.parameters.r=2.2; value.view='diagram';
  token=encodeCase(value);
  page=await context.newPage(); page.setDefaultTimeout(15000);
  page.on('pageerror',e=>report.errors.push(e.message));
  report.ledgerBefore=ledger();

  await check('Il lettore propone i laboratori della competenza anche nel ripasso C6', async () => {
    for (const [id, course, lesson, hasPoiseuille] of [
      ['C2-E001', 'C2', 'C2-L001', false],
      ['C2-E007', 'C2', 'C2-L004', false],
      ['C2-L004', 'C2', 'C2-L004', false],
      ['C2-E015', 'C2', 'C2-L008', true],
      ['C2-L008', 'C6', 'C2-L008', true],
      ['C2-E007', 'C6', 'C2-L004', false],
    ]) {
      await page.goto(url + '/#materiale/' + id + '/' + course);
      const reader = page.locator('.reader');
      await reader.locator('.meta').filter({hasText: id}).waitFor();
      const lab = reader.locator('a[href="#lab/LAB-C2/' + course + '"]');
      assert.equal(await lab.count(), Number(hasPoiseuille), id + ' · Poiseuille');
      const simulations = reader.getByRole('link', {name: /Simulazioni 3D della lezione/});
      assert.equal(await simulations.getAttribute('href'), '#laboratori/' + course + '/' + lesson);
    }
    await page.getByRole('link', {name: /Simulazioni 3D della lezione/}).click();
    await page.locator('a[href^="#banco/SIM-C2-L004-03/"]').click();
    await page.getByRole('heading', {name: 'Condizioni di galleggiamento e immersione', exact: true}).waitFor();
    await page.goto(url + '/#corso/C2/attivita');
    await page.getByRole('link', {name: /La quarta potenza/}).waitFor();
  });

  await check('Desktop to mobile closes the untouched index without changing links or case',async()=>{
    await open(); const before=await measure('desktop-initial'); assert.equal(before.open,true);
    const measurements=[];
    for(const width of [390,320]) {
      await resize(width); const after=await measure('desktop-to-'+width);
      await page.screenshot({path:path.join(evidence,'reader-'+width+'.png'),fullPage:true,animations:'disabled'});
      measurements.push(after);
    }
    for(const after of measurements) {
      assert.equal(after.open,false,'The index must follow the mobile layout after resize');
      assert.deepEqual(after.links,before.links); assert.ok(after.overflow<=1);
      assert.ok(after.titleTop<650,'The title must remain near the collapsed index');
      assert.ok(await page.getByRole('link',{name:'Torna al caso',exact:true}).isVisible());
    }
  });
  await check('The existing layout boundary is 640/641 CSS px',async()=>{
    await open(390); assert.equal(await isOpen(),false);
    for(const [width,want] of [[641,true],[640,false],[1280,true]]) {
      await resize(width); assert.equal(await isOpen(),want,'Index at width '+width);
    }
  });
  await check('Enter and Space preserve deliberate disclosure across viewport changes',async()=>{
    await open(390); await summary().press('Enter'); assert.equal(await isOpen(),true);
    await page.locator('.reader .lettura-inizia').focus();
    await resize(1280); await resize(320); assert.equal(await isOpen(),true);
    await summary().press('Space'); assert.equal(await isOpen(),false);
    await page.locator('.reader .lettura-inizia').focus();
    await resize(1280); assert.equal(await isOpen(),false,'Explicit close persists in the current page');
    await page.reload(); await page.locator('main:not([aria-busy]) .reader [data-lettore]').waitFor();
    assert.equal(await isOpen(),true,'A new page uses the responsive default, without a new stored preference');
  });
  await check('A focused index link remains visible until focus leaves the index',async()=>{
    await open(); const last=index().locator('a').last(); await last.focus();
    await resize(390); assert.equal(await isOpen(),true); assert.ok(await last.evaluate(el=>el===document.activeElement));
    await last.press('Tab'); await settle();
    assert.equal(await isOpen(),false); assert.ok(await page.evaluate(()=>!document.querySelector('.index').contains(document.activeElement)));
  });
  await check('A pending close respects the latest viewport and summary activation',async()=>{
    await open(); await index().locator('a').last().focus();
    await resize(390); await resize(1280);
    await page.keyboard.press('Tab'); await settle(); assert.equal(await isOpen(),true);
    await summary().focus(); await resize(390); assert.equal(await isOpen(),true,'Focused summary is not toggled automatically');
    await summary().press('Space'); assert.equal(await isOpen(),false,'One activation closes exactly once');
    await page.locator('.reader .lettura-inizia').focus(); await resize(1280); assert.equal(await isOpen(),false);
  });
  await check('Retained reading steps and focus survive two bench returns; automatic resize still works',async()=>{
    await open();
    await page.getByRole('button',{name:'Un passaggio alla volta',exact:true}).click();
    const next=page.getByRole('button',{name:'Avanti',exact:true}); await next.click(); await next.click();
    const step=await page.locator('.lettura-stato').innerText(); assert.match(step,/Passaggio 3 di/);
    const retained=await index().elementHandle();
    const bench=page.locator('.reader a[href^="#banco/LAB3D-04/"]:visible').first();
    for(let i=0;i<2;i++) {
      const href=await bench.getAttribute('href'); await bench.click();
      await page.locator('[data-bench="LAB3D-04"] [data-predict]').waitFor();
      const oldOpen=await retained.evaluate(el=>el.open);
      await resize(390); assert.equal(await retained.evaluate(el=>el.open),oldOpen,'Suspended reader is untouched');
      await page.getByRole('link',{name:'Torna all’attività',exact:true}).click();
      await page.locator('main:not([aria-busy]) .reader').waitFor(); await settle();
      assert.equal(await page.locator('.lettura-stato').innerText(),step);
      assert.equal(await page.evaluate(()=>document.activeElement.getAttribute('href')),href);
      assert.ok(await retained.evaluate(el=>el===document.querySelector('.index details')),'The native fragment is reused');
      assert.equal(await isOpen(),false,'The restored reader recalculates its automatic state');
      await resize(1280); assert.equal(await isOpen(),true,'Listener remains active after the return');
    }
    await retained.dispose();
  });
  await check('A deliberate disclosure survives the native bench fragment round trip',async()=>{
    await open(); await summary().click(); assert.equal(await isOpen(),false);
    await page.locator('.reader a[href^="#banco/LAB3D-04/"]').first().click();
    await page.locator('[data-bench="LAB3D-04"] [data-predict]').waitFor();
    await page.getByRole('link',{name:'Torna all’attività',exact:true}).click();
    await page.locator('main:not([aria-busy]) .reader').waitFor(); await settle();
    assert.equal(await isOpen(),false); await resize(390); await resize(1280); assert.equal(await isOpen(),false);
  });
  await check('Leaving the reader retires its responsive behavior and preserves the course route',async()=>{
    await open(); const old=await index().elementHandle();
    const course=page.locator('main .crumb a[href^="#corso/C2/"]').first();
    // The breadcrumb uses the existing course link, not a second navigation surface.
    const candidates=page.locator('main a[href^="#corso/C2/"]');
    const entry=await course.count()?course:candidates.first();
    await entry.click(); await page.locator('.reader').waitFor({state:'detached'}); await page.locator('main:not([aria-busy])').waitFor();
    assert.ok(page.url().includes('#corso/C2/')); assert.equal(await index().count(),0);
    await resize(390); assert.equal(await old.evaluate(el=>el.open),true); assert.equal(await old.evaluate(el=>el.isConnected),false);
    await old.dispose();
  });
  await check('Reader concentration and print retain all editorial blocks',async()=>{
    await open(390); const count=await page.locator('.lettura-contenuto > .copy > *').count();
    await page.getByText('Testo e ascolto',{exact:true}).click();
    await page.getByLabel('Modalità concentrazione',{exact:true}).check();
    assert.equal(await page.locator('.layout > .index').isVisible(),false);
    await resize(1280); assert.equal(await page.locator('.layout > .index').isVisible(),false);
    await page.getByLabel('Modalità concentrazione',{exact:true}).uncheck();
    assert.equal(await page.locator('.layout > .index').isVisible(),true);
    await page.emulateMedia({media:'print'});
    assert.equal(await page.locator('.lettura-contenuto > .copy > :visible').count(),count);
    await page.emulateMedia({media:'screen'});
  });
  await check('Navigation, resizing and disclosure write no learning result or edition',async()=>{
    report.ledgerAfter=ledger(); assert.deepEqual(report.ledgerAfter,report.ledgerBefore);
    report.fingerprintsAfter=await fingerprints(); assert.deepEqual(report.fingerprintsAfter,report.fingerprintsBefore);
    assert.deepEqual(report.errors,[]);
  });
  report.status=report.checks.every(c=>c.status==='PASS')?'PASS':'FAIL';
} catch(error) { report.status='FAIL'; report.failure=String(error.stack||error); }
finally {
  report.finishedAt=new Date().toISOString();
  await fs.writeFile(path.join(evidence,'report.json'),JSON.stringify(report,null,2)+'\n');
  await browser?.close();
  if(service.exitCode===null) { service.kill('SIGTERM'); await once(service,'exit'); }
  await fs.rm(storage,{recursive:true,force:true});
}
console.log(JSON.stringify({status:report.status,checks:report.checks,failure:report.failure},null,2));
if(report.status!=='PASS') process.exitCode=1;
