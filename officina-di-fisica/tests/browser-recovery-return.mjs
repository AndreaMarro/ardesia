// Exercise the ordinary native run and reader through the composed CRIC server.
import assert from 'node:assert/strict';
import {grantTestAccess} from './grant-test-access.mjs';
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
const evidence = path.resolve(process.env.ASTRA_RECOVERY_RESULTS || path.join(root, 'var/arch/browser/recovery-return'));
const storage = await fs.mkdtemp(path.join(tmpdir(), 'cric-recovery-return-'));
await fs.mkdir(evidence, { recursive:true });
const env = { ...process.env, ASTRA_DATA:storage, ASTRA_HOSTED:'0', PYTHONDONTWRITEBYTECODE:'1' };
const boot = 'from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
const corpus = JSON.parse(await fs.readFile(path.join(root, 'content/C2.json')));
const report = { status:'RUNNING', startedAt:new Date().toISOString(), checks:[], errors:[] };
let server, browser, page, url;

// Playwright timeout diagnostics can contain raw cookies and request headers.
const safeError = error => String(error.stack || error).replace(/\nCall log:[\s\S]*?(?=\n\s+at |$)/u, '\n');

function python(code, ...args) {
  const result = spawnSync('python3', ['-c', code, ...args], { cwd:root, env, encoding:'utf8' });
  assert.equal(result.status, 0, result.stderr);
  return JSON.parse(result.stdout);
}

function ledger() {
  return python(`import hashlib,json
from server import store
with store.connect() as db:
 names={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
 result={}
 for name in ('reads','exposed','attempts','runs','run_policies','lab_events','discipline_events','discipline_skill_stats','heads','versions','audit'):
  if name not in names: continue
  rows=[tuple(r) for r in db.execute('SELECT * FROM '+name+' ORDER BY rowid')]
  result[name]={'count':len(rows),'sha256':hashlib.sha256(store.encode(rows).encode()).hexdigest()}
 print(json.dumps(result))`);
}

async function api(context, suffix, data, status=200, headers={}) {
  const response = data === undefined ? await context.request.get(url + suffix) :
    await context.request.post(url + suffix, { headers:{'X-Astra-Request':'1', ...headers}, data });
  assert.equal(response.status(), status, suffix);
  return response.json();
}

const route = (p = page) => new URL(p.url()).hash.slice(1).split('?')[0];
const activeQuestion = (p = page) => p.locator('main:not([aria-busy]) .pager [aria-current="step"]');
const recoveredReader = (p = page) => p.locator('main:not([aria-busy]) .reader');
const returnLink = (p = page) => p.getByRole('link',{name:'Torna al quesito',exact:true});
const explanation = (p = page) => p.getByRole('link',{name:'Rileggi la spiegazione',exact:true});

const fullRoute = (p = page) => new URL(p.url()).hash;
const benchReady = (p = page) => p.locator('main:not([aria-busy]) [data-bench] [data-predict]');
const focusHref = (p = page) => p.evaluate(() => document.activeElement.getAttribute('href'));

async function runResponse(p, id, status, action) {
  const request = p.waitForResponse(response => new URL(response.url()).pathname === '/api/run/' + id &&
    response.request().method() === 'GET');
  await action();
  const response = await request;
  assert.equal(response.status(), status);
  return response.json();
}

function courseAccess(user, allowed) {
  return python(`import sys
from server import store
with store.connect() as db:
 if sys.argv[2] == '1':
  db.execute("INSERT INTO access VALUES(?, 'C6', 'verifica')", (sys.argv[1],))
 else:
  db.execute("DELETE FROM access WHERE user=? AND course='C6'", (sys.argv[1],))
print('true')`, user, allowed ? '1' : '0');
}

async function track(context) {
  const p = await context.newPage();
  p.setDefaultTimeout(15000);
  p.on('pageerror', e => report.errors.push(safeError(e)));
  return p;
}

