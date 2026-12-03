// Uso con due checkout puliti, dipendenze del package installate e Chrome disponibile.
// node ripeti.mjs /percorso/base/officina-di-fisica /percorso/merge/officina-di-fisica > ricevuta.json
// PYTHON e ASTRA_CHROME possono indicare gli eseguibili. PACKAGE_PLAYWRIGHT permette di riusare le dipendenze locali.
import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { createInterface } from 'node:readline';
import { setTimeout as sleep } from 'node:timers/promises';

const full = [0,1,2,3,4,5,6];
const groups = [[0,1,2],[3,4],[5,6]];
const savedText = 'Preferenza salvata nel quaderno.';
const courseDelay = 160;
const minimumObservation = 100;
const pause = () => Promise.withResolvers();

function saved(page) {
  return page.locator('.reader .lettore-opzioni').getByText(savedText, {exact:true}).waitFor({state:'attached'});
}
async function persisted(page, url) {
  const response = await page.request.get(url + 'api/v1/me/reading-preferences');
  assert.equal(response.status(), 200);
  return (await response.json()).pace;
}
function target(page, course) {
  return page.waitForFunction(course => {
    const pane = document.querySelector('.reader');
    const crumb = document.querySelector('.crumb a[href^="#corso/"]');
    return !document.querySelector('main')?.hasAttribute('aria-busy') && crumb?.hash.split('/')[1] === course &&
      pane?.querySelector('.meta')?.textContent.endsWith(' · C1-E018') && Boolean(pane.querySelector('[name=pace]'));
  }, course);
}
function paneState(page) {
  return page.evaluate(() => {
    const reader = document.querySelector('.reader');
    const pace = reader.querySelector('[name=pace]');
    return {
      materiale:reader.querySelector('.meta').textContent.split(' · ').at(-1),
      contesto:document.querySelector('.crumb a[href^="#corso/"]').hash,
      pannello:pace.getAttribute('aria-labelledby'),
      ariaBusy:document.querySelector('main').hasAttribute('aria-busy'),
      scelta:pace.value,
      blocchi:[...reader.querySelector('#testo-dei-passaggi').children].flatMap((node,i) => node.hidden ? [] : [i]),
    };
  });
}
async function countShown(page, count) {
  await page.waitForFunction(count => [...(document.querySelector('#testo-dei-passaggi')?.children || [])]
    .filter(node=>!node.hidden).length === count, count);
}
async function verify(packageDirectory) {
  const pkg = path.resolve(packageDirectory);
  const require = createRequire(path.join(process.env.PACKAGE_PLAYWRIGHT || pkg, 'package.json'));
  const { chromium } = require('playwright');
  const src = await readFile(path.join(pkg, 'tests/browser.mjs'), 'utf8');
  const first = src.indexOf('async function visit('), end = src.indexOf('async function signedAreasFlow(');
  assert.ok(first >= 0 && end > first);
  const helpers = src.slice(first,end);
  const scratch = await mkdtemp(path.join(tmpdir(), 'cric-ci-lettura-'));
  const server = spawn(process.env.PYTHON || 'python3', ['app.py', 'serve', '--port', '0'], {
    cwd:pkg, env:{...process.env,ASTRA_DATA:scratch,ASTRA_HOSTED:'0',PYTHONDONTWRITEBYTECODE:'1'},
    stdio:['ignore','pipe','inherit'],
  });
  const exit = once(server,'exit');
  let browser;
  try {
    const [opening] = await Promise.race([
      once(createInterface({input:server.stdout}), 'line'),
      exit.then(()=>{throw Error('Il server è terminato prima di aprire la porta.');}),
    ]);
    const url = opening.match(/http:\/\/127\.0\.0\.1:\d+\//)?.[0];
    assert.ok(url);
    const module = "import assert from 'node:assert/strict'; const screen=async()=>{}; const url=" +
      JSON.stringify(url) + ";\n" + helpers + "\nexport { guidedReading, visit };";
    const { guidedReading, visit } = await import('data:text/javascript;base64,' + Buffer.from(module).toString('base64'));
    browser = await chromium.launch(process.env.ASTRA_CHROME ? {executablePath:process.env.ASTRA_CHROME} : {channel:'chrome'});
    const tablet = {viewport:{width:810,height:1080},hasTouch:true};
    async function demo() {
      const context = await browser.newContext(tablet);
      const page = await context.newPage();
      page.setDefaultTimeout(10000);
      await visit(page,'studio','#demo');
      await page.locator('#demo').click();
      await page.locator('#logout').waitFor();
      return {context,page};
    }
    const report = {
      sha:execFileSync('git',['-C',pkg,'rev-parse','HEAD'],{encoding:'utf8'}).trim(),
      chrome:browser.version(), playwright:require('playwright/package.json').version,
      sha256FunzioniOriginali:createHash('sha256').update(helpers).digest('hex'),
    };
    for (const mode of ['ordinario-1','ordinario-2','ritardo','attesa']) {
      const {context,page} = await demo();
      const committed = pause(), release = pause(), delivered = pause();
      try {
        await guidedReading(page,'C6-AE01','C6',[[0,1,2],[3,4],[5,6,7]]);
        await guidedReading(page,'C4-E018','C4',[[0],[1,2]]);
        if (mode.startsWith('ordinario')) {
          const c1 = await guidedReading(page,'C1-E018','C1',groups);
          const c6 = await guidedReading(page,'C1-E018','C6',groups);
          assert.equal(c1,c6);
          await target(page,'C6');
          await saved(page);
          assert.deepEqual((await paneState(page)).blocchi,full);
          assert.equal(await persisted(page,url),'continuous');
          report.sequenzeOrdinarieConcluse = (report.sequenzeOrdinarieConcluse || 0) + 1;
          continue;
        }
        // La risposta genuina del POST viene consegnata solo dopo il segnale di rilascio.
        await saved(page);
        let armed = true;
        await page.route('**/api/v1/me/reading-preferences', async route => {
          const req = route.request();
          if (!armed || req.method() !== 'POST' || req.postDataJSON().pace !== 'continuous') return route.continue();
          armed = false;
          const response = await route.fetch();
          assert.equal(response.status(),200);
          assert.equal((await response.json()).pace,'continuous');
          committed.resolve(performance.now());
          await release.promise;
          await route.fulfill({response});
          delivered.resolve(performance.now());
        });
        // Durante questa risposta reale C1 conserva il proprio pannello visibile, come su una connessione più lenta.
        await page.route('**/api/course/C6',async route=>{
          const response = await route.fetch();
          await sleep(courseDelay);
          await route.fulfill({response});
        });
        const original = await guidedReading(page,'C1-E018','C1',groups);
        const commitTime = await committed.promise;
        const origin = await paneState(page);
        const serverChoice = await persisted(page,url);
        assert.equal(serverChoice,'continuous');
        if (mode === 'attesa') {
          const originSaved = saved(page);
          const returnedTooEarly = await Promise.race([originSaved.then(()=>true),sleep(minimumObservation).then(()=>false)]);
          assert.equal(returnedTooEarly,false);
          release.resolve();
          await originSaved;
          const received = performance.now();
          assert.equal(await guidedReading(page,'C1-E018','C6',groups),original);
          await target(page,'C6');
          await saved(page);
          const dest = await paneState(page);
          assert.deepEqual(dest.blocchi,full);
          report.attesaSulPannelloC1 = {ricevutaDopoCommitMs:Math.round(received-commitTime),
            contestoPoiVerificato:dest.contesto,blocchiFinali:dest.blocchi,
            contenutoC1UgualeAC6:true,server:await persisted(page,url)};
          continue;
        }
        // L'asserzione originale viene eseguita dentro guidedReading, incluso il suo visit().
        const attempt = guidedReading(page,'C1-E018','C6',groups).then(
          ()=>({completato:true}), error=>({codice:error.code,attuale:error.actual,atteso:error.expected}));
        await target(page,'C6');
        await countShown(page,3);
        const before = await paneState(page);
        const firstObservation = performance.now();
        const failure = await Promise.race([attempt,sleep(1000).then(()=>null)]);
        assert.deepEqual(failure,{codice:'ERR_ASSERTION',attuale:groups[0],atteso:full});
        await sleep(minimumObservation);
        assert.deepEqual((await paneState(page)).blocchi,groups[0]);
        const lastObservation = performance.now();
        release.resolve();
        const delivery = await delivered.promise;
        await countShown(page,7);
        const after = await paneState(page);
        const converged = performance.now();
        assert.equal(before.contesto,'#corso/C6/parti');
        assert.equal(before.ariaBusy,false);
        assert.notEqual(origin.pannello,before.pannello);
        assert.equal(before.pannello,after.pannello);
        assert.deepEqual(after.blocchi,full);
        report.rispostaRitardata = {
          c1:origin,c6Prima:before,c6Dopo:after,serverPrimaESubitoDopo:[serverChoice,await persisted(page,url)],
          asserzione:failure,msDalCommit:{primaOsservazioneC6:Math.round(firstObservation-commitTime),
            ultimaOsservazioneTreBlocchi:Math.round(lastObservation-commitTime),
            ricevutaConsegnata:Math.round(delivery-commitTime),osservatiSetteBlocchi:Math.round(converged-commitTime)},
        };
      } finally { release.resolve(); await context.close(); }
    }
    const {context,page} = await demo();
    try {
      await page.goto(url+'#materiale/C1-E018/C1');
      await target(page,'C1');
      await page.locator('.lettura-inizia').click();
      await saved(page);
      assert.equal(await persisted(page,url),'steps');
      const other = await browser.newContext({...tablet,storageState:await context.storageState()});
      try {
        const second = await other.newPage();
        await second.goto(url+'#materiale/C1-E018/C6');
        await target(second,'C6');
        const steps = await paneState(second);
        assert.deepEqual(steps.blocchi,groups[0]);
        await second.locator('.lettura-tutto').click();
        await saved(second);
        await second.reload();
        await target(second,'C6');
        const continuous = await paneState(second);
        assert.deepEqual(continuous.blocchi,full);
        report.secondoContestoAutorizzato = {sceltaConfermata:'steps',prima:steps.blocchi,
          dopoMostraTuttoConfermatoERicarica:continuous.blocchi,server:await persisted(second,url)};
      } finally { await other.close(); }
    } finally { await context.close(); }
    return report;
  } finally { await browser?.close(); server.kill(); await exit; await rm(scratch,{recursive:true,force:true}); }
}
const packages = process.argv.slice(2);
if (!packages.length) throw Error('Indicare almeno un checkout di officina-di-fisica.');
const dati = [];
for (const directory of packages) dati.push(await verify(directory));
const receipt = {rilevataUTC:new Date().toISOString(),ambiente:'Chrome desktop locale, viewport tablet 810 × 1080 con touch, archivio temporaneo separato per SHA.',
  metodo:'Funzioni visit, noOverflow e guidedReading lette dal checkout. Le prove con ritardo trattengono la risposta genuina del POST e ritardano la risposta genuina di GET corso C6 di 160 ms. Le durate sono del laboratorio locale.',
  dati};
console.log(JSON.stringify(receipt,null,2));
