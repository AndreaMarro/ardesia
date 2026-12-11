import {grantTestAccess} from './grant-test-access.mjs';
// A delayed genuine receipt must not change the first view of the same edition in C6.
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';
import { chromium, webkit } from 'playwright';

const pkg = fileURLToPath(new URL('../', import.meta.url));
const data = await mkdtemp(path.join(tmpdir(), 'cric-ritmo-'));
const server = spawn(process.env.PYTHON || 'python3', ['-u', 'app.py', 'serve', '--port', '0'], {
  cwd:pkg, env:{...process.env, ASTRA_HOSTED:'0', ASTRA_DATA:data}, stdio:['ignore','pipe','inherit'],
});
const exited = once(server, 'exit');
const prefs = '/api/v1/me/reading-preferences';
const all = [0,1,2,3,4,5,6];
const stepTwo = [3,4];

async function blocks(page) {
  return page.locator('#testo-dei-passaggi').evaluate(copy =>
    [...copy.children].flatMap((node, i) => node.hidden ? [] : [i]));
}

async function check(browser, base, shell, chooseStep) {
  const ctx = await browser.newContext();
  const release = Promise.withResolvers();
  try {
    assert.ok((await ctx.request.post(base + '/api/demo', {headers:{'X-Astra-Request':'1'}, data:{}})).ok());
    await grantTestAccess(ctx.request, base, data);
    const page = await ctx.newPage();
    await page.goto(base + shell + '#materiale/C1-E018/C1');
    const status = page.locator('.reader [data-message]');
    await page.getByRole('button', {name:'Un passaggio alla volta'}).click();
    await status.getByText('Preferenza salvata nel quaderno.', {exact:true}).waitFor();
    const committed = Promise.withResolvers();
    await page.route('**' + prefs, async route => {
      if (route.request().method() !== 'POST' || route.request().postDataJSON().pace !== 'continuous') {
        return route.continue();
      }
      const response = await route.fetch();
      committed.resolve(response);
      await release.promise;
      await route.fulfill({response});
    });
    const ack = page.waitForResponse(r => r.url().endsWith(prefs) && r.request().postDataJSON()?.pace === 'continuous');
    await page.getByRole('button', {name:'Mostra tutto'}).click();
    assert.equal((await committed.promise).status(), 200);
    assert.equal((await (await ctx.request.get(base + prefs)).json()).pace, 'continuous');
    await page.goto(base + shell + '#materiale/C1-E018/C6');
    await page.locator('main:not([aria-busy]) .crumb a[href^="#corso/C6/"]').waitFor();
    assert.deepEqual(await blocks(page), all);
    assert.match(await status.textContent(), /in corso/);
    if (chooseStep) {
      await page.getByRole('button', {name:'Un passaggio alla volta'}).press('Enter');
      await page.getByRole('button', {name:'Avanti', exact:true}).press('Enter');
      assert.deepEqual(await blocks(page), stepTwo);
    }
    release.resolve();
    assert.equal(await (await ack).text(), await (await committed.promise).text());
    await status.getByText('Preferenza salvata nel quaderno.', {exact:true}).waitFor();
    const expected = chooseStep ? stepTwo : all;
    assert.deepEqual(await blocks(page), expected);
    if (chooseStep) assert.equal(await page.locator('.lettura-avanti').evaluate(el => el === document.activeElement), true);
    await page.reload();
    await page.locator('main:not([aria-busy]) .reader [name=pace]').waitFor({state:'attached'});
    assert.deepEqual(await blocks(page), expected);
  } finally { release.resolve(); await ctx.close(); }
}

try {
  const [line] = await Promise.race([once(createInterface({input:server.stdout}), 'line'),
    exited.then(() => { throw Error('Il server si è fermato prima della prova.'); })]);
  const base = line.match(/http:\/\/127\.0\.0\.1:\d+/)[0];
  for (const engine of [chromium, webkit]) {
    const browser = await engine.launch(engine === chromium && process.env.ASTRA_CHROME
      ? {executablePath:process.env.ASTRA_CHROME} : {});
    try {
      for (const shell of ['/', '/index.html']) {
        for (const chooseStep of [false, true]) await check(browser, base, shell, chooseStep);
      }
      console.log(engine.name(), '· due ingressi, lettura continua e secondo passaggio verificati');
    } finally { await browser.close(); }
  }
} finally {
  server.kill();
  await exited;
  await rm(data, {recursive:true, force:true});
}
