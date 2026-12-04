import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import { createHash, randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { createInterface } from 'node:readline';

export const banco = 'SIM-C2-L004-03';
export const prefix = '/api/v1/resource-cases';
export const sha256 = (value) => createHash('sha256').update(value).digest('hex');
export async function settled(page) {
  await page.waitForFunction(() => !document.querySelector('main')?.hasAttribute('aria-busy'));
  await page.evaluate(() =>
    new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)))
  );
}
export function timed(actions) {
  const start = performance.now();
  return async (gesture, work, extra = {}) => {
    const begin = performance.now();
    const value = await work();
    actions.push({
      gesto: gesture,
      ms: Math.round(performance.now() - start),
      durataMs: Math.round(performance.now() - begin),
      ...extra,
    });
    return value;
  };
}
export async function read(context, base, route, payload, session) {
  const headers = { 'X-Astra-Request': '1', ...(session ? { 'X-Officina-Session': session } : {}) };
  const response = payload === undefined
    ? await context.request.get(base + route)
    : await context.request.post(base + route, { headers, data: payload });
  let body;
  try {
    body = await response.json();
  } catch {
    body = await response.text();
  }
  return { http: response.status(), body };
}
export async function lab(project, destination) {
  const app = path.resolve(project), out = path.resolve(destination);
  const require = createRequire(
    path.join(path.resolve(process.env.PACKAGE_PLAYWRIGHT || app), 'package.json'),
  );
  const pw = require('playwright'), python = process.env.PYTHON || 'python3';
  const folder = await mkdtemp(path.join(tmpdir(), 'cric-f5-revisore-'));
  const env = {
    PATH: process.env.PATH,
    LANG: 'en_US.UTF-8',
    PYTHONDONTWRITEBYTECODE: '1',
    ASTRA_DATA: folder,
    ASTRA_HOSTED: '0',
    ASTRA_HTTPS: '0',
  };
  const execute = (sql, ...args) =>
    JSON.parse(
      execFileSync(python, [
        '-c',
        'import json,sqlite3,sys\nwith sqlite3.connect(sys.argv[1]) as db: print(json.dumps(db.execute(sys.argv[2],sys.argv[3:]).fetchall()))',
        path.join(folder, 'officina.sqlite3'),
        sql,
        ...args,
      ], { env, encoding: 'utf8' }),
    );
  const git = (...args) => execFileSync('git', args, { cwd: app, encoding: 'utf8' }).trim();
  await mkdir(out, { recursive: true });
  const service = spawn(python, ['-Bu', 'app.py', 'serve', '--port', '0'], {
    cwd: app,
    env,
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  service.stderr.on('data', () => {});
  const stopped = once(service, 'exit');
  const [line] = await Promise.race([
    once(createInterface({ input: service.stdout }), 'line'),
    stopped.then(() => {
      throw Error('Servizio concluso prima del test.');
    }),
  ]);
  const base = line.match(/http:\/\/127\.0\.0\.1:\d+/)[0];
  async function actor(browser, nickname, entitled = true) {
    const key = randomUUID(),
      email = nickname + '-' + key + '@example.invalid',
      password = 'Quaderno-sintetico-' + key;
    const context = await session(browser), p = await context.newPage();
    const registered = await read(context, base, '/api/register', { email, password });
    assert.equal(registered.http, 200);
    const state = await read(context, base, '/api/state');
    assert.equal(state.http, 200);
    const uid = state.body.user.id;
    if (entitled) execute("INSERT INTO access VALUES(?, 'C2', 'verifica')", uid);
    const check = await read(context, base, '/api/item/' + banco);
    assert.equal(check.http, entitled ? 200 : 403);
    return { p, context, email, password, uid, key: state.body.draftSession };
  }
  async function session(browser) {
    const ctx = await browser.newContext({
      locale: 'it-IT',
      timezoneId: 'Europe/Rome',
      viewport: { width: 1280, height: 820 },
      reducedMotion: 'reduce',
    });
    ctx.setDefaultTimeout(9000);
    return ctx;
  }
  async function relog(browser, person) {
    const context = await session(browser);
    const before = await read(context, base, '/api/state');
    assert.equal(before.body.user, null);
    const login = await read(context, base, '/api/login', {
      email: person.email,
      password: person.password,
    });
    assert.equal(login.http, 200);
    const p = await context.newPage();
    const state = await read(context, base, '/api/state');
    assert.equal(state.body.user.id, person.uid);
    return { ...person, p, context, key: state.body.draftSession };
  }
  const report = {
    sha: git('rev-parse', 'HEAD'),
    tree: git('rev-parse', 'HEAD^{tree}'),
    differenzeLocali: git('status', '--porcelain', '--untracked-files=no', '--', '.').split('\n').filter(
      Boolean,
    ),
    avvioUTC: new Date().toISOString(),
    playwright: require('playwright/package.json').version,
    sistema: process.platform,
    profili: [],
  };
  async function ledger(person) {
    const data = await read(person.context, base, '/api/studio');
    assert.equal(data.http, 200);
    return {
      letture: data.body.reads.map((r) => [r.id, r.v]),
      attivita: data.body.lastRuns.length,
      padronanza: Object.keys(data.body.skills).length,
      osservazioni: data.body.notes.length,
      tentativi: execute('SELECT COUNT(*) FROM attempts WHERE user=?', person.uid)[0][0],
      diritti: execute('SELECT course,mode FROM access WHERE user=? ORDER BY course,mode', person.uid),
    };
  }
  async function stop() {
    if (service.exitCode === null && !service.killed) {
      service.kill();
      await stopped;
    }
  }
  async function close(name) {
    report.fineUTC = new Date().toISOString();
    await writeFile(path.join(out, name), JSON.stringify(report, null, 2) + '\n');
    await stop();
    await rm(folder, { recursive: true, force: true });
  }
  return {
    app,
    out,
    pw,
    base,
    actor,
    session,
    relog,
    execute,
    ledger,
    close,
    report,
    env,
    folder,
    python,
    stop,
  };
}
export async function route(page, base, hash) {
  if (page.url() === 'about:blank') {
    await page.goto(base + '/#' + hash);
  } else {
    await page.evaluate((value) => {
      location.hash = value;
    }, '#' + hash);
  }
}
