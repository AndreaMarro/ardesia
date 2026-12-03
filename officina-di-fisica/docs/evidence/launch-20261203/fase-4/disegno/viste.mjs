// Real course reader and practice, an isolated SQLite archive for each invocation.
import assert from 'node:assert/strict';
import path from 'node:path';
import os from 'node:os';
import { createRequire } from 'node:module';
import { spawn, execFileSync } from 'node:child_process';
import { once } from 'node:events';
import { createHash } from 'node:crypto';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
const [project, destination, stage = 'candidata'] = process.argv.slice(2);
assert.ok(
  project && destination && ['base', 'candidata', 'merge'].includes(stage),
  'node viste.mjs /percorso/officina-di-fisica /cartella/ricevute [base|candidata|merge]',
);
const root = path.resolve(project),
  out = path.resolve(destination);
const require = createRequire(path.join(root, 'package.json'));
const { chromium, webkit } = require('playwright');
const { PNG } = require('pngjs');
const scratch = await mkdtemp(path.join(os.tmpdir(), 'cric-f4-disegno-'));
await mkdir(out, { recursive: true });
const boot =
  "from server.store import initialize; from http.server import ThreadingHTTPServer; from multidiscipline.web import Handler; initialize(); s=ThreadingHTTPServer(('127.0.0.1',0),Handler); print(s.server_port,flush=True); s.serve_forever()";
