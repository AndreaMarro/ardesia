import assert from 'node:assert/strict';
import path from 'node:path';
import os from 'node:os';
import { createRequire } from 'node:module';
import { spawn, execFileSync } from 'node:child_process';
import { once } from 'node:events';
import { mkdtemp, mkdir, writeFile, rm } from 'node:fs/promises';
const [appArg, outArg, depsArg = appArg] = process.argv.slice(2);
const app = path.resolve(appArg),
  out = path.resolve(outArg),
  deps = path.resolve(depsArg);
const { chromium, webkit } = createRequire(path.join(deps, 'package.json'))('playwright');
await mkdir(out, { recursive: true });
const tmp = await mkdtemp(path.join(os.tmpdir(), 'cric-f5-prima-'));
const server = spawn(
  'python3',
  [
    '-uc',
    "from server.store import initialize;from multidiscipline.web import Handler;from http.server import ThreadingHTTPServer;initialize();s=ThreadingHTTPServer(('127.0.0.1',0),Handler);print(s.server_port,flush=True);s.serve_forever()",
  ],
  {
    cwd: app,
    env: { PATH: process.env.PATH, PYTHONDONTWRITEBYTECODE: '1', ASTRA_DATA: tmp, ASTRA_HOSTED: '0' },
    stdio: ['ignore', 'pipe', 'inherit'],
  },
);
const rep = {
  sha: execFileSync('git', ['rev-parse', 'HEAD'], { cwd: app, encoding: 'utf8' }).trim(),
  utc: new Date().toISOString(),
  sessions: [],
};
let browser;
try {
  const [port] = await once(server.stdout, 'data');
  const base = 'http://127.0.0.1:' + String(port).trim();
  for (const [which, engine] of Object.entries({ chromium, webkit })) {
    browser = await engine.launch(which === 'chromium' ? { args: ['--enable-unsafe-swiftshader'] } : {});
    const result = { browser: which, version: browser.version(), actions: [] };
    rep.sessions.push(result);
    const start = performance.now();
    const mark = (gesture) => result.actions.push({ gesture, ms: Math.round(performance.now() - start) });
    const ctx = await browser.newContext({ viewport: { width: 1024, height: 790 }, reducedMotion: 'reduce' }),
      recipient = await browser.newContext({
        viewport: { width: 320, height: 780 },
        reducedMotion: 'reduce',
      });
    for (const c of [ctx, recipient]) {
      const v = await c.request.post(base + '/api/demo', { data: {}, headers: { 'X-Astra-Request': '1' } });
      assert.ok(v.ok());
    }
    const t = await ctx.newPage(),
      s = await recipient.newPage();
    const gesture = async (page, sel, label) => {
      await page.locator(sel).first().click();
      mark(label);
    };
    async function material(page, id) {
      await page.goto(base + '/#materiale/' + id + '/C2');
      await page.locator('.reader h1').waitFor();
    }
    async function bank(page) {
      await gesture(page, '.reader a[href^="#laboratori/C2/C2-L004"]', 'Simulazioni della lezione');
      await gesture(page, 'a[href^="#banco/SIM-C2-L004-03/"]', 'Galleggiamento');
      await page.getByRole('radio', { name: 'Aumenta', exact: true }).check();
      mark('Previsione Aumenta');
      await gesture(page, '[data-predict] button', 'Confronta con il banco');
      await page.locator('[data-readings]').waitFor();
    }
    async function choose900(page) {
      await gesture(page, '[data-compare]', 'Seconda misura a 800 kg/m³');
      const input = page.locator('[data-controls] [name=x]');
      await input.press('ArrowRight');
      mark('Densità 850');
      await input.press('ArrowRight');
      mark('Densità 900');
      assert.equal(await input.inputValue(), '900');
    }
    await material(t, 'C2-E007');
    mark('Apri E007 v1');
    const handoff = {
      link: new URL(t.url()).hash,
      instruction: 'Nel banco usa 450 cm³ e 900 kg/m³ in acqua. Spiega quale parte emerge.',
    };
    result.handoff = handoff;
    await gesture(t, '.mast-search', 'Cerca un esempio imprevisto');
    await t.locator('#search-term').fill('C2-E008');
    mark('Digita C2-E008');
    await t.locator('#search-term').press('Enter');
    mark('Invia ricerca');
    await gesture(t, 'a[href^="#materiale/C2-E008"]', 'Apri E008');
    await bank(t);
    await choose900(t);
    const diagram = t.locator('[data-view=diagram]');
    await diagram.click();
    mark('Tavola 2D');
    await t.locator('[data-drawing] svg:visible').first().waitFor();
    result.tutor = {
      control: await t.locator('[name=x]').inputValue(),
      view: await t.locator('[data-view][aria-pressed=true]').getAttribute('data-view'),
      readings: await t.locator('[data-readings]').innerText(),
      supportsVolume: (await t.locator('[data-controls] [name=volume]').count()) > 0,
    };
    await t.locator('[data-readings]').screenshot({ path: path.join(out, which + '-tutor-letture.png') });
    const note = t.locator('.bench-note');
    for (let i = 0; i < 6 && !(await note.isVisible()); i++) {
      await t.locator('[data-next]').click();
      mark('Passo seguente del banco');
    }
    await note.locator('textarea').fill('Appunto privato del tutor. Richiamare la spiegazione di E007.');
    mark('Annota il ragionamento privato');
    await note.locator('button').click();
    mark('Salva nel quaderno');
    await t.getByText('Osservazione salvata nel quaderno.').waitFor();
    await t.locator('footer').getByRole('link', { name: 'Torna all’attività' }).click();
    mark('Ritorna al catalogo della lezione');
    await t.goto(base + '/#studio');
    await t.getByText('Rileggi le tue osservazioni').click();
    result.privato = await t
      .locator('details[open]')
      .filter({ hasText: 'Appunto privato del tutor' })
      .innerText();
    await s.goto(base + '/' + handoff.link);
    await s.locator('.reader h1').waitFor();
    mark('Destinatario apre il link ricevuto');
    await bank(s);
    result.recipientBefore = {
      density: await s.locator('[name=x]').inputValue(),
      readings: await s.locator('[data-readings]').innerText(),
    };
    await s
      .locator('[data-readings]')
      .screenshot({ path: path.join(out, which + '-destinatario-iniziale.png') });
    await choose900(s);
    result.recipientAfter = await s.locator('[data-readings]').innerText();
    assert.equal(result.recipientBefore.density, '250');
    await s.goto(base + '/#studio');
    await s.getByRole('heading', { name: 'Il tuo quaderno' }).waitFor();
    assert.equal(await s.getByText('Appunto privato del tutor', { exact: false }).count(), 0);
    result.recopied = [
      'Istruzione del tutor: trascrivere nello scritto volume 450 cm³ e densità 900 kg/m³',
      'Destinatario: impostare a mano la densità 900; il modello non espone volume, V immerso o V emerso',
    ];
    result.contexts =
      'Due sessioni demo con diritto; il passaggio esterno consiste nel link del materiale e in un messaggio di testo sintetico. Nessun invio esterno.';
    await browser.close();
    browser = null;
  }
  rep.status = 'PASS';
} catch (e) {
  rep.error = e.stack;
  throw e;
} finally {
  await writeFile(path.join(out, 'lezione-prima.json'), JSON.stringify(rep, null, 2) + '\n');
  await browser?.close();
  server.kill();
  await rm(tmp, { recursive: true, force: true });
}
