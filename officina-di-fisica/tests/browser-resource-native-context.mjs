import {grantTestAccess} from './grant-test-access.mjs';
// Native physics journeys through the composed Cric client, with disposable data.
// ASTRA_CHROME=/usr/bin/chromium ASTRA_RESULTS=/tmp/cric-native-context node tests/browser-resource-native-context.mjs
import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { once } from 'node:events';
import fs from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';
import { encodeCase, caseRoute } from '../multidiscipline/static/js/risorse-stato.js';

const root = fileURLToPath(new URL('../', import.meta.url));
const storage = await fs.mkdtemp(path.join(tmpdir(), 'cric-native-context-'));
const evidence = path.resolve(process.env.ASTRA_RESULTS || path.join(root, 'var/arch/browser/resource-native-context'));
await fs.mkdir(evidence, {recursive:true});
const env = {...process.env, ASTRA_DATA:storage, ASTRA_HOSTED:'0', PYTHONDONTWRITEBYTECODE:'1'};
const boot = 'from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
const service = spawn('python3', ['-uc', boot], {cwd:root, env, stdio:['ignore','pipe','inherit']});
const report = {startedAt:new Date().toISOString(), checks:[], errors:[], status:'RUNNING',
  scope:'Composed native practice, formative recovery, draft round trip, access isolation and deliberate navigation boundary',
  notChecked:['Editorial approval', 'Scientific corpus validation', 'Pedagogical effectiveness', 'Production deployment', 'Cross-tab logout (covered separately)']};
const pages = [];
let browser, url;

function ledger() {
  const code = `import hashlib,json
from server import store
with store.connect() as db:
 result={}
 tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
 for name in ('attempts','lab_events','discipline_events','discipline_skill_stats'):
  if name not in tables: continue
  rows=[tuple(row) for row in db.execute('SELECT * FROM '+name+' ORDER BY rowid')]
  result[name]={'count':len(rows),'sha256':hashlib.sha256(store.encode(rows).encode()).hexdigest()}
 print(json.dumps(result))`;
  const result = spawnSync('python3', ['-c', code], {cwd:root, env, encoding:'utf8'});
  assert.equal(result.status, 0, result.stderr);
  return JSON.parse(result.stdout);
}

async function api(context, suffix, data, expected=200) {
  const response = data === undefined ? await context.request.get(url + suffix) :
    await context.request.post(url + suffix, {headers:{'X-Astra-Request':'1'}, data});
  assert.equal(response.status(), expected, `${suffix}: ${await response.text()}`);
  return response.json();
}

async function track(context) {
  const page = await context.newPage();
  page.setDefaultTimeout(20000);
  page.on('pageerror', error => report.errors.push(error.message));
  pages.push(page);
  return page;
}

function routeOf(page) {
  const hash = new URL(page.url()).hash.slice(1);
  const split = hash.indexOf('?');
  return {hash, path:split < 0 ? hash : hash.slice(0,split),
    query:new URLSearchParams(split < 0 ? '' : hash.slice(split+1))};
}

async function reference(page, token, value) {
  assert.equal(routeOf(page).query.get('caso'), token, 'The current route keeps the same public case');
  const link = page.getByRole('link', {name:'Torna al caso',exact:true});
  await link.waitFor();
  assert.equal(await link.getAttribute('href'), '#' + caseRoute(value));
  assert.equal(await page.locator('[data-resource-study]').count(), 1, 'A redraw must not duplicate the reference');
}

async function screenshot(page, name) {
  await page.evaluate(async () => { await document.fonts.ready; scrollTo({top:0,behavior:'instant'}); });
  await page.screenshot({path:path.join(evidence,name+'.png'),fullPage:true,animations:'disabled'});
}

