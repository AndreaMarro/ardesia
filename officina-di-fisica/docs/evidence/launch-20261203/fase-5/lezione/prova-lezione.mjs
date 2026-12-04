// node prova-lezione.mjs CARTELLA_PROVE CHECKOUT/officina-di-fisica [CHECKOUT_CON_PLAYWRIGHT]
// Two named synthetic accounts. Only the course grant is seeded; all work goes
// through the real browser and locally served Core. No external delivery occurs.
import assert from 'node:assert/strict';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { spawn, execFileSync } from 'node:child_process';
import { once } from 'node:events';
import { mkdtemp, mkdir, writeFile, rm } from 'node:fs/promises';

const pkg = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [outArg, appArg = pkg, depsArg = appArg] = process.argv.slice(2);
const app = path.resolve(appArg);
const evidence = outArg ? path.resolve(outArg) : await mkdtemp(path.join(os.tmpdir(), 'cric-case-result-'));
const { chromium, webkit } = createRequire(path.resolve(depsArg, 'package.json'))('playwright');
const data = await mkdtemp(path.join(os.tmpdir(), 'cric-case-lesson-'));
const env = { PATH: process.env.PATH, PYTHONDONTWRITEBYTECODE: '1', ASTRA_DATA: data, ASTRA_HOSTED: '0' };
const git = (...args) => execFileSync('git', args, { cwd: app, encoding: 'utf8' }).trim();
const grant = (email, course, active = true) =>
  execFileSync(
    'python3',
    [
      '-c',
      `
import sys
from server.store import connect
with connect() as db:
    uid = db.execute('SELECT id FROM users WHERE email=?', (sys.argv[1],)).fetchone()[0]
    if sys.argv[3] == 'yes':
        db.execute("INSERT OR IGNORE INTO access VALUES(?, ?, 'verifica')", (uid, sys.argv[2]))
    else:
        db.execute("DELETE FROM access WHERE user=? AND course=?", (uid, sys.argv[2]))
`,
      email,
      course,
      active ? 'yes' : 'no',
    ],
    { cwd: app, env },
  );
const receiptPath = '/api/v1/resource-cases/deliveries';
const privateWord = 'taccuino-riservato';
const instruction = 'Confronta i due casi in acqua. Spiega perché emerge una parte diversa.';
const nativeBench = 'SIM-C2-L004-03';
const report = {
  utc: new Date().toISOString(),
  sha: git('rev-parse', 'HEAD'),
  tree: git('rev-parse', 'HEAD^{tree}'),
  checkoutClean: !git('status', '--porcelain', '--untracked-files=normal'),
  os: [os.platform(), os.release(), os.arch()],
  humanParticipants: 0,
  sessions: [],
};
const start = `from server.store import initialize
from multidiscipline.web import Handler
from http.server import ThreadingHTTPServer
initialize()
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
print(server.server_port,flush=True)
server.serve_forever()`;
await mkdir(evidence, { recursive: true });
const server = spawn('python3', ['-uc', start], { cwd: app, env, stdio: ['ignore', 'pipe', 'inherit'] });
let browser;
let activePage;

async function retryOnLimitedDevice(browser, owner, student, collectionUrl, mode) {
  const context = await browser.newContext({ storageState: await owner.context.storageState() });
  await context.addInitScript((mode) => {
    if (mode === 'digest') Object.defineProperty(crypto, 'subtle', { value: undefined });
    else {
      const native = Storage.prototype.setItem;
      Storage.prototype.setItem = function (key, value) {
        if (this === sessionStorage) throw new DOMException('Archivio non scrivibile', 'QuotaExceededError');
        return native.call(this, key, value);
      };
    }
  }, mode);
  const page = await context.newPage(),
    ownInstruction = instruction + ' ' + mode;
  await page.goto(collectionUrl);
  const form = page.locator('[data-deliver]');
  async function fill() {
    await form.locator('[name=recipient]').fill(student.email);
    await form.locator('[name=instruction]').fill(ownInstruction);
  }
  const endpoint = '**/api/v1/resource-cases/collections/*/deliver';
  const requests = [];
  page.on('request', (req) => {
    if (req.url().endsWith('/deliver')) requests.push(req.postDataJSON().requestId);
  });
  let firstReceipt;
  await page.route(
    endpoint,
    async (route) => {
      const response = await route.fetch();
      assert.equal(response.status(), 200);
      firstReceipt = await response.json();
      await route.abort('failed');
    },
    { times: 1 },
  );
  await fill();
  await form.getByRole('button').click();
  await form.getByRole('button', { name: 'Riprova consegna' }).waitFor();
  await page.reload();
  await fill();
  await form.getByRole('button').click();
  const explicitSend = form.getByRole('button', { name: 'Assegna una nuova copia' });
  await explicitSend.waitFor();
  assert.equal(requests.length, 1);
  const inbox = async () => {
    const response = await student.context.request.get(new URL(receiptPath, collectionUrl).href);
    return (await response.json()).received.filter((entry) => entry.instruction === ownInstruction);
  };
  assert.deepEqual(
    (await inbox()).map((entry) => entry.id),
    [firstReceipt.id],
  );
  await explicitSend.click();
  await form.getByText(/Consegna registrata nel Core/).waitFor();
  const fresh = await inbox();
  assert.equal(new Set(fresh.map((entry) => entry.id)).size, 2);
  assert.equal(new Set(requests).size, 2);
  await context.close();
  return {
    device: mode,
    postBeforeExplicitNewIntent: 1,
    activeBeforeExplicitNewIntent: 1,
    distinctAfterExplicitNewIntent: 2,
  };
}

