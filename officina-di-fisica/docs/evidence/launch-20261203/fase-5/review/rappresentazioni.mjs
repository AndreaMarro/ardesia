import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import path from 'node:path';
import { lab, settled, sha256 } from './comune.mjs';
import { setDensity, values } from './banco.mjs';
const [pkg, out, stage = 'head'] = process.argv.slice(2);
const l = await lab(pkg, out);
l.report.fase = stage;
const require = createRequire(
  path.join(path.resolve(process.env.PACKAGE_PLAYWRIGHT || pkg), 'package.json'),
);
const { PNG } = require('pngjs');
function countColors(bytes) {
  const png = PNG.sync.read(bytes);
  const colors = new Set();
  for (let i = 0; i < png.data.length; i += 4) {
    colors.add((png.data[i] << 16) + (png.data[i + 1] << 8) + png.data[i + 2]);
  }
  return { larghezza: png.width, altezza: png.height, colori: colors.size, sha256: sha256(bytes) };
}
async function observe(page, label, ordinal) {
  const status = page.locator('[data-display]');
  await status.waitFor();
  await settled(page);
  const renderer = await page.evaluate(() => {
    const canvas = document.querySelector('.bench-stage canvas');
    const gl = window.__f5Context;
    const drawing = document.querySelector('[data-drawing] svg');
    const shown = (el) => !!el && el.checkVisibility() && el.getBoundingClientRect().height > 0;
    let adapter = null;
    if (gl && !gl.isContextLost()) {
      const ext = gl.getExtension('WEBGL_debug_renderer_info');
      adapter = gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER);
    }
    return {
      tipoWebGL: gl?.constructor.name ?? null,
      adattatore: adapter,
      canvasVisibile: shown(canvas),
      svgVisibile: shown(drawing),
      chiamateWebGL: window.__f5Calls,
    };
  });
  const view = await page.locator('[data-view][aria-pressed=true]').getAttribute('data-view');
  const actual = renderer.canvasVisibile ? 'canvas' : '[data-drawing] svg';
  const target = page.locator('.bench-stage ' + actual);
  const bytes = await target.screenshot({
    path: ordinal ? path.join(l.out, label + '.png') : undefined,
    animations: 'disabled',
  });
  const img = countColors(bytes);
  assert.ok(img.colori > 8, label + ' ' + JSON.stringify(img));
  const readout = await values(page);
  return {
    selezione: view,
    annuncio: await status.innerText(),
    ...renderer,
    fotogramma: img,
    rho: readout.densitaKgM3,
    misure: readout.lettureDelBanco,
  };
}
async function run(engine, browser, deny) {
  const tutor = await l.actor(browser, 'viste-fisiche');
  const page = tutor.p;
  await page.addInitScript((flag) => {
    const get = HTMLCanvasElement.prototype.getContext;
    window.__f5Calls = 0;
    HTMLCanvasElement.prototype.getContext = function (kind, ...args) {
      if (kind.includes('webgl')) {
        window.__f5Calls++;
        if (flag) return null;
        const ctx = get.call(this, kind, ...args);
        if (ctx && this.closest('.bench-stage')) window.__f5Context = ctx;
        return ctx;
      }
      return get.call(this, kind, ...args);
    };
  }, deny);
  const act = (_, fn) => fn();
  await page.goto(l.base + '/#materiale/C2-E007/C2');
  await page.getByRole('link', { name: 'Apri il banco di galleggiamento', exact: true }).click();
  await page.locator('[data-readings]').waitFor();
  await setDensity(page, 800, act);
  const active = page.locator('[data-view][aria-pressed=true]');
  await active.waitFor();
  if (deny) await page.locator('[data-drawing] svg').waitFor();
  else await page.locator('.bench-stage canvas:visible').waitFor();
  const first = await observe(page, engine + (deny ? '-senza-webgl-800' : '-webgl-800'), true);
  assert.equal(first.rho, 800);
  assert.match(first.misure, /Volume immerso\s+360 cm³/);
  assert.match(first.misure, /Volume emerso\s+90 cm³/);
  assert.ok(first.chiamateWebGL > 0);
  assert.equal(first.canvasVisibile, !deny);
  assert.equal(first.svgVisibile, deny);
  assert.equal(await page.locator('[data-view=orbit]').isDisabled(), deny);
  await setDensity(page, 900, act);
  const second = await observe(page, engine + (deny ? '-senza-webgl-900' : '-webgl-900'), false);
  assert.match(second.misure, /Volume immerso\s+405 cm³/);
  assert.match(second.misure, /Volume emerso\s+45 cm³/);
  const button = page.locator('[data-view=diagram]');
  await button.press('Enter');
  await page.locator('[data-drawing] svg').waitFor();
  const flat = await observe(page, engine + (deny ? '-senza-webgl-900' : '-tavola-900'), true);
  assert.ok(flat.svgVisibile);
  assert.equal(flat.canvasVisibile, false);
  assert.equal(flat.selezione, 'diagram');
  assert.match(flat.misure, /Volume immerso\s+405 cm³/);
  l.report.profili.push({
    motore: engine,
    versione: browser.version(),
    webglImpedito: deny,
    inizio: first,
    cambioDensita: second,
    vistaPiana: flat,
  });
}
try {
  for (const name of (process.env.F5_MOTORI?.split(',') || ['chromium', 'webkit'])) {
    const browser = await l.pw[name].launch(
      name === 'chromium' ? { args: ['--enable-unsafe-swiftshader'] } : {},
    );
    try {
      for (const denied of [false, true]) await run(name, browser, denied);
    } finally {
      await browser.close();
    }
  }
  l.report.esito = 'PASS';
  console.log(
    stage,
    l.report.profili.map(
      (row) => [row.motore, row.webglImpedito, row.inizio.adattatore, row.inizio.selezione],
    ),
  );
} catch (error) {
  l.report.errore = error.message;
  throw error;
} finally {
  await l.close('rappresentazioni.json');
}
