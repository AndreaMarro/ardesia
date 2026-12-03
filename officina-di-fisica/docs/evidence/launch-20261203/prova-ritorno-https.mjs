import { createHash } from 'node:crypto';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const [destination, expectedSha, cookieFile, evidenceFile, variant = 'ordinary'] = process.argv.slice(2);
const packageRoot = resolve(process.env.CRIC_HTTPS_PACKAGE ||
  fileURLToPath(new URL('../integration.nosync/officina-di-fisica/',import.meta.url)));
const report = {
  status:'FAIL', stage:'configuration', startedAt:new Date().toISOString(),
  expectedCommit:expectedSha ?? null, observedCommits:{}, checks:[],
  fixture:'Demo sintetico su preview protetta, sola modalità verifica', variant,
};
let browser, context, page, origin, demoAttempted = false;
class ProbeFailure extends Error {}
function check(condition, message) {
  if (!condition) throw new ProbeFailure(message);
}
function ok(message) { report.checks.push(message); }

async function request(path, data) {
  const request = context.request;
  const response = data === undefined ? await request.get(origin + path,{timeout:25000,maxRedirects:0}) :
    await request.post(origin + path,{data,timeout:25000,maxRedirects:0,headers:{'X-Astra-Request':'1'}});
  check(response.status() === 200,'API HTTP ' + response.status());
  return response.json();
}

async function pin(phase) {
  const release = await request('/api/health');
  report.observedCommits[phase] = /^[a-f0-9]{40}$/.test(release.commit || '') ? release.commit : null;
  check(release.product === 'officina-di-fisica' && release.commit === expectedSha, 'Health non coincide con la candidata attesa');
}

function hashRoute() { return new URL(page.url()).hash.split('?')[0]; }
const active = () => page.locator('main:not([aria-busy]) .pager [aria-current=step]');
const reader = () => page.locator('main:not([aria-busy]) .reader');
const feedback = () => page.locator('main .feedback');
const returnLink = () => page.getByRole('link',{name:'Torna al quesito',exact:true});
const benchReturn = () => page.getByRole('link',{name:'Torna all’attività',exact:true});
const next = where => where.getByRole('button',{name:'Avanti',exact:true});
const step = where => where.locator('.lettura-stato').textContent();

async function wrongResponse(target, record) {
  const field = page.locator('#response [name=value]');
  if (target.type === 'choice') {
    check(record?.version === target.version,'Nessuna controprova locale per l’edizione a scelta multipla');
    const candidates = await field.evaluateAll(nodes => nodes.map(node => node.value));
    const selected = candidates.findIndex(value => value !== record.answer.value);
    check(selected >= 0,'Nessuna risposta errata determinabile');
    await field.nth(selected).check();
  } else {
    await field.fill(target.type === 'numeric' ? '-999999' : 'risposta errata della fixture');
  }
  await page.getByRole('button',{name:'Verifica risposta',exact:true}).click();
}