try {
  const [port] = await Promise.race([
    once(service.stdout,'data'),
    once(service,'exit').then(([code]) => { throw Error('Application exited before startup: ' + code); }),
  ]);
  url = 'http://127.0.0.1:' + Number(String(port).trim());
  assert.ok(Number.isInteger(Number(String(port).trim())), 'Server prints its ephemeral port');
  browser = await chromium.launch({
    ...(process.env.ASTRA_CHROME ? {executablePath:process.env.ASTRA_CHROME} : {}),
    args:['--enable-unsafe-swiftshader'],
  });
  report.browser = browser.version();
  const head = spawnSync('git', ['rev-parse','HEAD'], {cwd:root,encoding:'utf8'});
  report.head = head.status === 0 ? head.stdout.trim() : 'UNAVAILABLE';
  const student = await browser.newContext({viewport:{width:1280,height:900},locale:'it-IT',reducedMotion:'reduce'});
  const stranger = await browser.newContext({viewport:{width:1280,height:900},locale:'it-IT',reducedMotion:'reduce'});
  const guest = await browser.newContext({viewport:{width:1280,height:900},locale:'it-IT',reducedMotion:'reduce'});
  await api(student,'/api/demo',{});
  await grantTestAccess(student.request, url, storage);
  await api(stranger,'/api/demo',{});
  await grantTestAccess(stranger.request, url, storage);
  // Public model state comes from the real server, including current edition/hash.
  // It is navigation metadata; neither course access nor run ownership comes from it.
  const spec = await api(guest,'/api/v1/resource-cases/spec/LAB3D-04');
  const value = structuredClone(spec.initialCase);
  value.parameters.r = 2.2;
  value.time = 0.1;
  value.view = 'diagram';
  await api(guest,'/api/v1/resource-cases/validate',{case:value});
  const token = encodeCase(value);
  report.case = value;
  const before = ledger();
  const page = await track(student);

  await page.goto(url + '/#materiale/C1-Q027/C1?caso=' + token);
  await page.getByRole('button',{name:'Inizia il quesito',exact:true}).click();
  await page.locator('main:not([aria-busy]) #response [name=value]').waitFor();
  const firstRoute = routeOf(page);
  assert.match(firstRoute.path,/^prova\/[^/]+$/,'The run starts through the native unindexed route');
  const signedRunId = firstRoute.path.split('/')[1];
  const initialRun = await api(student,'/api/run/' + signedRunId);
  assert.equal(initialRun.items.length,1);
  assert.equal(initialRun.items[0].id,'C1-Q027');
  assert.equal(initialRun.items[0].version,2);
  assert.equal(initialRun.items[0].formative,undefined);
  await reference(page,token,value);
  assert.deepEqual(ledger(),before,'Starting the run without an answer creates no learning attempt');
  await page.locator('#response [name=value]').fill('-2');
  await page.getByRole('button',{name:'Verifica risposta',exact:true}).click();
  const entry = page.getByRole('button',{name:'Prova il ritorno di 7 s',exact:true});
  await entry.waitFor();
  await page.waitForURL(current => current.hash.startsWith('#prova/' + signedRunId + '/0?caso='));
  await reference(page,token,value);
  const afterAnswer = ledger();
  assert.equal(afterAnswer.attempts.count,before.attempts.count+1);
  const answered = await api(student,'/api/run/' + signedRunId);
  assert.equal(answered.items[0].answer,'-2');
  assert.equal(answered.items[0].correct,false);
  assert.equal(answered.items[0].formative.variant.legs[1].duration,7);
  const indexedRoute = routeOf(page).hash;
  report.formativeRoute = indexedRoute;
  await screenshot(page,'01-formative-reference');
  await entry.click();
  const recovery = page.locator('.campo-recupero');
  const recoveryInput = recovery.getByLabel('Spostamento finale (m)',{exact:true});
  await recoveryInput.fill('+2');
  await recovery.getByRole('button',{name:'Verifica lo spostamento',exact:true}).click();
  await recovery.locator('#campo-riscontro').filter({hasText:'Modulo corretto, segno errato'}).waitFor();
  await page.reload();
  await page.getByRole('heading',{name:'Il ritorno dura 7 secondi',exact:true}).waitFor();
  assert.equal(await recoveryInput.inputValue(),'+2','The native formative draft reopens after reload');
  assert.match(await recovery.locator('#campo-riscontro').innerText(),/Modulo corretto, segno errato/);
  assert.equal(routeOf(page).hash,indexedRoute,'replaceState keeps the indexed question and its context on reload');
  await reference(page,token,value);
  assert.deepEqual(ledger(),afterAnswer,'Formative local recovery adds no official learning evidence');
  await screenshot(page,'02-formative-reload');
  report.checks.push('C1-Q027 starts through the UI; answer -2 opens the 7 s formative recovery, indexes /0 and preserves case reference plus local recovery on reload');

  await page.goto(url + '/#materiale/C2-Q071/C2?caso=' + token);
  await page.getByRole('button',{name:'Inizia il quesito',exact:true}).click();
  const draft = page.locator('main:not([aria-busy]) #response [name=value]');
  await draft.waitFor();
  const fluidRunId = routeOf(page).path.split('/')[1];
  const fluidRun = await api(student,'/api/run/' + fluidRunId);
  assert.equal(fluidRun.items[0].id,'C2-Q071');
  assert.equal(fluidRun.items[0].type,'numeric');
  await draft.fill('4,2');
  const origin = routeOf(page).hash;
  const bench = page.locator('.question-shell a[href^="#banco/LAB3D-04/"]').first();
  await bench.waitFor();
  const benchLink = await bench.getAttribute('href');
  assert.equal(decodeURIComponent(benchLink.split('?')[0].split('/')[2]),origin,
    'The native bench carries the exact activity origin, including the public case query');
  await bench.click();
  await page.locator('[data-bench="LAB3D-04"] [data-predict]').waitFor();
  await reference(page,token,value);
  const back = page.getByRole('link',{name:'Torna all’attività',exact:true});
  assert.equal(await back.getAttribute('href'),'#'+origin);
  await back.click();
  await draft.waitFor();
  assert.equal(await draft.inputValue(),'4,2','The unsubmitted numeric draft survives the native bench round trip');
  assert.equal(routeOf(page).hash,origin,'Return keeps the exact activity and query');
  await reference(page,token,value);
  const unsubmitted = await api(student,'/api/run/' + fluidRunId);
  assert.equal(unsubmitted.items[0].sent,false);
  assert.equal(unsubmitted.items[0].answer,null,'Returning from the bench does not submit the draft');
  assert.deepEqual(ledger(),afterAnswer,'Bench navigation and a restored draft create no extra learning attempts');
  await screenshot(page,'03-numeric-draft-restored');
  report.checks.push('C2-Q071 numeric draft → native LAB3D-04 → Torna all’attività preserves value, full origin/query and authorized run without submitting');

  await api(guest,'/api/run/' + fluidRunId,undefined,401);
  await api(stranger,'/api/run/' + fluidRunId,undefined,404);
  const visitor = await track(guest);
  await visitor.goto(url + '/#' + origin);
  await visitor.getByRole('heading',{name:'Apri il tuo quaderno',exact:true}).waitFor();
  assert.equal(await visitor.locator('#response').count(),0,'The public reference never grants private run access');
  await visitor.getByRole('link',{name:'Torna al caso',exact:true}).click();
  await visitor.locator('[data-bench="LAB3D-04"] [data-view="diagram"][aria-pressed="true"]').waitFor();
  assert.equal(Number(await visitor.locator('[name=r]').inputValue()),2.2);
  report.checks.push('Guest is denied the run (401) and another account is denied it (404); the same guest can reopen only the public model case');

  // Leave the study flow through its real mast navigation, then choose a fresh
  // material through search. A full page reload alone would miss ambient leaks.
  await page.locator('.mast nav').getByRole('link',{name:'Risorse',exact:true}).click();
  await page.getByRole('heading',{name:'Risorse per capire e spiegare',exact:true}).waitFor();
  assert.equal(routeOf(page).hash,'risorse');
  assert.equal(await page.locator('[data-resource-study]').count(),0);
  await page.locator('.mast-search').click();
  await page.getByLabel('Percorso',{exact:true}).selectOption('C1');
  await page.getByRole('searchbox').fill('C1-Q027');
  await page.getByRole('searchbox').press('Enter');
  const result = page.locator('[data-result="C1-Q027"]');
  await result.waitFor();
  assert.equal(await result.getAttribute('href'),'#materiale/C1-Q027/C1');
  await result.click();
  await page.getByRole('button',{name:'Inizia il quesito',exact:true}).waitFor();
  assert.equal(routeOf(page).hash,'materiale/C1-Q027/C1');
  assert.equal(await page.locator('[data-resource-study]').count(),0);
  await page.getByRole('button',{name:'Inizia il quesito',exact:true}).click();
  await page.locator('main:not([aria-busy]) #response').waitFor();
  assert.equal(routeOf(page).query.has('caso'),false);
  assert.equal(await page.locator('[data-resource-study]').count(),0,'A new native run does not inherit the abandoned context');
  assert.deepEqual(ledger(),afterAnswer);
  report.checks.push('Deliberate mast Risorse → search → new material → new practice clears the prior reference without reloading the app');
  report.ledgerBefore = before;
  report.ledgerAfter = ledger();
  assert.deepEqual(report.errors,[]);
  report.status = 'PASS';
  console.log(JSON.stringify({status:report.status,checks:report.checks},null,2));
} catch(error) {
  report.status = 'FAIL';
  report.failure = String(error.stack || error);
  for (const [i,page] of pages.entries()) if (!page.isClosed()) {
    await page.screenshot({path:path.join(evidence,`failure-${i}.png`),fullPage:true}).catch(()=>{});
    await fs.writeFile(path.join(evidence,`failure-${i}.txt`),page.url()+'\n'+await page.locator('main').innerText().catch(()=>''));
  }
  throw error;
} finally {
  report.finishedAt = new Date().toISOString();
  await fs.writeFile(path.join(evidence,'report.json'),JSON.stringify(report,null,2)+'\n');
  if (browser) await browser.close();
  if (service.exitCode === null && service.signalCode === null) {
    service.kill('SIGTERM');
    await once(service,'exit');
  }
  await fs.rm(storage,{force:true,recursive:true});
}
