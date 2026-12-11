import fs from 'node:fs/promises';
import path from 'node:path';
import http from 'node:http';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';

const [siteArg, manifestArg, outputArg, hostedOrigin] = process.argv.slice(2);
if (!siteArg || !manifestArg || !outputArg) {
  throw new Error('Usage: PLAYWRIGHT_MODULE=/absolute/path/index.mjs node verify_book_browser.mjs SITE MANIFEST OUTPUT [https://cric.studio]');
}
if (hostedOrigin && hostedOrigin !== 'https://cric.studio') throw new Error('Unexpected public origin');
const site = path.resolve(siteArg);
const output = path.resolve(outputArg);
const sha = value => crypto.createHash('sha256').update(value).digest('hex');
const manifestBytes = await fs.readFile(manifestArg);
const manifest = JSON.parse(manifestBytes);
const modulePath = process.env.PLAYWRIGHT_MODULE;
if (!modulePath) throw new Error('An existing Playwright installation must be supplied; this runner installs nothing.');
const { chromium } = await import(pathToFileURL(modulePath).href);
await fs.mkdir(output, {recursive: true});

let server;
let origin = hostedOrigin;
if (!origin) {
  const mime = {'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.png':'image/png','.webp':'image/webp','.svg':'image/svg+xml','.pdf':'application/pdf','.woff2':'font/woff2'};
  server = http.createServer(async (req, res) => {
    try {
      const pathname = decodeURIComponent(new URL(req.url, 'http://127.0.0.1').pathname);
      const relative = pathname.slice(1) + (pathname.endsWith('/') ? 'index.html' : '');
      if (!Object.hasOwn(manifest.files, relative)) { res.writeHead(404); res.end(); return; }
      const bytes = await fs.readFile(path.join(site, relative));
      assert.equal(sha(bytes), manifest.files[relative]);
      res.writeHead(200, {'Content-Type':mime[path.extname(relative)] || 'application/octet-stream','Cache-Control':'no-store'});
      res.end(bytes);
    } catch { res.writeHead(500); res.end(); }
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  origin = `http://127.0.0.1:${server.address().port}`;
}

const report = {
  startedAt:new Date().toISOString(), timezone:'Europe/Rome', origin,
  mode:hostedOrigin ? 'PUBLIC_HOSTED_SMOKE' : 'LOCAL_ISOLATED_BROWSER',
  manifestSHA256:sha(manifestBytes), sourcePDFSHA256:manifest.bookSourcePDFSHA256,
  excerptSHA256:manifest.files['estratto-fluidi.pdf'],
  scope:'Three updated excerpt images, reader navigation/focus, download bytes and responsive layout. No account, contact, external link or PDF-reader click is exercised.',
  checks:[], errors:[], externalRequests:[], screenshots:[]
};
const check = async (label, action) => {
  try { report.checks.push({label,status:'PASS',evidence:await action()}); }
  catch (error) { report.checks.push({label,status:'FAIL',message:error.message}); }
};
const browser = await chromium.launch({headless:true});
report.browserVersion = browser.version();
const context = await browser.newContext({locale:'it-IT'});
await context.route('**/*', route => {
  const url = new URL(route.request().url());
  if (url.origin === origin) return route.continue();
  report.externalRequests.push(url.origin + url.pathname);
  return route.abort();
});
const page = await context.newPage();
page.on('pageerror', error => report.errors.push(error.message));
page.on('console', message => { if (message.type() === 'error') report.errors.push(message.text()); });
const exact = async (response, file) => {
  assert.equal(response.status(), 200);
  assert.equal(sha(await response.body()), manifest.files[file]);
  return {file,status:200,sha256:manifest.files[file]};
};
const settlePage = async () => {
  const image = page.locator('[data-book-page]:not([hidden]) img');
  await image.waitFor({state:'visible'});
  await page.waitForFunction(() => {
    const img = document.querySelector('[data-book-page]:not([hidden]) img');
    return img?.complete && img.naturalWidth === 738 && img.naturalHeight === 1080;
  });
  await image.evaluate(img => img.decode());
  await page.waitForFunction(() => getComputedStyle(document.querySelector('.reader-cover')).opacity === '0');
  await page.locator('[data-book-viewer]').evaluate(el => Promise.all(el.getAnimations({subtree:true}).map(animation => animation.finished.catch(() => {}))));
  return image;
};
try {
  await check('Four changed assets match the reviewed manifest', async () => {
    const evidence = [];
    for (const file of manifest.changedFiles) evidence.push(await exact(await context.request.get(origin + '/' + file), file));
    return evidence;
  });
  for (const width of (hostedOrigin ? [390] : [1440,390,320])) {
    await page.setViewportSize({width,height:1000});
    await check(`Reader opens all three updated pages at ${width}px`, async () => {
      await exact(await page.goto(origin + '/', {waitUntil:'networkidle'}), 'index.html');
      await page.locator('[data-book-open]').click();
      const observed = [];
      for (let i=0; i<3; i++) {
        if (i) await page.keyboard.press('ArrowRight');
        const image = await settlePage();
        assert.match(await page.locator('[data-book-status]').innerText(), new RegExp(`Pagina ${72+i}`));
        assert.ok((await image.getAttribute('src')).endsWith(`estratto-${i+1}.png`));
        const geometry = await page.evaluate(() => {
          const img = document.querySelector('[data-book-page]:not([hidden]) img').getBoundingClientRect();
          return {documentWidth:document.documentElement.scrollWidth, viewport:innerWidth, imageLeft:img.left, imageRight:img.right, imageWidth:img.width};
        });
        assert.ok(geometry.documentWidth <= width + 1, JSON.stringify(geometry));
        assert.ok(geometry.imageLeft >= -1 && geometry.imageRight <= width + 1, JSON.stringify(geometry));
        if (width === 1440 || i === 1) {
          const name = `book-${width}-page-${72+i}.png`;
          await page.locator('[data-book-viewer]').screenshot({path:path.join(output,name)});
          report.screenshots.push({name,sha256:sha(await fs.readFile(path.join(output,name))),visuallyReviewed:false});
        }
        observed.push({printedPage:72+i,image:manifest.files[`assets/estratto-${i+1}.png`],geometry});
      }
      return observed;
    });
    await check(`Boundary focus and close remain usable at ${width}px`, async () => {
      assert.equal(await page.evaluate(() => document.activeElement?.hasAttribute('data-book-prev')), true);
      await page.keyboard.press('ArrowLeft');
      assert.match(await page.locator('[data-book-status]').innerText(), /Pagina 73/);
      await page.locator('[data-book-close]').click();
      assert.equal(await page.evaluate(() => document.activeElement?.hasAttribute('data-book-open')), true);
      return {boundaryFocus:true,previousPage:true,closeFocus:true};
    });
  }
  await check('Book download and source descriptions remain reachable', async () => {
    const response = await page.goto(origin + '/materiali/', {waitUntil:'networkidle'});
    await exact(response, 'materiali/index.html');
    assert.ok(await page.locator('a[href$="estratto-fluidi.pdf"]').count());
    assert.match(await page.locator('main').innerText(), /inglese/);
    const pdf = await context.request.get(origin + '/estratto-fluidi.pdf');
    return exact(pdf, 'estratto-fluidi.pdf');
  });
  await check('No page errors or outside requests', async () => {
    assert.deepEqual(report.errors, []); assert.deepEqual(report.externalRequests, []);
    return {errors:0,externalRequests:0};
  });
} finally {
  await browser.close();
  if (server) await new Promise(resolve => server.close(resolve));
  report.finishedAt = new Date().toISOString();
  report.passed = report.checks.filter(row => row.status === 'PASS').length;
  report.failed = report.checks.filter(row => row.status === 'FAIL').length;
  await fs.writeFile(path.join(output,'report.json'), JSON.stringify(report,null,2) + '\n');
  console.log(JSON.stringify({passed:report.passed,failed:report.failed,failures:report.checks.filter(row=>row.status==='FAIL'),output}));
}
process.exitCode = report.failed ? 1 : 0;