try {
  check(destination && expectedSha && cookieFile && evidenceFile,
    'Uso: node prova-ritorno-https.mjs URL SHA file-cookie|ospite report.json [ordinary|worked]');
  check(variant === 'ordinary' || variant === 'worked','Variante non valida');
  const url = new URL(destination);
  check(url.protocol === 'https:' && url.hostname.endsWith('.vercel.app') &&
    url.pathname === '/' && !url.search && !url.hash && !url.username && !url.password,
    'Usare una sola origine HTTPS Vercel senza credenziali nell’URL');
  check(/^[a-f0-9]{40}$/.test(expectedSha),'SHA di release non valida');
  origin = url.origin;
  report.origin = origin;
  report.scriptSha256 = createHash('sha256').update(await readFile(fileURLToPath(import.meta.url))).digest('hex');
  let cookies = [];
  if (origin === 'https://officina-di-fisica.vercel.app') {
    check(cookieFile === 'ospite','Sul dominio pubblico il browser parte come ospite');
    report.fixture = 'Quaderno demo sintetico sul dominio pubblico in modalità verifica';
  } else {
    const loaded = JSON.parse(await readFile(cookieFile,'utf8'));
    cookies = Array.isArray(loaded) ? loaded : Array.isArray(loaded?.cookies) ? loaded.cookies : [loaded];
    check(cookies.length > 0 && !loaded?.origins?.length && cookies.every(cookie =>
      typeof cookie?.name === 'string' && /vercel/i.test(cookie.name) &&
      typeof cookie.value === 'string' && cookie.value.length > 0),'Il file deve contenere solo cookie provider');
  }
  const { chromium } = await import(pathToFileURL(resolve(packageRoot,'node_modules/playwright/index.mjs')));
  const corpusBytes = await readFile(resolve(packageRoot,'content/C2.json'));
  report.matchingCorpusSha256 = createHash('sha256').update(corpusBytes).digest('hex');
  const corpus = JSON.parse(corpusBytes);
  const { passaggi } = await import(pathToFileURL(resolve(packageRoot,'static/js/lettura.js')));
  browser = await chromium.launch({args:['--enable-unsafe-swiftshader']});
  report.browser = browser.version();
  context = await browser.newContext({viewport:{width:1280,height:844},locale:'it-IT',reducedMotion:'reduce'});
  await context.addCookies(cookies);
  report.stage = 'health and guest state';
  await pin('first');
  const guest = await request('/api/state');
  check(!guest.user && guest.mode === 'verifica','La fixture deve iniziare ospite e in modalità verifica');
  await pin('beforeDemo');
  report.stage = 'demo setup';
  demoAttempted = true;
  await request('/api/demo',{});
  const student = await request('/api/state');
  check(student.mode === 'verifica' && student.user?.role === 'lettore','Il quaderno non è un demo di verifica');
  const ledgerBefore = await request('/api/studio');
  check(ledgerBefore.lastRuns?.length === 0,'Il demo non parte con uno storico vuoto');
  ok('Versione attesa, ospite iniziale e quaderno demo di verifica confermati.');
  page = await context.newPage();
  page.setDefaultTimeout(25000);
  const counters = { runCreations:0, runWrites:0, explicitReadWrites:0, otherLearningWrites:0,
    readingPreferenceWrites:0, authorizedReturnGets:0 };
  let expectedReturnEndpoint;
  let studyErrors = 0;
  page.on('pageerror', () => studyErrors++);
  page.on('request', req => {
    const url = new URL(req.url());
    if (url.origin !== origin) return;
    if (req.method() === 'POST' && url.pathname === '/api/runs') counters.runCreations++;
    if (req.method() === 'POST' && url.pathname.startsWith('/api/run/')) counters.runWrites++;
    if (req.method() === 'POST' && url.pathname === '/api/read') counters.explicitReadWrites++;
    if (req.method() === 'POST' && /^\/api\/(?:lab|recupero)(?:\/|$)/.test(url.pathname)) counters.otherLearningWrites++;
    if (req.method() === 'POST' && url.pathname === '/api/v1/me/reading-preferences') counters.readingPreferenceWrites++;
  });
  page.on('response', res => {
    const url = new URL(res.url());
    if (url.origin === origin && url.pathname === expectedReturnEndpoint &&
        res.request().method() === 'GET' && res.status() === 200) counters.authorizedReturnGets++;
  });

  report.stage = 'C6 run from material UI';
  await page.goto(origin+(variant === 'ordinary' ? '/#materiale/C2-L006/C6' : '/#materiale/C2-Q056/C6'));
  check(new URL(page.url()).origin === origin,'Navigazione uscita dall’origine della preview');
  await page.getByRole('button',{name:variant === 'ordinary' ? 'Prova un problema' : 'Inizia il quesito',exact:true}).click();
  await active().waitFor();
  check(/^#prova\/[^/]+$/.test(hashRoute()), 'La pratica non è partita dalla rotta ordinaria non indicizzata');
  const runId = hashRoute().split('/')[1];
  const endpoint = '/api/run/' + encodeURIComponent(runId);
  const initial = await request(endpoint);
  check(initial.course === 'C6' && initial.mode === 'practice' && !initial.sealed &&
    initial.items.every(item => !item.sent),'Run C6 non ordinaria o già iniziata');
  check(variant === 'ordinary' ? initial.items.length > 1 :
    initial.items.length === 1 && initial.items[0].id === 'C2-Q056','Campione di esercizi diverso da quello atteso');
  const records = initial.items.map(item => corpus.find(record => record.id === item.id && record.version === item.version));
  const sought = records.findIndex(record => record && passaggi('worked',record.blocks).length > 1);
  const index = sought >= 0 ? sought : 0;
  if (index > 0) {
    await page.locator('.pager [data-jump="' + index + '"]').click();
    await page.waitForFunction(value => document.querySelector('main:not([aria-busy]) .pager [aria-current=step]')?.dataset.jump === String(value),index);
  }
  const picked = initial.items[index];
  report.exercise = {item:picked.id,edition:picked.version,index,count:initial.items.length};
  await wrongResponse(picked,records[index]);
  await page.getByRole('link',{name:'Rileggi la spiegazione',exact:true}).waitFor();
  const afterAnswer = await request(endpoint);
  const submitted = afterAnswer.items[index];
  check(submitted.sent && submitted.correct === false && submitted.answer !== null,
    'La risposta della fixture non risulta registrata come errata');
  const ledgerAfterAnswer = await request('/api/studio');
  report.stage = 'capture worked solution and recover explanation';
  let savedStep;
  if (passaggi('worked',submitted.solution).length > 1) {
    const start = feedback().getByRole('button',{name:'Un passaggio alla volta',exact:true});
    if (await start.isVisible()) {
      await start.click();
      await feedback().getByText('Preferenza salvata nel quaderno.',{exact:true}).waitFor({state:'attached'});
    }
    await next(feedback()).click();
    savedStep = await step(feedback());
    check(/^Passaggio 2 di /.test(savedStep),'Passaggio 2 della soluzione non raggiunto');
  }
  check(variant === 'ordinary' || savedStep,'La variante Q056 richiede il passaggio 2 visibile');
  await page.getByRole('link',{name:'Rileggi la spiegazione',exact:true}).click();
  await reader().waitFor();
  await returnLink().waitFor();
  check(hashRoute() === '#materiale/C2-L006/C6','La spiegazione non conserva il contenitore C6');
  check(await page.locator('main .crumb a[href^="#corso/C6/lezioni"]').count() === 1,'Breadcrumb C6 mancante');
  check(await returnLink().count() === 1,'Ritorno esplicito duplicato');
  check(!page.url().includes(runId),'L’URL condivisibile della lezione contiene la run');
  ok('Spiegazione C2 nel contenitore e breadcrumb C6. Un solo ritorno. Nessuna run nell’URL della lezione.');
  if (savedStep && await reader().getByRole('button',{name:'Mostra tutto',exact:true}).isVisible()) {
    await reader().getByRole('button',{name:'Mostra tutto',exact:true}).click();
    await reader().getByText('Preferenza salvata nel quaderno.',{exact:true}).waitFor({state:'attached'});
    report.deliberateReadingPreferenceChange = true;
  }

  report.stage = 'nested bench';
  const bench = reader().locator('a[href^="#banco/"]:visible').first();
  await bench.waitFor();
  const href = await bench.getAttribute('href');
  await bench.press('Enter');
  await page.locator('main:not([aria-busy]) [data-bench] [data-predict]').waitFor();
  report.bench = (await page.locator('main [data-bench]').first().getAttribute('data-bench'));
  await benchReturn().press('Enter');
  await reader().waitFor();
  check(await returnLink().count() === 1 && hashRoute() === '#materiale/C2-L006/C6','Ritorno privato perso dopo il banco');
  check(await page.evaluate(() => document.activeElement.getAttribute('href')) === href,'Il focus non torna al collegamento della lezione');
  ok('Giro nel banco e ritorno alla stessa spiegazione con ripristino del focus.');

  report.stage = 'authorized exact return';
  const preferencesBeforeReturn = counters.readingPreferenceWrites;
  expectedReturnEndpoint = endpoint;
  await returnLink().press('Enter');
  await active().waitFor();
  check(hashRoute() === '#prova/' + runId + '/' + index,'La rotta non identifica la stessa run e lo stesso indice');
  check(await active().getAttribute('data-jump') === String(index),'Indice visibile diverso');
  check(counters.authorizedReturnGets >= 1,'Il ritorno UI non ha riletto la run autorizzata');
  const reopened = await request(endpoint);
  const actual = reopened.items[index];
  check(reopened.course === 'C6' && actual.id === submitted.id && actual.version === submitted.version &&
    actual.sent && actual.correct === false && actual.answer === submitted.answer,
    'Attività, edizione o risposta diverse dopo la riapertura');
  check(await page.locator('h1.exercise-prompt').textContent() === submitted.prompt,'Quesito in pagina diverso da quello registrato');
  if (savedStep) {
    check(await step(feedback()) === savedStep,'Il passaggio visuale della soluzione non è stato ripristinato');
    report.workedPosition = {status:'PASS',visibleStep:savedStep};
  } else {
    report.workedPosition = {status:'NON_APPLICABILE',reason:'Nessuna soluzione multipasso nel campione della run disponibile'};
  }
  const ledgerAfterReturn = await request('/api/studio');
  check(JSON.stringify(ledgerAfterReturn.lastRuns) === JSON.stringify(ledgerAfterAnswer.lastRuns) &&
    JSON.stringify(ledgerAfterReturn.skills) === JSON.stringify(ledgerAfterAnswer.skills) &&
    ledgerAfterReturn.lastRuns.length === 1,'Il quaderno mostra una nuova attività o evidenza diversa');
  report.counters = counters;
  check(counters.runCreations === 1 && counters.runWrites === 1 && counters.explicitReadWrites === 0 &&
    counters.otherLearningWrites === 0 && counters.readingPreferenceWrites === preferencesBeforeReturn,
    'Il browser ha scritto più della sola creazione e della risposta deliberata');
  check(studyErrors === 0,'Eccezione JavaScript durante il percorso');
  ok('Stessa attività, indice, quesito, edizione e risposta. Una sola creazione, una sola risposta già registrata e nessun POST lettura.');
  await pin('afterPath');
  report.stage = 'completed before logout';
  report.status = 'PASS';
} catch (error) {
  // Driver diagnostics can contain authorization headers, private routes or cookies.
  report.error = error instanceof ProbeFailure ? error.message :
    error?.name === 'TimeoutError' ? 'Timeout del browser o trasporto' : 'Errore tecnico del browser o della fixture';
} finally {
  if (demoAttempted && context) {
    try {
      await request('/api/logout',{});
      const guest = await request('/api/state');
      check(!guest.user && !guest.draftSession,'Logout non verificato');
      report.logout = 'PASS: nuova lettura stato come ospite';
      if (report.status === 'PASS') report.stage = 'completed';
    } catch {
      report.logout = 'FAIL: non è stato possibile confermare lo stato ospite';
      report.status = 'FAIL';
    }
  } else report.logout = 'NON_NECESSARIO: sessione demo non richiesta';
  await browser?.close();
  report.finishedAt = new Date().toISOString();
  if (evidenceFile) {
    await mkdir(dirname(resolve(evidenceFile)),{recursive:true});
    await writeFile(evidenceFile,JSON.stringify(report,null,2)+'\n');
  }
  console.log(JSON.stringify({status:report.status,stage:report.stage,logout:report.logout}));
  if (report.status !== 'PASS') process.exitCode = 1;
}
