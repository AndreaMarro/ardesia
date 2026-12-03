/* Isola lo spostamento del risultato E003 nel lettore con diritto sul corso. */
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
  'Uso: node misura-posizione.mjs BASE_PRODOTTO CARTELLA_ESITI prima|dopo',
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
async function shot(page, filename, element) {
  if (element) await element.scrollIntoViewIfNeeded();
  await page.evaluate(() => document.fonts.ready);
  const bytes = await page.screenshot({ path: path.join(out, filename), animations: 'disabled' });
  report.immagini[filename] = hash(bytes);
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
    () => byRole(page, 'heading', 'Il tuo quaderno').waitFor(),
  );
}
const copies = (page) => page.locator('.lettura-contenuto > .copy');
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
        }),
    );
    movements++;
    now = await bounds();
  }
  assert.ok(now.visible);
  return { valore: value, inizio: start, pressioniPaginaGiu: movements, arrivo: now };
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
    hash(ticket),
  );
  await call(author, 'owner', { ticket });
  const secondBrowser = await webkit.launch();
  browsers.push(secondBrowser);

  for (const [engine, name] of [
    [firstBrowser, 'chromium'],
    [secondBrowser, 'webkit'],
  ]) {
    const { ctx, page } = await student(engine, name, 1280, 'C3', author);
    try {
      await call(ctx, 'read', { id: 'C3-E003' });
      for (const width of [1280, 320]) {
        await page.setViewportSize({ width, height: 820 });
        await notebook(page, []);
        await page.locator('a[href="#materiale/C3-E003"]').first().press('Enter');
        await page.locator('.lettura-contenuto[data-lettore]').waitFor({ state: 'attached' });
        await page.evaluate(() => document.fonts.ready);
        const views =
          fase === 'prima'
            ? ['base']
            : (await page.locator('.lettura-breve-testata').count())
              ? ['riga-definitiva']
              : ['head', 'riga-rimossa', 'riga-meta'];
        for (const condition of views) {
          await page.evaluate(() => scrollTo(0, 0));
          if (condition === 'riga-rimossa') {
            await page.locator('.lettura-breve-invito').evaluate((el) => (el.hidden = true));
          }
          if (condition === 'riga-meta') {
            await page.addStyleTag({
              content:
                '.lettura-breve-testata{display:flex;flex-wrap:wrap;align-items:center;gap:.125rem 1rem;margin-block-end:.75rem}.reader .lettura-breve-testata .meta,.reader .lettura-breve-testata .lettura-breve-invito{margin:0}.lettura-breve-testata a{display:inline-flex;align-items:center;min-block-size:24px;line-height:1.35}@media print{.lettura-breve-testata .lettura-breve-invito{display:none}}',
            });
            await page.evaluate(() => {
              const meta = document.querySelector('.reader .meta'),
                invito = document.querySelector('.lettura-breve-invito');
              invito.hidden = false;
              const header = document.createElement('div');
              header.className = 'lettura-breve-testata';
              meta.before(header);
              header.append(meta, invito);
            });
          }
          const dimensions = await page.evaluate(() => {
            const fields = {
              meta: '.reader .meta',
              titolo: '.reader h1',
              collegamento: '.lettura-breve-invito a, a.lettura-breve-invito',
              paragrafo: '.lettura-breve-invito',
              testo: '.lettura-contenuto',
              opzioni: '.lettore-opzioni',
            };
            const rect = (el) => {
              const b = el.getBoundingClientRect();
              return { x: b.x, y: b.y, w: b.width, h: b.height };
            };
            const measures = Object.fromEntries(
              Object.entries(fields).map(([field, sel]) => [
                field,
                document.querySelector(sel) ? rect(document.querySelector(sel)) : null,
              ]),
            );
            return { ...measures, larga: document.documentElement.scrollWidth, scrollY };
          });
          if (
            name === 'chromium' &&
            width === 1280 &&
            ['riga-meta', 'head', 'base', 'riga-definitiva'].includes(condition)
          ) {
            await shot(page, condition + '-' + width + '.png');
          }
          const result = await reachResult(page, 'integrale', 'C3-E003');
          const line = { name, width, condition, dimensions, result };
          if (['riga-meta', 'riga-definitiva'].includes(condition)) {
            const l = page.getByRole('link', { name: 'Leggi in breve', exact: true });
            await page.emulateMedia({ media: 'print' });
            line.invitoStampato = await l.isVisible();
            assert.equal(line.invitoStampato, false);
            await page.emulateMedia({ media: 'screen' });
            const b = await l.boundingBox();
            assert.ok(b.width > 24 && b.height >= 24);
            await l.focus();
            line.focus = await l.evaluate((a) => ({
              attivo: a === document.activeElement,
              outline: getComputedStyle(a).outlineStyle,
            }));
            await l.press('Enter');
            await page.locator('[data-risposta-breve]').waitFor();
            line.aperto = new URL(page.url()).hash;
          }
          report.sessioni.push(line);
        }
      }
    } finally {
      await ctx.close();
    }
  }
  await writeFile(path.join(out, 'geometria-invito.json'), JSON.stringify(report, null, 2));
} finally {
  for (const browser of browsers) await browser.close();
  server.kill();
  await rm(temp, { recursive: true, force: true });
}
