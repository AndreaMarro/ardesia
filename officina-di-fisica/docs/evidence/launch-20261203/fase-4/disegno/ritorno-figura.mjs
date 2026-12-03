// From the focused sign diagnostic, reach the figure and the response with actual key strokes.
import assert from 'node:assert/strict';
import path from 'node:path';
import os from 'node:os';
import { createRequire } from 'node:module';
import { spawn, execFileSync } from 'node:child_process';
import { once } from 'node:events';
import { mkdtemp, mkdir, writeFile, rm, readFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
const [project, destination, stage] = process.argv.slice(2);
assert.ok(
  project && destination && ['base', 'candidata', 'merge'].includes(stage),
  'node ritorno-figura.mjs /percorso/officina-di-fisica /cartella/ricevute base|candidata|merge',
);
const root = path.resolve(project),
  out = path.resolve(destination);
const { chromium, webkit } = createRequire(path.join(root, 'package.json'))('playwright');
const data = await mkdtemp(path.join(os.tmpdir(), 'cric-f4-focus-'));
await mkdir(out, { recursive: true });
const server = spawn(
  'python3',
  [
    '-uc',
    "from server.store import initialize; from http.server import ThreadingHTTPServer; from multidiscipline.web import Handler; initialize(); s=ThreadingHTTPServer(('127.0.0.1',0),Handler); print(s.server_port,flush=True); s.serve_forever()",
  ],
  {
    cwd: root,
    env: { PATH: process.env.PATH, PYTHONDONTWRITEBYTECODE: '1', ASTRA_DATA: data, ASTRA_HOSTED: '0' },
    stdio: ['ignore', 'pipe', 'inherit'],
  },
);
const report = {
  sha: execFileSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8' }).trim(),
  fileModificatiNelPackage: execFileSync('git', ['status', '--porcelain', '--', '.'], {
    cwd: root,
    encoding: 'utf8',
  })
    .trim()
    .split('\n')
    .filter(Boolean),
  replaySha256: createHash('sha256')
    .update(await readFile(new URL(import.meta.url)))
    .digest('hex'),
  stage,
  utc: new Date().toISOString(),
  os: os.release(),
  viewport: [320, 780],
  journeys: [],
};
let browser;
async function focused(page) {
  return page.evaluate(() => {
    const e = document.activeElement;
    return {
      tag: e.tagName,
      id: e.id,
      name: (e.getAttribute('aria-label') || e.getAttribute('alt') || e.value || e.innerText || '')
        .trim()
        .slice(0, 140),
      route: location.hash,
    };
  });
}
async function pathTo(page, target, keys) {
  const trace = [];
  for (let i = 0; i < 36; i++) {
    await page.keyboard.press(keys);
    trace.push(await focused(page));
    if (await target.evaluate((el) => el === document.activeElement))
      return { key: keys, reached: true, trace };
    if (
      trace.length > 1 &&
      trace.some((x, j) => j < trace.length - 1 && JSON.stringify(x) === JSON.stringify(trace.at(-1)))
    )
      break;
  }
  return { key: keys, reached: false, trace };
}
async function walk(page, origin, destination, reverse = false) {
  // Safari's ordinary Tab and its alternate all-controls navigation are both measured from the same origin.
  const ordinary = reverse ? 'Shift+Tab' : 'Tab';
  const steps = [await pathTo(page, destination, ordinary)];
  if (!steps[0].reached) {
    await origin.focus();
    steps.push(await pathTo(page, destination, reverse ? 'Alt+Shift+Tab' : 'Alt+Tab'));
  }
  return steps;
}
async function area(locator) {
  return locator.evaluate((el) => {
    const b = el.getBoundingClientRect();
    const visible = Math.max(0, Math.min(innerHeight, b.bottom) - Math.max(0, b.top));
    return {
      top: Math.round(b.top),
      bottom: Math.round(b.bottom),
      height: Math.round(b.height),
      visibleHeight: Math.round(visible),
    };
  });
}
try {
  const [line] = await once(server.stdout, 'data');
  const base = 'http://127.0.0.1:' + String(line).trim();
  for (const [name, engine] of Object.entries({ chromium, webkit })) {
    browser = await engine.launch();
    const ctx = await browser.newContext({ viewport: { width: 320, height: 780 }, reducedMotion: 'reduce' });
    await ctx.addInitScript(() => {
      const original = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (name, ...args) {
        return name.includes('webgl') ? null : original.call(this, name, ...args);
      };
    });
    const page = await ctx.newPage();
    const post = async (route, body) => {
      const response = await ctx.request.post(base + '/api/' + route, {
        data: body,
        headers: { 'X-Astra-Request': '1' },
      });
      assert.ok(response.ok());
      return response.json();
    };
    await post('demo', {});
    const run = await post('runs', {
      course: 'C1',
      item: 'C1-Q027',
      mode: 'practice',
      requestId: 'f4-focus-' + name,
    });
    await page.goto(base + '/#prova/' + run.id);
    const field = page.locator('#response [name=value]');
    await field.fill('-2');
    await field.press('Enter');
    const entry = page.getByRole('button', { name: 'Prova il ritorno di 7 s' });
    await entry.press('Enter');
    const panel = page.locator('.campo-recupero'),
      input = panel.locator('#campo-valore'),
      feedback = panel.locator('#campo-riscontro'),
      button = panel.locator('[data-apri-pista]'),
      heading = panel.locator('#campo-titolo-pista'),
      slider = panel.locator('#campo-tempo');
    await input.fill('+2');
    await input.press('Enter');
    assert.ok(await feedback.evaluate((e) => e === document.activeElement));
    const result = { engine: name, version: browser.version(), from: await focused(page), sequences: {} };
    report.journeys.push(result);
    async function activate(label, origin, target, reverse = false) {
      const steps = await walk(page, origin, target, reverse);
      result.sequences[label] = steps;
      if (!steps.at(-1).reached)
        throw new Error(name + ' ' + label + ': comando irraggiungibile dai due percorsi di tastiera');
      await page.keyboard.press('Enter');
    }
    await activate('diagnosticaAllaPista', feedback, button);
    assert.ok(await heading.evaluate((el) => el === document.activeElement));
    const drawing = panel.locator('[data-pista-piana] svg');
    await drawing.waitFor();
    result.firstOpen = {
      focus: await focused(page),
      figure: await area(drawing),
      answer: await input.inputValue(),
      time: await slider.inputValue(),
    };
    assert.equal(result.firstOpen.answer, '+2');
    assert.equal(result.firstOpen.time, '0');
    await page.screenshot({ path: path.join(out, 'tastiera-primo-rientro-' + name + '.png') });
    const track = panel.locator('[data-vista=pista]'),
      table = panel.locator('[data-vista=tabella]');
    await activate('pistaAllaTabella', heading, table);
    assert.ok(await panel.locator('[data-tabella]').isVisible());
    await activate('tabellaAllaPista', table, track, true);
    await drawing.waitFor();
    assert.equal(await track.getAttribute('aria-pressed'), 'true');
    result.fromTable = {
      focus: await focused(page),
      figure: await area(drawing),
      answer: await input.inputValue(),
      time: await slider.inputValue(),
    };
    assert.equal(result.fromTable.answer, '+2');
    assert.equal(result.fromTable.time, '0');
    await page.screenshot({ path: path.join(out, 'tastiera-dalla-tabella-' + name + '.png') });
    // Use the range itself as a keyboard user. Return to the response and then revisit the same instant.
    const toSlider = await walk(page, track, slider);
    result.sequences.pistaAlCursore = toSlider;
    assert.ok(toSlider.at(-1).reached);
    await page.keyboard.press('End');
    const back = panel.locator('[data-rispondi]');
    await activate('pistaAllaRisposta', slider, back);
    assert.ok(await input.evaluate((el) => el === document.activeElement));
    assert.equal(await input.inputValue(), '+2');
    await activate('rispostaAllaStessaFigura', input, button);
    assert.equal(await slider.inputValue(), '11');
    result.secondOpen = {
      focus: await focused(page),
      figure: await area(drawing),
      label: await drawing.getAttribute('aria-label'),
      answer: await input.inputValue(),
      time: await slider.inputValue(),
    };
    assert.equal(result.secondOpen.answer, '+2');
    assert.ok(await heading.evaluate((el) => el === document.activeElement));
    if (stage !== 'base') {
      for (const step of [result.firstOpen, result.fromTable, result.secondOpen])
        assert.equal(
          step.figure.visibleHeight,
          step.figure.height,
          'La figura deve rientrare completamente.',
        );
    }
    await page.screenshot({ path: path.join(out, 'tastiera-pista-' + name + '.png') });
    await page.goto(base + '/#materiale/C2-E007/C2');
    await page.locator('.reader .figure img').first().waitFor();
    const copy = page.locator('.lettura-contenuto .copy').first();
    const exampleFigure = copy.locator('figure').first();
    const last = copy.locator(':scope > p').last();
    await copy.evaluate(async () => document.fonts.ready);
    result.ritornoDallaProsaE007 = [];
    for (const zoom of [100, 200]) {
      await page.evaluate((percent) => {
        document.documentElement.style.fontSize = percent + '%';
      }, zoom);
      await page.evaluate(
        () => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))),
      );
      await last.evaluate((el) => el.scrollIntoView({ block: 'end', behavior: 'instant' }));
      const links = page.locator('article.reader').getByRole('button', { name: 'Rivedi la figura' });
      const measure = {
        zoom,
        prosa: await area(last),
        diagramma: await area(exampleFigure.locator('img')),
        distanzaVerticale: await last.evaluate((el) =>
          Math.round(
            el.getBoundingClientRect().bottom -
              el.closest('.copy').querySelector('.figure img').getBoundingClientRect().top,
          ),
        ),
        richiamiVisibili: await links.isVisible(),
      };
      result.ritornoDallaProsaE007.push(measure);
      if (stage !== 'base') assert.equal(measure.richiamiVisibili, zoom === 200);
      if (zoom === 200 && stage !== 'base') {
        const formula = copy.locator('.math[tabindex="0"]').last();
        await formula.focus();
        const sameRoute = page.url();
        await activate('formulaAlRichiamoE007', formula, links);
        assert.equal(page.url(), sameRoute);
        const image = exampleFigure.locator('img');
        const after = { focus: await focused(page), figure: await area(image) };
        assert.ok(await image.evaluate((el) => el === document.activeElement));
        assert.equal(after.figure.visibleHeight, after.figure.height);
        measure.dopoInvio = after;
        await page.screenshot({ path: path.join(out, 'tastiera-E007-' + name + '.png') });
        await page.locator('.lettura-inizia').press('Enter');
        measure.richiamoInPassaggi = await links.isVisible();
        assert.equal(measure.richiamoInPassaggi, false);
        await page.locator('.lettura-tutto').press('Enter');
        await page.setViewportSize({ width: 1024, height: 780 });
        assert.equal(await links.isVisible(), false);
        await page.setViewportSize({ width: 320, height: 780 });
        await page.goto(base + '/#materiale/C2-E007/C6/breve-v1');
        const details = page.locator('[data-modello-passaggi]');
        await details.waitFor();
        assert.equal(await links.isVisible(), false);
        await details.locator(':scope > summary').press('Enter');
        await links.waitFor();
        await links.press('Enter');
        const briefImage = details.locator('.figure img');
        measure.dettaglioBreveC6 = {
          focus: await focused(page),
          figure: await area(briefImage),
          dettaglioAperto: await details.evaluate((el) => el.open),
        };
        assert.equal(measure.dettaglioBreveC6.figure.visibleHeight, measure.dettaglioBreveC6.figure.height);
        assert.ok(await briefImage.evaluate((el) => el === document.activeElement));
      }
    }
    await ctx.close();
    await browser.close();
    browser = null;
  }
  report.status = 'PASS';
} catch (e) {
  report.error = e.stack;
  throw e;
} finally {
  await writeFile(path.join(out, 'tastiera-pista.json'), JSON.stringify(report, null, 2) + '\n');
  await browser?.close();
  server.kill();
  await rm(data, { recursive: true, force: true });
}