const server = spawn('python3', ['-uc', boot], {
  cwd: root,
  env: {
    PATH: process.env.PATH,
    PYTHONDONTWRITEBYTECODE: '1',
    PYTHONIOENCODING: 'utf-8',
    ASTRA_DATA: scratch,
    ASTRA_HOSTED: '0',
  },
  stdio: ['ignore', 'pipe', 'inherit'],
});
const results = {
  utc: new Date().toISOString(),
  stage,
  sha: execFileSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8' }).trim(),
  tree: execFileSync('git', ['rev-parse', 'HEAD^{tree}'], { cwd: root, encoding: 'utf8' }).trim(),
  fileModificatiNelPackage: execFileSync('git', ['diff', '--name-only', 'HEAD', '--', '.'], {
    cwd: root,
    encoding: 'utf8',
  })
    .trim()
    .split('\n')
    .filter(Boolean),
  replaySha256: createHash('sha256')
    .update(await readFile(new URL(import.meta.url)))
    .digest('hex'),
  ambiente: {
    sistema: os.type(),
    kernel: os.release(),
    arch: os.arch(),
    node: process.version,
    macOS:
      process.platform === 'darwin'
        ? execFileSync('sw_vers', ['-productVersion'], { encoding: 'utf8' }).trim()
        : undefined,
    playwright: require('playwright/package.json').version,
  },
  browsers: [],
  captures: [],
};
let host;
async function post(ctx, route, data) {
  const res = await ctx.request.post(host + '/api/' + route, { headers: { 'X-Astra-Request': '1' }, data });
  assert.equal(res.status(), 200, route);
  return res.json();
}
async function capture(view, file) {
  const png = await view.screenshot({ path: path.join(out, file), animations: 'disabled' });
  results.captures.push({
    file,
    width: png.readUInt32BE(16),
    height: png.readUInt32BE(20),
    sha256: createHash('sha256').update(png).digest('hex'),
  });
  return png;
}
async function grey(page, locator, name) {
  const style = await page.addStyleTag({ content: 'html {filter:grayscale(1)}' });
  const png = PNG.sync.read(await capture(locator, name));
  let chroma = 0;
  for (let i = 0; i < png.data.length; i += 4)
    chroma = Math.max(
      chroma,
      Math.abs(png.data[i] - png.data[i + 1]),
      Math.abs(png.data[i] - png.data[i + 2]),
    );
  await style.evaluate((el) => el.remove());
  assert.ok(chroma <= 1);
  return { pixelChromaMax: chroma };
}
const visited = [];
async function chart(page, report, label, logImage) {
  const img = page.locator('.question-shell img[src$="/C1-aree.svg"]').first();
  await img.waitFor();
  await img.scrollIntoViewIfNeeded();
  const stats = await img.evaluate(async (el) => {
    await el.decode();
    await document.fonts.ready;
    const source = await fetch(el.currentSrc);
    if (!source.ok) throw Error('Figure ' + source.status);
    const parsed = new DOMParser().parseFromString(await source.text(), 'image/svg+xml');
    const bounds = el.getBoundingClientRect();
    const svg = parsed.documentElement;
    const vb = svg.getAttribute('viewBox').split(/\s+/).map(Number);
    const scale = Math.min(bounds.width / vb[2], bounds.height / vb[3]);
    // Load in its own viewport and measure rendered glyph boxes, including transforms, using the same browser.
    const segments = [...svg.querySelectorAll('rect[x]')].map((r) =>
      ['x', 'y', 'width', 'height'].map((k) => +r.getAttribute(k)),
    );
    return {
      image: [bounds.width, bounds.height],
      viewport: innerWidth,
      documentWidth: document.documentElement.scrollWidth,
      src: new URL(el.currentSrc).pathname + new URL(el.currentSrc).search,
      alt: el.alt,
      scale,
      segments,
    };
  });
  // Reopen the very bytes of the authorised image, at its own CSS width. SIG tests below also sample real raster ink.
  const reader = await page.context().newPage();
  await reader.setViewportSize({ width: Math.round(stats.image[0]), height: Math.round(stats.image[1]) });
  await reader.goto(host + stats.src);
  const labels = await reader.locator('svg text').evaluateAll((nodes) =>
    nodes.map((el) => {
      const b = el.getBBox(),
        m = el.getCTM();
      const p = new DOMPoint(b.x, b.y).matrixTransform(m);
      return {
        text: el.textContent,
        fontCSS: +(parseFloat(getComputedStyle(el).fontSize) * Math.hypot(m.a, m.b)).toFixed(2),
        box: [p.x, p.y, b.width * m.a, b.height * m.d].map((n) => +n.toFixed(2)),
      };
    }),
  );
  await reader.close();
  const screenshot = PNG.sync.read(await img.screenshot());
  // Bounding ink of the isolated time-axis unit, in the actual image raster. Original coordinates in its 580×226 viewBox.
  const raster = (left, right, top, bottom) => {
    let x0 = screenshot.width,
      x1 = -1,
      y0 = screenshot.height,
      y1 = -1;
    for (
      let y = Math.max(0, Math.floor(top * screenshot.height));
      y < Math.min(screenshot.height, Math.ceil(bottom * screenshot.height));
      y++
    )
      for (
        let x = Math.floor(left * screenshot.width);
        x < Math.min(screenshot.width, Math.ceil(right * screenshot.width));
        x++
      ) {
        const i = 4 * (y * screenshot.width + x);
        if (Math.max(...screenshot.data.subarray(i, i + 3)) < 140) {
          x0 = Math.min(x, x0);
          x1 = Math.max(x, x1);
          y0 = Math.min(y, y0);
          y1 = Math.max(y, y1);
        }
      }
    return { x: x0, y: y0, width: x1 - x0 + 1, height: y1 - y0 + 1 };
  };
  const ink = raster(512 / 580, 1, 0.24, 0.68);
  assert.ok(ink.width > 6 && ink.height >= 5, JSON.stringify(ink));
  assert.deepEqual(stats.segments, [
    [82, 44, 160, 72],
    [242, 116, 200, 48],
  ]);
  assert.equal(stats.documentWidth, stats.viewport);
  assert.equal(labels.length, 7);
  assert.ok(
    labels.every(
      (l) =>
        l.box[0] >= -1 &&
        l.box[1] >= -1 &&
        l.box[0] + l.box[2] <= stats.image[0] + 1 &&
        l.box[1] + l.box[3] <= stats.image[1] + 1,
    ),
    JSON.stringify(labels),
  );
  for (let i = 0; i < labels.length; i++)
    for (let j = i + 1; j < labels.length; j++) {
      let [x, y, w, h] = labels[i].box,
        [a, b, c, d] = labels[j].box;
      assert.ok(x + w <= a || a + c <= x || y + h <= b || b + d <= y, JSON.stringify([labels[i], labels[j]]));
    }
  if (stage !== 'base' && stats.viewport === 320) {
    assert.ok(
      labels.every((l) => l.fontCSS >= 14),
      JSON.stringify(labels),
    );
    assert.ok(ink.height >= 12, 'Actual rendered t (s) too small: ' + JSON.stringify(ink));
  }
  report.graph.push({ label, ...stats, labels, timeUnitInk: ink });
  if (logImage) {
    const panel = img.locator('..').locator('xpath=ancestor::figure[1] | self::figure').first();
    await capture(panel, report.engine + '-' + label + '-figura.png');
    report.graph.at(-1).grayscale = await grey(page, panel, report.engine + '-' + label + '-monocromo.png');
  }
}
async function tabTrail(page, reader) {
  await page.locator('main').focus();
  const steps = [];
  for (let n = 0; n < 40; n++) {
    await page.keyboard.press('Tab');
    const focus = await page.evaluate(() => {
      const e = document.activeElement,
        box = e.getBoundingClientRect();
      return {
        role: e.getAttribute('role') || e.tagName.toLowerCase(),
        name: (e.getAttribute('aria-label') || e.textContent || '').trim().slice(0, 64),
        inMain: !!e.closest('main'),
        y: Math.round(box.y + scrollY),
        outline: getComputedStyle(e).outlineStyle,
      };
    });
    if (!focus.inMain) break;
    steps.push(focus);
  }
  assert.ok(steps.length > 0 && steps.length < 40);
  return steps;
}
async function material(page, id, report) {
  await page.goto(host + '/#materiale/' + id + '/' + id.slice(0, 2));
  const reader = page
    .locator('article.reader')
    .filter({ has: page.locator('.meta').filter({ hasText: id }) });
  await reader.locator('h1').waitFor();
  await reader.locator('.lettura-contenuto .copy').waitFor();
  await page.evaluate(() => document.fonts.ready);
  report.fonts = await reader.evaluate((el) => ({
    testo: getComputedStyle(el.querySelector('.copy p')).fontFamily,
    titolo: getComputedStyle(el.querySelector('h1')).fontFamily,
    fontLocaliCaricati: [...document.fonts]
      .filter((f) => f.status === 'loaded')
      .map((f) => [f.family, f.style, f.weight]),
  }));
  const blocks = reader.locator('.lettura-contenuto .copy').first();
  const optional = reader
    .locator('button')
    .filter({ hasText: /Mostra tutto/ })
    .first();
  if (await optional.isVisible()) await optional.click();
  const math = blocks.locator('.math');
  await math.first().locator('.katex').waitFor();
  const formulas = await math.evaluateAll((nodes) =>
    nodes.map((el) => ({
      client: el.clientWidth,
      scroll: el.scrollWidth,
      tabindex: el.tabIndex,
      role: el.getAttribute('role'),
      name: el.getAttribute('aria-label'),
      bases: el.querySelectorAll('.katex-html > .base').length,
      text: el.querySelector('annotation')?.textContent,
    })),
  );
  for (const entry of formulas) if (entry.scroll > entry.client + 1) assert.equal(entry.tabindex, 0, id);
  const long = blocks.locator('.math[tabindex="0"]').first();
  let keyboard = null;
  if (await long.count()) {
    await long.focus();
    const before = await long.evaluate((el) => el.scrollLeft);
    await long.press('ArrowRight');
    const after = await long.evaluate((el) => el.scrollLeft);
    assert.ok(after > before);
    keyboard = { before, after };
    await long.press('ArrowLeft');
  }
  await blocks.scrollIntoViewIfNeeded();
  await capture(blocks, report.engine + '-' + id + '-testo.png');
  const keys = await tabTrail(page, reader);
  const data = {
    id,
    title: await reader.locator('h1').innerText(),
    formulas,
    keyboard,
    tab: keys,
    monochrome: await grey(page, blocks, report.engine + '-' + id + '-monocromo.png'),
  };
  if (report.engine === 'chromium' && id === 'C2-E007') {
    const file = path.join(out, 'E007-A4.pdf');
    await page.pdf({
      path: file,
      format: 'A4',
      printBackground: true,
      preferCSSPageSize: false,
      tagged: true,
    });
    data.print = {
      fonts: execFileSync('pdffonts', [file], { encoding: 'utf8' }).trim().split('\n').slice(2),
      file: 'E007-A4.pdf',
      metadata: execFileSync('pdfinfo', [file], { encoding: 'utf8' })
        .split('\n')
        .filter((l) => /^Page(s| size):|^Tagged:/.test(l)),
      text: execFileSync('pdftotext', ['-layout', file, '-'], { encoding: 'utf8' }).replace(/\s+/g, ' '),
    };
    assert.match(data.print.text, /densità|galleggia/i);
    assert.ok(data.print.metadata.some((x) => x.includes('A4')));
    if (stage !== 'base') {
      assert.ok(data.print.metadata.some((x) => /^Pages:\s+1$/.test(x)));
      assert.match(data.print.text, /Appunti/);
      assert.doesNotMatch(data.print.text, /Leggi in breve/);
      const short = reader.getByRole('link', { name: 'Leggi in breve', exact: true });
      await short.click();
      const details = page.locator('[data-modello-passaggi]');
      await details.locator(':scope > summary').waitFor();
      data.print.alternative = [];
      for (const open of [false, true]) {
        if (open) await details.locator(':scope > summary').press('Enter');
        const name = 'E007-' + (open ? 'passaggi' : 'breve') + '-A4.pdf';
        const file = path.join(out, name);
        await page.pdf({
          path: file,
          format: 'A4',
          printBackground: true,
          preferCSSPageSize: false,
          tagged: true,
        });
        const text = execFileSync('pdftotext', ['-layout', file, '-'], { encoding: 'utf8' }).replace(
          /\s+/g,
          ' ',
        );
        assert.match(text, /Appunti/);
        assert.equal(/Il rapporto/.test(text), open);
        assert.equal((text.match(/In equilibrio la forza di Archimede/g) || []).length, 1);
        data.print.alternative.push({
          name,
          detailsOpen: open,
          characters: text.length,
          hasFinalComparison: /Il rapporto/.test(text),
        });
      }
    }
  }
  report.materials.push(data);
}
async function fluids(page, report) {
  const start = performance.now(),
    actions = [];
  const mark = async (label) =>
    actions.push({
      label,
      ms: Math.round(performance.now() - start),
      focus: await page.evaluate(() => document.activeElement?.outerHTML.split('>')[0].slice(0, 120)),
    });
  await page.goto(host + '/#materiale/C2-E007/C2');
  await page.locator('.reader a[href="#laboratori/C2/C2-L004"]').click();
  await mark('Apri le simulazioni della lezione di E007');
  await page.locator('a[href^="#banco/SIM-C2-L004-03/"]').click();
  await mark('Apri il banco di galleggiamento');
  await page.getByRole('radio', { name: 'Aumenta', exact: true }).check();
  await mark('Formula la previsione');
  await page.locator('[data-predict] button').click();
  await mark('Confronta con il banco');
  await page.locator('[data-readings]').waitFor();
  await page.locator('[data-compare]').click();
  await mark('Scegli seconda misura');
  const slider = page.locator('[data-controls] input[name=x]'),
    states = [];
  for (const density of [800, 900]) {
    let presses = 0;
    while (Number(await slider.inputValue()) < density) {
      const previous = await slider.inputValue();
      await slider.press('ArrowRight');
      assert.notEqual(await slider.inputValue(), previous, 'Il cursore deve avanzare');
      presses++;
    }
    assert.equal(Number(await slider.inputValue()), density);
    const values = await page.locator('[data-readings]').innerText();
    assert.ok(values.includes(density / 10 + ' %'));
    await mark('Imposta ' + density + ' kg/m³');
    states.push({ density, presses, values });
  }
  const drawing = page.locator('[data-drawing] svg:visible').first();
  await drawing.waitFor();
  await capture(drawing, report.engine + '-fluidi-900-disegno.png');
  await capture(page.locator('[data-readings]'), report.engine + '-fluidi-900-letture.png');
  report.fluidi = {
    actions,
    states,
    view: 'Tavola 2D, WebGL indisponibile',
    reducedMotion: await page.evaluate(() => matchMedia('(prefers-reduced-motion: reduce)').matches),
  };
}
async function walkthrough(engine, browser) {
  const context = await browser.newContext({
    viewport: { width: 320, height: 780 },
    deviceScaleFactor: 1,
    reducedMotion: 'reduce',
  });
  await context.addInitScript(() => {
    const original = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (name, ...args) {
      if (['webgl', 'webgl2', 'experimental-webgl'].includes(name)) return null;
      return original.call(this, name, ...args);
    };
  });
  const report = { engine, version: browser.version(), graph: [], materials: [] };
  results.browsers.push(report);
  const guestStatus = (await context.request.get(host + '/figures/C1-aree.svg?lettura=grande')).status();
  report.guest = guestStatus;
  assert.equal(guestStatus, 403);
  await post(context, 'demo', {});
  const page = await context.newPage();
  const open = await post(context, 'runs', {
    course: 'C1',
    item: 'C1-Q027',
    mode: 'practice',
    requestId: 'f4-disegno-' + engine,
  });
  await page.goto(host + '/#prova/' + open.id);
  const field = page.locator('#response [name=value]');
  await field.waitFor();
  assert.equal(
    await page.locator('.feedback,img[src*="C1-Q027-andata"],img[src*="C1-Q027-somma"]').count(),
    0,
  );
  for (const [width, label, images] of [
    [320, 'iniziale-320', true],
    [1024, 'allargato-1024', false],
    [320, 'ristretto-320', true],
  ]) {
    await page.setViewportSize({ width, height: 780 });
    await chart(page, report, label, images);
  }
  await capture(page, engine + '-frame-320.png');
  const ink = page.locator('.exercise-prompt');
  const fontAt100 = await ink.evaluate((el) => parseFloat(getComputedStyle(el).fontSize));
  const bigger = await page.addStyleTag({ content: 'html {font-size:200%}' });
  await page.evaluate(() => document.fonts.ready);
  const fontAt200 = await ink.evaluate((el) => parseFloat(getComputedStyle(el).fontSize));
  report.zoom = {
    text200: {
      before: fontAt100,
      after: fontAt200,
      width: await page.evaluate(() => document.documentElement.scrollWidth),
    },
  };
  report.zoom.text200.outside = await page.evaluate(() =>
    [...document.querySelectorAll('body *')]
      .filter((el) => el.getBoundingClientRect().right > 321)
      .map((el) => [
        el.tagName,
        el.className.toString().slice(0, 40),
        el.textContent?.trim().slice(0, 30),
        Math.round(el.getBoundingClientRect().width),
      ])
      .slice(0, 20),
  );
  assert.ok(fontAt200 >= fontAt100 * 1.99);
  if (stage !== 'base')
    assert.equal(report.zoom.text200.width, 320, JSON.stringify(report.zoom.text200.outside));
  await bigger.evaluate((el) => el.remove());
  if (engine === 'chromium') {
    const session = await context.newCDPSession(page);
    await session.send('Emulation.setPageScaleFactor', { pageScaleFactor: 2 });
    report.zoom.optical = await page.evaluate(() => ({
      scale: visualViewport.scale,
      width: visualViewport.width,
      layout: document.documentElement.clientWidth,
    }));
    assert.equal(report.zoom.optical.scale, 2);
    await capture(page, engine + '-zoom-200.png');
    await session.send('Emulation.setPageScaleFactor', { pageScaleFactor: 1 });
    await session.detach();
  }
  await field.fill('-2');
  await field.press('Enter');
  await page.locator('.feedback').waitFor();
  const before = await context.request.get(host + '/api/run/' + open.id);
  const saved = (await before.json()).items[0];
  report.official = {
    id: saved.id,
    version: saved.version,
    given: saved.given,
    correct: saved.correct,
    hints: saved.hints,
    aided: saved.aided,
  };
  assert.equal(saved.version, 2);
  assert.equal(saved.aided, false);
  const entry = page.getByRole('button', { name: 'Prova il ritorno di 7 s' });
  await entry.focus();
  await entry.press('Enter');
  const variant = page.locator('.campo-recupero');
  const input = variant.getByLabel('Spostamento finale (m)', { exact: true });
  await input.fill('+2');
  await input.press('Enter');
  await variant.locator('#campo-riscontro').waitFor();
  const feedback = await variant.locator('#campo-riscontro').evaluate((el) => ({
    focus: el === document.activeElement,
    text: el.innerText,
    role: el.getAttribute('role'),
    live: el.getAttribute('aria-live'),
  }));
  const track = variant.getByRole('button', { name: 'Rivedi questi 7 s sulla pista' });
  await track.focus();
  await track.press('Enter');
  const slider = variant.locator('#campo-tempo');
  await slider.waitFor();
  await slider.focus();
  await slider.press('End');
  const planar = variant.locator('[data-pista-piana] svg');
  await planar.waitFor();
  const desc = await planar.getAttribute('aria-label');
  assert.match(desc, /−2 m al secondo 11/);
  const live = await slider.getAttribute('aria-valuetext');
  await capture(planar, engine + '-campo-2d.png');
  const table = variant.getByRole('button', { name: 'Tabella', exact: true });
  await table.focus();
  await table.press('Enter');
  const values = await variant.getByRole('table').innerText();
  assert.match(values, /26/);
  await page.reload();
  await variant.getByRole('table').waitFor();
  report.campo = {
    feedback,
    alternative: desc,
    live,
    values,
    afterReload: await slider.inputValue(),
    focus: await page.evaluate(() => document.activeElement.id),
    reducedMotion: await page.evaluate(() => ({
      requested: matchMedia('(prefers-reduced-motion: reduce)').matches,
      animations: document.getAnimations().filter((a) => a.playState === 'running').length,
    })),
    monochrome: await grey(page, variant.getByRole('table'), engine + '-campo-tabella-bn.png'),
  };
  if (engine === 'chromium') {
    const file = path.join(out, 'Campo-tabella-A4.pdf');
    await page.pdf({ path: file, format: 'A4', printBackground: true, tagged: true });
    report.campo.a4 = {
      file: path.basename(file),
      text: execFileSync('pdftotext', ['-layout', file, '-'], { encoding: 'utf8' }).replace(/\s+/g, ' '),
    };
    assert.match(report.campo.a4.text, /Tempo \(s\).*Posizione \(m\).*Distanza \(m\)/);
  }
  const back = variant.locator('[data-rispondi]');
  await back.press('Enter');
  assert.ok(await input.evaluate((el) => el === document.activeElement));
  await input.fill('-2');
  await input.press('Enter');
  const correction = await variant.locator('#campo-riscontro').innerText();
  assert.match(correction, /−2/);
  report.campo.correction = { text: correction, focus: await page.evaluate(() => document.activeElement.id) };
  await variant.locator('[data-torna]').press('Enter');
  const after = (await (await context.request.get(host + '/api/run/' + open.id)).json()).items[0];
  assert.deepEqual(
    [after.id, after.version, after.correct, after.aided, after.hints],
    [saved.id, saved.version, saved.correct, saved.aided, saved.hints],
  );
  for (const id of ['C2-E007', 'C3-E003']) await material(page, id, report);
  await fluids(page, report);
  await page.goto(host + '/index.html#prova/' + open.id);
  await page.locator('.feedback').waitFor();
  await chart(page, report, 'indice-fisica-320', false);
  await context.close();
}
try {
  const [msg] = await once(server.stdout, 'data');
  host = 'http://127.0.0.1:' + String(msg).trim();
  for (const [name, driver] of Object.entries({ chromium, webkit })) {
    const browser = await driver.launch();
    visited.push(browser);
    await walkthrough(name, browser);
    await browser.close();
  }
  results.status = 'PASS';
} catch (e) {
  results.error = e.stack;
  throw e;
} finally {
  await writeFile(path.join(out, 'misure.json'), JSON.stringify(results, null, 2) + '\n');
  for (const b of visited) await b.close();
  server.kill();
  await rm(scratch, { recursive: true, force: true });
}
