// One local read-only consultation journey; no answer, run, note or reading is submitted.
import { spawn, spawnSync } from 'node:child_process';
import { once } from 'node:events';
import fs from 'node:fs/promises';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { chromium } from '/workspace/scratch/4b0b9a73354c/ardesia-cric-commerce/officina-di-fisica/node_modules/playwright/index.mjs';

const root = '/workspace/scratch/4b0b9a73354c/ardesia-cric-commerce/officina-di-fisica';
const evidence = '/workspace/scratch/4b0b9a73354c/review/gold-sample-audit';
const storage = await fs.mkdtemp(path.join(evidence, 'temporary-seed-'));
const env = { ...process.env, ASTRA_DATA: storage, ASTRA_HOSTED: '0', PYTHONDONTWRITEBYTECODE: '1' };
const boot = 'from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
const server = spawn('python3', ['-uc', boot], { cwd: root, env, stdio: ['ignore', 'pipe', 'pipe'] });
const logs = [];
server.stderr.on('data', b => logs.push(String(b)));
const report = { scope: 'One consultation journey: E015 → Q071 entry → native Poiseuille bench → same entry, without starting a run or submitting work.', startedAtUTC: new Date().toISOString(), observations: {}, errors: [], requests: [] };
const paths = ['content/C2.json', 'content/banchi.json', 'content/labs.json', 'static/figures/C2-raggio.svg', 'static/js/app.js', 'static/js/practice.js', 'static/js/lettura.js', 'static/js/banchi/collegamenti.js', 'static/js/banchi/banco.js', 'static/js/banchi/modelli/tubo.js', 'multidiscipline/frontend.py', 'multidiscipline/resource_frontend.py'];
async function fingerprints() {
  return Object.fromEntries(await Promise.all(paths.map(async p => [p, createHash('sha256').update(await fs.readFile(path.join(root, p))).digest('hex')])));
}
function installationReceipt() {
  const code = `import json,hashlib
from server import store
ids=['C2-Q071','C2-L008','C2-E015','LAB-C2','LAB3D-04']
with store.connect(readonly=True) as db:
 rows=[]
 for key in ids:
  row=db.execute('SELECT heads.id,heads.live,heads.draft,versions.payload FROM heads JOIN versions USING(id) WHERE heads.id=? AND versions.v=heads.live',(key,)).fetchone()
  rec=json.loads(row['payload'])
  rows.append({'id':key,'live':row['live'],'draft':row['draft'],'payloadSha256':hashlib.sha256(row['payload'].encode()).hexdigest(),'review':rec.get('review'),'payload':rec})
 tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
 counts={}
 for name in ('attempts','lab_events','reads','reading_events','runs','discipline_events','discipline_skill_stats'):
  if name in tables:counts[name]=db.execute('SELECT COUNT(*) FROM '+name).fetchone()[0]
 print(json.dumps({'records':rows,'learningCounts':counts},ensure_ascii=False))`;
  const r = spawnSync('python3', ['-c', code], { cwd: root, env, encoding: 'utf8' });
  if (r.status !== 0) throw new Error(r.stderr);
  return JSON.parse(r.stdout);
}
let browser;
try {
  const [port] = await Promise.race([once(server.stdout, 'data'), once(server, 'exit').then(([code]) => { throw new Error('Server exited: ' + code); })]);
  const url = 'http://127.0.0.1:' + Number(String(port).trim());
  report.head = spawnSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8' }).stdout.trim();
  report.fingerprintsBefore = await fingerprints();
  report.installationBefore = installationReceipt();
  browser = await chromium.launch({ executablePath: '/tmp/chromium', args: ['--enable-unsafe-swiftshader'] });
  report.browser = browser.version();
  const context = await browser.newContext({ viewport: { width: 390, height: 844 }, locale: 'it-IT', reducedMotion: 'reduce' });
  // Session creation is the only explicit POST; the content journey is consultation only.
  const login = await context.request.post(url + '/api/demo', { headers: { 'X-Astra-Request': '1' }, data: {} });
  report.demoSessionStatus = login.status();
  if (!login.ok()) throw new Error('Disposable demo session failed');
  const page = await context.newPage();
  page.setDefaultTimeout(15000);
  page.on('pageerror', e => report.errors.push(String(e.message)));
  page.on('request', request => { if (request.method() !== 'GET') report.requests.push({ method: request.method(), pathname: new URL(request.url()).pathname }); });
  await page.goto(url + '/#materiale/C2-E015/C2');
  await page.getByRole('heading', { name: 'Mezzo raggio, nuova portata', exact: true }).waitFor();
  await page.evaluate(async () => { await document.fonts.ready; });
  const figure = page.locator('img[src="/figures/C2-raggio.svg"]');
  await figure.scrollIntoViewIfNeeded();
  await figure.evaluate(img => img.decode());
  report.observations.example = await page.evaluate(() => {
    const img = document.querySelector('img[src="/figures/C2-raggio.svg"]');
    const rect = img.getBoundingClientRect();
    return { route: location.hash, figureWidthCSS: rect.width, intrinsicViewBoxWidth: 580, svgLabelFontUserUnits: 17, effectiveLabelFontCSS: 17 * rect.width / 580, figureAlt: img.alt, hasStepControl: [...document.querySelectorAll('button')].some(b => b.textContent === 'Un passaggio alla volta'), pageOverflowPx: document.documentElement.scrollWidth - innerWidth, visibleText: document.querySelector('main').innerText };
  });
  await page.screenshot({ path: path.join(evidence, 'example-C2-E015-390.png'), fullPage: true, animations: 'disabled' });
  await page.goto(url + '/#materiale/C2-Q071/C2');
  await page.getByRole('button', { name: 'Inizia il quesito', exact: true }).waitFor();
  const bench = page.getByRole('link', { name: /Osserva in 3D · Poiseuille nel capillare/ });
  report.observations.questionEntry = { route: new URL(page.url()).hash, benchHref: await bench.getAttribute('href'), text: await page.locator('main').innerText() };
  await bench.click();
  await page.locator('[data-bench="LAB3D-04"]').waitFor();
  await page.locator('select[name="mode"]').waitFor({ state: 'attached' });
  report.observations.bench = await page.evaluate(() => ({ route: location.hash, mode: document.querySelector('select[name="mode"]').value, prediction: document.querySelector('[data-predict] legend').textContent, controlsHidden: document.querySelector('[data-experiment]').hidden, returnHref: [...document.querySelectorAll('a')].find(a => a.textContent === 'Torna all’attività')?.getAttribute('href'), text: document.querySelector('main').innerText }));
  await page.screenshot({ path: path.join(evidence, 'question-to-bench-390.png'), fullPage: true, animations: 'disabled' });
  await page.getByRole('link', { name: 'Torna all’attività', exact: true }).click();
  await page.getByRole('button', { name: 'Inizia il quesito', exact: true }).waitFor();
  report.observations.returnRoute = new URL(page.url()).hash;
  report.installationAfter = installationReceipt();
  report.fingerprintsAfter = await fingerprints();
  report.status = 'OBSERVED';
} catch (error) {
  report.status = 'INCOMPLETE';
  report.failure = String(error.stack || error);
  process.exitCode = 1;
} finally {
  await browser?.close();
  server.kill('SIGTERM');
  await once(server, 'exit').catch(() => {});
  report.completedAtUTC = new Date().toISOString();
  await fs.writeFile(path.join(evidence, 'consultation.json'), JSON.stringify(report, null, 2) + '\n');
  await fs.writeFile(path.join(evidence, 'server.log'), logs.join(''));
  await fs.rm(storage, { recursive: true, force: true });
  console.log(JSON.stringify({ status: report.status, browser: report.browser, observations: Object.keys(report.observations), failure: report.failure, errors: report.errors }));
}
