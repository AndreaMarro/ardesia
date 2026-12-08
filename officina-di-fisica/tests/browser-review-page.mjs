// Native review instrumentation with a deterministic client-contract fixture.
// It verifies UI attribution, scoped evidence and touch/keyboard mechanics; the
// separate server/client tests verify authenticated persistence and its API.
import assert from 'node:assert/strict';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';
import {createServer} from 'node:http';
import {readFile, mkdir, writeFile} from 'node:fs/promises';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const {chromium} = createRequire(path.join(root, 'package.json'))('playwright');
const sourceCommit = 'f'.repeat(40);
const catalog = {schema: 'cric-review-catalog/1', sourceFingerprint: 'synthetic-contract-catalog', sections: [{items: [
  {id: 'route:home', title: 'Ingresso della prova', url: '/fixture/#home'},
  {id: 'native:T-002', title: 'Secondo materiale', url: '/fixture/#materiale/T-002/C1'}
]}]};
const clientFixture = `
const parse = (key, fallback) => { try { return JSON.parse(localStorage.getItem(key)) || fallback; } catch { return fallback; } };
const copy = value => value == null ? value : JSON.parse(JSON.stringify(value));
export function createReviewClient() {
  let profile = parse('contract:profile', null), cache = parse('contract:records:' + profile?.id, []), failed = false, identityChanged = false, state = profile ? 'synced' : 'guest';
  const listeners = new Set();
  const status = () => ({state, identityChanged, profile: copy(profile), pending: 0, error: state === 'error' ? 'Quota sintetica esaurita' : null});
  const notify = () => { for (const listener of listeners) listener(status()); };
  const refresh = () => { const next = parse('contract:profile', null); if (profile && next?.id !== profile.id) { identityChanged = true; state = 'error'; } else { profile = next; cache = parse('contract:records:' + profile?.id, []); state = profile ? 'synced' : 'guest'; } notify(); };
  addEventListener('storage', event => { if (event.key === 'contract:profile') refresh(); });
  const client = {
    ready: async () => copy(profile), get profile() { return copy(profile); },
    get: key => copy(cache.find(record => record.key === key) || null), list: () => copy(cache),
    async put(key, value) {
      if (!profile || identityChanged) throw Error('Nessuna identità confermata');
      const previous = cache.find(record => record.key === key);
      const record = {key, value: copy(value), revision: (previous?.revision || 0) + 1, updatedAt: new Date().toISOString()};
      cache = cache.filter(item => item.key !== key).concat(record);
      if (failed) { state = 'error'; notify(); throw Error('Quota sintetica esaurita'); }
      localStorage.setItem('contract:records:' + profile.id, JSON.stringify(cache)); state = 'synced'; notify(); return copy(record);
    },
    status, subscribe(listener) { listeners.add(listener); listener(status()); return () => listeners.delete(listener); },
    async sync() { state = profile ? 'synced' : 'guest'; notify(); },
    async uploadImage(dataUrl) {
      const bytes = Uint8Array.from(atob(dataUrl.split(',')[1]), c => c.charCodeAt(0));
      const sha256 = [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))].map(n => n.toString(16).padStart(2, '0')).join('');
      const ref = {id: 'img-' + sha256, sha256, mime: 'image/png', size: bytes.length};
      localStorage.setItem('contract:image:' + ref.id, dataUrl); return ref;
    },
    async readImage(ref) { const result = localStorage.getItem('contract:image:' + ref.id); if (!result) throw Error('Immagine mancante'); return result; }
  };
  window.__reviewFixture = {client, fail: value => { failed = value; }, switchProfile(value) { localStorage.setItem('contract:profile', JSON.stringify(value)); refresh(); }};
  return client;
}
`;
const html = '<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Pagina di prova della revisione</title><body style="margin:20px;min-height:1800px;font:18px Arial"><h1>Pagina di prova</h1><p>Un controllo nativo rimane utilizzabile durante la revisione.</p><label>Valore nativo <input id="native-range" type="range" value="30"></label><script type="module" src="/daiana/pagina.js"></script></body></html>';
const server = createServer(async (req, res) => {
  const url = new URL(req.url, 'http://localhost');
  if (url.pathname === '/fixture/') { res.setHeader('content-type', 'text/html'); res.end(html); return; }
  if (url.pathname === '/daiana/review-client.js') { res.setHeader('content-type', 'text/javascript'); res.end(clientFixture); return; }
  if (url.pathname === '/daiana/manifest.json' || url.pathname === '/daiana/catalogo.json') { res.setHeader('content-type', 'application/json'); res.end(JSON.stringify(url.pathname.endsWith('manifest.json') ? {version: 'contract-fixture', codeCommit: sourceCommit} : catalog)); return; }
  if (/^\/daiana\/[a-z-]+\.(js|css)$/.test(url.pathname)) {
    try { res.setHeader('content-type', url.pathname.endsWith('.js') ? 'text/javascript' : 'text/css'); res.end(await readFile(path.join(root, 'preview', url.pathname))); return; } catch { /* Missing fixture asset is an explicit 404. */ }
  }
  res.statusCode = 404; res.end('Not found');
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const origin = 'http://127.0.0.1:' + server.address().port;
const output = process.env.REVIEW_PAGE_OUTPUT_DIR || path.join(os.tmpdir(), 'cric-review-page');
await mkdir(output, {recursive: true});
const report = {startedAt: new Date().toISOString(), scope: 'Local deterministic review-client contract fixture; desktop and touch emulation, no physical-device or human acceptance', groups: [], errors: [], status: 'RUNNING'};
let browser;
const profileA = {id: 'reviewer-A', name: 'Persona A', role: 'Revisore di prova'}, profileB = {id: 'reviewer-B', name: 'Persona B', role: 'Revisore di prova'};
const records = page => page.evaluate(() => window.__reviewFixture.client.list());
const control = (page, name) => page.locator('[data-review-action="' + name + '"]');
const field = (page, name) => page.locator('[data-review-field="' + name + '"]');
async function openPanel(page) { if (await page.locator('#cric-review-panel').isHidden()) await page.locator('#cric-review-toggle').click(); }
async function settleResource(page, title) { await page.locator('[data-review-resource]').filter({hasText: title}).waitFor({state: 'attached'}); await page.waitForFunction(() => !document.querySelector('.cric-review-controls').disabled); }
try {
  browser = await chromium.launch({...(process.env.ASTRA_CHROME ? {executablePath: process.env.ASTRA_CHROME} : {}), args: ['--enable-unsafe-swiftshader']});
  const context = await browser.newContext({viewport: {width: 1280, height: 900}, reducedMotion: 'reduce'});
  await context.route('**/*', route => new URL(route.request().url()).origin === origin ? route.continue() : route.abort());
  const page = await context.newPage(); page.on('pageerror', error => report.errors.push(error.message));
  await page.goto(origin + '/fixture/#home');
  assert.equal(await page.locator('#cric-review-dock').count(), 0);
  assert.equal(await page.evaluate(() => localStorage.getItem('contract:records:undefined')), null);
  await page.goto(origin + '/fixture/?cric_review_item=route:home#home');
  await page.locator('[data-review-identity]').filter({hasText: 'Nessuna persona'}).waitFor();
  assert.equal((await records(page)).length, 0);
  assert.equal(await field(page, 'text').isDisabled(), true);
  report.groups.push({name: 'No review opt-in or no identified person creates no attributed visit', status: 'PASS'});

  await page.evaluate(person => localStorage.setItem('contract:profile', JSON.stringify(person)), profileA);
  await page.reload(); await settleResource(page, 'Ingresso della prova');
  let progress = (await records(page)).find(record => record.key === 'progress:route:home').value;
  assert.ok(progress.openedAt); assert.equal(progress.seenAt, null); assert.equal(progress.triedAt, null);
  await page.locator('#cric-review-toggle').focus(); await page.keyboard.press('Enter');
  assert.equal(await page.locator('#cric-review-toggle').getAttribute('aria-expanded'), 'true');
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('#cric-review-toggle').getAttribute('aria-expanded'), 'false');
  await page.locator('#native-range').focus(); await page.keyboard.press('ArrowRight');
  assert.equal(await page.locator('#native-range').inputValue(), '31');
  await openPanel(page);
  await page.getByText('Che cosa hai effettivamente fatto?', {exact: true}).click();
  await control(page, 'seen').click();
  await page.waitForFunction(() => window.__reviewFixture.client.get('progress:route:home')?.value.seenAt);
  assert.equal((await records(page)).find(record => record.key === 'progress:route:home').value.triedAt, null);
  await page.evaluate(async () => { const client = window.__reviewFixture.client; await client.put('progress:route:home', {...client.get('progress:route:home').value, seenAt: null}); });
  assert.equal(await control(page, 'seen').getAttribute('aria-pressed'), 'true', 'A stale aggregate must not erase the latest explicit reading event.');
  await control(page, 'seen').click();
  await page.waitForFunction(() => window.__reviewFixture.client.get('progress:route:home')?.value.seenAt === null);
  assert.ok((await records(page)).some(record => record.value.type === 'review-event' && record.value.action === 'seen' && record.value.confirmed === false));
  report.groups.push({name: 'Opening, explicit reading, explicit attempt and undo stay distinct; keyboard and native control work', status: 'PASS'});

  await field(page, 'text').fill('Il secondo passaggio mi costringe a tornare indietro.');
  await page.reload(); await settleResource(page, 'Ingresso della prova'); await openPanel(page);
  assert.equal(await field(page, 'text').inputValue(), 'Il secondo passaggio mi costringe a tornare indietro.');
  await field(page, 'category').selectOption('unclear');
  await page.getByText('Aggiungi dettagli o una proposta', {exact: true}).click();
  await field(page, 'expected').fill('Mi aspettavo la spiegazione del cambio di segno.');
  await field(page, 'proposal').fill('Inserire un passaggio intermedio con una frase.');
  await control(page, 'save').click();
  await page.waitForFunction(() => document.querySelector('[data-review-field="text"]').value === '');
  const feedback = (await records(page)).filter(record => record.value.type === 'feedback');
  assert.equal(feedback.length, 1); assert.equal(feedback[0].value.category, 'unclear'); assert.equal(feedback[0].value.sourceCommit, sourceCommit);
  assert.ok(feedback[0].value.expected); assert.ok(feedback[0].value.proposal);
  assert.doesNotMatch(feedback[0].value.route, /cric_review|secret|token/);
  progress = (await records(page)).find(record => record.key === 'progress:route:home').value;
  assert.equal(progress.seenAt, null); assert.equal(progress.triedAt, null);
  await field(page, 'text').fill('Bozza della prima pagina.');
  await page.evaluate(() => { location.hash = 'materiale/T-002/C1'; }); await settleResource(page, 'Secondo materiale');
  assert.equal(await field(page, 'text').inputValue(), '');
  await field(page, 'text').fill('Bozza della seconda pagina.');
  await page.evaluate(() => { location.hash = 'materiale/T-002/C6'; }); await settleResource(page, 'Secondo materiale');
  await page.waitForFunction(() => window.__reviewFixture.client.get('progress:native:T-002')?.value.route.endsWith('/C6'));
  assert.equal(await field(page, 'text').inputValue(), 'Bozza della seconda pagina.');
  assert.equal((await records(page)).filter(record => record.key.startsWith('progress:uncatalogued:')).length, 0);
  await page.evaluate(() => { location.hash = 'home'; }); await settleResource(page, 'Ingresso della prova');
  assert.equal(await field(page, 'text').inputValue(), 'Bozza della prima pagina.');
  const redirected = await context.newPage();
  await redirected.goto(origin + '/fixture/?cric_review_item=native:T-002#pagina-estranea'); await settleResource(redirected, 'pagina fuori catalogo');
  assert.ok((await records(redirected)).some(record => record.key.startsWith('progress:uncatalogued:') && record.value.route.endsWith('#pagina-estranea')));
  assert.equal((await records(redirected)).find(record => record.key === 'progress:native:T-002').value.route, '/fixture/#materiale/T-002/C6');
  await redirected.close();
  report.groups.push({name: 'Quick draft survives reload; detailed feedback and route-specific recovery do not complete tasks', status: 'PASS'});

  const other = await context.newPage(); await other.goto(origin + '/fixture/');
  await other.evaluate(person => localStorage.setItem('contract:profile', JSON.stringify(person)), profileB);
  await page.locator('.cric-review-notice').filter({hasText: 'persona collegata è cambiata'}).waitFor();
  assert.equal(await field(page, 'text').isDisabled(), true);
  assert.match(await page.locator('[data-review-identity]').textContent(), /Persona A/);
  const second = await context.newPage(); second.on('pageerror', error => report.errors.push(error.message));
  await second.goto(origin + '/fixture/?cric_review_item=route:home#home'); await settleResource(second, 'Ingresso della prova'); await openPanel(second);
  assert.equal(await field(second, 'text').inputValue(), '');
  await field(second, 'text').fill('Appunto distinto della persona B.');
  assert.equal(await second.evaluate(() => JSON.parse(localStorage.getItem('contract:records:reviewer-A')).find(record => record.key === 'draft:route:home').value.text), 'Bozza della prima pagina.');
  await page.reload();
  await page.locator('[data-review-identity]').filter({hasText: 'Appunti di Persona A'}).waitFor();
  assert.equal(await field(page, 'text').isDisabled(), true);
  report.groups.push({name: 'Two tabs keep original person attribution; a changed account freezes old drafts, also after reload', status: 'PASS'});

  await second.evaluate(() => window.__reviewFixture.fail(true));
  await field(second, 'text').fill('Testo da esportare dopo un errore di quota.');
  await second.locator('.cric-review-notice').filter({hasText: 'Salvataggio della bozza non confermato'}).waitFor();
  const downloadPromise = second.waitForEvent('download'); await control(second, 'backup').click();
  const download = await downloadPromise;
  const backup = JSON.parse(await readFile(await download.path(), 'utf8'));
  assert.equal(backup.schema, 'cric-review/3'); assert.equal(backup.profile.id, profileB.id); assert.equal(backup.unsavedDraft.text, 'Testo da esportare dopo un errore di quota.');
  assert.ok(backup.records.every(record => record.value.text !== 'Bozza della prima pagina.'));
  report.groups.push({name: 'Unconfirmed storage is visible and the recovery backup retains the unsaved draft and correct identity', status: 'PASS'});

  const scopePage = await context.newPage(); await scopePage.goto(origin + '/fixture/');
  const scopeResult = await scopePage.evaluate(async ({a, b, commit}) => {
    const annotations = await import('/daiana/annotazioni.js');
    const instances = {};
    for (const [key, storageScope] of [['legacy', undefined], ['a', a.id], ['b', b.id]]) {
      const container = document.createElement('section'); container.id = 'scope-' + key; document.body.append(container);
      const instance = annotations.createAnnotator({container, targetWindow: null, storageScope, task: {id: 'route:home', title: 'Prova per persona'}, candidate: {codeCommit: commit, version: 'contract-fixture'}});
      await instance.ready;
      const input = container.querySelector('[data-annotation-field="observed"]'); input.value = 'Osservazione ' + key; input.dispatchEvent(new Event('input'));
      await instance.save(); instances[key] = instance;
    }
    const aBackup = await instances.a.exportData(), oldBackup = await annotations.exportArchive();
    let crossRejected = false, legacyRejected = false;
    try { await instances.b.importData(aBackup); } catch { crossRejected = true; }
    try { await instances.a.importData(oldBackup); } catch { legacyRejected = true; }
    const result = {counts: await Promise.all(Object.values(instances).map(async instance => (await instance.list()).length)), crossRejected, legacyRejected, legacyScoped: !!oldBackup.storageScope, aScope: aBackup.storageScope};
    window.scopeTest = {annotations, instances};
    return result;
  }, {a: profileA, b: profileB, commit: sourceCommit});
  assert.deepEqual(scopeResult.counts, [1, 1, 1]); assert.equal(scopeResult.crossRejected, true); assert.equal(scopeResult.legacyRejected, true); assert.equal(scopeResult.legacyScoped, false); assert.equal(scopeResult.aScope, profileA.id);
  const canvasData = await scopePage.evaluate(() => { const canvas = document.createElement('canvas'); canvas.width = 120; canvas.height = 80; const ctx = canvas.getContext('2d'); ctx.fillStyle = '#b83b2a'; ctx.fillRect(0, 0, 120, 80); return canvas.toDataURL(); });
  await scopePage.locator('#scope-a [data-annotation-action="image-upload"]').setInputFiles({name: 'prova.png', mimeType: 'image/png', buffer: Buffer.from(canvasData.split(',')[1], 'base64')});
  await scopePage.waitForFunction(() => !!window.scopeTest.instances.a.getDraft().image);
  await scopePage.evaluate(() => window.scopeTest.instances.a.save());
  const synchronized = await scopePage.evaluate(async person => {
    localStorage.setItem('contract:profile', JSON.stringify(person));
    const client = (await import('/daiana/review-client.js')).createReviewClient();
    const bridge = (await import('/daiana/review-annotations.js')).createReviewAnnotations({client, storageScope: person.id, deviceId: 'contract-device'});
    await bridge.ready; await bridge.sync(window.scopeTest.instances.a); bridge.stop();
    const record = client.list().find(record => record.value.type === 'annotation' && record.value.entry.image);
    return {record, bytes: await client.readImage(record.value.imageRef), archive: await window.scopeTest.instances.a.exportData()};
  }, profileA);
  assert.ok(synchronized.record.value.imageRef.id.startsWith('img-')); assert.equal(synchronized.record.value.entry.image.dataUrl, undefined); assert.equal(synchronized.record.value.sourceCommit, sourceCommit); assert.equal(synchronized.record.value.deviceId, 'contract-device');
  assert.equal(synchronized.bytes, synchronized.archive.entries.find(entry => entry.kind === 'annotation').image.dataUrl);
  report.groups.push({name: 'Legacy, A and B annotation stores are separate; imports reject reassignment and remote image payload uses a verified reference', status: 'PASS'});

  const touch = await browser.newContext({viewport: {width: 390, height: 844}, hasTouch: true, isMobile: true, deviceScaleFactor: 1});
  const touchPage = await touch.newPage(); await touchPage.goto(origin + '/fixture/');
  await touchPage.evaluate(person => localStorage.setItem('contract:profile', JSON.stringify(person)), profileA);
  await touchPage.goto(origin + '/fixture/?cric_review_item=route:home#home'); await settleResource(touchPage, 'Ingresso della prova');
  for (const width of [390, 320, 768]) {
    await touchPage.setViewportSize({width, height: 844});
    if (await touchPage.locator('#cric-review-panel').isHidden()) await touchPage.locator('#cric-review-toggle').tap();
    const geometry = await touchPage.evaluate(() => { const panel = document.querySelector('#cric-review-panel'), textarea = document.querySelector('[data-review-field="text"]'), rect = panel.getBoundingClientRect(); return {overflow: document.documentElement.scrollWidth > innerWidth, left: rect.left, right: rect.right, inputHeight: textarea.getBoundingClientRect().height, activeTextarea: document.activeElement === textarea}; });
    assert.equal(geometry.overflow, false); assert.ok(geometry.left >= 0 && geometry.right <= width); assert.ok(geometry.inputHeight >= 44); assert.equal(geometry.activeTextarea, false);
    await touchPage.getByRole('button', {name: 'Chiudi pannello', exact: true}).tap();
  }
  await touchPage.locator('#cric-review-toggle').tap(); await field(touchPage, 'text').fill('Critica sintetica da schermo touch.'); await control(touchPage, 'save').tap();
  assert.ok((await records(touchPage)).some(record => record.value.type === 'feedback' && record.value.text === 'Critica sintetica da schermo touch.'));
  await touchPage.screenshot({path: path.join(output, 'touch-768.png')});
  report.groups.push({name: 'Touch emulation at 320, 390 and 768 CSS pixels keeps panel and inputs in view without opening a keyboard automatically', status: 'PASS'});
  assert.deepEqual(report.errors, []);
  report.status = 'PASS';
} catch (error) { report.status = 'FAIL'; report.failure = error.stack || String(error); throw error; }
finally { report.finishedAt = new Date().toISOString(); await writeFile(path.join(output, 'report.json'), JSON.stringify(report, null, 2)); await browser?.close(); await new Promise(resolve => server.close(resolve)); console.log(JSON.stringify({status: report.status, groups: report.groups.length, report: path.join(output, 'report.json')})); }