async function submitWrong(target, item) {
  const record = corpus.find(q => q.id === item.id);
  assert.ok(record, item.id);
  const value = target.locator('#response [name=value]');
  const fields = await value.count();
  if (record.answer.type === 'choice') {
    const choices = [];
    for (let i = 0; i < fields; i++) {
      const field = value.nth(i);
      if (await field.inputValue() !== record.answer.value) choices.push(field);
    }
    await choices[0].check();
  } else {
    await value.fill(record.answer.type === 'numeric' ? '-9999' : 'risposta errata di collaudo');
  }
  await target.getByRole('button',{name:'Verifica risposta',exact:true}).click();
  await explanation(target).waitFor();
}

async function openOrdinary(context, target, query = '') {
  await target.goto(url + '/#materiale/C2-L006/C6' + query);
  await target.getByRole('button',{name:'Prova un problema',exact:true}).click();
  await activeQuestion(target).waitFor();
  assert.match(route(target), /^prova\/[^/]+$/);
  const id = route(target).split('/')[1];
  const initial = await api(context, '/api/run/' + id);
  assert.equal(initial.course, 'C6');
  assert.equal(initial.mode, 'practice');
  assert.ok(initial.items.length > 1);
  assert.ok(initial.items.every(q => !q.sent));
  const first = initial.items[0];
  await submitWrong(target,first);
  const answered = await api(context, '/api/run/' + id);
  assert.equal(answered.items[0].correct, false);
  assert.equal(answered.items[0].formative, undefined);
  assert.equal(answered.items[1].sent, false);
  assert.equal(route(target), 'prova/' + id);
  return { id, answered };
}

