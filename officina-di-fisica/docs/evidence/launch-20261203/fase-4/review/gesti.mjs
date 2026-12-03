// node gesti.mjs /checkout/officina-di-fisica /cartella-ricevute baseline|gate
// Il grafico viene misurato nel quesito, prima di inviare una risposta.
import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import { createHash, randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { createInterface } from 'node:readline';
const [source, folder, mode] = process.argv.slice(2);
assert.ok(source && folder && ['baseline', 'gate'].includes(mode));
const app = path.resolve(source), out = path.resolve(folder);
const require = createRequire(
  path.join(path.resolve(process.env.PACKAGE_PLAYWRIGHT || source), 'package.json'),
);
const pw = require('playwright'), { PNG } = require('pngjs');
const sha = (bytes) => createHash('sha256').update(bytes).digest('hex');
const run = (bin, args) => execFileSync(bin, args, { cwd: app, encoding: 'utf8' }).trim();
const temp = await mkdtemp(path.join(tmpdir(), 'cric-f4-gesti-'));
await mkdir(out, { recursive: true });
const svc = spawn(process.env.PYTHON || 'python3', ['-Bu', 'app.py', 'serve', '--port', '0'], {
  cwd: app,
  env: {
    PATH: process.env.PATH,
    LANG: 'en_US.UTF-8',
    PYTHONDONTWRITEBYTECODE: '1',
    ASTRA_DATA: temp,
    ASTRA_HOSTED: '0',
    ASTRA_HTTPS: '0',
  },
  stdio: ['ignore', 'pipe', 'pipe'],
});
svc.stderr.on('data', () => {});
const exited = once(svc, 'exit');
const report = {
  sha: run('git', ['rev-parse', 'HEAD']),
  tree: run('git', ['rev-parse', 'HEAD^{tree}']),
  avvioUTC: new Date().toISOString(),
  os: process.platform,
  playwright: require('playwright/package.json').version,
  profili: [],
};
let url;
async function demo(browser) {
  const context = await browser.newContext({
    locale: 'it-IT',
    viewport: { width: 320, height: 780 },
    deviceScaleFactor: 1,
    reducedMotion: 'reduce',
  });
  const response = await context.request.post(url + '/api/demo', {
    data: {},
    headers: { 'X-Astra-Request': '1' },
  });
  assert.equal(response.status(), 200);
  const page = await context.newPage();
  page.setDefaultTimeout(10000);
  return { context, page };
}
async function get(page, endpoint) {
  const r = await page.request.get(url + endpoint);
  assert.equal(r.status(), 200);
  return r.json();
}
async function settled(page) {
  await page.waitForFunction(() => !document.querySelector('main')?.hasAttribute('aria-busy'));
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
}
async function frameMeasure(page, img) {
  const size = await img.evaluate(async (el) => {
    await el.decode();
    const { width, height } = el.getBoundingClientRect();
    const asset = new URL(el.currentSrc);
    return {
      viewport: innerWidth,
      documento: document.documentElement.scrollWidth,
      sorgente: asset.pathname + asset.search,
      larghezza: width,
      altezza: height,
      alt: el.alt,
    };
  });
  // Il browser apre il vero SVG autorizzato nel proprio documento. Il raster del
  // lettore sotto misura resta indipendente da questo secondo viewport geometrico.
  const view = await page.context().newPage();
  try {
    await view.setViewportSize({ width: Math.round(size.larghezza), height: Math.round(size.altezza) });
    const response = await view.goto(url + size.sorgente);
    assert.equal(response.status(), 200);
    const metrics = await view.evaluate(() => {
      const entries = [...document.querySelectorAll('svg text')].map((t) => {
        const b = t.getBoundingClientRect(), m = t.getScreenCTM();
        return {
          testo: t.textContent,
          emCSS: parseFloat(getComputedStyle(t).fontSize) * Math.hypot(m.c, m.d),
          x: b.x,
          y: b.y,
          w: b.width,
          h: b.height,
        };
      });
      const intersections = [];
      for (let i = 0; i < entries.length; i++) {
        for (let j = i + 1; j < entries.length; j++) {
          const a = entries[i], b = entries[j];
          if (
            Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x) > 0.3 &&
            Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y) > 0.3
          ) intersections.push([a.testo, b.testo]);
        }
      }
      return {
        etichette: entries,
        intersezioni: intersections,
        fuoriCornice: entries.filter((b) =>
          b.x < -.5 || b.y < -.5 || b.x + b.w > innerWidth + 1 || b.y + b.h > innerHeight + 1
        ).map((b) => b.testo),
      };
    });
    return { ...size, ...metrics };
  } finally {
    await view.close();
  }
}
async function graph(browser, name) {
  const { context, page } = await demo(browser);
  const measured = [];
  try {
    await page.goto(url + '/#materiale/C1-Q027/C1');
    await page.getByRole('button', { name: 'Inizia il quesito' }).press('Enter');
    await page.locator('#response').waitFor();
    await settled(page);
    const model = await get(page, '/api/item/C1-Q027');
    assert.equal(model.version, 2);
    const img = page.locator('.question-shell img[src$="/C1-aree.svg"]').first();
    const source = await page.request.get(url + '/figures/C1-aree.svg');
    assert.equal(source.status(), 200);
    const identity = sha(await source.body());
    await page.addStyleTag({ content: '.question-shell figure img { filter: grayscale(1) }' });
    for (const [index, width] of [320, 1024, 320].entries()) {
      await page.setViewportSize({ width, height: 780 });
      await settled(page);
      await img.scrollIntoViewIfNeeded();
      const figure = await frameMeasure(page, img);
      const body = await page.request.get(url + figure.sorgente);
      assert.equal(body.status(), 200);
      figure.sha256 = sha(await body.body());
      const image = await img.screenshot({
        path: path.join(out, `${name}-Q027-${index + 1}-${width}.png`),
        animations: 'disabled',
      });
      const png = PNG.sync.read(image);
      figure.framebuffer = [png.width, png.height];
      for (const label of figure.etichette) {
        let ink = 0, rows = 0;
        for (
          let y = Math.max(0, Math.floor(label.y));
          y < Math.min(png.height, Math.ceil(label.y + label.h));
          y++
        ) {
          let inRow = 0;
          for (
            let x = Math.max(0, Math.floor(label.x));
            x < Math.min(png.width, Math.ceil(label.x + label.w));
            x++
          ) {
            const i = 4 * (y * png.width + x);
            const red = png.data[i], green = png.data[i + 1], blue = png.data[i + 2];
            // La cattura appartiene al framebuffer autentico, in scala di grigi.
            assert.ok(Math.max(red, green, blue) - Math.min(red, green, blue) <= 2);
            if (red < 128 && png.data[i + 3] > 200) {
              ink++;
              inRow++;
            }
          }
          if (inRow) rows++;
        }
        label.righeInchiostro = rows;
        label.pixelScuri = ink;
      }
      assert.deepEqual(figure.etichette.map((l) => l.testo), [
        't (s)',
        'v (m/s)',
        '+3',
        '−2',
        '0',
        '4',
        '9',
      ]);
      const originalLabel = model.figures.find((f) => f.src?.endsWith('C1-aree.svg'))?.text;
      assert.equal(figure.alt, originalLabel);
      assert.equal(
        await page.locator('[data-risposta-breve],.feedback, [data-modello-passaggi]').count(),
        0,
      );
      measured.push(figure);
    }
    const studio = await get(page, '/api/studio');
    return {
      item: 'C1-Q027',
      edizione: model.version,
      sha256Originale: identity,
      misure: measured,
      stato: { letture: studio.reads.length, competenze: Object.keys(studio.skills).length },
      setteLeggibili: measured.every((v) =>
        v.etichette.every((e) => e.emCSS >= 14 && e.righeInchiostro >= 9)
      ),
      rientroStabile: measured[0].sorgente === measured[2].sorgente &&
        measured[0].sha256 === measured[2].sha256,
      tutteIntere: measured.every((v) =>
        !v.fuoriCornice.length && !v.intersezioni.length && v.documento <= v.viewport
      ),
    };
  } finally {
    await context.close();
  }
}
function blockText(node) {
  return [...node.children].map((c) =>
    c.dataset.tex || c.querySelector('annotation[encoding="application/x-tex"]')?.textContent ||
    c.querySelector('img')?.alt || c.textContent.trim()
  );
}
async function routes(browser, name) {
  const { context, page } = await demo(browser);
  const cases = [];
  try {
    for (const [id, course] of [['C3-E003', 'C3'], ['C2-E007', 'C6']]) {
      const original = await get(page, '/api/item/' + id);
      assert.equal(original.version, 1);
      await page.goto(url + '/#materiale/' + id + '/' + course);
      await page.locator('#read').waitFor();
      await settled(page);
      const all = await page.locator('.lettura-contenuto .copy').first().evaluate(blockText);
      assert.deepEqual(all, original.blocks.map((b) => b.text));
      await page.locator('#read').press('Enter');
      await page.getByRole('button', { name: 'Lettura registrata' }).waitFor();
      await page.goto(url + '/#home');
      const resume = page.getByRole('link', { name: 'Riprendi lo studio', exact: true });
      await resume.waitFor();
      await resume.press('Enter');
      await page.locator('#logout').waitFor();
      await settled(page);
      const choice = page.getByRole('link', {
        name: (course === 'C6' ? 'Leggi in breve da C6' : 'Leggi in breve') + ' · ' + original.title +
          ' · v1',
        exact: true,
      });
      const shortPresent = await choice.count();
      const c = { id, corso: course, edizione: original.version, opzioneBreve: shortPresent === 1 };
      if (shortPresent) {
        await choice.press('Enter');
        const quick = page.locator('[data-risposta-breve] .copy');
        await quick.waitFor();
        await settled(page);
        assert.equal(new URL(page.url()).hash, '#materiale/' + id + '/' + course + '/breve-v1');
        c.blocchiBrevi = await quick.evaluate(blockText);
        assert.deepEqual(c.blocchiBrevi, [all[1], all[3]]);
        const details = page.locator('[data-modello-passaggi]'),
          summary = details.locator(':scope > summary');
        assert.equal(await details.getAttribute('open'), null);
        await summary.focus();
        await summary.press('Enter');
        assert.notEqual(await details.getAttribute('open'), null);
        const rows = await details.locator('.lettura-contenuto .copy').first().evaluate(blockText);
        assert.deepEqual(rows, all);
        c.focusSuDettaglio = await summary.evaluate((s) => s === document.activeElement);
        c.modelloCompleto = rows.length;
        const png = `${name}-${id}-${course}-dettaglio.png`;
        await page.screenshot({ path: path.join(out, png), animations: 'disabled' });
        c.cattura = png;
        if (name === 'chromium') {
          const pdf = path.join(out, id + '-dettaglio.pdf');
          await page.pdf({ path: pdf, format: 'A4', printBackground: true, preferCSSPageSize: true });
          const text = run('pdftotext', ['-layout', pdf, '-']).replace(/\s+/g, ' ');
          const info = run('pdfinfo', [pdf]);
          const dims = info.match(/Page size:\s+([0-9.]+) x ([0-9.]+) pts/);
          assert.ok(dims);
          c.stampa = {
            dimensioniPt: dims.slice(1).map(Number),
            caratteriEstratti: text.length,
            appunti: text.includes('Appunti'),
            porzioneOriginale: text.includes(id === 'C2-E007' ? 'massa del blocco' : 'gas perfetto'),
          };
          assert.ok(
            Math.abs(c.stampa.dimensioniPt[0] - 595) < 2 && Math.abs(c.stampa.dimensioniPt[1] - 842) < 2,
          );
          assert.ok(c.stampa.caratteriEstratti > 160 && c.stampa.porzioneOriginale);
        }
      }
      cases.push(c);
    }
    const ledger = await get(page, '/api/studio');
    const inspected = {
      letture: ledger.reads.map((r) => [r.id, r.v]),
      attivita: ledger.lastRuns.length,
      competenze: Object.keys(ledger.skills).length,
    };
    assert.deepEqual(inspected.letture.sort(), [['C2-E007', 1], ['C3-E003', 1]]);
    assert.equal(inspected.attivita, 0);
    assert.equal(inspected.competenze, 0);
    return { casi: cases, quaderno: inspected };
  } finally {
    await context.close();
  }
}
async function accessAndVersion(browser) {
  const { context, page } = await demo(browser);
  try {
    const reading = await get(page, '/api/item/C1-L006');
    assert.equal(reading.version, 2);
    const state = await get(page, '/api/state');
    const headers = { 'X-Astra-Request': '1', 'X-Officina-Session': state.draftSession };
    const stale = await context.request.post(url + '/api/read', {
      headers,
      data: { id: 'C1-L006', version: 1 },
    });
    const afterStale = (await get(page, '/api/studio')).reads.filter((r) => r.id === 'C1-L006').map(
      (r) => r.v,
    );
    const correct = await context.request.post(url + '/api/read', {
      headers,
      data: { id: 'C1-L006', version: 2 },
    });
    const afterCurrent = (await get(page, '/api/studio')).reads.filter((r) => r.id === 'C1-L006').map(
      (r) => r.v,
    );
    const mismatches = [];
    for (
      const [id, course, requested, available] of [['C2-E007', 'C6', 2, 1], ['C1-L006', 'C1', 1, 2]]
    ) {
      const oldLink = await context.newPage();
      try {
        await oldLink.goto(url + `/#materiale/${id}/${course}/breve-v${requested}`);
        await oldLink.locator('main h1').first().waitFor();
        await settled(oldLink);
        const mismatch = await oldLink.evaluate(() => ({
          hash: location.hash,
          titolo: document.querySelector('main h1')?.textContent || '',
          articolo: document.querySelector('.reader .meta')?.textContent || null,
          breve: !!document.querySelector('[data-risposta-breve]'),
          letturaIntegrale: !!document.querySelector('.reader .lettura-contenuto .copy'),
          puoSegnare: !!document.querySelector('#read'),
          avviso: document.querySelector('main .notice')?.textContent || '',
          apreVigente: [...document.querySelectorAll('.reader a.button')].map((a) =>
            a.getAttribute('href')
          ),
        }));
        mismatch.richiesta = requested;
        mismatch.corrente = available;
        const deliberate = oldLink.getByRole('link', {
          name: 'Apri il testo integrale v' + available,
          exact: true,
        });
        if (await deliberate.count()) {
          await deliberate.press('Enter');
          await oldLink.locator('.reader .lettura-contenuto .copy').waitFor();
          await settled(oldLink);
          mismatch.risorsaScelta = await oldLink.locator('.reader .meta').innerText();
        }
        mismatches.push(mismatch);
      } finally {
        await oldLink.close();
      }
    }
    const exams = [], sets = new Set();
    for (let i = 1; i <= 3; i++) {
      const created = await context.request.post(url + '/api/runs', {
        headers,
        data: { course: 'C6', mode: 'exam', exam: i, minutes: 50, requestId: randomUUID() },
      });
      assert.equal(created.status(), 200);
      const rid = (await created.json()).id;
      const core = await get(page, '/api/run/' + rid);
      assert.equal(core.items.length, 31);
      assert.ok(core.sealed && !core.finished && core.result === null);
      const fingerprint = sha(Buffer.from(core.items.map((q) => q.id).join('\n')));
      assert.ok(!sets.has(fingerprint));
      sets.add(fingerprint);
      const allowed = core.items.every((q) =>
        ['key', 'solution', 'correct', 'error', 'hintTexts'].every((k) => !(k in q))
      );
      assert.ok(allowed);
      const index = Math.max(0, core.items.findIndex((q) => q.figures?.length));
      await page.goto(url + '/#prova/' + rid + '/' + index);
      await page.waitForFunction(
        (idx) => document.querySelector('.pager [aria-current=step]')?.dataset.jump === String(idx),
        index,
      );
      const row = core.items[index];
      assert.equal(await page.locator('h1.exercise-prompt').textContent(), row.prompt);
      assert.equal(
        await page.locator('.feedback,#hint,#reveal,[data-risposta-breve],[data-modello-passaggi]')
          .count(),
        0,
      );
      const alt = await page.locator('.question-shell .figure img').evaluateAll((imgs) =>
        imgs.map((img) => img.alt)
      );
      assert.deepEqual(alt, (row.figures || []).filter((f) => f.type === 'figure').map((f) => f.text));
      const denied = {};
      for (const action of ['hint', 'reveal']) {
        denied[action] = (await context.request.post(url + '/api/run/' + rid, {
          headers,
          data: { action, idx: index },
        })).status();
        assert.equal(denied[action], 400);
      }
      exams.push({
        fascicolo: i,
        sha256SequenzaID: fingerprint,
        quesiti: core.items.length,
        chiaviSoluzioniAiutiAssenti: allowed,
        indiceVisualizzato: index,
        alternativeDellaConsegna: alt.length,
        aiuti: denied,
      });
    }
    return {
      letturaPrecedente: {
        id: reading.id,
        versioneEffettiva: reading.version,
        versioneNonCorrenteInviata: 1,
        http: stale.status(),
        ricevuteDopoTentativo: afterStale,
        versioneCorrenteHTTP: correct.status(),
        ricevuteFinali: afterCurrent,
      },
      collegamentiVersionati: mismatches,
      esami: exams,
    };
  } finally {
    await context.close();
  }
}
try {
  const [line] = await Promise.race([
    once(createInterface({ input: svc.stdout }), 'line'),
    exited.then(() => {
      throw Error('Server terminato.');
    }),
  ]);
  url = line.match(/http:\/\/127\.0\.0\.1:\d+/)[0];
  for (const name of ['chromium', 'webkit']) {
    const b = await pw[name].launch();
    try {
      const p = { motore: name, versione: b.version() };
      report.profili.push(p);
      p.grafico = await graph(b, name);
      p.percorsi = await routes(b, name);
      p.confini = await accessAndVersion(b);
      console.log(
        name,
        p.grafico.setteLeggibili,
        p.grafico.tutteIntere,
        p.percorsi.casi.map((c) => c.opzioneBreve),
      );
    } finally {
      await b.close();
    }
  }
  report.fineUTC = new Date().toISOString();
} finally {
  await writeFile(path.join(out, 'gesti.json'), JSON.stringify(report, null, 2) + '\n');
  if (svc.exitCode === null) {
    svc.kill();
    await exited;
  }
  await rm(temp, { recursive: true, force: true });
}
if (mode === 'gate') {
  for (const p of report.profili) {
    assert.ok(p.grafico.setteLeggibili && p.grafico.tutteIntere && p.grafico.rientroStabile);
    assert.ok(p.percorsi.casi.every((c) => c.opzioneBreve && c.focusSuDettaglio));
    const v = p.confini.letturaPrecedente;
    assert.equal(v.http, 409);
    assert.deepEqual(v.ricevuteDopoTentativo, []);
    assert.equal(v.versioneCorrenteHTTP, 200);
    assert.deepEqual(v.ricevuteFinali, [2]);
    for (const link of p.confini.collegamentiVersionati) {
      assert.ok(!link.breve && !link.letturaIntegrale && !link.puoSegnare);
      assert.ok(link.avviso.includes('v' + link.richiesta) && link.avviso.includes('v' + link.corrente));
      assert.ok(link.risorsaScelta.toLowerCase().endsWith('v' + link.corrente));
    }
  }
}
