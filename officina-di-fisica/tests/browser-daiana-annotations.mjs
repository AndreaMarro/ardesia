// Isolated Chromium on a local preview only. Native HTML fixture controls exercise
// overlay mechanics; this does not certify questionnaire content or human acceptance.
import assert from 'node:assert/strict';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';
import {mkdir, writeFile, mkdtemp, rm} from 'node:fs/promises';
import {spawn} from 'node:child_process';
import {createInterface} from 'node:readline';
const project = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const {chromium} = createRequire(path.join(project, 'package.json'))('playwright');
let server, data;
let origin;
if (process.env.ANN_REVIEW_URL) origin = new URL(process.env.ANN_REVIEW_URL);
else {
  data = await mkdtemp(path.join(os.tmpdir(), 'cric-ann-preview-'));
  server = spawn('python3', ['tools/revision_preview.py', '--port', '0', '--data-dir', data], {cwd: project, env: {...process.env, PYTHONDONTWRITEBYTECODE: '1'}, stdio: ['ignore', 'pipe', 'inherit']});
  const lines = createInterface({input: server.stdout});
  origin = new URL(await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error('Preview startup timeout')), 30000);
    lines.on('line', (line) => { const match = line.match(/http:\/\/127\.0\.0\.1:\d+/); if (match) { clearTimeout(timer); resolve(match[0]); } });
    server.once('error', (error) => { clearTimeout(timer); reject(error); });
    server.once('exit', (code) => { clearTimeout(timer); reject(new Error('Preview exited: ' + code)); });
  }));
}
assert.ok(['127.0.0.1', 'localhost', '[::1]'].includes(origin.hostname), 'This test only permits a local preview.');
const output = process.env.ANN_OUTPUT_DIR || path.join(os.tmpdir(), 'cric-daiana-annotations');
await mkdir(output, {recursive: true});
const report = {startedAt: new Date().toISOString(), scope: 'Local synthetic native-page annotation module, isolated Chromium; no human or scientific acceptance', origin: origin.origin, groups: [], errors: [], status: 'RUNNING'};
const browser = await chromium.launch({...(process.env.ASTRA_CHROME ? {executablePath: process.env.ASTRA_CHROME} : {}), args: ['--enable-unsafe-swiftshader']});
const context = await browser.newContext({viewport: {width: 1280, height: 900}, reducedMotion: 'reduce'});
await context.route('**/*', (route) => {
  const url = new URL(route.request().url());
  return url.origin === origin.origin || ['data:', 'blob:'].includes(url.protocol) ? route.continue() : route.abort();
});
const page = await context.newPage();
page.on('pageerror', (error) => report.errors.push(error.message));
page.setDefaultTimeout(15000);
async function mount(targetPage) {
  await targetPage.evaluate(async () => {
    const module = await import('/daiana/annotazioni.js');
    let style = document.querySelector('link[data-ann-test-style]');
    if (!style) { style = document.createElement('link'); style.rel = 'stylesheet'; style.href = '/daiana/annotazioni.css'; style.dataset.annTestStyle = 'true'; document.head.append(style); }
    const fixture = document.createElement('section'); fixture.id = 'ann-native-fixture';
    fixture.style.cssText = 'position:absolute;top:80px;left:25px;width:500px;background:white;padding:20px;z-index:100';
    const selected = document.createElement('p'); selected.id = 'ann-selectable'; selected.textContent = 'Una previsione chiara prima del calcolo.';
    const slider = document.createElement('input'); slider.type = 'range'; slider.id = 'ann-native-slider'; slider.value = '30';
    const open = document.createElement('button'); open.id = 'ann-open-dialog'; open.textContent = 'Apri finestra nativa';
    const dialog = document.createElement('dialog'); dialog.id = 'ann-native-dialog'; dialog.textContent = 'Finestra nativa utilizzabile';
    const close = document.createElement('button'); close.id = 'ann-close-dialog'; close.textContent = 'Chiudi'; close.onclick = () => dialog.close();
    dialog.append(close); open.onclick = () => dialog.showModal(); fixture.append(selected, slider, open, dialog); document.body.append(fixture);
    document.body.style.minHeight = '2800px';
    const container = document.createElement('aside'); container.id = 'ann-test-panel';
    container.style.cssText = 'position:fixed;right:8px;top:8px;width:380px;max-width:95vw;max-height:90vh;overflow:auto;z-index:2147483605';
    document.body.append(container);
    window.annModule = module;
    window.annTest = module.createAnnotator({container, targetWindow: window, task: {id: 'libera', number: 1, title: 'Prova sintetica annotazioni'}, candidate: {version: 'synthetic-local-test', codeCommit: '76072e798031e168569f8437b6faaf5e963382e5'}});
    await window.annTest.ready;
  });
}
const draft = (p = page) => p.evaluate(() => window.annTest.getDraft());
const mode = (value, p = page) => p.evaluate((v) => window.annTest.setMode(v), value);
try {
  await page.goto(origin.origin + '/?cric_review=libera&_vercel_share=synthetic-secret#home');
  await page.evaluate(() => localStorage.setItem('cric:daiana:feedback:v1', '{"schemaVersion":1,"notes":[{"text":"nota v1 da preservare"}]}'));
  await mount(page);
  assert.equal(await page.locator('[data-cric-annotation-overlay]').evaluate((el) => getComputedStyle(el).pointerEvents), 'none');
  await page.locator('#ann-native-slider').focus();
  await page.keyboard.press('ArrowRight');
  assert.equal(await page.locator('#ann-native-slider').inputValue(), '31');
  await page.locator('#ann-open-dialog').click();
  assert.equal(await page.locator('#ann-native-dialog').evaluate((el) => el.open), true);
  await page.locator('#ann-close-dialog').click();
  report.groups.push({name: 'Navigate preserves native range and top-layer dialog', status: 'PASS'});

  await page.evaluate(() => {
    const node = document.querySelector('#ann-selectable');
    const range = document.createRange(); range.selectNodeContents(node);
    getSelection().removeAllRanges(); getSelection().addRange(range);
  });
  await page.locator('#ann-test-panel [data-annotation-action="selection"]').click();
  assert.equal((await draft()).page.selectedText, 'Una previsione chiara prima del calcolo.');
  await mode('rectangle');
  await page.mouse.move(80, 260); await page.mouse.down(); await page.mouse.move(280, 330, {steps: 6}); await page.mouse.up();
  await mode('pen');
  await page.mouse.move(100, 370); await page.mouse.down(); await page.mouse.move(180, 400, {steps: 10}); await page.mouse.move(260, 360, {steps: 10}); await page.mouse.up();
  await mode('point'); await page.mouse.click(180, 450);
  assert.equal((await draft()).shapes.length, 3);
  await page.evaluate(() => window.annTest.undo());
  assert.equal((await draft()).shapes.length, 2);
  await mode('navigate');
  await page.evaluate(() => scrollTo(0, 350));
  const scrollY = await page.evaluate(() => scrollY);
  await mode('point'); await page.mouse.click(130, 180);
  const afterScroll = await draft();
  assert.ok(Math.abs(afterScroll.shapes.at(-1).y - (scrollY + 180)) < 2);
  assert.doesNotMatch(afterScroll.page.uri, /_vercel_share|synthetic-secret|cric_review/);
  assert.equal(afterScroll.candidate.version, 'synthetic-local-test');
  report.groups.push({name: 'Selection, rectangle, pen, point, undo, document coordinates and URL/candidate provenance', status: 'PASS', marks: 3, scrollY});

  await mode('navigate');
  const screenshot = await page.screenshot({clip: {x: 0, y: 0, width: 500, height: 300}});
  await page.locator('#ann-test-panel [data-annotation-action="image-upload"]').setInputFiles({name: 'screenshot-volontario.png', mimeType: 'image/png', buffer: screenshot});
  await page.waitForFunction(() => window.annTest.getDraft().image?.width === 500);
  const stage = page.locator('#ann-test-panel .ann-image-stage');
  await stage.scrollIntoViewIfNeeded();
  await mode('rectangle');
  const box = await stage.boundingBox();
  await page.mouse.move(box.x + 30, box.y + 35); await page.mouse.down(); await page.mouse.move(box.x + 130, box.y + 90, {steps: 5}); await page.mouse.up();
  assert.equal((await draft()).imageShapes.length, 1);
  await mode('navigate');
  await page.locator('#ann-test-panel [data-annotation-field="observed"]').fill('Prova sintetica: questo rimando richiede una spiegazione.');
  await page.locator('#ann-test-panel [data-annotation-field="expected"]').fill('Ritrovare figura e significato dei dati.');
  const saved = await page.evaluate(() => window.annTest.save());
  assert.equal(saved.persisted, true);
  const png = await page.evaluate(async () => {
    const blob = await window.annTest.exportPNG();
    const image = await createImageBitmap(blob); const result = {type: blob.type, size: blob.size, width: image.width, height: image.height, bytes: Array.from(new Uint8Array(await blob.arrayBuffer()))}; image.close(); return result;
  });
  assert.equal(png.type, 'image/png'); assert.equal(png.width, 500); assert.equal(png.height, 300); assert.ok(png.size > 200);
  await writeFile(path.join(output, 'annotated-screenshot.png'), Buffer.from(png.bytes));
  const bundle = await page.evaluate(() => window.annTest.exportData());
  const savedEntry = bundle.entries.find((entry) => entry.id === saved.id);
  assert.equal(savedEntry.image.contentIncluded, true); assert.equal(savedEntry.shapes.length, 3); assert.equal(savedEntry.imageShapes.length, 1);
  await writeFile(path.join(output, 'archive-synthetic.json'), JSON.stringify(bundle, null, 2) + '\n');
  report.groups.push({name: 'Voluntary screenshot bytes, separate image marks, persistent save and real annotated PNG decode', status: 'PASS', png: {...png, bytes: undefined}, archiveCounts: bundle.counts});

  await page.setViewportSize({width: 1100, height: 760});
  assert.equal((await draft()).changedViewport, true);
  // The viewport command acknowledges geometry before the browser necessarily
  // dispatches resize. Require the observable hiding, rather than racing it.
  await page.waitForFunction(() => document.querySelectorAll('[data-cric-annotation-overlay] rect,[data-cric-annotation-overlay] polyline,[data-cric-annotation-overlay] circle').length === 0, null, {timeout: 3000});
  assert.equal(await page.locator('[data-cric-annotation-overlay]').locator('rect,polyline,circle').count(), 0);
  await page.setViewportSize({width: 1280, height: 900});
  await page.reload(); await mount(page);
  assert.equal((await page.evaluate(() => window.annTest.list())).length, 1);
  await page.evaluate((key) => window.annTest.load(key), saved.id);
  assert.equal((await draft()).image.width, 500);
  assert.equal((await draft()).shapes.length, 3);
  assert.equal(await page.evaluate(() => localStorage.getItem('cric:daiana:feedback:v1')), '{"schemaVersion":1,"notes":[{"text":"nota v1 da preservare"}]}');
  report.groups.push({name: 'Viewport mismatch hides page vectors; reload/load preserves image, marks, candidate and v1 notes', status: 'PASS'});

  const second = await context.newPage();
  second.on('pageerror', (error) => report.errors.push(error.message));
  await second.goto(origin.origin + '/?cric_review=libera#home'); await mount(second);
  await second.evaluate((key) => window.annTest.load(key), saved.id);
  await page.locator('#ann-test-panel [data-annotation-field="observed"]').fill('Variante A: osservazione della prima scheda.');
  await page.evaluate(() => window.annTest.save());
  await second.locator('#ann-test-panel [data-annotation-field="observed"]').fill('Variante B: osservazione della seconda scheda.');
  const conflict = await second.evaluate(() => window.annTest.save());
  assert.equal(conflict.conflict, true);
  const entries = await second.evaluate(() => window.annTest.list());
  assert.equal(entries.length, 2);
  assert.ok(entries.some((entry) => entry.observation.observed.startsWith('Variante A')));
  assert.ok(entries.some((entry) => entry.observation.observed.startsWith('Variante B')));
  await second.close();
  report.groups.push({name: 'Two-tab edit conflict preserves both actual IndexedDB versions', status: 'PASS'});

  await page.locator('#ann-test-panel [data-annotation-field="observed"]').fill('Bozza non salvata sul percorso home.');
  await page.evaluate(() => window.annTest.exportData());
  await page.evaluate(() => { location.hash = 'studio'; });
  await page.waitForFunction(() => window.annTest.getDraft().page.uri.endsWith('#studio'));
  assert.equal((await draft()).shapes.length, 0);
  assert.equal((await draft()).observation.observed, '');
  await page.evaluate(() => { location.hash = 'home'; });
  await page.waitForFunction(() => window.annTest.getDraft().observation.observed === 'Bozza non salvata sul percorso home.');
  await page.evaluate(() => window.annTest.clearDraft());
  await page.reload(); await mount(page);
  assert.equal((await draft()).observation.observed, '');
  assert.equal((await page.evaluate(() => window.annTest.list())).length, 2);
  report.groups.push({name: 'Route changes park/restore draft; clear stays cleared after reload without deleting saved observations', status: 'PASS'});

  const restored = await browser.newContext({viewport: {width: 1280, height: 900}});
  const restoredPage = await restored.newPage();
  // The available Chromium fixture may share origin storage between contexts.
  // A second local origin plus an explicit empty check establishes a real restore boundary.
  const restoreOrigin = new URL(origin.origin);
  restoreOrigin.hostname = origin.hostname === 'localhost' ? '127.0.0.1' : 'localhost';
  await restoredPage.goto(restoreOrigin.origin + '/#home'); await mount(restoredPage);
  assert.equal((await restoredPage.evaluate(() => window.annModule.exportArchive())).entries.length, 0);
  const imported = await restoredPage.evaluate((value) => window.annTest.importData(value), bundle);
  assert.equal(imported.imported, 1);
  await restoredPage.evaluate((key) => window.annTest.load(key), saved.id);
  assert.equal((await draft(restoredPage)).image.width, 500);
  const restoredPNG = await restoredPage.evaluate(async () => { const blob = await window.annTest.exportPNG(); const bitmap = await createImageBitmap(blob); const size = [bitmap.width, bitmap.height]; bitmap.close(); return size; });
  assert.deepEqual(restoredPNG, [500, 300]);
  const beforeReplay = await restoredPage.evaluate(() => window.annModule.exportArchive());
  const repeatedImport = await restoredPage.evaluate((value) => window.annTest.importData(value), bundle);
  if (repeatedImport.unchanged !== 1) {
    const afterReplay = await restoredPage.evaluate(() => window.annModule.exportArchive());
    await writeFile(path.join(output, 'import-repeat-diagnostic.json'), JSON.stringify({result: repeatedImport, before: beforeReplay, after: afterReplay}, (key, value) => key === 'dataUrl' ? '[image bytes omitted from diagnostic]' : value, 2) + '\n');
  }
  assert.equal(repeatedImport.unchanged, 1);
  await restoredPage.close();
  report.groups.push({name: 'Complete backup restores into a verified empty archive on a second local origin, decodes PNG and merges identical IDs without duplication', status: 'PASS'});
  assert.deepEqual(report.errors, []);
  await page.setViewportSize({width: 390, height: 844});
  await page.screenshot({path: path.join(output, 'annotation-panel-390.png')});
  const overflow = await page.locator('#ann-test-panel .ann-panel').evaluate((node) => node.scrollWidth > node.clientWidth + 2);
  assert.equal(overflow, false);
  report.groups.push({name: 'Annotation panel at 390 CSS pixels has no internal horizontal overflow', status: 'PASS'});
  report.status = 'PASS';
} catch (error) {
  report.status = 'FAIL'; report.failure = {message: error.message, stack: error.stack};
  await page.screenshot({path: path.join(output, 'failure.png')}).catch(() => {});
  throw error;
} finally {
  report.finishedAt = new Date().toISOString();
  await writeFile(path.join(output, 'report.json'), JSON.stringify(report, null, 2) + '\n');
  await browser.close();
  server?.kill('SIGTERM');
  if (data) await rm(data, {recursive: true, force: true});
  console.log(JSON.stringify({status: report.status, groups: report.groups.length, output}));
}
