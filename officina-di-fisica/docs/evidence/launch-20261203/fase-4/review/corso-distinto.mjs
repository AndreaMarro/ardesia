// Controprova della risposta in lavorazione quando un altro diritto cambia.
import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { createInterface } from 'node:readline';
import { setTimeout as delay } from 'node:timers/promises';
const [source, folder, mode] = process.argv.slice(2);
const app = path.resolve(source), out = path.resolve(folder);
const require = createRequire(
  path.join(path.resolve(process.env.PACKAGE_PLAYWRIGHT || source), 'package.json'),
);
const pw = require('playwright'), python = process.env.PYTHON || 'python3';
const dir = await mkdtemp(path.join(tmpdir(), 'cric-f4-corso-'));
await mkdir(out, { recursive: true });
const env = {
  PATH: process.env.PATH,
  LANG: 'en_US.UTF-8',
  PYTHONDONTWRITEBYTECODE: '1',
  ASTRA_DATA: dir,
  ASTRA_HOSTED: '0',
  ASTRA_HTTPS: '0',
};
const service = spawn(python, ['-Bu', 'app.py', 'serve', '--port', '0'], {
  cwd: app,
  env,
  stdio: ['ignore', 'pipe', 'pipe'],
});
service.stderr.on('data', () => {});
const exit = once(service, 'exit');
const mutate = (query, ...args) =>
  execFileSync(python, [
    '-c',
    'import sqlite3,sys\nwith sqlite3.connect(sys.argv[1]) as db: db.execute(sys.argv[2],sys.argv[3:])',
    path.join(dir, 'officina.sqlite3'),
    query,
    ...args,
  ], { env });
const report = {
  sha: execFileSync('git', ['rev-parse', 'HEAD'], { cwd: app, encoding: 'utf8' }).trim(),
  inizioUTC: new Date().toISOString(),
  os: process.platform,
  profili: [],
};
try {
  const [line] = await Promise.race([
    once(createInterface({ input: service.stdout }), 'line'),
    exit.then(() => {
      throw Error('Servizio concluso.');
    }),
  ]);
  const url = line.match(/http:\/\/127\.0\.0\.1:\d+/)[0];
  for (const name of ['chromium', 'webkit']) {
    for (const revoked of ['C5', 'C2']) {
      const browser = await pw[name].launch();
      const ctx = await browser.newContext({ locale: 'it-IT', viewport: { width: 810, height: 1080 } });
      const commit = Promise.withResolvers(), release = Promise.withResolvers();
      try {
        const p = await ctx.newPage();
        p.setDefaultTimeout(10000);
        const get = async (endpoint) => ctx.request.get(url + endpoint);
        const headers = { 'X-Astra-Request': '1' };
        const reg = await ctx.request.post(url + '/api/register', {
          headers,
          data: { email: name + '-' + revoked + '@example.invalid', password: 'quaderno-sintetico' },
        });
        assert.equal(reg.status(), 200);
        const uid = (await (await get('/api/state')).json()).user.id;
        for (const course of ['C1', 'C2', 'C5']) {
          mutate("INSERT INTO access VALUES(?,?,'verifica')", uid, course);
        }
        await p.goto(url + '/#materiale/C1-E018/C1');
        await p.locator('[name=pace]').waitFor({ state: 'attached' });
        await p.route('**/api/v1/me/reading-preferences', async (route) => {
          if (route.request().method() !== 'POST') {
            return route.continue();
          }
          const real = await route.fetch();
          assert.equal(real.status(), 200);
          commit.resolve();
          await release.promise;
          await route.fulfill({ response: real });
        }, { times: 1 });
        const ack = p.waitForResponse((resp) =>
          new URL(resp.url()).pathname === '/api/v1/me/reading-preferences' &&
          resp.request().method() === 'POST'
        );
        await p.locator('.lettura-inizia').press('Enter');
        await commit.promise;
        await p.goto(url + '/#materiale/C2-Q036/C2');
        await p.getByRole('button', { name: 'Inizia il quesito' }).press('Enter');
        const field = p.locator('#response input[name=value]').first();
        await field.waitFor();
        await field.fill('12.5');
        await field.focus();
        const route = new URL(p.url()).hash;
        const run = route.split('/')[1];
        const before = await field.evaluate((input) => ({
          valore: input.value,
          focus: document.activeElement === input,
          documento: performance.timeOrigin,
        }));
        mutate('DELETE FROM access WHERE user=? AND course=?', uid, revoked);
        const right = {
          c1: (await get('/api/item/C1-E018')).status(),
          c2: (await get('/api/run/' + run)).status(),
          c5: (await get('/api/item/C5-E002')).status(),
        };
        assert.deepEqual(right, {
          c1: 200,
          c2: revoked === 'C2' ? 403 : 200,
          c5: revoked === 'C5' ? 403 : 200,
        });
        const recheck = p.waitForResponse((resp) => new URL(resp.url()).pathname === '/api/state');
        release.resolve();
        const answer = await ack;
        assert.equal(answer.status(), 200);
        await answer.finished();
        await (await recheck).finished();
        await delay(400);
        if (revoked === 'C2') {
          await p.waitForFunction(() =>
            !document.querySelector('.question-shell') &&
            /Accesso al materiale|Apri il tuo quaderno/.test(
              document.querySelector('main h1')?.textContent || '',
            )
          );
        } else await field.waitFor();
        await p.evaluate(() =>
          new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))
        );
        const after = await p.evaluate(() => {
          const input = document.querySelector('#response input[name=value]');
          return {
            valore: input?.value ?? null,
            focus: !!input && document.activeElement === input,
            documento: performance.timeOrigin,
            quesitoVisibile: !!document.querySelector('.question-shell'),
            statoAccesso: document.querySelector('.question-shell')
              ? 'quesito autorizzato'
              : document.querySelector('main h1')?.textContent || '',
          };
        });
        const attempts = Number(
          execFileSync(python, [
            '-c',
            'import sqlite3,sys\nwith sqlite3.connect(sys.argv[1]) as db: print(db.execute("SELECT COUNT(*) FROM attempts WHERE user=?",(sys.argv[2],)).fetchone()[0])',
            path.join(dir, 'officina.sqlite3'),
            uid,
          ], { env, encoding: 'utf8' }),
        );
        assert.equal(attempts, 0);
        const result = {
          motore: name,
          versione: browser.version(),
          dirittoRevocato: revoked,
          dirittiDopoRevoca: right,
          rispostaPreferenzaHTTP: answer.status(),
          prima: before,
          dopo: after,
          stessoDocumento: before.documento === after.documento,
          stessaRun: route === new URL(p.url()).hash,
          rispostaDigitataConservata: after.valore === before.valore,
          tentativi: attempts,
        };
        report.profili.push(result);
        console.log(name, revoked, result.rispostaDigitataConservata, result.stessoDocumento);
      } finally {
        release.resolve();
        await ctx.close();
        await browser.close();
      }
    }
  }
  report.fineUTC = new Date().toISOString();
} finally {
  await writeFile(path.join(out, 'corso-distinto.json'), JSON.stringify(report, null, 2) + '\n');
  if (service.exitCode === null) {
    service.kill();
    await exit;
  }
  await rm(dir, { recursive: true, force: true });
}
if (mode === 'gate') {
  assert.ok(
    report.profili.every((p) =>
      p.dirittoRevocato === 'C2'
        ? !p.dopo.quesitoVisibile
        : p.stessaRun && p.rispostaDigitataConservata && p.dopo.focus
    ),
  );
}
