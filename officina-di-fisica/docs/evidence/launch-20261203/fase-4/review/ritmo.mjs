// node ritmo.mjs /checkout/officina-di-fisica /cartella-ricevute baseline|gate
// Per riusare Playwright da un altro checkout di pari versione: PACKAGE_PLAYWRIGHT=/.../officina-di-fisica
import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { once } from 'node:events';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { createInterface } from 'node:readline';
import { setTimeout as delay } from 'node:timers/promises';

const [dir, dest, mode] = process.argv.slice(2);
assert.ok(
  dir && dest && ['baseline', 'gate'].includes(mode),
  'Specificare package, destinazione e baseline|gate.',
);
const pkg = path.resolve(dir), out = path.resolve(dest);
const require = createRequire(
  path.join(path.resolve(process.env.PACKAGE_PLAYWRIGHT || dir), 'package.json'),
);
const pw = require('playwright');
const git = (...args) => execFileSync('git', args, { cwd: pkg, encoding: 'utf8' }).trim();
const python = process.env.PYTHON || 'python3';
const prefs = '/api/v1/me/reading-preferences', item = '/api/item/C1-E018';
const full = [0, 1, 2, 3, 4, 5, 6], first = [0, 1, 2], second = [3, 4];
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const sha256 = (bytes) => createHash('sha256').update(bytes).digest('hex');
const pathIs = (url, name) => new URL(url).pathname === name;
const requestWrite = (req) => pathIs(req.url(), prefs) && req.method() === 'POST';
const shots = ['continua', 'scelta-in-c6'];
const scenarios = [
  'continua',
  'continua-prima-del-commit',
  'scelta-in-c6',
  'passaggi-da-c6',
  'rifiutata',
  'scaduta',
  'sostituita',
  'revocata',
  'revocata-dopo-montaggio',
];
const only = process.env.F4_SCENARI?.split(',') || scenarios;
const engines = process.env.F4_BROWSER?.split(',') || ['chromium', 'webkit'];
const entry = process.env.F4_DOCUMENTO || '/';
assert.ok(['/', '/index.html'].includes(entry));
const pause = () => Promise.withResolvers();
function timed(promise, message) {
  let timeout;
  return Promise.race([
    promise,
    new Promise((_, no) => {
      timeout = setTimeout(() => no(Error(message)), 15000);
    }),
  ]).finally(() => clearTimeout(timeout));
}

