/* node prova-percorsi.mjs BASE_PRODOTTO CARTELLA_ESITI prima|dopo */
import assert from 'node:assert/strict';
import { spawn, execFileSync } from 'node:child_process';
import { once } from 'node:events';
import { createHash, randomBytes } from 'node:crypto';
import { mkdtemp, mkdir, writeFile, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const [appArg, outArg, fase] = process.argv.slice(2);
assert.ok(
  appArg && outArg && ['prima', 'dopo'].includes(fase),
  'Uso: node prova-percorsi.mjs BASE_PRODOTTO CARTELLA_ESITI prima|dopo'
);
const app = path.resolve(appArg),
  out = path.resolve(outArg);
const { chromium, webkit } = createRequire(path.join(app, 'package.json'))('playwright');
const python = process.env.F4_PYTHON || 'python3';
const temp = await mkdtemp(path.join(tmpdir(), 'cric-f4-percorsi-'));
const env = {
  PATH: process.env.PATH,
  LANG: 'en_US.UTF-8',
  PYTHONIOENCODING: 'utf-8',
  PYTHONDONTWRITEBYTECODE: '1',
  ASTRA_DATA: temp,
  ASTRA_HOSTED: '0',
};
const git = (...args) => execFileSync('git', args, { cwd: app, encoding: 'utf8' }).trim();
const py = (code, ...args) =>
  execFileSync(python, ['-c', code, ...args], { cwd: app, env, encoding: 'utf8' });
const boot =
  'from server.store import initialize; from http.server import ThreadingHTTPServer; from multidiscipline.web import Handler; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
const server = spawn(python, ['-uc', boot], { cwd: app, env, stdio: ['ignore', 'pipe', 'pipe'] });
server.stderr.resume();
const report = {
  fase,
  utc: new Date().toISOString(),
  prodotto: git('rev-parse', 'HEAD'),
  modificheLocaliProdotto: git('status', '--porcelain', '--', '.').split('\n').filter(Boolean),
  strumenti: {},
  sessioni: [],
  controlli: [],
  verificheValutate: [],
  immagini: {},
  errori: [],
};
const browsers = [];
let base;
await mkdir(out, { recursive: true });
const form = { 'X-Astra-Request': '1' };
async function call(ctx, route, data, expected = 200) {
  const url = base + '/api/' + route;
  const res =
    data === undefined ? await ctx.request.get(url) : await ctx.request.post(url, { headers: form, data });
  const payload = await res.json();
  assert.equal(res.status(), expected, route + ' ' + (payload.error || ''));
  return payload;
}
const hash = (data) => createHash('sha256').update(data).digest('hex');
const target = { 'C2-E007': 'La parte che emerge', 'C3-E003': 'Volume di un campione gassoso' };
async function shot(page, filename, element) {
  if (element) await element.scrollIntoViewIfNeeded();
  await page.evaluate(() => document.fonts.ready);
  const bytes = await page.screenshot({ path: path.join(out, filename), animations: 'disabled' });
  report.immagini[filename] = hash(bytes);
}
async function receipt(ctx) {
  const s = await call(ctx, 'studio');
  return {
    letture: s.reads.map((r) => [r.id, r.v, r.stamp]),
    tentativi: s.lastRuns.length,
    competenze: Object.keys(s.skills),
    laboratorio: s.labCount,
  };
}
async function measured(page, log, label, action, stable) {
  const t = performance.now();
  await action();
  await stable();
  log.push({
    gesto: label,
    ms: Math.round(performance.now() - t),
    route: new URL(page.url()).hash,
    focus: await page.evaluate(() => {
      const e = document.activeElement;
      return [e.tagName, e.id, e.getAttribute('aria-label') || e.textContent.trim().slice(0, 35)];
    }),
  });
}
const byRole = (page, role, name) => page.getByRole(role, { name, exact: true });
async function notebook(page, gestures, captureHome) {
  await page.goto(base + '/#home');
  const button = byRole(page, 'link', 'Riprendi lo studio');
  await button.waitFor();
  if (captureHome) await captureHome();
  await measured(
    page,
    gestures,
    'Riprendi lo studio',
    () => button.press('Enter'),
    () => byRole(page, 'heading', 'Il tuo quaderno').waitFor()
  );
}
const copies = (page) => page.locator('.lettura-contenuto > .copy');
async function metrics(page) {
  return page.evaluate(() => ({
    pagina: document.documentElement.scrollWidth,
    viewport: innerWidth,
    altezza: innerHeight,
    dpr: devicePixelRatio,
    titolo: document.querySelector('.reader h1').textContent,
    idVisibile: document.querySelector('.reader .meta')?.textContent,
    blocchiCompleti: [...document.querySelector('.lettura-contenuto > .copy').children].flatMap((b, i) =>
      b.checkVisibility() && b.getBoundingClientRect().height > 0 ? [i + 1] : []
    ),
    rispostaBreve: document.querySelector('[data-risposta-breve]')?.innerText || null,
    formuleBrevi: [...document.querySelectorAll('[data-risposta-breve] .math')].map((e) => ({
      area: e.clientWidth,
      contenuto: e.scrollWidth,
      mathML: !!e.querySelector('math'),
    })),
    rilievoFormula: [...document.querySelectorAll('.lettura-contenuto .math')].map((e) => ({
      area: e.clientWidth,
      contenuto: e.scrollWidth,
      mathML: !!e.querySelector('math'),
    })),
    figure: [...document.querySelectorAll('.lettura-contenuto figure img')].map((e) => ({
      alt: e.alt,
      larghezza: e.getBoundingClientRect().width,
    })),
    dettaglioAperto: document.querySelector('[data-modello-passaggi]')?.open ?? null,
  }));
}
async function student(engine, name, width, course, author) {
  const ctx = await engine.newContext({
    locale: 'it-IT',
    viewport: { width, height: 820 },
    deviceScaleFactor: 1,
    reducedMotion: 'reduce',
  });
  const mail = 'prova-' + randomBytes(8).toString('hex') + '@example.invalid';
  await call(ctx, 'register', { email: mail, password: randomBytes(20).toString('hex') });
  const state = await call(ctx, 'state');
  const o = await call(ctx, 'orders', { course, offer: 'digitale', accepted: true });
  await call(author, 'order/' + o.id, { action: 'confirm', verified: true, amount: '1,00' });
  assert.ok((await call(ctx, 'course/' + course)).owned);
  const page = await ctx.newPage();
  page.setDefaultTimeout(7500);
  page.on('pageerror', (e) => report.errori.push({ motore: name, errore: e.message }));
  return { ctx, page, uid: state.user.id };
}
async function reachResult(page, mode, id) {
  const result =
    mode === 'breve'
      ? page.locator('[data-risposta-breve] .copy > :last-child')
      : copies(page).locator(':scope > *').nth(3);
  await page.evaluate(() => document.fonts.ready);
  const value = id === 'C2-E007' ? '90' : '0,499 L';
  const bounds = () =>
    result.evaluate((el, needle) => {
      // KaTeX renders an accessible MathML branch and a visible HTML branch. Measure only the actual printed glyphs.
      const content = el.querySelector('.katex-html') || el;
      const walker = document.createTreeWalker(content, NodeFilter.SHOW_TEXT);
      const nodes = [];
      let text = '';
      while (walker.nextNode()) {
        const node = walker.currentNode;
        nodes.push({ node, from: text.length });
        text += node.textContent;
      }
      const offset = text.indexOf(needle);
      if (offset < 0) throw Error('Risultato non trovato nel blocco editoriale');
      const end = offset + needle.length,
        first = nodes.findLast((n) => n.from <= offset),
        last = nodes.findLast((n) => n.from < end);
      const range = document.createRange();
      range.setStart(first.node, offset - first.from);
      range.setEnd(last.node, end - last.from);
      const box = range.getBoundingClientRect();
      return {
        y: Math.round(box.y),
        height: Math.round(box.height),
        visible: box.top >= 0 && box.bottom <= innerHeight,
      };
    }, value);
  const start = await bounds();
  let now = start,
    movements = 0;
  while (!now.visible && movements < 12) {
    const y = await page.evaluate(() => scrollY);
    await page.keyboard.press('PageDown');
    await page.waitForFunction((old) => scrollY !== old, y);
    // Wait for the native page movement to settle before measuring the next key.
    await page.evaluate(
      () =>
        new Promise((resolve) => {
          let previous = scrollY,
            frames = 0;
          function frame() {
            if (previous === scrollY) frames++;
            else frames = 0;
            previous = scrollY;
            if (frames === 4) resolve();
            else requestAnimationFrame(frame);
          }
          requestAnimationFrame(frame);
        })
    );
    movements++;
    now = await bounds();
  }
  assert.ok(now.visible);
  return { valore: value, inizio: start, pressioniPaginaGiu: movements, arrivo: now };
}
async function flow(engine, name, width, id, alternative, author) {
  const course = id.slice(0, 2);
  const { ctx, page } = await student(engine, name, width, course, author);
  try {
    const item = await call(ctx, 'item/' + id);
    assert.equal(item.version, 1);
    await call(ctx, 'read', { id });
    const before = await receipt(ctx),
      log = [];
    const prefix = `${name}-${width}-${id}-${alternative}`;
    const capture = name === 'chromium' && (width === 320 || id === 'C2-E007');
    const capturePath = capture && id === 'C2-E007' && alternative === 'integrale';
    await notebook(page, log, capturePath ? () => shot(page, prefix + '-home.png') : undefined);
    if (capturePath)
      await shot(page, prefix + '-quaderno.png', page.getByRole('heading', { name: /Letture segnate/ }));
    const entry =
      alternative === 'integrale'
        ? page.locator(`a[href="#materiale/${id}"]`).first()
        : page.locator(`a[href="#materiale/${id}/${course}/breve-v1"]`).first();
    await measured(
      page,
      log,
      alternative === 'integrale' ? 'Apri la lettura segnata' : 'Apri In breve dal quaderno',
      () => entry.press('Enter'),
      () => page.locator('.lettura-contenuto[data-lettore]').waitFor({ state: 'attached' })
    );
    const beginning = await metrics(page);
    assert.equal(beginning.viewport, beginning.pagina);
    assert.equal(beginning.titolo, target[id]);
    const resultInView = await reachResult(page, alternative, id);
    if (width === 1280 && id === 'C3-E003' && alternative === 'integrale') {
      assert.equal(resultInView.pressioniPaginaGiu, 0, 'Il risultato E003 deve rimanere nel primo framebuffer.');
      if (name === 'chromium') await shot(page, 'chromium-1280-C3-E003-risultato.png');
    }
    if (fase === 'dopo' && alternative === 'integrale') {
      const invite = page.getByRole('link', { name: 'Leggi in breve', exact: true });
      const box = await invite.boundingBox();
      assert.ok(box && box.width >= 24 && box.height >= 24);
      await page.emulateMedia({ media: 'print' });
      assert.equal(await invite.isVisible(), false);
      await page.emulateMedia({ media: 'screen' });
      beginning.invitoBreve = { larghezza: box.width, altezza: box.height, stampato: false };
    }
    if (capture)
      await shot(
        page,
        prefix + '-lettore.png',
        alternative === 'integrale' ? page.locator('.reader h1') : page.locator('[data-risposta-breve]')
      );
    if (alternative === 'breve') {
      assert.deepEqual(beginning.blocchiCompleti, []);
      assert.ok(beginning.formuleBrevi.every((f) => f.mathML && f.contenuto <= f.area + 1));
      assert.ok(beginning.rispostaBreve.includes(id === 'C2-E007' ? '90' : '0,499'));
      const details = page.locator('[data-modello-passaggi]');
      await measured(
        page,
        log,
        'Modello e passaggi',
        () => details.locator(':scope > summary').press('Enter'),
        () => copies(page).waitFor()
      );
    }
    const expanded = await metrics(page);
    assert.equal(expanded.blocchiCompleti.length, item.blocks.length);
    const start = byRole(page, 'button', 'Un passaggio alla volta');
    await measured(
      page,
      log,
      'Un passaggio alla volta',
      () => start.press('Enter'),
      () => byRole(page, 'button', 'Avanti').waitFor()
    );
    const first = await metrics(page);
    await measured(
      page,
      log,
      'Avanti',
      () => byRole(page, 'button', 'Avanti').press('Enter'),
      () => page.getByText('Passaggio 2 di 2', { exact: true }).waitFor()
    );
    const second = await metrics(page);
    assert.deepEqual([...first.blocchiCompleti, ...second.blocchiCompleti], expanded.blocchiCompleti);
    await measured(
      page,
      log,
      'Mostra tutto',
      () => byRole(page, 'button', 'Mostra tutto').press('Enter'),
      () => start.waitFor()
    );
    if (capture && alternative === 'breve')
      await shot(page, prefix + '-dettaglio.png', copies(page).locator(':scope > *').first());
    const after = await receipt(ctx);
    assert.deepEqual(before, after);
    report.sessioni.push({
      motore: name,
      larghezza: width,
      id,
      versione: item.version,
      via: alternative,
      gesti: log,
      prima: beginning,
      dettaglio: expanded,
      gruppi: [first.blocchiCompleti, second.blocchiCompleti],
      risultatoNelFramebuffer: resultInView,
      ricevutaPrima: before,
      ricevutaDopo: after,
    });
  } finally {
    await ctx.close();
  }
}
async function edges(engine, name, author) {
  const { ctx, page, uid } = await student(engine, name, 320, 'C6', author);
  try {
    const log = [];
    await notebook(page, log);
    const book = page
      .locator('.sheetpanel')
      .filter({ has: page.getByRole('heading', { name: /Letture segnate/ }) });
    await book.waitFor();
    assert.equal(await book.locator('a').count(), 0);
    report.controlli.push({
      motore: name,
      caso: 'Quaderno vuoto',
      letture: await receipt(ctx),
      destinazioni: 0,
    });
    for (const id of Object.keys(target)) {
      await page.goto(base + '/#materiale/' + id + '/C6');
      await page.locator('.lettura-contenuto[data-lettore]').waitFor();
      if (fase === 'dopo') {
        const brief = page.locator(`.reader a[href="#materiale/${id}/C6/breve-v1"]`);
        await brief.press('Enter');
        await page.locator('[data-risposta-breve]').waitFor();
        assert.ok(page.url().endsWith(`/C6/breve-v1`));
        assert.ok(await page.locator('.crumb a[href^="#corso/C6/"]').count());
      }
      await byRole(page, 'button', 'Segna come letta').press('Enter');
      await byRole(page, 'button', 'Lettura registrata').waitFor();
      const announcement = await page.locator('#toast').innerText();
      if (fase === 'dopo') assert.ok(announcement.includes(id + ' v1'));
      report.controlli.push({
        annuncioLettura: announcement,
        motore: name,
        caso: 'Apertura esplicita da C6',
        id,
        route: new URL(page.url()).hash,
        ricevuta: await receipt(ctx),
      });
      if (id === 'C2-E007') {
        // Le ricevute native usano secondi. Aspetta il secondo successivo del server prima di registrare il distrattore.
        const stamp = (await receipt(ctx)).letture[0][2];
        while (Date.now() < 1000 * (stamp + 1)) await new Promise((resolve) => setTimeout(resolve, 80));
      }
    }
    await notebook(page, log);
    const rec = await receipt(ctx);
    assert.equal(rec.letture[0][0], 'C3-E003');
    await page.goto(base + '/#materiale/C2-E007/C6/breve-v2');
    let mismatch;
    if (fase === 'dopo') {
      const message = page.locator('.reader [role=status]');
      await message.waitFor();
      mismatch = await message.innerText();
      assert.ok(mismatch.includes('v2') && mismatch.includes('v1'));
      assert.equal(await page.locator('.lettura-contenuto,[data-risposta-breve],#read').count(), 0);
      if (name === 'chromium') await shot(page, 'segnalibro-edizione.png', message);
      await byRole(page, 'link', 'Apri il testo integrale v1').press('Enter');
      await page.locator('.lettura-contenuto[data-lettore]').waitFor();
      assert.ok(page.url().endsWith('/C6'));
    } else {
      await page.locator('.lettura-contenuto[data-lettore]').waitFor();
      mismatch = 'Apertura integrale senza avviso';
      if (name === 'chromium') await shot(page, 'segnalibro-edizione.png', page.locator('.reader h1'));
    }
    report.controlli.push({
      motore: name,
      caso: 'Segnalibro breve riferito a un’altra edizione',
      richiesta: 2,
      disponibile: 1,
      messaggio: mismatch,
      routeDopoScelta: new URL(page.url()).hash,
    });
    assert.deepEqual(await receipt(ctx), rec);
    await notebook(page, log);
    const desired = book.locator('a[href="#materiale/C2-E007"]');
    await desired.press('Enter');
    await page.locator('.reader h1').filter({ hasText: target['C2-E007'] }).waitFor();
    report.controlli.push({
      motore: name,
      caso: 'Ultima lettura diversa dal compito E007',
      primaInLista: rec.letture[0].slice(0, 2),
      aperto: new URL(page.url()).hash,
      letture: rec.letture.length,
    });
    await notebook(page, log);
    // La gestione commerciale non espone una revoca in UI. Rimuovi solo il grant di questo profilo nel database effimero.
    py(
      'from server.store import connect\nimport sys\nwith connect() as db: assert db.execute("DELETE FROM access WHERE user=? AND course=?",(sys.argv[1],"C6")).rowcount==1',
      uid
    );
    const stale =
      fase === 'dopo'
        ? book.locator('a[href="#materiale/C2-E007/C2/breve-v1"]')
        : book.locator('a[href="#materiale/C2-E007"]');
    const response = page.waitForResponse((r) => new URL(r.url()).pathname === '/api/item/C2-E007');
    await stale.press('Enter');
    assert.equal((await response).status(), 403);
    await byRole(page, 'heading', 'Accesso al materiale').waitFor();
    assert.equal(await page.locator('.reader').count(), 0);
    await page.reload();
    await byRole(page, 'heading', 'Accesso al materiale').waitFor();
    assert.equal(await page.locator('.reader').count(), 0);
    await notebook(page, log);
    assert.equal(await book.locator('a[href$="/breve-v1"]').count(), 0);
    report.controlli.push({
      motore: name,
      caso: 'Diritto revocato tra quaderno e lettore',
      http: 403,
      reloadAccessoNegato: true,
      lettoriMostrati: 0,
      breviDopoAggiornamento: 0,
      ricevuta: await receipt(ctx),
    });
  } finally {
    await ctx.close();
  }
}
async function editionChange(engine, name, author) {
  const { ctx, page } = await student(engine, name, 320, 'C1', author);
  const key = 'C1-E005';
  const historical = fileURLToPath(new URL('./C1-E005-v1.json', import.meta.url));
  const bytes = await readFile(historical);
  const original = JSON.parse(bytes);
  assert.equal(original.id, key);
  assert.equal(original.version, 1);
  assert.equal((await call(ctx, 'item/' + key)).version, 2);
  py(
    `from server.store import connect,NOW
import json,sys
r=json.load(open(sys.argv[1]))
with connect() as db:
 db.execute("INSERT OR IGNORE INTO versions VALUES(?,?,?,?,?)",(r['id'],1,json.dumps(r,ensure_ascii=False),'fixture storica F4',NOW()))
 assert db.execute("UPDATE heads SET live=1 WHERE id=? AND live=2 AND draft IS NULL",(r['id'],)).rowcount==1`,
    historical
  );
  try {
    await page.goto(base + '/#materiale/' + key + '/C1');
    await page.locator('.lettura-contenuto[data-lettore]').waitFor();
    const firstItem = await call(ctx, 'item/' + key);
    assert.equal(firstItem.version, 1);
    await byRole(page, 'button', 'Segna come letta').press('Enter');
    await byRole(page, 'button', 'Lettura registrata').waitFor();
    const oldReceipt = await receipt(ctx);
    assert.equal(oldReceipt.letture[0][1], 1);
    py(
      'from server.store import connect\nwith connect() as db: assert db.execute("UPDATE heads SET live=2 WHERE id=? AND live=1",("C1-E005",)).rowcount==1'
    );
    const pending = page.waitForResponse((r) => new URL(r.url()).pathname === '/api/read');
    await byRole(page, 'button', 'Lettura registrata').press('Enter');
    const response = await pending;
    assert.equal(response.status(), fase === 'dopo' ? 409 : 200);
    const newReceipt = await receipt(ctx);
    assert.equal(newReceipt.letture[0][1], fase === 'dopo' ? 1 : 2);
    if (fase === 'dopo') assert.deepEqual(oldReceipt, newReceipt);
    await notebook(page, []);
    const label = await page.locator(`a[href="#materiale/${key}"]`).innerText();
    if (fase === 'dopo') assert.ok(label.includes('v1 letta · ora v2'));
    if (name === 'chromium') await shot(page, 'ricevuta-edizione.png', page.locator(`a[href="#materiale/${key}"]`));
    await page.locator(`a[href="#materiale/${key}"]`).press('Enter');
    const resumed = await call(ctx, 'item/' + key);
    assert.equal(resumed.version, 2);
    await byRole(
      page,
      'button',
      fase === 'dopo' ? 'Segna la nuova versione come letta' : 'Lettura registrata'
    ).waitFor();
    if (fase === 'dopo') assert.match(await page.locator('.reader .meta').innerText(), /v2$/i);
    await page.reload();
    await byRole(
      page,
      'button',
      fase === 'dopo' ? 'Segna la nuova versione come letta' : 'Lettura registrata'
    ).waitFor();
    assert.deepEqual(await receipt(ctx), newReceipt);
    report.controlli.push({
      motore: name,
      caso: 'Edizione pubblicata sostituita durante la lettura',
      id: key,
      precedente: 1,
      attuale: 2,
      http: response.status(),
      edizioneSegnataPrima: oldReceipt.letture[0][1],
      edizioneSegnataDopo: newReceipt.letture[0][1],
      riapertaDopoReload: resumed.version,
      etichettaQuaderno: label,
      sha256V1: hash(bytes),
      fonteV1: '0b3db3a0a1ad807b6546ab77508e0ff6041d0737',
    });
  } finally {
    await ctx.close();
  }
}
async function aids(engine, name, author) {
  for (const kind of ['autonomo', 'dopoIndizio', 'svolgimentoRichiesto']) {
    const { ctx, page } = await student(engine, name, 320, 'C2', author);
    try {
      const run = await call(ctx, 'runs', {
        course: 'C2',
        item: 'C2-Q036',
        mode: 'practice',
        requestId: 'f4-' + kind,
      });
      const initial = (await call(ctx, 'run/' + run.id)).items[0];
      assert.ok(!('key' in initial) && !('solution' in initial));
      await page.goto(base + '/#prova/' + run.id);
      await page.locator('#response').waitFor();
      assert.equal(await page.locator('[data-risposta-breve],.feedback').count(), 0);
      if (kind === 'dopoIndizio') {
        await byRole(page, 'button', 'Leggi un suggerimento').press('Enter');
        await page.locator('.question-shell .notice').first().waitFor();
      }
      if (kind === 'svolgimentoRichiesto')
        await byRole(page, 'button', 'Leggi lo svolgimento').press('Enter');
      else {
        await page.locator('#response [name=value]').fill('13');
        await byRole(page, 'button', 'Verifica risposta').press('Enter');
      }
      await page.locator('.feedback').waitFor();
      const end = (await call(ctx, 'run/' + run.id)).items[0],
        study = await call(ctx, 'studio');
      assert.equal(end.aided, kind !== 'autonomo');
      assert.equal(end.correct, kind === 'svolgimentoRichiesto' ? null : true);
      const skill = Object.values(study.skills)[0];
      assert.equal(skill?.families || 0, kind === 'autonomo' ? 1 : 0);
      report.verificheValutate.push({
        motore: name,
        tipo: kind,
        quesito: end.id,
        versione: end.version,
        aiuti: end.hints,
        assistito: end.aided,
        corretto: end.correct,
        primaEvidenza: skill?.state,
        famiglieAutonome: skill?.families || 0,
        tentativiAssistiti: skill?.aided || 0,
      });
    } finally {
      await ctx.close();
    }
  }
}
async function assessed(engine, name, author) {
  const { ctx, page } = await student(engine, name, 320, 'C6', author);
  try {
    for (const exam of [1, 2, 3]) {
      const run = await call(ctx, 'runs', {
        course: 'C6',
        mode: 'exam',
        exam,
        minutes: 50,
        requestId: `f4-sigillata-${exam}`,
      });
      const info = await call(ctx, 'run/' + run.id);
      assert.equal(info.items.length, 31);
      assert.ok(info.sealed);
      const figs = [];
      for (const [index, item] of info.items.entries()) {
        assert.ok(!('key' in item) && !('solution' in item) && !item.hintTexts?.length);
        if (!item.figures?.length) continue;
        await page.goto(base + '/#prova/' + run.id + '/' + index);
        await page.locator('.exercise-prompt').filter({ hasText: item.prompt }).waitFor();
        const alts = await page
          .locator('.question-shell figure img')
          .evaluateAll((nodes) => nodes.map((n) => n.getAttribute('alt')));
        assert.deepEqual(
          alts,
          item.figures.filter((f) => f.type === 'figure').map((f) => f.text)
        );
        figs.push({ id: item.id, alt: alts });
      }
      await page.goto(base + '/#prova/' + run.id + '/0');
      await page.locator('.exercise-prompt').filter({ hasText: info.items[0].prompt }).waitFor();
      assert.equal(await page.locator('#hint,#reveal,.feedback,[data-risposta-breve]').count(), 0);
      if (exam === 1) {
        const first = info.items[0];
        const chosen = first.options[0];
        await page.getByLabel(chosen, { exact: false }).check();
        await byRole(page, 'button', 'Registra risposta').press('Enter');
        await page.getByText('Risposta registrata.', { exact: false }).first().waitFor();
        await page.reload();
        await page.locator('#response').waitFor();
        assert.ok(await page.getByLabel(chosen, { exact: false }).isChecked());
      }
      report.verificheValutate.push({
        motore: name,
        fascicolo: exam,
        quesiti: info.items.length,
        soluzioniIniziali: 0,
        aiuti: 0,
        altStimoli: figs,
        rientroDopoRisposta: exam === 1,
      });
    }
  } finally {
    await ctx.close();
  }
}
try {
  const [msg] = await Promise.race([
    once(server.stdout, 'data', { signal: AbortSignal.timeout(60000) }),
    once(server, 'exit').then(() => {
      throw Error('Avvio fallito');
    }),
  ]);
  base = 'http://127.0.0.1:' + Number(String(msg).trim());
  const firstBrowser = await chromium.launch();
  browsers.push(firstBrowser);
  const author = await firstBrowser.newContext();
  const ticket = randomBytes(32).toString('base64url');
  py(
    'from server.store import connect,NOW\nimport sys\nwith connect() as db: db.execute("INSERT INTO tickets VALUES(?,?)",(sys.argv[1],NOW()+150))',
    hash(ticket)
  );
  await call(author, 'owner', { ticket });
  const secondBrowser = await webkit.launch();
  browsers.push(secondBrowser);
  for (const [engine, name] of [
    [firstBrowser, 'chromium'],
    [secondBrowser, 'webkit'],
  ]) {
    report.strumenti[name] = engine.version();
    for (const width of [320, 1280])
      for (const id of Object.keys(target))
        for (const via of fase === 'prima' ? ['integrale'] : ['integrale', 'breve'])
          await flow(engine, name, width, id, via, author);
    await edges(engine, name, author);
    await editionChange(engine, name, author);
    await assessed(engine, name, author);
    await aids(engine, name, author);
    console.log(name, 'completato');
  }
  assert.deepEqual(report.errori, []);
  await writeFile(path.join(out, 'ricevuta-percorsi.json'), JSON.stringify(report, null, 2) + '\n');
} finally {
  for (const browser of browsers) await browser.close();
  server.kill();
  await rm(temp, { recursive: true, force: true });
}
