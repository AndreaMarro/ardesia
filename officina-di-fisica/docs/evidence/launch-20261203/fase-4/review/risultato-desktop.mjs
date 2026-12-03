// Dove appare il valore di E003 v1 quando si apre la lettura segnata dal quaderno?
import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { createInterface } from 'node:readline';

const [source, target, mode] = process.argv.slice(2);
assert.ok(source && target && ['gate', 'osserva'].includes(mode));
const app = path.resolve(source);
const out = path.resolve(target);
const require = createRequire(
  path.join(path.resolve(process.env.PACKAGE_PLAYWRIGHT || app), 'package.json'),
);
const { chromium, webkit } = require('playwright');
const python = process.env.PYTHON || 'python3';
const dir = await mkdtemp(path.join(tmpdir(), 'e003-lettura-'));
const env = { PATH: process.env.PATH, ASTRA_HOSTED: '0', ASTRA_DATA: dir, PYTHONDONTWRITEBYTECODE: '1' };
await mkdir(out, { recursive: true });
const service = spawn(python, ['-Bu', 'app.py', 'serve', '--port', '0'], {
  cwd: app,
  env,
  stdio: ['ignore', 'pipe', 'inherit'],
});
const exited = once(service, 'exit');
const report = {
  sha: execFileSync('git', ['rev-parse', 'HEAD'], { cwd: app, encoding: 'utf8' }).trim(),
  inizioUTC: new Date().toISOString(),
  profili: [],
};

async function bounds(page) {
  return page.locator('.lettura-contenuto > .copy > :nth-child(4)').evaluate((paragraph) => {
    const text = '0,499 L';
    const walk = document.createTreeWalker(paragraph, NodeFilter.SHOW_TEXT);
    while (walk.nextNode()) {
      const node = walk.currentNode;
      const offset = node.textContent.indexOf(text);
      if (offset < 0) continue;
      const range = document.createRange();
      range.setStart(node, offset);
      range.setEnd(node, offset + text.length);
      const rect = range.getBoundingClientRect();
      return {
        testo: range.toString(),
        y: rect.y,
        altezza: rect.height,
        visibile: rect.top >= 0 && rect.bottom <= innerHeight,
        scorrimento: scrollY,
        viewport: [innerWidth, innerHeight],
      };
    }
    throw Error('Il quarto blocco non contiene il valore atteso.');
  });
}

try {
  const [line] = await Promise.race([
    once(createInterface({ input: service.stdout }), 'line'),
    exited.then(() => {
      throw Error('Server terminato prima della prova.');
    }),
  ]);
  const base = line.match(/http:\/\/127\.0\.0\.1:\d+/)[0];
  for (const [motore, engine] of Object.entries({ chromium, webkit })) {
    const browser = await engine.launch();
    const context = await browser.newContext({
      viewport: { width: 1280, height: 820 },
      deviceScaleFactor: 1,
      reducedMotion: 'reduce',
      locale: 'it-IT',
    });
    try {
      const headers = { 'X-Astra-Request': '1' };
      const registration = await context.request.post(base + '/api/register', {
        headers,
        data: { email: motore + '@example.invalid', password: 'quaderno-desktop-sintetico' },
      });
      assert.equal(registration.status(), 200);
      const profile = await (await context.request.get(base + '/api/state')).json();
      execFileSync(python, [
        '-c',
        'import sqlite3,sys\nwith sqlite3.connect(sys.argv[1]) as db: db.execute("INSERT INTO access VALUES(?, ?, ?)", (sys.argv[2], "C3", "verifica"))',
        path.join(dir, 'officina.sqlite3'),
        profile.user.id,
      ], { env });
      const material = await (await context.request.get(base + '/api/item/C3-E003')).json();
      assert.equal(material.version, 1);
      const read = await context.request.post(base + '/api/read', {
        headers,
        data: { id: 'C3-E003', version: 1 },
      });
      assert.equal(read.status(), 200);
      const page = await context.newPage();
      page.setDefaultTimeout(10000);
      await page.goto(base + '/#home');
      await page.getByRole('link', { name: 'Riprendi lo studio', exact: true }).press('Enter');
      await page.locator('a[href="#materiale/C3-E003"]').first().press('Enter');
      await page.locator('.lettura-contenuto > .copy > :nth-child(4)').waitFor();
      await page.waitForFunction(() => !document.querySelector('main')?.hasAttribute('aria-busy'));
      await page.evaluate(() => document.fonts.ready);
      await page.evaluate(() =>
        new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)))
      );
      const first = await bounds(page);
      assert.equal(first.scorrimento, 0);
      let end = first, presses = 0;
      while (!end.visibile && presses < 3) {
        await page.keyboard.press('PageDown');
        const scroll = end.scorrimento;
        await page.waitForFunction((before) => scrollY > before, scroll);
        await page.waitForFunction(() => {
          const current = scrollY;
          const previous = window.f4DesktopScroll || { current: -1, frames: 0 };
          window.f4DesktopScroll = {
            current,
            frames: previous.current === current ? previous.frames + 1 : 0,
          };
          return window.f4DesktopScroll.frames >= 4;
        });
        end = await bounds(page);
        presses++;
      }
      assert.ok(end.visibile);
      const invitation = page.getByRole('link', { name: 'Leggi in breve', exact: true });
      let brief = null;
      if (await invitation.count()) {
        await invitation.press('Enter');
        await page.locator('[data-risposta-breve]').waitFor();
        brief = new URL(page.url()).hash;
      }
      report.profili.push({
        motore,
        versione: browser.version(),
        primo: first,
        pressioniPaginaGiu: presses,
        arrivo: end,
        apreBreve: brief,
      });
    } finally {
      await context.close();
      await browser.close();
    }
  }
} finally {
  await writeFile(path.join(out, 'risultato-desktop.json'), JSON.stringify(report, null, 2) + '\n');
  if (service.exitCode === null) {
    service.kill();
    await exited;
  }
  await rm(dir, { recursive: true, force: true });
}
if (mode === 'gate') {
  assert.ok(
    report.profili.length === 2 &&
      report.profili.every((profile) =>
        profile.primo.visibile && profile.pressioniPaginaGiu === 0 &&
        profile.apreBreve === '#materiale/C3-E003/C3/breve-v1'
      ),
  );
}