// Monitor passivo: ancorare la schermata al breadcrumb autentico oltre che all'hash.
// Il campione del DOM montato e il primo frame sono entrambi registrati.
function installWitness() {
  let lastFrame, lastMount;
  const trace = [];
  const read = () => {
    const root = document.querySelector('.reader');
    const blocks = root?.querySelector('#testo-dei-passaggi') ||
      root?.querySelector('.lettura-contenuto .copy');
    const controls = root?.querySelector('.lettura-strumenti');
    const field = root?.querySelector('[name=pace]');
    const scope = document.querySelector('.crumb a[href^="#corso/"]')?.hash?.split('/')[1];
    const focus = document.activeElement;
    const liveStatus = [
      ...document.querySelectorAll('main [role=status], main [role=alert], main [aria-live=polite]'),
    ]
      .filter((el) =>
        el.textContent.trim() && el.getClientRects().length &&
        !el.closest('[hidden], [aria-hidden=true]') &&
        (!el.closest('details:not([open])') || el.closest('summary'))
      )
      .map((el) => el.textContent.trim()).filter((value, i, all) => all.indexOf(value) === i);
    return {
      hash: location.hash,
      corso: scope || null,
      item: root?.querySelector('.meta')?.textContent?.match(/\bC\d+-[A-Z]+\d+\b/)?.[0] || null,
      preferenza: field?.value || null,
      pannello: field?.getAttribute('aria-labelledby') || null,
      blocchi: blocks ? [...blocks.children].flatMap((b, i) => b.hidden ? [] : [i]) : [],
      passo: controls?.querySelector('[role=status]')?.textContent || '',
      messaggio: root?.querySelector('[data-message]')?.textContent || '',
      statiAccessibili: liveStatus,
      focus: {
        tag: focus?.tagName || null,
        id: focus?.id || '',
        classe: focus?.className || '',
        nome: (focus?.getAttribute('aria-label') ||
          (['BUTTON', 'A', 'SUMMARY', 'H1'].includes(focus?.tagName) ? focus.textContent : '') || '')
          .trim().slice(0, 100),
        visibile: Boolean(focus?.getClientRects().length),
      },
      occupato: document.querySelector('main')?.hasAttribute('aria-busy') ?? true,
      titolo: document.querySelector('main h1')?.textContent || '',
    };
  };
  function record(type) {
    const v = read();
    if (!v.item || !v.corso) return;
    const value = JSON.stringify([
      v.hash,
      v.corso,
      v.item,
      v.preferenza,
      v.blocchi,
      v.passo,
      v.messaggio,
      v.statiAccessibili,
      v.occupato,
      v.focus,
    ]);
    if (type === 'frame') {
      if (lastFrame === value) return;
      lastFrame = value;
    } else {
      if (lastMount === value) return;
      lastMount = value;
    }
    if (trace.length < 500) trace.push({ tipo: type, ms: Math.round(performance.now()), ...v });
  }
  new MutationObserver(() => record('dom')).observe(document, {
    subtree: true,
    attributes: true,
    childList: true,
    characterData: true,
  });
  function frame() {
    record('frame');
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
  window.f4Witness = { read, trace };
}

await mkdir(out, { recursive: true });
const scratch = await mkdtemp(path.join(tmpdir(), 'cric-f4-review-'));
const dbFile = path.join(scratch, 'officina.sqlite3');
const env = {
  PATH: process.env.PATH,
  LANG: 'en_US.UTF-8',
  PYTHONDONTWRITEBYTECODE: '1',
  ASTRA_DATA: scratch,
  ASTRA_HOSTED: '0',
  ASTRA_HTTPS: '0',
};
const sql = (statement, ...args) =>
  JSON.parse(
    execFileSync(python, [
      '-c',
      'import json,sqlite3,sys\nwith sqlite3.connect(sys.argv[1]) as db: print(json.dumps(db.execute(sys.argv[2], sys.argv[3:]).fetchall()))',
      dbFile,
      statement,
      ...args,
    ], { env, encoding: 'utf8' }),
  );
const service = spawn(python, ['-Bu', 'app.py', 'serve', '--port', '0'], {
  cwd: pkg,
  env,
  stdio: ['ignore', 'pipe', 'pipe'],
});
let serviceErrors = '';
service.stderr.on('data', (bytes) => {
  serviceErrors = (serviceErrors + bytes).slice(-1800);
});
const exit = once(service, 'exit');
const receipt = {
  sha: git('rev-parse', 'HEAD'),
  tree: git('rev-parse', 'HEAD^{tree}'),
  differenzaLocale: git('status', '--porcelain', '--untracked-files=no', '--', '.').split('\n').filter(
    Boolean,
  ),
  documento: entry,
  avvioUTC: new Date().toISOString(),
  playwright: require('playwright/package.json').version,
  sistema: process.platform,
  protocollo:
    'Archivio SQLite nuovo, HTTP locale e UI autentica. Gli orologi DOM/frame hanno origine nel documento. I tempi delle azioni hanno origine all’inizio di ciascuno scenario. Nessuna persona coinvolta.',
  profili: [],
};
let base;
async function read(page, endpoint) {
  const r = await page.request.get(base + endpoint);
  return { http: r.status(), corpo: await r.json() };
}
async function write(page, endpoint, data) {
  const r = await page.request.post(base + endpoint, { data, headers: { 'X-Astra-Request': '1' } });
  assert.equal(r.status(), 200, endpoint + ' ' + (await r.text()).slice(0, 120));
  return r.json();
}
async function frames(page) {
  await page.evaluate(() =>
    new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)))
  );
}
// Anche una navigazione ad hash può aver già emesso «networkidle» prima della
// consegna. Misuriamo le richieste effettive e due frame successivi al rilascio.
function observeHttp(page) {
  const active = new Set();
  let last = performance.now();
  const local = (req) => new URL(req.url()).pathname.startsWith('/api/');
  page.on('request', (req) => {
    if (local(req)) {
      active.add(req);
      last = performance.now();
    }
  });
  for (const name of ['requestfailed', 'requestfinished']) {
    page.on(name, (req) => {
      if (local(req)) {
        active.delete(req);
        last = performance.now();
      }
    });
  }
  return async function idle() {
    last = performance.now();
    const deadline = last + 20000;
    while (performance.now() < deadline) {
      await delay(50);
      if (active.size || performance.now() - last < 250) continue;
      try {
        await frames(page);
      } catch {
        continue;
      }
      if (!active.size && performance.now() - last >= 250) return;
    }
    throw Error('Riconciliazione HTTP ancora attiva');
  };
}
async function atReader(page, course) {
  await page.waitForFunction((course) => {
    const v = window.f4Witness.read();
    return v.item === 'C1-E018' && v.corso === course && Boolean(v.preferenza) && !v.occupato;
  }, course);
  await frames(page);
}
async function atGate(page) {
  await page.waitForFunction(() =>
    !document.querySelector('main')?.hasAttribute('aria-busy') &&
    !document.querySelector('.reader') &&
    /Accesso al materiale|Apri il tuo quaderno/.test(
      document.querySelector('main h1')?.textContent || '',
    )
  );
}
async function routeTo(page, hash) {
  if (page.url() === 'about:blank') await page.goto(base + entry + hash);
  else {await page.evaluate((h) => {
      location.hash = h;
    }, hash);}
}
async function scenario(browser, engine, name) {
  const started = performance.now(), elapsed = () => Math.round(performance.now() - started);
  const observed = { caso: name, azioni: [], post: [], letture: {}, controlli: {} };
  const log = (gesto, fields = {}) => observed.azioni.push({ ms: elapsed(), gesto, ...fields });
  const context = await browser.newContext({
    locale: 'it-IT',
    viewport: { width: 810, height: 1080 },
    reducedMotion: 'reduce',
  });
  await context.addInitScript(installWitness);
  const page = await context.newPage();
  page.setDefaultTimeout(15000);
  const idle = observeHttp(page);
  const snapshot = async (label) => {
    const state = await page.evaluate(() => window.f4Witness.read());
    observed.letture[label] = { ms: elapsed(), ...state };
    if (
      entry === '/' && shots.includes(name) && ['c6-prima', 'dopo-risposta', 'scelta-p2'].includes(label)
    ) {
      const file = [engine, name, label].join('-') + '.png';
      await page.screenshot({ path: path.join(out, file), animations: 'disabled' });
      observed.letture[label].immagine = file;
    }
    return state;
  };
  const from = name === 'passaggi-da-c6' ? 'C6' : 'C1', to = from === 'C1' ? 'C6' : 'C1';
  const hash = (c) => '#materiale/C1-E018/' + c;
  const wanted = ['passaggi-da-c6', 'sostituita'].includes(name) ? 'steps' : 'continuous';
  const initial = wanted === 'steps' ? 'continuous' : 'steps';
  const beforeCore = pause(),
    allowCore = pause(),
    gotCore = pause(),
    allowBrowser = pause(),
    gotBrowser = pause();
  let issue, handled = false, userId;
  const checks = observed.controlli;
  try {
    if (name.startsWith('revocata')) {
      await write(page, '/api/register', {
        email: name + '-' + engine + '@example.invalid',
        password: 'solo-archivio-sintetico',
      });
      userId = (await read(page, '/api/state')).corpo.user.id;
      sql("INSERT INTO access VALUES(?, 'C6', 'verifica')", userId);
    } else {
      await write(page, '/api/demo', {});
      userId = (await read(page, '/api/state')).corpo.user.id;
    }
    assert.equal((await read(page, item)).corpo.version, 1);
    page.on('response', (resp) => {
      if (requestWrite(resp.request())) {
        observed.post.push({
          ms: elapsed(),
          richiesta: resp.request().postDataJSON(),
          http: resp.status(),
        });
      }
    });
    await routeTo(page, hash(from));
    await atReader(page, from);
    if (name === only[0]) {
      observed.moduliServiti = {};
      for (const module of ['/js/preferenze-lettura.js', '/js/lettura.js', '/js/app.js']) {
        const asset = await page.request.get(base + module);
        assert.equal(asset.status(), 200);
        observed.moduliServiti[module] = sha256(await asset.body());
      }
    }
    if (initial === 'steps') {
      await page.locator('.lettura-inizia').press('Enter');
      await page.waitForFunction(() =>
        [...document.querySelectorAll('[role=status]')].some((el) =>
          el.textContent.includes('salvata nel quaderno')
        )
      );
    }
    assert.equal((await read(page, prefs)).corpo.pace, initial);
    const source = await snapshot('partenza');
    const expectedSource = initial === 'steps' ? first : full;
    assert.deepEqual(source.blocchi, expectedSource);
    if (name === 'rifiutata') {
      // Difetto di scrittura isolato: il vero Core tenta DELETE e annulla la transazione.
      sql(
        "CREATE TRIGGER f4_rifiuto BEFORE DELETE ON reading_preferences BEGIN SELECT RAISE(ABORT,'archivio sintetico temporaneamente non scrivibile'); END",
      );
    }
    await page.route((url) => url.pathname === prefs, async (route) => {
      if (handled || !requestWrite(route.request())) return route.continue();
      handled = true;
      try {
        assert.equal(route.request().postDataJSON().pace, wanted);
        log('POST intercettato prima del Core', { richiesta: { pace: wanted } });
        beforeCore.resolve();
        await allowCore.promise;
        const real = await route.fetch();
        const payload = await real.json(), bytes = await real.body();
        observed.rispostaCore = {
          http: real.status(),
          byte: bytes.length,
          sha256: sha256(bytes),
          corpo: payload,
        };
        log('il Core ha risposto al POST', { http: real.status() });
        gotCore.resolve();
        await allowBrowser.promise;
        // Playwright riutilizza stato, intestazioni e corpo dell'APIResponse originale.
        await route.fulfill({ response: real });
        log('risposta HTTP autentica rilasciata al browser');
        gotBrowser.resolve();
      } catch (error) {
        issue = error;
        beforeCore.reject(error);
        gotCore.reject(error);
        gotBrowser.reject(error);
      }
    });
    const originalReceipt = page.waitForResponse(
      (resp) => requestWrite(resp.request()) && resp.request().postDataJSON().pace === wanted,
      { timeout: 60000 },
    );
    originalReceipt.catch(() => {}); // Il rendez-vous appartiene al rilascio, anche con una nuova login intermedia.
    log('attiva con Invio ' + (wanted === 'continuous' ? 'Mostra tutto' : 'Un passaggio alla volta'));
    await page.locator(wanted === 'continuous' ? '.lettura-tutto' : '.lettura-inizia').press('Enter');
    await timed(beforeCore.promise, 'Il lettore non ha inviato il POST.');
    await snapshot('cambio-in-sospeso');
    if (!['continua-prima-del-commit', 'rifiutata', 'scaduta'].includes(name)) {
      allowCore.resolve();
      await timed(gotCore.promise, 'Il Core non ha risposto.');
      const durable = await read(page, prefs);
      assert.equal(durable.corpo.pace, wanted);
      log('GET indipendente della preferenza prima della consegna', {
        http: durable.http,
        pace: durable.corpo.pace,
      });
    }
    if (name === 'sostituita') {
      await routeTo(page, '#studio');
      await page.locator('#logout').waitFor();
      log('esce dal primo quaderno');
      await page.locator('#logout').press('Enter');
      await page.waitForURL(/#home$/);
      await routeTo(page, '#studio');
      await page.locator('#demo').waitFor();
      log('apre un altro quaderno dalla UI');
      await page.locator('#demo').press('Enter');
      await page.locator('#logout').waitFor();
      const secondId = (await read(page, '/api/state')).corpo.user.id;
      assert.notEqual(secondId, userId);
      checks.secondoAccountSeparato = (await read(page, prefs)).corpo.pace === 'continuous';
    }
    if (name === 'revocata') {
      sql("DELETE FROM access WHERE user=? AND course='C6'", userId);
      const denied = await read(page, item);
      assert.equal(denied.http, 403);
      log('Core revoca C6 sullo stesso conto sintetico', { httpItem: denied.http });
    }
    log('apre il medesimo materiale in ' + to);
    await routeTo(page, hash(to));
    if (name === 'revocata') await atGate(page);
    else await atReader(page, to);
    const initialView = await snapshot(to.toLowerCase() + '-prima');
    const beforeFrames = await page.evaluate(
      (c) =>
        window.f4Witness.trace.filter((v) =>
          v.hash === '#materiale/C1-E018/' + c && v.corso === c && v.tipo === 'frame'
        ),
      to,
    );
    observed.primoFrame = beforeFrames[0] || null;
    observed.primoFrameConControlli = beforeFrames.find((v) => v.preferenza) || null;
    if (name === 'revocata-dopo-montaggio') {
      sql("DELETE FROM access WHERE user=? AND course='C6'", userId);
      const denied = await read(page, item);
      assert.equal(denied.http, 403);
      log('revoca C6 dopo montaggio, 200 di A ancora trattenuta', { httpItem: denied.http });
    }
    if (name === 'rifiutata') {
      const control = page.locator('.lettura-inizia:visible, .lettura-avanti:visible').first();
      await control.focus();
      log('porta il focus sul ritmo prima del rifiuto');
    }
    if (name === 'scaduta') {
      sql('UPDATE sessions SET expires=0 WHERE user=?', userId);
      const expired = await read(page, prefs);
      assert.equal(expired.http, 401);
      log('termine di sessione superato nell’archivio sintetico', { httpPreferenze: expired.http });
    }
    if (name === 'continua-prima-del-commit') {
      const before = await read(page, prefs);
      assert.equal(before.corpo.pace, initial);
      log('GET sul primo rendering, prima del commit', { http: before.http, pace: before.corpo.pace });
      allowCore.resolve();
      await timed(gotCore.promise, 'Il Core non ha risposto.');
      const durable = await read(page, prefs);
      assert.equal(durable.corpo.pace, wanted);
      log('GET dopo commit, browser ancora in attesa', { http: durable.http, pace: durable.corpo.pace });
    }
    if (['rifiutata', 'scaduta'].includes(name)) {
      allowCore.resolve();
      await timed(gotCore.promise, 'Il rifiuto del Core manca.');
      const persisted = await read(page, prefs);
      log('GET dopo rifiuto Core prima della consegna', {
        http: persisted.http,
        pace: persisted.corpo.pace || null,
      });
      assert.equal(observed.rispostaCore.http, name === 'rifiutata' ? 500 : 401);
    } else assert.equal(observed.rispostaCore.http, 200);
    if (['scelta-in-c6', 'passaggi-da-c6'].includes(name)) {
      const start = page.locator('.lettura-inizia');
      if (await start.isVisible()) {
        log('sceglie Un passaggio alla volta nel lettore di arrivo');
        await start.press('Enter');
      }
      log('sceglie esplicitamente Passaggio 2 con Avanti');
      await page.locator('.lettura-avanti').press('Enter');
      assert.deepEqual((await snapshot('scelta-p2')).blocchi, second);
      observed.inizioP2DocumentoMs = await page.evaluate(() => Math.round(performance.now()));
    }
    await frames(page);
    await snapshot('subito-prima-rilascio');
    const releaseTime = elapsed();
    allowBrowser.resolve();
    await timed(gotBrowser.promise, 'Il browser non ha ricevuto il POST.');
    const delivered = await originalReceipt;
    const clientBytes = await delivered.body();
    observed.rispostaBrowser = {
      http: delivered.status(),
      byte: clientBytes.length,
      sha256: sha256(clientBytes),
    };
    checks.byteAutentici = observed.rispostaCore.sha256 === observed.rispostaBrowser.sha256 &&
      observed.rispostaCore.http === observed.rispostaBrowser.http;
    assert.ok(checks.byteAutentici);
    // Consenti i callback della risposta, eventuale nuova scrittura e due frame. Il campionamento continuo resta acceso.
    await idle();
    await snapshot('dopo-risposta');
    const after = observed.letture['dopo-risposta'];
    const persist = await read(page, prefs);
    observed.verificaCore = { http: persist.http, pace: persist.corpo.pace || null };
    observed.tracciaDestinazione = await page.evaluate(
      (c) => window.f4Witness.trace.filter((v) => v.hash === '#materiale/C1-E018/' + c && v.corso === c),
      to,
    );
    log('ricarica la stessa voce della cronologia');
    await page.reload();
    if (name.startsWith('revocata') || name === 'scaduta') await atGate(page);
    else await atReader(page, to);
    const reloaded = await snapshot('ricarica');
    if (
      ['continua', 'continua-prima-del-commit', 'scelta-in-c6', 'rifiutata', 'scaduta'].includes(name)
    ) {
      checks.primoRenderingContinuo = same(observed.primoFrame?.blocchi, full) &&
        same(observed.primoFrameConControlli?.blocchi, full) && same(initialView.blocchi, full);
    }
    if (['continua', 'continua-prima-del-commit'].includes(name)) {
      checks.continuitaDalPrimoFrame = observed.tracciaDestinazione.filter((v) =>
        v.blocchi.length && v.tipo === 'frame'
      ).every((v) => same(v.blocchi, full));
      checks.rispostaERicarica = same(after.blocchi, full) && same(reloaded.blocchi, full) &&
        persist.corpo.pace === 'continuous';
    } else if (['scelta-in-c6', 'passaggi-da-c6'].includes(name)) {
      if (name === 'passaggi-da-c6') {
        checks.primoRenderingPassaggi = same(observed.primoFrame?.blocchi, first) &&
          same(initialView.blocchi, first);
      }
      checks.nessunFrameIntermedioPerso = observed.tracciaDestinazione.filter((v) =>
        v.tipo === 'frame' && v.ms >= observed.inizioP2DocumentoMs
      ).every((v) => same(v.blocchi, second));
      checks.secondoPassaggioDopoRisposta = same(after.blocchi, second) &&
        after.passo === 'Passaggio 2 di 3';
      checks.focusDopoConferma = after.focus.visibile &&
        same(after.focus, observed.letture['scelta-p2'].focus);
      checks.secondoPassaggioDopoReload = same(reloaded.blocchi, second) &&
        reloaded.passo === 'Passaggio 2 di 3' && persist.corpo.pace === 'steps';
    } else if (name === 'rifiutata') {
      checks.rollback = same(after.blocchi, first) && same(reloaded.blocchi, first) &&
        persist.corpo.pace === 'steps';
      checks.focusDopoRollback = after.focus.visibile && after.focus.tag === 'BUTTON';
      checks.esitoAnnunciato = after.statiAccessibili.some((s) =>
        /non salvat|impossibil|riprov|errore/i.test(s)
      );
    } else if (name === 'scaduta') {
      checks.sessioneScaduta = persist.http === 401 && !reloaded.item;
      checks.esito401Riconoscibile = !after.item ||
        after.statiAccessibili.some((s) => /non salvat|acced|scadut|riapri/i.test(s));
    } else if (name === 'sostituita') {
      checks.nessunaPreferenzaDelPrecedente = same(initialView.blocchi, full) &&
        same(after.blocchi, full) && same(reloaded.blocchi, full) && persist.corpo.pace === 'continuous';
      checks.nessunaRicevutaDelPrecedente = !after.messaggio;
    } else if (name.startsWith('revocata')) {
      checks.materialeInaccessibile =
        (name === 'revocata' ? !initialView.item : Boolean(initialView.item)) && !after.item &&
        !reloaded.item && (await read(page, item)).http === 403;
    }
    const records = sql(
      'SELECT (SELECT COUNT(*) FROM reads),(SELECT COUNT(*) FROM attempts),(SELECT COUNT(*) FROM runs)',
    )[0];
    checks.nessunEventoDidattico = records.every((v) => v === 0);
    observed.evidenze = { letture: records[0], tentativi: records[1], attivita: records[2] };
    observed.msDopoRilascio = after.ms - releaseTime;
    if (issue) throw issue;
    return observed;
  } finally {
    allowCore.resolve();
    allowBrowser.resolve();
    if (name === 'rifiutata') sql('DROP TRIGGER IF EXISTS f4_rifiuto');
    await context.close();
  }
}
try {
  const [line] = await Promise.race([
    once(createInterface({ input: service.stdout }), 'line'),
    exit.then(() => {
      throw Error(serviceErrors);
    }),
  ]);
  base = line.match(/http:\/\/127\.0\.0\.1:\d+/)?.[0];
  assert.ok(base);
  for (const name of engines) {
    const browser = await pw[name].launch();
    const profile = { motore: name, versione: browser.version(), casi: [] };
    receipt.profili.push(profile);
    try {
      for (const test of only) {
        const result = await scenario(browser, name, test);
        profile.casi.push(result);
        console.log(
          name,
          test,
          Object.entries(result.controlli).filter(([, v]) => !v).map(([k]) => k).join(' ') || 'PASS',
        );
      }
    } finally {
      await browser.close();
    }
  }
  receipt.fineUTC = new Date().toISOString();
  receipt.controlliFalliti = receipt.profili.flatMap((p) =>
    p.casi.flatMap((c) =>
      Object.entries(c.controlli).filter(([, v]) => !v).map(([k]) => p.motore + '/' + c.caso + '/' + k)
    )
  );
} finally {
  await writeFile(path.join(out, 'ricevuta.json'), JSON.stringify(receipt, null, 2) + '\n');
  if (service.exitCode === null) {
    service.kill();
    await exit;
  }
  await rm(scratch, { recursive: true, force: true });
}
if (mode === 'gate') assert.deepEqual(receipt.controlliFalliti, [], 'Controprova F4');