try {
  const git = spawnSync('git',['rev-parse','HEAD'],{ cwd:root, encoding:'utf8', timeout:5000 });
  report.head = git.stdout?.trim() || 'UNAVAILABLE';
  const files = ['static/js/app.js', 'static/js/practice.js', 'static/js/lettura.js',
    'static/js/preferenze-lettura.js', 'multidiscipline/frontend.py', 'multidiscipline/web.py',
    'multidiscipline/static/js/recupero-rientro.js', 'tools/pubblica_statici.py', 'tests/browser-recovery-return.mjs'];
  report.fingerprints = Object.fromEntries(await Promise.all(files.map(async file => [
    file, await fs.readFile(path.join(root,file)).then(b => createHash('sha256').update(b).digest('hex'))
      .catch(e => { if (e.code === 'ENOENT') return null; throw e; }),
  ])));
  server = spawn('python3', ['-uc', boot], { cwd:root, env, stdio:['ignore','pipe','inherit'] });
  const [port] = await Promise.race([
    once(server.stdout,'data',{signal:AbortSignal.timeout(60000)}),
    once(server,'exit').then(([code]) => { throw Error('Server exited: ' + code); }),
  ]);
  url = 'http://127.0.0.1:' + Number(String(port).trim());
  browser = await chromium.launch({
    ...(process.env.ASTRA_CHROME ? { executablePath:process.env.ASTRA_CHROME } : {}),
    ignoreDefaultArgs:['--disable-back-forward-cache'],
    args:['--enable-unsafe-swiftshader'],
  });
  report.browser = browser.version();
  report.composed = Object.fromEntries(await Promise.all(
    ['/multidiscipline/js/app.js','/multidiscipline/js/practice.js','/multidiscipline/js/recupero-rientro.js',
      '/js/lettura.js','/js/preferenze-lettura.js'].map(async name => {
      const response = await fetch(url + name, {signal:AbortSignal.timeout(15000)});
      assert.equal(response.status,200);
      return [name,createHash('sha256').update(Buffer.from(await response.arrayBuffer())).digest('hex')];
    }),
  ));
  const context = await browser.newContext({ viewport:{width:1280,height:844}, locale:'it-IT', reducedMotion:'reduce' });
  await context.addInitScript(() => {
    window.addEventListener('pageshow', e => {
      if (e.persisted) sessionStorage.setItem('cric-test-bfcache', 'observed');
    });
  });
  // Disposable student, so revocation exercises the same role as a real enrollment.
  const credentials = { email:'continuita@example.test', password:'password-di-fixture-locale' };
  await api(context,'/api/register',credentials);
  const account = await api(context,'/api/state');
  courseAccess(account.user.id, true);
  page = await track(context);
  const spec = await api(context,'/api/v1/resource-cases/spec/LAB3D-04');
  const caseToken = encodeCase(spec.initialCase);
  const collection = await api(context,'/api/v1/resource-cases/collections',
    {title:'Raccolta di collaudo',note:'',caseIds:[],requestId:'recovery-collection-fixture'},200,
    {'X-Officina-Session':account.draftSession});
  const collectionRoute = 'raccolta/' + collection.id;
  const query = '?' + new URLSearchParams({caso:caseToken,raccolta:collectionRoute});
  report.ledgerBefore = ledger();
  const { id, answered } = await openOrdinary(context, page, query);
  const afterAnswer = ledger();
  assert.equal(afterAnswer.runs.count, report.ledgerBefore.runs.count + 1);
  assert.equal(afterAnswer.attempts.count, report.ledgerBefore.attempts.count + 1);
  await explanation().click();
  await recoveredReader().waitFor();
  report.firstRecovery = {
    materialRoute: route(),
    exactReturnLinks: await returnLink().count(),
    courseBreadcrumb: (await page.locator('.crumb a').last().getAttribute('href')).split('?')[0],
    pinnedItem: { id:answered.items[0].id, version:answered.items[0].version },
    ledgerAfterAnswer: afterAnswer,
  };
  await page.screenshot({path:path.join(evidence,'recovered-reader.png'),fullPage:true});
  const direct = await track(context);
  await direct.goto(url + '/#prova/' + id);
  await activeQuestion(direct).waitFor();
  report.firstRecovery.indexFromNakedRoute = Number(await activeQuestion(direct).getAttribute('data-jump'));
  assert.equal(report.firstRecovery.indexFromNakedRoute, 1, 'A naked run URL selects the next unanswered question');
  assert.deepEqual(ledger(), afterAnswer);
  assert.deepEqual(
    [report.firstRecovery.materialRoute, report.firstRecovery.exactReturnLinks],
    ['materiale/C2-L006/C6', 1],
    'Recovery must retain the C6 container and offer exactly one explicit return',
  );
  const originalItem = answered.items[0];
  const indexed = 'prova/' + id + '/0';
  const readerHash = fullRoute();
  assert.ok(!readerHash.includes(id), 'The recovered lesson URL contains only shareable context');
  assert.equal(new URLSearchParams(readerHash.split('?')[1]).get('raccolta'), collectionRoute);
  assert.equal(report.firstRecovery.courseBreadcrumb, '#corso/C6/lezioni');
  assert.match(await recoveredReader().locator('.meta').first().textContent(), /C2-L006/);
  assert.match(await page.getByRole('link',{name:'Segui un esempio',exact:true}).getAttribute('href'), /^#materiale\/C2-[^/]+\/C6/);
  const simulations = recoveredReader().getByRole('link', {name: /Simulazioni 3D della lezione/});
  assert.equal((await simulations.getAttribute('href')).split('?')[0], '#laboratori/C6/C2-L006');
  assert.equal(await recoveredReader().locator('a[href^="#lab/LAB-C2/"]').count(), 0,
    'Bernoulli links to its own simulations, while Poiseuille belongs to C2-L008');
  assert.equal(await page.getByRole('link',{name:'Torna alla raccolta',exact:true}).getAttribute('href'), '#' + collectionRoute);
  assert.equal(await page.locator('[data-resource-study]').count(),1);

  await direct.goto(url + '/' + readerHash);
  await recoveredReader(direct).waitFor();
  assert.equal(await returnLink(direct).count(),0,'The shared reader URL has no run origin');
  await direct.close();

  // An artificial newer head lives only in this test database. The native run
  // must still return its immutable ID/version and already recorded answer.
  const newer = python(`import json,sys
from server import store
with store.connect() as db:
 id=sys.argv[1]
 previous,max_version=db.execute("SELECT payload,max(v) FROM versions WHERE id=?", (id,)).fetchone()
 item=json.loads(previous)
 item.update(version=max_version+1, prompt="Controprova: edizione più recente nella sola fixture")
 db.execute("INSERT INTO versions VALUES(?,?,?,?,?)", (id,item["version"],store.encode(item),"fixture",0))
 db.execute("UPDATE heads SET live=? WHERE id=?", (item["version"],id))
 print(item["version"])`, originalItem.id);
  assert.ok(newer > originalItem.version);
  assert.equal((await api(context, '/api/item/' + originalItem.id)).version, newer);
  const afterEditionFixture = ledger();

  await page.setViewportSize({width:390,height:844});
  const index = page.locator('.layout > .index > details');
  const summary = index.locator('summary');
  await page.waitForFunction(() => !document.querySelector('.layout > .index > details').open);
  await summary.press('Enter');
  assert.equal(await index.evaluate(el=>el.open),true);
  await page.getByRole('button',{name:'Un passaggio alla volta',exact:true}).click();
  const next = page.getByRole('button',{name:'Avanti',exact:true});
  await next.click();
  const step = await page.locator('.lettura-stato').textContent();
  const bench = recoveredReader().locator('a[href^="#banco/"]:visible').first();
  const benchHref = await bench.getAttribute('href');
  await bench.press('Enter');
  await benchReady().waitFor();
  const benchReturn = page.getByRole('link',{name:'Torna all’attività',exact:true});
  await benchReturn.press('Enter');
  await recoveredReader().waitFor();
  assert.equal(await focusHref(),benchHref);
  assert.equal(await index.evaluate(el=>el.open),true);
  assert.equal(await page.locator('.lettura-stato').textContent(),step);
  assert.equal(await returnLink().count(),1);
  assert.equal(fullRoute(),readerHash);

  await page.goBack();
  await benchReady().waitFor();
  await page.goBack();
  await recoveredReader().waitFor();
  assert.equal(await returnLink().count(),1);
  await page.goForward();
  await benchReady().waitFor();
  await page.reload();
  await benchReady().waitFor();
  await benchReturn.press('Enter');
  await recoveredReader().waitFor();
  assert.equal(await returnLink().count(),1, 'Reloading the bench preserves its private parent entry');
  await page.reload();
  await recoveredReader().waitFor();
  assert.equal(await returnLink().count(),1, 'Reloading the explanation preserves the same-session return');

  const returned = await runResponse(page,id,200,() => returnLink().press('Enter'));
  await activeQuestion().waitFor();
  assert.equal(route(),indexed);
  assert.equal(returned.course,'C6');
  assert.deepEqual(returned.items[0],originalItem);
  assert.equal(await page.locator('h1.exercise-prompt').textContent(),originalItem.prompt);
  assert.equal(await activeQuestion().getAttribute('data-jump'),'0');
  assert.ok(await activeQuestion().evaluate(el=>el===document.activeElement));
  assert.deepEqual(ledger(), afterEditionFixture);
  report.checks.push('C6 lesson, examples and lab retain C6; explicit return reauthorizes the exact run/index and pinned answer/edition despite a newer fixture head, with unchanged learning and publication ledgers.');
  report.checks.push('Nested bench, retained reading passage/index/focus, Back/Forward, bench and reader reloads keep one return and the public case/collection.');
  await page.screenshot({path:path.join(evidence,'returned-question.png'),fullPage:true});

  await page.goBack();
  await recoveredReader().waitFor();
  assert.equal(await returnLink().count(),1);
  await page.locator('.crumb a[href^="#corso/C6/lezioni"]').click();
  await page.locator('.reader').waitFor({state:'detached'});
  await page.locator('main:not([aria-busy])').waitFor();
  assert.equal(route(),'corso/C6/lezioni');
  await page.goBack();
  await recoveredReader().waitFor();
  assert.equal(await returnLink().count(),0,'An intentional exit invalidates an older recovery history entry');

  await page.goto(url + '/#' + indexed);
  await activeQuestion().waitFor();
  await explanation().click();
  await recoveredReader().waitFor();
  const runsBeforeNew = ledger();
  await page.getByRole('button',{name:'Prova un problema',exact:true}).click();
  await activeQuestion().waitFor();
  const newId = route().split('/')[1];
  assert.notEqual(newId,id);
  assert.equal((await api(context,'/api/run/' + newId)).course,'C6');
  await page.goBack();
  await recoveredReader().waitFor();
  assert.equal(await returnLink().count(),0);
  assert.equal(ledger().runs.count,runsBeforeNew.runs.count + 1);
  assert.deepEqual(ledger().attempts,runsBeforeNew.attempts);
  report.checks.push('Course breadcrumb and deliberate new C6 practice end the private link; an independent explanation has no origin.');

  const guest = await browser.newContext();
  const other = await browser.newContext();
  await api(other,'/api/demo',{});
  for (const [visitor,status] of [[guest,401],[other,404]]) {
    const p = await track(visitor);
    await runResponse(p,id,status,() => p.goto(url + '/#' + indexed));
    await p.getByRole('heading',{name:'Apri il tuo quaderno',exact:true}).waitFor();
    assert.equal(await p.locator('#response').count(),0);
  }
  async function recoverAgain() {
    await page.goto(url + '/#' + indexed);
    await activeQuestion().waitFor();
    await explanation().click();
    await recoveredReader().waitFor();
    await returnLink().waitFor();
  }
  await recoverAgain();
  const beforeDenials = ledger();
  courseAccess(account.user.id,false);
  await runResponse(page,id,403,() => returnLink().click());
  await page.getByRole('heading',{name:'Accesso al materiale',exact:true}).waitFor();
  assert.equal(await page.locator('#response').count(),0);
  courseAccess(account.user.id,true);
  assert.deepEqual(ledger(),beforeDenials);

  // Replace the cookie in the same context without an app event. The explicit
  // return must detect the new session even though the GET would allow its owner.
  await recoverAgain();
  await api(context,'/api/login',credentials);
  const secondSession = await api(context,'/api/state');
  assert.equal(secondSession.user.id,account.user.id);
  assert.ok(secondSession.draftSession !== account.draftSession);
  const sameTabReload = page.waitForEvent('load');
  await returnLink().click();
  await sameTabReload;
  await recoveredReader().waitFor();
  assert.equal(await returnLink().count(),0);
  assert.equal(route(),'materiale/C2-L006/C6');

  // Use the application's real session notification in a different tab.
  await recoverAgain();
  const switcher = await track(context);
  await switcher.goto(url + '/#home');
  const otherAccountReload = page.waitForEvent('load');
  await switcher.evaluate(async () => (await import('/js/ui.js')).api('/demo', {}));
  await otherAccountReload;
  await grantTestAccess(context.request, url, storage);
  await page.reload();
  await recoveredReader().waitFor();
  assert.equal(await returnLink().count(),0);
  assert.notEqual((await api(context,'/api/state')).user.id,account.user.id);
  assert.equal(route(),'materiale/C2-L006/C6');
  assert.equal(await page.locator('#response').count(),0);
  assert.deepEqual(ledger(), beforeDenials);
  report.checks.push('Guest 401, different owner 404, revoked course 403; same-account session rotation and cross-tab account replacement remove the link.');

  await api(context,'/api/login',credentials);
  await page.reload();
  await recoveredReader().waitFor();
  await recoverAgain();
  await bench.press('Enter');
  await benchReady().waitFor();
  await page.reload(); // No retained DOM is available to trigger native reload.
  await benchReady().waitFor();
  const benchSessionReload = page.waitForEvent('load');
  await switcher.evaluate(async credentials => (await import('/js/ui.js')).api('/login', credentials), credentials);
  await benchSessionReload;
  await benchReady().waitFor();
  await benchReturn.press('Enter');
  await recoveredReader().waitFor();
  assert.equal(await returnLink().count(),0);
  assert.deepEqual(ledger(), beforeDenials);

  await page.goto(url + '/#materiale/C2-Q071/C2');
  await page.getByRole('button',{name:'Inizia il quesito',exact:true}).click();
  await activeQuestion().waitFor();
  const practiceDraft = page.locator('#response [name=value]');
  const numericId = route().split('/')[1];
  await practiceDraft.fill('4,2');
  const draftLedger = ledger();
  await page.locator('.question-shell a[href^="#banco/LAB3D-04/"]').first().click();
  await benchReady().waitFor();
  const draftBenchReload = page.waitForEvent('load');
  await switcher.evaluate(async credentials => (await import('/js/ui.js')).api('/login', credentials), credentials);
  await draftBenchReload;
  await benchReady().waitFor();
  await runResponse(page,numericId,200,() => benchReturn.click());
  await activeQuestion().waitFor();
  assert.equal(await practiceDraft.inputValue(),'');
  assert.equal((await api(context,'/api/run/' + numericId)).items[0].answer,null);
  assert.deepEqual(ledger(),draftLedger);
  report.checks.push('Cross-tab reauthentication of the same student clears recovery even on a reloaded bench and drops unsubmitted numeric input without recording it.');

  await page.goto(url + '/#prova/' + id + '/1');
  await activeQuestion().waitFor();
  assert.equal(await activeQuestion().getAttribute('data-jump'),'1');
  await submitWrong(page,answered.items[1]);
  await explanation().click();
  await recoveredReader().waitFor();
  const afterNonzero = ledger();
  const reopened = await runResponse(page,id,200,() => returnLink().click());
  await activeQuestion().waitFor();
  assert.equal(route(),'prova/' + id + '/1');
  assert.equal(reopened.items[1].id,answered.items[1].id);
  assert.equal(reopened.items[1].correct,false);
  assert.deepEqual(ledger(),afterNonzero);
  await page.getByRole('button',{name:'Controlla con un altro problema',exact:true}).click();
  await page.waitForURL(p => /^#prova\/[^/?]+(?:\?|$)/.test(p.hash));
  await activeQuestion().waitFor();
  const retestId = route().split('/')[1];
  assert.notEqual(retestId,id);
  const retest = await api(context,'/api/run/' + retestId);
  assert.equal(retest.course,'C6');
  assert.equal(retest.mode,'retest');
  assert.deepEqual(ledger().attempts,afterNonzero.attempts);
  await page.goBack();
  await activeQuestion().waitFor();
  await page.goBack();
  await recoveredReader().waitFor();
  assert.equal(await returnLink().count(),0);
  report.checks.push('A second, nonzero index returns to the same registered item. Deliberate retest creates a distinct C6 activity and retires the recovery.');

  const { id:worked } = await api(context,'/api/runs',{
    course:'C6',mode:'practice',item:'C2-Q056',requestId:'recovery-worked-steps-fixture',
  });
  const { draftSession } = await api(context,'/api/state');
  await api(context,'/api/v1/me/reading-preferences',{pace:'continuous'},200,{'X-Officina-Session':draftSession});
  await page.goto('about:blank');
  await page.goto(url + '/#prova/' + worked);
  await activeQuestion().waitFor();
  await submitWrong(page,{id:'C2-Q056'});
  const feedback = page.locator('.feedback');
  const feedbackPosition = feedback.locator('.lettura-stato');
  await feedback.getByRole('button',{name:'Un passaggio alla volta',exact:true}).click();
  await feedback.getByText('Preferenza salvata nel quaderno.',{exact:true}).waitFor({state:'attached'});
  await feedback.getByRole('button',{name:'Avanti',exact:true}).click();
  assert.equal(await feedbackPosition.textContent(),'Passaggio 2 di 2');
  await explanation().click();
  await recoveredReader().waitFor();
  const checkpoint = await page.evaluate(() => history.state.cricRecoveryReturn.solution);
  assert.deepEqual(Object.keys(checkpoint).sort(),['edition','item','position']);
  assert.deepEqual(checkpoint.position,{mode:'steps',index:1});
  const readerMode = recoveredReader().getByRole('button',{name:'Mostra tutto',exact:true});
  await readerMode.click();
  await recoveredReader().getByText('Preferenza salvata nel quaderno.',{exact:true}).waitFor({state:'attached'});
  const beforeVisualReturn = ledger();
  const implicitPreferenceWrites = [];
  const watchPreferences = request => {
    if (request.method() === 'POST' && request.url().endsWith('/api/v1/me/reading-preferences'))
      implicitPreferenceWrites.push(request.url());
  };
  page.on('request',watchPreferences);
  await runResponse(page,worked,200,() => returnLink().click());
  await activeQuestion().waitFor();
  assert.equal(await feedbackPosition.textContent(),'Passaggio 2 di 2','The explicit return restores the native worked solution');
  await page.goBack();
  await recoveredReader().waitFor();
  await page.goBack();
  await activeQuestion().waitFor();
  assert.equal(await feedbackPosition.textContent(),'Passaggio 2 di 2','Browser Back restores the source entry and its worked step');
  await page.reload();
  await activeQuestion().waitFor();
  assert.equal(await feedbackPosition.textContent(),'Passaggio 2 di 2','Reload restores only the authorized question snapshot');
  await page.goto('about:blank');
  await page.goBack();
  await activeQuestion().waitFor();
  assert.equal(await feedbackPosition.textContent(),'Passaggio 2 di 2','Cross-document Back restores the authorized visual snapshot');
  report.bfcache = (await page.evaluate(() => sessionStorage.getItem('cric-test-bfcache'))) || 'not observed';
  if (report.bfcache === 'not observed') {
    const persistedReload = page.waitForEvent('load');
    const cleared = await page.evaluate(() => {
      window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}));
      return document.querySelector('main').childElementCount === 0;
    });
    assert.equal(cleared,true,'The persisted pageshow handler removes the previous private DOM before reload');
    await persistedReload;
    await activeQuestion().waitFor();
    assert.equal(await feedbackPosition.textContent(),'Passaggio 2 di 2');
    report.persistedHandler = 'PASS with a synthetic persisted pageshow in real Chromium';
  }
  assert.equal((await api(context,'/api/state')).readingPreferences.pace,'continuous');
  page.off('request',watchPreferences);
  assert.deepEqual(implicitPreferenceWrites,[]);
  assert.deepEqual(ledger(),beforeVisualReturn);
  report.checks.push('The native worked solution restores step 2 on explicit return, Back and reload, even after a deliberate global pace change in the lesson.');

  await explanation().click();
  await recoveredReader().waitFor();
  await api(context,'/api/login',credentials);
  await runResponse(page,worked,200,() => page.goBack());
  await activeQuestion().waitFor();
  assert.equal(await feedbackPosition.textContent(),'','A history traversal cannot resume the previous session checkpoint');
  assert.deepEqual(ledger(),beforeVisualReturn);
  report.checks.push('After a silent same-account session change, browser Back still reauthorizes the run but drops the prior visual checkpoint.');

  const signedHost = await track(context);
  await signedHost.goto(url + '/index.html#materiale/C2-L006/C6');
  await recoveredReader(signedHost).waitFor();
  assert.equal(await signedHost.locator('.mast strong').textContent(),'Officina di Fisica');
  await recoveredReader(signedHost).getByRole('button',{name:'Un passaggio alla volta',exact:true}).click();
  await recoveredReader(signedHost).getByText('Preferenza salvata nel quaderno.',{exact:true}).waitFor({state:'attached'});
  await recoveredReader(signedHost).getByRole('button',{name:'Avanti',exact:true}).click();
  assert.match(await recoveredReader(signedHost).locator('.lettura-stato').textContent(),/^Passaggio 2 di/);
  assert.equal(await returnLink(signedHost).count(),0);
  await signedHost.close();
  report.checks.push('The hosted native shell at /index.html still uses its own navigation and reader gestures with the shared additive reader modules.');

  const { id:exam } = await api(context,'/api/runs',{ course:'C6',mode:'exam',exam:1,requestId:'recovery-exam-fixture' });
  await page.goto(url + '/#prova/' + exam + '/0');
  await activeQuestion().waitFor();
  const assertSealed = async () => {
    assert.equal(await page.locator('.feedback [data-recovery-diagnosis]').count(),0);
    assert.equal(await explanation().count(),0);
    assert.equal(await returnLink().count(),0);
    const run = await api(context,'/api/run/' + exam);
    assert.equal(run.finished,null);
    assert.equal(run.items[0].solution,undefined);
    assert.equal(run.items[0].correct,undefined);
  };
  await assertSealed();
  const sealed = ledger();
  await page.locator('#response [name=value]').first().check();
  await page.getByRole('button',{name:'Registra risposta',exact:true}).click();
  await page.getByText('Risposta registrata.',{exact:false}).waitFor();
  await assertSealed();
  assert.deepEqual(ledger().attempts,sealed.attempts);
  const examSnapshot = ledger();
  python(`import sys
from server import store
with store.connect() as db: db.execute("UPDATE runs SET deadline=1 WHERE id=?", (sys.argv[1],))
print('true')`, exam);
  await page.reload();
  await page.getByRole('heading',{name:'Esito della consegna',exact:true}).waitFor();
  const finalized = await api(context,'/api/run/' + exam);
  assert.equal(finalized.finished,1);
  assert.ok(finalized.items[0].solution);
  assert.ok(ledger().attempts.count > examSnapshot.attempts.count);
  const { id:manual } = await api(context,'/api/runs',{ course:'C2',mode:'mid',part:1,requestId:'recovery-checkpoint-fixture' });
  await page.goto(url + '/#prova/' + manual + '/0');
  await activeQuestion().waitFor();
  assert.equal(await page.locator('.feedback').count(),0);
  assert.equal(await explanation().count(),0);
  page.once('dialog', dialog => dialog.accept());
  await page.getByRole('button',{name:'Consegna l’attività',exact:true}).click();
  await page.getByRole('heading',{name:'Esito della consegna',exact:true}).waitFor();
  assert.ok((await api(context,'/api/run/' + manual)).finished > 1);
  report.checks.push('The sealed exam hides recovery and solutions while viewing/saving, then existing server expiry finalizes the submitted answer. A sealed checkpoint also finalizes through deliberate delivery.');

  assert.deepEqual(report.errors,[]);
  console.log(JSON.stringify({status:'PASS',checks:report.checks},null,2));
  report.ledgerAfter = ledger();
  report.status = 'PASS';
} catch (error) {
  report.status = 'FAIL';
  report.failure = safeError(error);
  console.error(report.failure);
  if (page && !page.isClosed())
    await page.screenshot({path:path.join(evidence,'failure.png'),fullPage:true}).catch(()=>{});
  process.exitCode = 1;
} finally {
  await browser?.close();
  if (server?.exitCode === null && server.signalCode === null) {
    server.kill();
    await once(server,'exit');
  }
  await fs.rm(storage, { recursive:true, force:true });
  report.finishedAt = new Date().toISOString();
  await fs.writeFile(path.join(evidence,'report.json'), JSON.stringify(report,null,2) + '\n');
}