async function run(base, which, engine) {
  browser = await engine.launch(
    which === 'chromium'
      ? { args: ['--enable-unsafe-swiftshader'], executablePath: process.env.ASTRA_CHROME }
      : {},
  );
  const session = { browser: which, version: browser.version(), actions: [], sources: [] };
  report.sessions.push(session);
  const tick = performance.now();
  const mark = (gesture) => session.actions.push({ gesture, ms: Math.round(performance.now() - tick) });
  async function account(role, width) {
    const context = await browser.newContext({ viewport: { width, height: 790 }, reducedMotion: 'reduce' });
    context.setDefaultTimeout(30000);
    const email = `${which}.${role}@lezione.invalid`;
    const registered = await context.request.post(base + '/api/register', {
      data: { email, password: 'solo-archivio-sintetico' },
      headers: { 'X-Astra-Request': '1' },
    });
    assert.equal(registered.status(), 200, await registered.text());
    grant(email, 'C2');
    const page = await context.newPage();
    page.on('pageerror', (err) => {
      session.jsErrors ??= [];
      session.jsErrors.push(err.message);
    });
    return { context, page, email };
  }
  async function click(locator, label) {
    await locator.click();
    mark(label);
  }
  async function open(locator, label) {
    await click(locator, label);
    await activePage.locator('.bench-room [data-case-link]').waitFor();
  }
  async function snapshot(page, density) {
    await page.locator('.bench-room [data-case-link]').waitFor();
    const controls = page.locator('[data-controls]');
    const result = {
      x: Number(await controls.locator('[name=x]').inputValue()),
      volume: Number(await controls.locator('[name=volume]').inputValue()),
      readings: await page.locator('[data-readings]').innerText(),
      view: await page.locator('[data-view][aria-pressed=true]').getAttribute('data-view'),
      viewport: await page.evaluate(() => [innerWidth, document.documentElement.scrollWidth]),
      hash: new URL(page.url()).hash.split('?')[0],
    };
    assert.equal(result.x, density);
    assert.equal(result.volume, 450);
    for (const [label, expected] of [
      ['Volume immerso', density * 0.45],
      ['Volume emerso', 450 - density * 0.45],
      ['Densità dell’acqua', 1000],
    ])
      assert.match(result.readings, new RegExp(label + '\\s*' + expected + '\\s*(cm³|kg/m³)'));
    return result;
  }
  async function save(page, density) {
    const form = page.locator('[data-save-case]');
    if (!(await form.isVisible()))
      await click(page.locator('.resource-toolbar details > summary'), 'Apri Salva nel quaderno');
    await form.locator('[name=title]').fill(`${privateWord} ${density}`);
    mark(`Nome privato del caso ${density}`);
    await form.locator('[name=note]').fill(`Nota ${privateWord} ${density}`);
    mark('Registra la nota privata');
    const response = page.waitForResponse(
      (r) => r.url().endsWith('/api/v1/resource-cases/cases') && r.request().method() === 'POST',
    );
    await click(form.getByRole('button'), 'Salva i controlli reali');
    const wrote = await response;
    assert.equal(wrote.status(), 200, await wrote.text());
    const { id, case: payload } = await wrote.json();
    assert.deepEqual(payload.parameters, { x: density, volume: 450 });
    assert.equal(payload.time, 0);
    await page.locator(`[data-save-status] a[href="#caso/${id}"]`).waitFor();
    return { id, case: payload };
  }
  const owner = await account('tutor', 1024),
    student = await account('studente', 320);
  const t = owner.page,
    s = student.page;
  activePage = t;
  await t.goto(base + '/#materiale/C2-E007/C2');
  await t.locator('.reader h1').waitFor();
  mark('Apri E007 v1');
  if (which === 'chromium') {
    await t.locator('.reader .math').last().locator('.katex').waitFor();
    await t.evaluate(async () => {
      await Promise.all([document.fonts.load('16px KaTeX_Main', '36090'), document.fonts.ready]);
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    });
    await t.pdf({
      path: path.join(evidence, 'E007-v1-originale.pdf'),
      format: 'A4',
      preferCSSPageSize: true,
      tagged: true,
    });
  }
  await click(t.locator('.mast-search'), 'Cerca un altro esempio');
  await t.locator('#search-term').fill('C2-E008');
  mark('Digita C2-E008');
  await t.locator('#search-term').press('Enter');
  mark('Invia ricerca');
  await click(t.locator('a[href^="#materiale/C2-E008"]').first(), 'Apri E008');
  await open(
    t.getByRole('link', { name: 'Apri il banco di galleggiamento' }),
    'Apri il banco direttamente dall’esempio',
  );
  session.actionsAfterExampleSearch = 2;
  session.firstCase = await snapshot(t, 800);
  await t.locator('.bench-stage').screenshot({ path: path.join(evidence, which + '-tutor-800-vista.png') });
  const existing = await save(t, 800);
  const density = t.locator('[data-controls] [name=x]');
  if (!(await density.isVisible())) await click(t.locator('[data-controls] summary'), 'Apri i parametri');
  await density.press('ArrowRight');
  mark('Porta la densità a 850');
  await density.press('ArrowRight');
  mark('Porta la densità a 900');
  await click(t.locator('[data-view=diagram]'), 'Scegli tavola 2D');
  await t.locator('[data-drawing] svg:visible').first().waitFor();
  session.newCase = await snapshot(t, 900);
  assert.equal(session.newCase.view, 'diagram');
  await t.locator('.bench-stage').screenshot({ path: path.join(evidence, which + '-tutor-900-tavola.png') });
  await t.locator('[data-readings]').screenshot({ path: path.join(evidence, which + '-tutor-900.png') });
  const current = await save(t, 900);
  session.versionedCases = {previous:existing.case, current:current.case};
  assert.notEqual(current.id, existing.id);
  assert.equal(current.case.view, session.newCase.view);
  await click(t.locator('[data-case-link]'), 'Mostra il collegamento al caso');
  const url = await t.locator('[data-case-link-result] input').inputValue();
  const encoded = new URL(url).hash.split('/')[2];
  const publicValues = JSON.parse(Buffer.from(encoded, 'base64url').toString());
  assert.equal(JSON.stringify(publicValues).includes(privateWord), false);
  session.canonicalLinkFields = Object.keys(publicValues).sort();
  await click(t.getByRole('link', { name: 'Torna al materiale' }), 'Ritorna al materiale E008');
  await t.locator('.reader h1').waitFor();
  assert.match(t.url(), /#materiale\/C2-E008\/C2/);
  await open(
    t.locator('[data-resource-study]').getByRole('link', { name: 'Torna al caso' }),
    'Riapri il caso appena lasciato',
  );
  session.backToCase = await snapshot(t, 900);
  await click(t.locator('footer').getByRole('link', { name: 'Le mie raccolte' }), 'Apri le raccolte');
  await t.locator('[data-saved-search]').fill('800');
  mark('Cerca 800 nei casi salvati');
  await open(t.locator('[data-saved-results] a'), 'Riapri il caso precedente dal risultato');
  session.actionsAfterSavedSearch = 1;
  session.oldCase = await snapshot(t, 800);
  await t.reload();
  mark('Ricarica il caso precedente');
  session.oldCaseAfterReload = await snapshot(t, 800);
  await click(t.locator('footer').getByRole('link', { name: 'Le mie raccolte' }), 'Torna alle raccolte');
  const form = t.locator('[data-new-collection]');
  await form.locator('[name=title]').fill('Selezione ' + privateWord);
  mark('Nomina la raccolta privata');
  await form.locator('[name=note]').fill('Promemoria ' + privateWord);
  mark('Annota il promemoria privato');
  await click(form.getByRole('button'), 'Crea la raccolta');
  for (const item of [current, existing]) {
    await t.locator('[data-add-case]').selectOption(item.id);
    mark('Seleziona il caso ' + item.case.parameters.x);
    await click(t.locator('[data-add-button]'), 'Aggiungi alla raccolta');
  }
  await click(t.locator('[data-collection-edit] button.solid'), 'Salva l’ordine 900 poi 800');
  await t.getByText('Raccolta salvata.', { exact: true }).waitFor();
  const deliver = t.locator('[data-deliver]');
  await deliver.locator('[name=recipient]').fill(student.email);
  mark('Indica lo studente autorizzato');
  await deliver.locator('[name=instruction]').fill(instruction);
  mark('Scrivi la consegna');
  const deliveryPost = '**/api/v1/resource-cases/collections/*/deliver';
  let firstReceipt, firstRequest;
  await t.route(deliveryPost, async (route) => {
    firstRequest = route.request().postDataJSON();
    const response = await route.fetch();
    if (response.status() === 200) firstReceipt = await response.json();
    else {
      await route.fulfill({ response });
      return;
    }
    await route.abort('failed');
  });
  await click(deliver.getByRole('button'), 'Consegna: la risposta si perde dopo la scrittura autentica');
  const retry = deliver.getByRole('button', { name: 'Riprova consegna' });
  await retry.waitFor();
  assert.ok(firstReceipt);
  await t.unroute(deliveryPost);
  await t.reload();
  mark('Ricarica prima di ricevere conferma');
  await t.getByText('Una conferma è rimasta in sospeso.', { exact: false }).waitFor();
  const stored = await t.evaluate(() => JSON.stringify(sessionStorage));
  assert.equal(
    stored.includes(student.email) || stored.includes(instruction) || stored.includes(privateWord),
    false,
  );
  await deliver.locator('[name=recipient]').fill(student.email);
  mark('Reinserisci lo stesso destinatario');
  await deliver.locator('[name=instruction]').fill(instruction);
  mark('Reinserisci la stessa istruzione');
  const repeated = t.waitForResponse((r) => r.url().endsWith('/deliver') && r.request().method() === 'POST');
  await click(deliver.getByRole('button'), 'Riprova il medesimo comando');
  const secondResponse = await repeated;
  assert.deepEqual(secondResponse.request().postDataJSON(), firstRequest);
  const secondReceipt = await secondResponse.json();
  assert.equal(secondReceipt.id, firstReceipt.id);
  await t.getByText(/Consegna registrata nel Core/).waitFor();
  assert.equal(await t.locator('[data-sent-deliveries] li').count(), 1);
  session.retry = {
    receipt: {id:secondReceipt.id, revision:secondReceipt.revision, revoked:secondReceipt.revoked},
    method:
      'POST autentico completato, prima risposta scartata dal trasporto, ricaricamento prima del nuovo invio',
    sameRequestId: true,
    sameDelivery: secondReceipt.id === firstReceipt.id,
    visibleSentReceipts: 1,
    revision: secondReceipt.revision,
  };
  activePage = s;
  await s.goto(base + '/#raccolte');
  mark('Seconda sessione: apri le tue raccolte');
  await click(s.getByRole('link', { name: instruction }), 'Apri l’istruzione ricevuta');
  await s.getByRole('link', { name: 'Apri il caso 1' }).waitFor();
  assert.equal((await s.locator('main').innerText()).includes(privateWord), false);
  const delivered = await (
    await student.context.request.get(base + receiptPath + '/' + firstReceipt.id)
  ).json();
  assert.equal(JSON.stringify(delivered).includes(privateWord), false);
  assert.deepEqual(
    delivered.cases.map((item) => item.case.parameters.x),
    [900, 800],
  );
  session.shared = {
    fields: Object.keys(delivered).sort(),
    caseFields: Object.keys(delivered.cases[0]).sort(),
    instruction: delivered.instruction,
    nativeValuesCopied: 0,
    privateTitlesOrNotesInAPI: false,
  };
  for (const [index, density] of [900, 800].entries()) {
    await open(
      s.getByRole('link', { name: 'Apri il caso ' + (index + 1) }),
      'Apri il caso assegnato ' + density,
    );
    assert.ok((await s.locator('.resource-toolbar').innerText()).includes(instruction));
    assert.equal((await s.locator('main').innerText()).includes(privateWord), false);
    const before = await snapshot(s, density);
    await s.reload();
    mark('Ricarica il caso assegnato ' + density);
    const after = await snapshot(s, density);
    assert.deepEqual(before, after);
    assert.equal(before.view, density === 900 ? current.case.view : existing.case.view);
    await s
      .locator('[data-readings]')
      .screenshot({ path: path.join(evidence, which + '-studente-' + density + '.png') });
    await s
      .locator('.bench-stage')
      .screenshot({ path: path.join(evidence, which + '-studente-' + density + '-vista.png') });
    await s
      .locator('.resource-toolbar')
      .screenshot({ path: path.join(evidence, which + '-istruzione-' + density + '.png') });
    assert.deepEqual(before.viewport, [320, 320]);
    if (which === 'chromium')
      await s.pdf({
        path: path.join(evidence, 'Caso-' + density + '-originale.pdf'),
        format: 'A4',
        preferCSSPageSize: true,
        tagged: true,
      });
    session.sources.push({ before, after });
    await click(s.getByRole('link', { name: 'Lezione associata' }), 'Apri la lezione associata');
    await s.locator('.reader h1').waitFor();
    assert.ok(s.url().includes('consegna=assegnazione'));
    await open(
      s.locator('[data-resource-study]').getByRole('link', { name: 'Torna al caso' }),
      'Ritorna con la tua ricevuta',
    );
    await snapshot(s, density);
    await click(
      s.locator('footer').getByRole('link', { name: 'Torna alla raccolta' }),
      'Ritorna alla raccolta',
    );
  }
  const foreign = await owner.context.request.get(base + receiptPath + '/' + firstReceipt.id);
  assert.equal(foreign.status(), 404);
  grant(student.email, 'C2', false);
  const revoked = await student.context.request.get(base + receiptPath + '/' + firstReceipt.id);
  assert.equal(revoked.status(), 403);
  await s.reload();
  mark('Ricarica dopo revoca del diritto sul corso');
  await s
    .getByText(/accesso|Accesso|diritto|disponibile|Disponibile/)
    .first()
    .waitFor();
  assert.equal(await s.locator('.resource-collection-cases a').count(), 0);
  assert.equal((await s.locator('main').innerText()).includes(instruction), false);
  grant(student.email, 'C2');
  await s.goto(base + '/#assegnazione/' + firstReceipt.id);
  await s.reload();
  await s.getByRole('link', { name: 'Apri il caso 1' }).waitFor();
  await click(t.locator('[data-sent-deliveries] [data-revoke]'), 'Il tutor revoca la consegna nominativa');
  await t.getByText('Consegna revocata.', { exact: true }).waitFor();
  const withdrawn = await student.context.request.get(base + receiptPath + '/' + firstReceipt.id);
  assert.equal(withdrawn.status(), 404);
  session.access = {
    foreign: foreign.status(),
    courseRevoked: revoked.status(),
    deliveryWithdrawn: withdrawn.status(),
  };
  await deliver.locator('[name=recipient]').fill(student.email);
  mark('Avvia una nuova consegna intenzionale dopo l’ACK');
  await deliver.locator('[name=instruction]').fill(instruction);
  const fresh = t.waitForResponse((r) => r.url().endsWith('/deliver') && r.request().method() === 'POST');
  await click(deliver.getByRole('button'), 'Assegna di nuovo la stessa istruzione');
  const confirmation = await fresh;
  assert.notEqual(confirmation.request().postDataJSON().requestId, firstRequest.requestId);
  assert.notEqual((await confirmation.json()).id, firstReceipt.id);
  assert.equal((await (await student.context.request.get(base + receiptPath)).json()).received.length, 1);
  session.retry.newIntentAfterAcknowledgement = true;
  session.limitedDevices = [];
  for (const mode of ['storage', 'digest'])
    session.limitedDevices.push(await retryOnLimitedDevice(browser, owner, student, t.url(), mode));
  assert.deepEqual(session.jsErrors || [], []);
  session.ms = Math.round(performance.now() - tick);
  await browser.close();
  browser = null;
  activePage = null;
}
try {
  const [port] = await once(server.stdout, 'data');
  const base = 'http://127.0.0.1:' + String(port).trim();
  for (const [which, engine] of Object.entries({ chromium, webkit })) await run(base, which, engine);
  report.status = 'PASS';
  console.log('Galleggiamento, quaderno, consegna nominativa e ritorno verificati su Chromium e WebKit.');
} catch (error) {
  report.error = error.stack;
  if (activePage) {
    report.lastPage = {
      hash: new URL(activePage.url()).hash,
      main: await activePage
        .locator('main')
        .innerText()
        .catch(() => ''),
    };
  }
  throw error;
} finally {
  await writeFile(path.join(evidence, 'lezione.json'), JSON.stringify(report, null, 2) + '\n');
  await browser?.close();
  server.kill();
  await rm(data, { recursive: true, force: true });
  if (!outArg && report.status === 'PASS') await rm(evidence, { recursive: true, force: true });
}
