// node controlli.mjs CHECKOUT/officina-di-fisica CARTELLA_PROVE [CHECKOUT_CON_PLAYWRIGHT]
import assert from 'node:assert/strict';
import path from 'node:path';
import os from 'node:os';
import { createRequire } from 'node:module';
import { spawn, execFileSync } from 'node:child_process';
import { once } from 'node:events';
import { mkdtemp, mkdir, writeFile, rm } from 'node:fs/promises';
const [source, output, modules = source] = process.argv.slice(2);
const app = path.resolve(source),
  out = path.resolve(output);
const { chromium, webkit } = createRequire(path.resolve(modules, 'package.json'))('playwright');
const dir = await mkdtemp(path.join(os.tmpdir(), 'cric-case-volume-'));
const git = (...args) => execFileSync('git', args, { cwd: app, encoding: 'utf8' }).trim();
const report = {
  sha: git('rev-parse', 'HEAD'),
  clean: !git('status', '--porcelain'),
  utc: new Date().toISOString(),
  sessions: [],
};
const core = `from server.store import initialize
from multidiscipline.web import Handler
from http.server import ThreadingHTTPServer
initialize()
s=ThreadingHTTPServer(('127.0.0.1',0),Handler)
print(s.server_port,flush=True)
s.serve_forever()`;
const server = spawn('python3', ['-uc', core], {
  cwd: app,
  env: { PATH: process.env.PATH, PYTHONDONTWRITEBYTECODE: '1', ASTRA_DATA: dir, ASTRA_HOSTED: '0' },
  stdio: ['ignore', 'pipe', 'inherit'],
});
let browser;
await mkdir(out, { recursive: true });
try {
  const [port] = await once(server.stdout, 'data');
  const base = 'http://127.0.0.1:' + String(port).trim();
  for (const [which, engine] of Object.entries({ chromium, webkit })) {
    browser = await engine.launch(which === 'chromium' ? { executablePath: process.env.ASTRA_CHROME } : {});
    const ctx = await browser.newContext({ viewport: { width: 320, height: 780 }, reducedMotion: 'reduce' });
    await ctx.addInitScript(() => {
      const native = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (kind, ...args) {
        return /webgl/i.test(kind) ? null : native.call(this, kind, ...args);
      };
    });
    assert.equal(
      (
        await ctx.request.post(base + '/api/demo', { data: {}, headers: { 'X-Astra-Request': '1' } })
      ).status(),
      200,
    );
    const s = await ctx.newPage();
    s.setDefaultTimeout(7000);
    const result = { browser: which, version: browser.version() };
    report.sessions.push(result);
    await s.goto(base + '/index.html#materiale/C2-E007/C2');
    await s.getByRole('link', { name: 'Apri il banco di galleggiamento' }).click();
    await s.locator('.resource-toolbar').waitFor();
    assert.equal(new URL(s.url()).pathname, '/');
    await s.waitForFunction(
      () => document.querySelector('[data-view=diagram]')?.getAttribute('aria-pressed') === 'true',
    );
    result.fallback = await s.locator('[data-help]').textContent();
    assert.match(result.fallback, /WebGL non disponibile/);
    const ctl = s.locator('[data-controls]');
    if (!(await ctl.locator('[name=volume]').isVisible())) await ctl.locator('summary').click();
    async function read(expected) {
      const body = await s.locator('[data-readings]').innerText();
      const x = Number(await ctl.locator('[name=x]').inputValue()),
        v = Number(await ctl.locator('[name=volume]').inputValue());
      const values = [
        x,
        v,
        Number(/Volume immerso\s*(\d+(?:,\d+)?)\s*cm³/.exec(body)[1].replace(',', '.')),
        Number(/Volume emerso\s*(\d+(?:,\d+)?)\s*cm³/.exec(body)[1].replace(',', '.')),
      ];
      assert.deepEqual(values, expected);
      return values;
    }
    result.aperturaConE007 = await read([800, 450, 360, 90]);
    await ctl.locator('[name=volume]').press('ArrowRight');
    for (let i = 0; i < 2; i++) await ctl.locator('[name=x]').press('ArrowRight');
    result.controlliModificati = await read([900, 500, 450, 50]);
    await s.locator('[data-case-link]').click();
    const publicUrl = await s.locator('[data-case-link-result] input').inputValue();
    const token = new URL(publicUrl).hash.split('/')[2],
      payload = JSON.parse(Buffer.from(token, 'base64url').toString());
    assert.deepEqual(payload.parameters, { x: 900, volume: 500 });
    assert.equal(payload.view, 'diagram');
    await s.goto(publicUrl);
    await s.reload();
    await s.locator('.resource-toolbar').waitFor();
    result.riaperto = await read([900, 500, 450, 50]);
    if (!(await ctl.locator('[name=volume]').isVisible())) await ctl.locator('summary').click();
    await ctl.locator('[name=x]').press('End');
    await ctl.locator('[name=volume]').press('Home');
    result.equilibrioAlLimite = await read([1000, 50, 50, 0]);
    await s.locator('.bench-stage').screenshot({ path: path.join(out, which + '-tavola-senza-webgl.png') });
    const drawing = s.locator('[data-drawing]');
    const box = () =>
      drawing.evaluate((node) => ({
        width: node.clientWidth,
        content: node.scrollWidth,
        left: node.scrollLeft,
      }));
    const initial = await box();
    await drawing.focus();
    if (initial.content > initial.width) {
      await drawing.press('ArrowRight');
      await s
        .waitForFunction(() => document.querySelector('[data-drawing]').scrollLeft > 0, null, {
          timeout: 900,
        })
        .catch(() => {});
    }
    result.tavola320 = { prima: initial, dopoFreccia: await box() };
    if (result.tavola320.dopoFreccia.left === initial.left && initial.content > initial.width) {
      await drawing.hover();
      await s.mouse.wheel(120, 0);
      await s
        .waitForFunction(() => document.querySelector('[data-drawing]').scrollLeft > 0, null, {
          timeout: 900,
        })
        .catch(() => {});
      result.tavola320.dopoRotellaOrizzontale = await box();
    }
    await s.goto(base + '/index.html#banco/SIM-C2-L004-03');
    await s.getByRole('radio', { name: 'Aumenta', exact: true }).check();
    await s.locator('[data-predict] button').click();
    result.guidatoPrimaMisura = await read([250, 450, 112.5, 337.5]);
    await s.locator('[data-compare]').click();
    result.guidatoSecondaMisura = await read([800, 450, 360, 90]);
    const name = await s.locator('.resource-toolbar [data-case-link]').count();
    assert.equal(name, 1);
    await browser.close();
    browser = null;
  }
  report.status = 'PASS';
  console.log(
    'Tre impostazioni di volume/densità, tavola senza WebGL e ingresso storico verificati nei due browser.',
  );
} catch (err) {
  report.error = err.stack;
  throw err;
} finally {
  await writeFile(path.join(out, 'controlli.json'), JSON.stringify(report, null, 2) + '\n');
  await browser?.close();
  server.kill();
  await rm(dir, { recursive: true, force: true });
}
