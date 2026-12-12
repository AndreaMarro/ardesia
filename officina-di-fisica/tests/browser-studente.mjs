// Candidate student journey. A fresh local database and synthetic browser context only.
import {grantTestAccess} from './grant-test-access.mjs';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { mkdtemp, mkdir, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { once } from 'node:events';
import net from 'node:net';

const require = createRequire(import.meta.url);
let playwright;
try { playwright = require('playwright'); }
catch {
  const modulePath = process.env.CRIC_PLAYWRIGHT_MODULE || (process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES && path.join(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES, 'playwright'));
  if (!modulePath) throw Error('Install the existing package devDependencies, or set CRIC_PLAYWRIGHT_MODULE to an installed Playwright module.');
  playwright = require(modulePath);
}
const root = fileURLToPath(new URL('../', import.meta.url));
const scratch = await mkdtemp(path.join(tmpdir(), 'cric-student-browser-'));
const output = process.env.ASTRA_SHOTS || path.join(scratch, 'evidence');
await mkdir(output, { recursive:true });
const socket = net.createServer();
socket.listen(0, '127.0.0.1'); await once(socket, 'listening');
const port = socket.address().port;
socket.close(); await once(socket, 'close');
const origin = 'http://127.0.0.1:' + port;
const app = spawn('python3', ['app.py','serve','--port',String(port)], {
  cwd:root, env:{ ...process.env, ASTRA_DATA:path.join(scratch,'data'), ASTRA_HOSTED:'0', PYTHONDONTWRITEBYTECODE:'1' }, stdio:['ignore','pipe','pipe'],
});
let browser, page;
const results = [], errors = [], stderr = [];
const visualChecks = { controls:[] };
app.stderr.on('data', chunk => stderr.push(chunk.toString()));
const record = (name, detail) => { results.push({ name, status:'PASS', detail }); console.log('PASS', name); };
try {
  await Promise.race([once(app.stdout,'data'), new Promise((_,reject) => setTimeout(()=>reject(Error('Local server startup timed out: '+stderr.join(''))),15000))]);
  browser = await playwright.chromium.launch({ headless:true, ...(process.env.ASTRA_CHROME ? { executablePath:process.env.ASTRA_CHROME } : { channel:'chrome' }) });
  const context = await browser.newContext({ viewport:{ width:1280, height:900 }, reducedMotion:'reduce' });
  page = await context.newPage();
  page.on('pageerror', e => errors.push(e.message));
  const visit = async route => {
    const url = origin + '/studente.html#' + route;
    if (page.url()===url) await page.reload();
    else await page.goto(url);
    await page.waitForFunction(() => document.querySelector('main')?.getAttribute('aria-busy') !== 'true' && document.querySelector('main h1'));
  };
  const api = async (path, data) => {
    const response = await context.request.fetch(origin+'/api'+path, {
      method:data === undefined ? 'GET':'POST', ...(data === undefined ? {}:{ data }), headers:{ Origin:origin, 'X-Astra-Request':'1' },
    });
    assert.ok(response.ok(), (await response.text())+' '+path);
    return response.json();
  };
  const noOverflow = async () => assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth+1), 'horizontal overflow at '+page.url());
  const captureViewports = async name => {
    for (const width of [1280,390,320]) {
      await page.setViewportSize({width,height:900}); await noOverflow();
      await page.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}));
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
      const controls = await page.locator('.student-mast > nav a, main button.solid:enabled, main a.button.solid').evaluateAll(nodes=>nodes
        .map(el=>({label:el.textContent.trim(),width:el.getBoundingClientRect().width,height:el.getBoundingClientRect().height}))
        .filter(el=>el.height>0));
      assert.ok(controls.every(el=>el.height>=44 && el.width>=44),name+' primary controls must be at least 44 × 44 px');
      visualChecks.controls.push({page:name,width,controls});
      if (name==='notebook' && width===1280) {
        visualChecks.notebookDOM = await page.evaluate(()=>({mastCount:document.querySelectorAll('header.student-mast').length,
          mainHeadingCount:document.querySelectorAll('main h1').length,scrollY:window.scrollY,documentHeight:document.documentElement.scrollHeight}));
        assert.equal(visualChecks.notebookDOM.mastCount,1);
        assert.equal(visualChecks.notebookDOM.mainHeadingCount,1);
      }
      await page.screenshot({path:path.join(output,'student-'+name+'-'+width+'.png'),fullPage:true,animations:'disabled'});
      if (name==='notebook' && width===1280) {
        await page.screenshot({path:path.join(output,'student-notebook-1280-viewport-top.png'),animations:'disabled'});
        await page.evaluate(()=>window.scrollTo({top:800,behavior:'instant'}));
        await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
        await page.screenshot({path:path.join(output,'student-notebook-1280-viewport-middle.png'),animations:'disabled'});
      }
    }
  };
  // Exercise the real public flow while the initial state request is unavailable.
  const requestsDuringOutage = [];
  const outage = async route => {
    const request = route.request();
    requestsDuringOutage.push(request.method() + ' ' + new URL(request.url()).pathname);
    await route.fulfill({ status:400, json:{ error:'private backend detail' } });
  };
  await page.route('**/api/**', outage);
  await visit('oggi');
  assert.match(await page.locator('[data-public-only]').innerText(), /non vengono salvate/);
  await page.locator('main a[href="#microcorsi"]').first().click();
  await page.locator('.student-course').first().waitFor();
  assert.equal(await page.locator('.student-course').count(), 6);
  assert.equal(await page.locator('main [data-notebook-pilot], main a[href^="#corso/"]').count(), 0);
  // The public examples must work from the course list without another API request.
  {
    const examples = [
      ['C1', 1, -3, 320], ['C2', 2, 8, 390], ['C3', 0, 40, 1280],
      ['C4', 1, 4, 320], ['C5', 2, 40, 390], ['C6', 0, 6, 1280],
    ];
    for (const [course, answer, expected, width] of examples) {
      await page.setViewportSize({ width, height:900 });
      await page.locator(`main a[href="#microcorsi/${course}/prova"]`).click();
      const example = page.locator(`main [data-first-example="${course}"]`);
      await example.waitFor();
      assert.equal(await page.locator('main [data-public-only]').count(), 1);
      assert.equal(await page.locator('main [data-notebook-pilot], main [data-native-practice], main a[href^="#corso/"], main a[href^="#accedi"]').count(), 0);
      const choice = example.locator('[data-step-choice]');
      assert.equal(await choice.locator('input[type="radio"]').count(), 3);
      for (const [index, status] of [[(answer + 1) % 3, 'review'], [answer, 'correct']]) {
        await choice.locator(`input[value="${index}"]`).check();
        await choice.locator('button[type="submit"]').click();
        assert.equal(await example.locator('[data-step-feedback]').getAttribute('data-result'), status);
        assert.ok((await example.locator('#step-why').innerText()).trim());
      }
      const number = example.locator('[data-step-number]');
      const checkAnswer = async status => {
        await example.locator('[data-step-retry] button[type="submit"]').click();
        assert.equal(await example.locator('[data-step-result]').getAttribute('data-result'), status);
      };
      await checkAnswer('invalid');
      await number.fill('0');
      await checkAnswer('review');
      await number.fill(String(Math.abs(expected)));
      if (expected < 0) await example.locator('[data-step-sign]').click();
      assert.equal(await number.inputValue(), String(expected));
      await checkAnswer('correct');
      await noOverflow();
      await example.locator('[data-step-reset]').click();
      assert.equal(await choice.locator('input:checked').count(), 0);
      assert.equal(await example.locator('[data-step-retry]').count(), 0);
      await example.locator('a[href="#microcorsi"]').click();
      await page.locator('.student-course').first().waitFor();
      assert.equal(new URL(page.url()).hash, '#microcorsi');
      assert.deepEqual(requestsDuringOutage, ['GET /api/state']);
    }
    await page.setViewportSize({ width:1280, height:900 });
    record('All six public exercises, contextual corrections and signed retries work during an outage without additional API requests');
  }
  await page.locator('main a[href="#metodo"]').click();
  await page.locator('[data-first-step] [value="units"]').check();
  await page.locator('[data-first-step] button').click();
  await page.locator('[data-method-feedback] h2').waitFor();
  assert.match(await page.locator('[data-method-feedback]').innerText(), /22 mL\/s/);
  assert.equal(await page.locator('main [data-native-practice], main a[href^="#accedi"]').count(), 0);
  for (const route of ['quaderno','metodo/continua','materiale/C2']) {
    await page.goto(origin + '/studente.html#' + route);
    await page.locator('main h1').filter({hasText:'richiede una connessione'}).waitFor();
    assert.equal(await page.locator('main form, main [data-native-practice]').count(), 0);
    assert.doesNotMatch(await page.locator('main').innerText(), /private backend detail/);
  }
  await visit('quaderno/esempio');
  await page.locator('.jb-book').waitFor();
  assert.ok(await page.locator('.jb-track [data-day]').count()>4);
  const activeDate=()=>page.locator('.jb-axis [aria-current=date]').getAttribute('data-day');
  await page.locator('[data-latest]').click();
  const initialDate=await activeDate();
  await page.getByRole('button',{name:'Giorno precedente'}).click();
  assert.notEqual(await activeDate(),initialDate);
  await page.locator('.jb-axis [aria-current=date]').press('ArrowRight');
  assert.equal(await activeDate(),initialDate);
  await page.locator('[data-topic]').selectOption('C2');
  assert.equal(await page.locator('.jb-entry').count(),1);
  await page.locator('.jb-path [data-event]').first().click();
  assert.equal(await activeDate(),'2026-12-02');
  await captureViewports('diario-esempio');
  await page.setViewportSize({width:1280,height:900});
  await page.locator('[data-topic]').selectOption('C1');
  await page.locator('[data-jump]').selectOption('2026-12-10');
  assert.equal(await page.locator('.jb-track [aria-current=date].jb-future').count(),1);
  assert.equal(await page.locator('[data-native-diary]').count(),0);
  record('Illustrative journal navigates by day, keyboard, topic and linked steps without private requests');
  assert.deepEqual(requestsDuringOutage, ['GET /api/state']);
  await page.locator('.student-mast > nav a[href="#oggi"]').click();
  await page.locator('.student-hero').waitFor();
  await page.unroute('**/api/**', outage);
  await page.locator('[data-retry-session]').click();
  await page.locator('main a[href="#accedi/entra/oggi"]').waitFor();
  assert.equal(await page.locator('[data-public-only]').count(), 0);
  record('Failed state load permits only bundled public activities, then reconnects');
  assert.equal(await page.locator('.student-mast > nav a').count(),3);
  assert.equal((await api('/state')).user, null);
  visualChecks.typography = await page.evaluate(async () => {
    await document.fonts.ready;
    return { body:getComputedStyle(document.body).fontFamily, heading:getComputedStyle(document.querySelector('main h1')).fontFamily,
      faces:[...document.fonts].filter(font=>/Work Sans|Baskervville/.test(font.family)).map(font=>({family:font.family,status:font.status})) };
  });
  assert.match(visualChecks.typography.body,/Work Sans/);
  assert.match(visualChecks.typography.heading,/Baskervville/);
  for (const family of ['Work Sans','Baskervville']) assert.ok(visualChecks.typography.faces.some(font=>font.family.replace(/["']/g,'')===family && font.status==='loaded'));
  for (const asset of ['/js/app.js','/multidiscipline/js/app.js','/multidiscipline/js/practice.js']) {
    const response = await context.request.get(origin+asset);
    assert.equal(response.status(),200,asset+' must survive source composition');
    assert.match(response.headers()['content-type'],/javascript/);
  }
  record('Native and multidiscipline JavaScript composition serves successfully');
  await captureViewports('welcome');
  record('Public entry and three navigation sections at 1280/390/320 px');
  await visit('microcorsi');
  await page.locator('.student-course').first().waitFor();
  assert.equal(await page.locator('.student-course').count(),6); await noOverflow();
  await page.getByText('Obiettivo e prerequisiti',{exact:true}).nth(5).click();
  await page.screenshot({path:path.join(output,'student-courses-320.png'),fullPage:true});
  record('Six comparable courses with explicit proposal status');
  await visit('metodo');
  await page.getByLabel('Divido la portata in ingresso in due parti uguali.').check();
  await page.getByRole('button',{name:'Confronta il primo passo'}).click();
  await page.getByRole('heading',{name:'Due rami non significano due portate uguali.'}).waitFor();
  await page.getByRole('button',{name:'Non so ancora',exact:true}).click();
  await page.getByText('Dal solo numero non si può stabilire',{exact:false}).waitFor();
  assert.equal((await api('/state')).user,null); await noOverflow();
  await captureViewports('method');
  record('Public method and chosen support do not create an account or diagnose a number');
  assert.equal(await page.locator('[data-native-practice]').count(),0);
  await page.getByRole('link',{name:'Accedi e continua',exact:true}).click();
  await page.locator('#auth input[name=email]').waitFor();
  await page.getByRole('button',{name:'Apri un quaderno di prova',exact:true}).click();
  await page.getByRole('link',{name:'Controlla l’accesso a C2',exact:true}).waitFor();
  assert.equal(await page.locator('[data-native-practice]').count(),0);
  const deniedPractice=await context.request.post(origin+'/api/runs',{
    headers:{Origin:origin,'X-Astra-Request':'1'},data:{course:'C2',mode:'retest',item:'C2-Q049',requestId:'student-browser-denied'}});
  assert.equal(deniedPractice.status(),403);
  record('Public trial keeps the notebook but cannot start complete-course practice');
  await grantTestAccess(context.request, origin, path.join(scratch,'data'));
  await page.reload();
  await page.getByRole('button',{name:'Prova una situazione nuova',exact:true}).click();
  await page.locator('#response').waitFor();
  assert.match(page.url(), /#prova\//);
  const nativeId = new URL(page.url()).hash.split('/')[1];
  assert.equal(await page.locator('[data-student-save]').innerText(),'La risposta sarà salvata quando la invii.');
  assert.equal(await page.locator('.student-return-actions a[href="#quaderno"]').count(),1);
  await captureViewports('exercise');
  await page.getByRole('button',{name:'Mostrami un indizio',exact:true}).click();
  await page.getByText('Calcola il tempo per spostare il volume interno della linea.',{exact:true}).waitFor();
  assert.equal(await page.locator('[data-student-save]').innerText(),'Aiuto registrato nel quaderno. La risposta sarà salvata quando la invii.');
  await page.locator('#response input[name=value]').fill('9');
  // Hold one answer request, observe the pending state, then fail before it reaches the server.
  const answerURL = origin+'/api/run/'+nativeId;
  let markPending, releaseFailure;
  const pendingRequest = new Promise(resolve=>{markPending=resolve;});
  const failRequest = new Promise(resolve=>{releaseFailure=resolve;});
  await page.route(answerURL, async route => {
    if (route.request().method()==='POST' && route.request().postDataJSON()?.action==='answer') {
      markPending(); await failRequest; await route.abort('failed');
    } else await route.continue();
  });
  const checkResult = page.getByRole('button',{name:'Controlla il risultato',exact:true});
  await checkResult.click(); await pendingRequest;
  assert.equal(await page.locator('#action-status').innerText(),'Salvataggio della risposta…');
  assert.equal(await page.locator('#action-status').getAttribute('data-saving'),'');
  assert.equal(await checkResult.isDisabled(),true);
  assert.equal(await page.locator('[data-student-save]').innerText(),'Aiuto registrato nel quaderno. La risposta sarà salvata quando la invii.');
  releaseFailure();
  await page.getByText('Connessione interrotta. Riprova quando il server risponde.',{exact:true}).first().waitFor();
  await page.unroute(answerURL);
  assert.equal(await page.locator('#action-status').innerText(),'Connessione interrotta. Riprova quando il server risponde.');
  assert.equal(await page.locator('#action-status').getAttribute('data-saving'),null);
  assert.equal(await page.locator('#response input[name=value]').inputValue(),'9');
  assert.equal(await checkResult.isDisabled(),false);
  assert.equal(await page.locator('#toast').innerText(),'','Native answer errors must stay inline without a duplicate toast');
  assert.equal(await checkResult.isVisible(),true,'The answer can be checked again after a failed save');
  const unsaved = (await api('/run/'+nativeId)).items[0];
  assert.equal(unsaved.sent,false); assert.equal(unsaved.answer,null);
  assert.equal(unsaved.aided,true);
  await page.screenshot({path:path.join(output,'student-save-error-320.png'),fullPage:true});
  await checkResult.click();
  await page.getByRole('heading',{name:'Risposta corretta',exact:true}).waitFor();
  assert.equal(await page.locator('[data-student-save]').innerText(),'Risposta salvata nel quaderno.');
  await page.waitForFunction(()=>document.querySelector('.feedback h3')===document.activeElement);
  assert.equal((await api('/run/'+nativeId)).items[0].answer,'9');
  record('Pending and failed saves preserve the answer and show no false success; retry saves it');
  await page.reload();
  await page.getByText('Questa attività è registrata come assistita.').waitFor();
  assert.equal(await page.locator('[data-student-save]').innerText(),'Risposta salvata nel quaderno.');
  await captureViewports('feedback');
  await page.getByRole('link',{name:'Torna al quaderno',exact:true}).click();
  await page.getByRole('heading',{name:'Il mio quaderno',exact:true}).waitFor();
  assert.equal(new URL(page.url()).hash,'#quaderno');
  await visit('oggi');
  const resume = page.getByRole('link',{name:'Continua l’attività',exact:true});
  assert.equal(await resume.getAttribute('href'),'#prova/'+nativeId);
  await resume.click();
  await page.getByText('Questa attività è registrata come assistita.').waitFor();
  record('Explicit course access enters a real native attempt and assistance survives reload');
  record('Native feedback returns to the notebook and Today resumes the same saved activity');
  const original = await api('/runs',{course:'C2',mode:'retest',item:'C2-Q044',requestId:'student-browser-origin'});
  await visit('prova/'+original.id);
  await page.locator('#response input[name=value]').fill('-804');
  await page.getByRole('button',{name:'Controlla il risultato',exact:true}).click();
  await page.locator('[data-c2-help-panel]').waitFor();
  await page.getByRole('button',{name:'Le unità di misura',exact:true}).click();
  await page.reload();
  await page.locator('[data-c2-help-panel]').waitFor();
  assert.equal((await api('/run/'+original.id)).items[0].answer,'-804');
  const v1=await api('/v1/courses/C2/error-diary?page=1&minutes=5');
  assert.ok(!('assistedCorrectAt' in v1.items.find(e=>e.run===original.id).observed));
  const newer = await api('/runs',{course:'C2',mode:'retest',item:'C2-Q044',requestId:'student-browser-newer-error'});
  await api('/run/'+newer.id,{action:'answer',idx:0,value:'-806'});
  await visit('quaderno');
  await page.locator('[data-state=clarify]').first().waitFor();
  await page.locator('[data-native-diary][data-run="'+original.id+'"]').click();
  await page.locator('.diary-entry[open] [data-c2-diary-help]').waitFor();
  assert.equal(await page.locator('.diary-entry[open]').getAttribute('data-run'),original.id);
  assert.ok(await page.locator('.diary-entry[open]').getByText('C2-Q044',{exact:false}).count());
  await page.getByRole('link',{name:'Torna al quaderno',exact:true}).click();
  await page.getByRole('heading',{name:'Il mio quaderno',exact:true}).waitFor();
  assert.equal(new URL(page.url()).hash,'#quaderno');
  record('C2 chosen help is integrated in native feedback and diary; original and V1 contract preserved');
  const helped=await api('/runs',{course:'C2',mode:'retest',item:'C2-Q046',requestId:'student-browser-assisted'});
  await api('/run/'+helped.id,{action:'hint',idx:0});
  await api('/run/'+helped.id,{action:'answer',idx:0,value:'0.17'});
  await visit('quaderno');
  await page.locator('[data-state=assisted]').first().waitFor();
  assert.equal(await page.locator('[data-student-suggestion]').count(),1);
  const diaryLinks = await page.locator('[data-native-diary]').evaluateAll(links=>links.map(el=>el.dataset.run+'/'+el.dataset.index));
  assert.ok(diaryLinks.length>0); assert.equal(new Set(diaryLinks).size,diaryLinks.length,'The suggested diary case must not be duplicated in history');
  assert.equal(await page.locator('.jb-book').count(),1);
  assert.equal(await page.locator('.jb-track [aria-current=date]').count(),1);
  await captureViewports('notebook');
  const observed=(await api('/v2/courses/C2/error-diary?page=1&minutes=5')).items.find(e=>e.run===original.id).observed;
  assert.ok(Number.isFinite(observed.assistedCorrectAt)); assert.equal(observed.transferAt,null); assert.equal(observed.delayedAt,null);
  await page.locator('[data-native-diary][data-run="'+original.id+'"]').click();
  const selectedCase = page.locator('.diary-entry[open][data-run="'+original.id+'"]');
  await selectedCase.waitFor();
  assert.equal(await selectedCase.locator('[data-diario-retest]').count(), 1);
  assert.ok(await selectedCase.locator('[data-diario-retest]').isVisible());
  await selectedCase.locator('[data-diario-retest]').click();
  await page.locator('#response input[name=value]').waitFor();
  assert.equal((await api('/run/'+original.id)).items[0].answer,'-804');
  await visit('quaderno');
  record('Assisted correct answer remains distinct from independent and delayed transfer');
  const readerSource = (await api('/course/C2')).items.find(item=>item.kind==='lesson' && item.course==='C2');
  assert.ok(readerSource,'C2 catalogue must expose a reading destination');
  await visit('materiale/'+readerSource.id+'/C2');
  await page.getByText('Testo e ascolto',{exact:true}).click();
  await page.getByLabel('Contrasto',{exact:true}).selectOption('high');
  await page.locator('[data-message]').filter({hasText:'Preferenza salvata nel quaderno.'}).waitFor();
  visualChecks.readerContrast = await page.locator('[data-contrast=high]').evaluate(el=>({
    color:getComputedStyle(el).color, background:getComputedStyle(el).backgroundColor,
    formulaBackground:getComputedStyle(el.querySelector('.math')).backgroundColor,
  }));
  assert.equal(visualChecks.readerContrast.background,'rgb(255, 255, 255)');
  assert.equal(visualChecks.readerContrast.formulaBackground,'rgb(255, 255, 255)');
  assert.equal(visualChecks.readerContrast.color,'rgb(21, 17, 27)');
  await page.getByLabel('Contrasto',{exact:true}).selectOption('paper');
  await page.locator('[data-message]').filter({hasText:'Preferenza salvata nel quaderno.'}).waitFor();
  record('Loaded typography, primary control sizes and local high-contrast reader remain available');
  await visit('studio'); await page.getByRole('button',{name:'Esci',exact:true}).click();
  await page.waitForURL(/#oggi$/);
  assert.equal((await api('/state')).user,null);
  await visit('quaderno');
  await page.locator('#auth').waitFor();
  assert.equal(await page.locator('.student-diary-entry').count(),0);
  await api('/demo',{});
  await grantTestAccess(context.request, origin, path.join(scratch,'data'));
  await visit('quaderno');
  assert.equal(await page.locator('.student-diary-entry').count(),0);
  const old=await context.request.get(origin+'/api/run/'+original.id);
  assert.ok([403,404].includes(old.status()));
  record('Logout and a new session cannot read the previous learner’s work');

  const accountContext = await browser.newContext({ viewport:{ width:390, height:844 } });
  const account = await accountContext.newPage();
  const peer = await accountContext.newPage();
  for (const tab of [account, peer]) tab.on('pageerror', e => errors.push(e.message));
  const enrollment = { email:'lettore-ordinario@example.invalid', password:'Collaudo locale 2026' };
  const completeForm = async (passwordType, submit, endpoint) => {
    const password = account.locator(`main #auth input[autocomplete="${passwordType}"]`);
    await password.waitFor();
    await account.getByLabel('Email', {exact:true}).fill(enrollment.email);
    await password.fill(enrollment.password);
    const [response] = await Promise.all([
      account.waitForResponse(r => r.url() === origin + '/api/' + endpoint && r.request().method() === 'POST'),
      account.getByRole('button', {name:submit, exact:true}).click(),
    ]);
    assert.equal(response.status(), 200, 'Ordinary account ' + endpoint + ' must succeed');
  };
  await account.goto(origin + '/studente.html#quaderno');
  await account.getByRole('link', {name:'Crea un account', exact:true}).click();
  await completeForm('new-password', 'Crea account', 'register');
  await account.getByRole('heading', {name:'Il mio quaderno', exact:true}).waitFor();
  const session = await (await accountContext.request.get(origin + '/api/state')).json();
  assert.equal(session.user.role, 'studente');
  assert.equal(session.courses.some(course => course.owned), false);
  await account.goto(origin + '/studente.html#studio');
  await peer.goto(origin + '/studente.html#studio');
  for (const tab of [account, peer]) await tab.getByText(enrollment.email, {exact:true}).waitFor();
  await peer.getByRole('button', {name:'Esci', exact:true}).click();
  await account.getByRole('button', {name:'Accedi', exact:true}).waitFor();
  assert.equal(await account.getByText(enrollment.email, {exact:true}).count(), 0);
  await peer.waitForURL('**/studente.html#oggi');
  await peer.locator('main .student-hero h1').waitFor();
  await account.goto(origin + '/studente.html#quaderno');
  await account.locator('main a[href="#accedi/nuovo/quaderno"]').waitFor();
  await completeForm('current-password', 'Accedi', 'login');
  await account.getByRole('heading', {name:'Il mio quaderno', exact:true}).waitFor();
  await accountContext.close();
  record('Ordinary enrollment, cross-tab logout and password login return to Quaderni');
  const legacy=await api('/runs',{course:'C2',mode:'retest',item:'C2-Q049',requestId:'student-browser-legacy'});
  await page.goto(origin+'/#prova/'+legacy.id);
  await page.locator('#response').waitFor();
  assert.equal(await page.locator('body[data-student-shell]').count(),0);
  await page.getByRole('button',{name:'Leggi un suggerimento',exact:true}).waitFor();
  await page.getByRole('button',{name:'Leggi lo svolgimento',exact:true}).waitFor();
  await page.locator('#response input[name=value]').fill('9');
  await page.getByRole('button',{name:'Verifica risposta',exact:true}).click();
  await page.getByRole('heading',{name:'Risposta corretta',exact:true}).waitFor();
  assert.equal(await page.locator('[data-student-save]').count(),0);
  assert.equal(await page.locator('.crumb a[href="#studio"]').count(),1);
  await page.goto(origin+'/#studio/diario/C2/1/5');
  await page.locator('.diary-page').waitFor();
  assert.equal(await page.locator('.crumb a[href="#studio"]').count(),1);
  assert.equal(await page.getByRole('link',{name:'Torna al quaderno',exact:true}).getAttribute('href'),'#studio');
  record('Legacy native practice and diary retain their labels and studio destinations');

  const offlineBook = await context.newPage();
  const bookRequests = [];
  await offlineBook.route('**/api/**', route => {
    bookRequests.push([route.request().method(), new URL(route.request().url()).pathname]);
    return route.fulfill({ status:503, json:{error:'Archivio indisponibile'} });
  });
  await offlineBook.goto(origin + '/manuale.html#u5t11');
  await offlineBook.getByText('Testo e ascolto', {exact:true}).click();
  const oldGuestSettings = await offlineBook.evaluate(() => localStorage.getItem('officina.lettura.ospite.v1'));
  await offlineBook.getByLabel('Contrasto', {exact:true}).selectOption('high');
  await offlineBook.getByText('Scelta applicata per questa pagina.', {exact:true}).waitFor();
  await offlineBook.getByRole('button', {name:'Leggi la trascrizione'}).click();
  await offlineBook.locator('[data-transcript] p').first().waitFor();
  assert.match(await offlineBook.locator('[data-transcript]').innerText(), /ventisette centimetri/);
  assert.equal(await offlineBook.evaluate(() => localStorage.getItem('officina.lettura.ospite.v1')), oldGuestSettings);
  assert.deepEqual(bookRequests, [['GET', '/api/state']]);
  await offlineBook.close();
  record('Authorized book keeps temporary contrast and its math transcript while the state endpoint is unavailable');

  const bookContext = await browser.newContext({viewport:{width:390,height:844},reducedMotion:'reduce'});
  const book = await bookContext.newPage();
  book.on('pageerror', e => errors.push(e.message));
  await book.goto(origin + '/manuale.html#u5t11');
  await book.getByRole('heading',{name:'Questo capitolo richiede l’accesso al percorso'}).waitFor();
  assert.equal(await book.locator('.book-prose').count(),0);
  assert.equal((await bookContext.request.post(origin+'/api/demo',{
    headers:{Origin:origin,'X-Astra-Request':'1'},data:{}})).status(),200);
  await grantTestAccess(bookContext.request, origin, path.join(scratch,'data'), ['C5']);
  await book.reload();
  await book.getByText('Testo e ascolto', {exact:true}).click();
  await book.getByRole('button', {name:'Leggi la trascrizione'}).click();
  const paragraph = book.locator('[data-transcript] p').first();
  await paragraph.waitFor();
  assert.match(await paragraph.innerText(), /Su un banco ottico poni un oggetto/);
  assert.match(await paragraph.innerText(), /lente convergente di focale/);
  const narration = await book.locator('[data-transcript]').innerText();
  for (const phrase of ['ventisette centimetri','dieci centimetri','centimetri alla meno uno',
    'circa quindici virgola nove centimetri','diciassette per sedici']) assert.ok(narration.includes(phrase), phrase);
  assert.doesNotMatch(narration, /asintoticamente|c normale m normale/);
  await book.getByText('Testo e ascolto', {exact:true}).click();
  await book.getByRole('button', {name:'Un passaggio alla volta'}).click();
  assert.equal(await book.locator('.book-prose .copy > :visible').count(),1);
  await book.getByRole('button', {name:'Mostra tutto'}).click();
  await book.getByRole('link', {name:'Simulazione · Banco ottico'}).click();
  await book.locator('[data-predict] input').first().waitFor();
  await book.locator('[data-predict] input').first().check();
  await book.locator('[data-predict] button').click();
  await book.locator('[data-phase="2"]').click();
  assert.equal(await book.locator('#bp-p').inputValue(), '27');
  assert.equal(await book.locator('#bp-f').inputValue(), '10');
  assert.match(await book.locator('[data-readings]').innerText(), /15,88 cm/);
  await book.getByRole('link', {name:'Torna alla pagina del manuale'}).first().click();
  await book.locator('.book-check').waitFor();
  assert.equal(new URL(book.url()).hash, '#u5t11');
  await bookContext.close();
  record('Book prose and inline formulas share native reading tools; p. 176 opens its authenticated optical case and returns');

  assert.deepEqual(errors,[]);
  await writeFile(path.join(output,'student-browser-receipt.json'),JSON.stringify({status:'PASS',results,pageErrors:errors,browser:browser.version(),viewports:[1280,390,320],visualChecks,synthetic:true,limitations:['No human acceptance','No physical device test','No external notebook integration','No full corpus certification']},null,2)+'\n');
} catch (error) {
  if (page) {
    await page.screenshot({path:path.join(output,'student-failure.png'),fullPage:true}).catch(()=>{});
    await writeFile(path.join(output,'student-failure.txt'),page.url()+'\n'+await page.locator('body').innerText()).catch(()=>{});
  }
  await writeFile(path.join(output,'student-browser-receipt.json'),JSON.stringify({status:'FAILED',results,error:String(error),pageErrors:errors},null,2)+'\n');
  throw error;
} finally {
  await browser?.close(); app.kill('SIGTERM');
  await rm(path.join(scratch,'data'),{recursive:true,force:true});
  console.log('Evidence directory:',output);
}
