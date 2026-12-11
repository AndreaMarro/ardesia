import fs from 'node:fs/promises';
import path from 'node:path';
import http from 'node:http';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';

const [siteArg, manifestArg, outputArg, mode = 'local'] = process.argv.slice(2);
if (!siteArg || !manifestArg || !outputArg || !['local', 'probe', 'hosted'].includes(mode)) {
  throw new Error('Usage: PLAYWRIGHT_MODULE=/existing/index.mjs node verify_zoom_browser.mjs SITE MANIFEST OUTPUT [local|probe|hosted]');
}
const site = path.resolve(siteArg);
const output = path.resolve(outputArg);
const sha = value => crypto.createHash('sha256').update(value).digest('hex');
const manifestBytes = await fs.readFile(manifestArg);
const manifest = JSON.parse(manifestBytes);
if (!process.env.PLAYWRIGHT_MODULE) throw new Error('Supply an existing Playwright installation; nothing is installed.');
const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE).href);
await fs.mkdir(output, {recursive: true});

let server;
let origin = 'https://cric.studio';
if (mode !== 'hosted') {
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
  mode:mode === 'hosted' ? 'PUBLIC_HOSTED_SMOKE' : mode === 'probe' ? 'INITIAL_FOCUS_COUNTEREXAMPLE' : 'LOCAL_ISOLATED_BROWSER',
  manifestSHA256:sha(manifestBytes), excerptSHA256:manifest.files['estratto-fluidi.pdf'],
  scope:'Native per-page enlargement links, reader keyboard focus and flow layout. Fresh isolated Chromium, no account or contact. PDF request and bytes are checked; the PDF reader opening at a fragment is not visually certified.',
  zoomScope:'The 720x500 CSS viewport with scale factor 2 emulates the reflow area of a 1440x1000 display at 200%; it is not an operating-system browser-zoom test.',
  checks:[], errors:[], externalRequests:[], screenshots:[]
};
const check = async (label, action) => {
  try { report.checks.push({label,status:'PASS',evidence:await action()}); }
  catch (error) { report.checks.push({label,status:'FAIL',message:error.message}); }
};
const browser = await chromium.launch({headless:true});
report.browserVersion = browser.version();
const contexts = [];
const freshPage = async options => {
  const context = await browser.newContext({locale:'it-IT',...options});
  contexts.push(context);
  await context.route('**/*', route => {
    const url = new URL(route.request().url());
    if (url.origin === origin) return route.continue();
    report.externalRequests.push(url.origin + url.pathname);
    return route.abort();
  });
  const page = await context.newPage();
  page.on('pageerror', error => report.errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') report.errors.push(message.text()); });
  return {context,page};
};
const exact = async (response, file) => {
  assert.equal(response.status(), 200);
  assert.equal(sha(await response.body()), manifest.files[file]);
  return {file,status:200,sha256:manifest.files[file]};
};
const activeLink = page => page.locator('[data-book-page]:not([hidden]) [data-book-enlarge]');
const settle = async page => {
  await page.waitForFunction(() => {
    const img = document.querySelector('[data-book-page]:not([hidden]) img');
    return img?.complete && img.naturalWidth === 738 && img.naturalHeight === 1080;
  });
  await page.locator('[data-book-page]:not([hidden]) img').evaluate(img => img.decode());
  await page.locator('[data-book-viewer]').evaluate(el => Promise.all(el.getAnimations({subtree:true}).map(a => a.finished.catch(() => {}))));
};
const geometry = async page => page.evaluate(() => {
  const figure = document.querySelector('[data-book-page]:not([hidden])');
  const image = figure.querySelector('img').getBoundingClientRect();
  const caption = figure.querySelector('figcaption').getBoundingClientRect();
  const link = figure.querySelector('[data-book-enlarge]').getBoundingClientRect();
  const summary = figure.querySelector('.reader-page-summary').getBoundingClientRect();
  const note = figure.querySelector('.reader-pdf-note').getBoundingClientRect();
  const controls = document.querySelector('[data-book-controls]').getBoundingClientRect();
  return {documentWidth:document.documentElement.scrollWidth, viewport:innerWidth,
    imageLeft:image.left,imageRight:image.right,imageBottom:image.bottom,
    captionTop:caption.top,captionBottom:caption.bottom,
    linkLeft:link.left,linkRight:link.right,linkTop:link.top,linkBottom:link.bottom,linkHeight:link.height,
    summaryBottom:summary.bottom,noteTop:note.top,
    controlsTop:controls.top};
});
const assertGeometry = g => {
  assert.ok(g.documentWidth <= g.viewport + 1, JSON.stringify(g));
  assert.ok(g.imageLeft >= -1 && g.imageRight <= g.viewport + 1, JSON.stringify(g));
  assert.ok(g.linkLeft >= -1 && g.linkRight <= g.viewport + 1 && g.linkHeight >= 44, JSON.stringify(g));
  assert.ok(g.captionTop >= g.imageBottom - 1 && g.controlsTop >= g.captionBottom, JSON.stringify(g));
  // The shared focus ring is 3px thick and offset by 5px.
  assert.ok(g.linkTop - g.summaryBottom >= 8 && g.noteTop - g.linkBottom >= 8, JSON.stringify(g));
};
const screenshot = async (page, name) => {
  await page.locator('[data-book-viewer]').screenshot({path:path.join(output,name)});
  report.screenshots.push({name,sha256:sha(await fs.readFile(path.join(output,name))),visuallyReviewed:false});
};

try {
  if (mode === 'probe') {
    const {page} = await freshPage({viewport:{width:390,height:900}});
    await exact(await page.goto(origin+'/', {waitUntil:'networkidle'}), 'index.html');
    await page.locator('[data-book-open]').click();
    await settle(page);
    await activeLink(page).focus();
    await page.keyboard.press('ArrowRight');
    await settle(page);
    const observation = await page.evaluate(() => ({
      activeTag:document.activeElement?.tagName,
      activeHref:document.activeElement?.getAttribute('href'),
      focusedVisibleLink:document.activeElement === document.querySelector('[data-book-page]:not([hidden]) [data-book-enlarge]'),
      status:document.querySelector('[data-book-status]').textContent
    }));
    report.observation = observation;
    await check('New-link focus survives page change in the initial candidate', async () => {
      assert.equal(observation.focusedVisibleLink,true,JSON.stringify(observation));
      return observation;
    });
  } else {
    const views = mode === 'hosted' ? [{name:'390',width:390,height:900}] : [
      {name:'1440',width:1440,height:1000},
      {name:'390',width:390,height:900},
      {name:'320',width:320,height:900},
      {name:'200-percent-reflow',width:720,height:500,deviceScaleFactor:2}
    ];
    for (const view of views) {
      const {context,page} = await freshPage({viewport:{width:view.width,height:view.height},deviceScaleFactor:view.deviceScaleFactor || 1});
      await check(`Three native page links, layout and focus at ${view.name}`, async () => {
        await exact(await page.goto(origin+'/', {waitUntil:'networkidle'}), 'index.html');
        await page.locator('[data-book-open]').click();
        await settle(page);
        const evidence = [];
        for (let i=0;i<3;i++) {
          if (i) await page.keyboard.press('ArrowRight');
          await settle(page);
          const link = activeLink(page);
          assert.equal(await link.getAttribute('href'),`/estratto-fluidi.pdf#page=${i+1}`);
          assert.equal(await link.innerText(),`Ingrandisci pagina ${72+i} (PDF)`);
          assert.equal(await link.evaluate(el=>el.tagName),'A');
          assert.equal(await link.getAttribute('target'),null);
          if (i) assert.equal(await link.evaluate(el=>document.activeElement===el),true);
          await link.focus();
          assert.equal(await link.evaluate(el=>document.activeElement===el),true);
          const g = await geometry(page); assertGeometry(g);
          evidence.push({printedPage:72+i,href:await link.getAttribute('href'),geometry:g});
          if (i===1 || (view.name==='1440' && i===2)) await screenshot(page,`reader-${view.name}-page-${72+i}.png`);
        }
        await page.keyboard.press('ArrowRight');
        assert.equal(await activeLink(page).evaluate(el=>document.activeElement===el),true);
        await page.keyboard.press('ArrowLeft');
        assert.match(await activeLink(page).innerText(),/pagina 73/);
        assert.equal(await activeLink(page).evaluate(el=>document.activeElement===el),true);
        await page.keyboard.press('Tab');
        assert.equal(await page.evaluate(()=>document.activeElement?.hasAttribute('data-book-prev')),true);
        await page.locator('[data-book-next]').focus();
        await page.keyboard.press('Enter');
        assert.equal(await page.evaluate(()=>document.activeElement?.hasAttribute('data-book-prev')),true);
        await page.locator('[data-book-close]').click();
        assert.equal(await page.evaluate(()=>document.activeElement?.hasAttribute('data-book-open')),true);
        return evidence;
      });
      if (view.name === '390') {
        await check('Native Enter follows the selected PDF link and returns the three-page excerpt', async () => {
          await page.locator('[data-book-open]').click();
          await settle(page);
          await activeLink(page).focus();
          await page.keyboard.press('ArrowRight');
          const pdfResponse = page.waitForResponse(response => new URL(response.url()).pathname === '/estratto-fluidi.pdf');
          await page.keyboard.press('Enter');
          const response = await pdfResponse;
          assert.equal(response.status(),200);
          const proof = await exact(await context.request.get(origin+'/estratto-fluidi.pdf'), 'estratto-fluidi.pdf');
          return {...proof,requestedByKeyboard:true,selectedHref:'/estratto-fluidi.pdf#page=2',pdfViewerFragmentVisuallyVerified:false};
        });
      }
      await context.close();
    }
    if (mode === 'local') {
      await check('Reduced motion preserves the active page link and suppresses reader transitions', async () => {
        const {page,context} = await freshPage({viewport:{width:390,height:900},reducedMotion:'reduce'});
        await page.goto(origin+'/',{waitUntil:'networkidle'});
        await page.locator('[data-book-open]').click();
        await settle(page);
        await activeLink(page).focus();
        await page.keyboard.press('ArrowRight');
        await settle(page);
        const result = await page.evaluate(() => ({
          pageAnimation:getComputedStyle(document.querySelector('[data-book-page]:not([hidden])')).animationName,
          coverTransition:getComputedStyle(document.querySelector('[data-book-open]')).transitionDuration,
          focusedVisibleLink:document.activeElement===document.querySelector('[data-book-page]:not([hidden]) [data-book-enlarge]')
        }));
        assert.equal(result.pageAnimation,'none');assert.equal(result.coverTransition,'0s');assert.equal(result.focusedVisibleLink,true);
        await context.close();return result;
      });
      await check('Without JavaScript all three native enlargement links and pages remain available', async () => {
        const {page,context}=await freshPage({viewport:{width:320,height:900},javaScriptEnabled:false});
        await page.goto(origin+'/',{waitUntil:'networkidle'});
        const links=page.locator('[data-book-enlarge]');assert.equal(await links.count(),3);
        const evidence=[];
        for(let i=0;i<3;i++){
          assert.equal(await links.nth(i).isVisible(),true);
          assert.equal(await links.nth(i).getAttribute('href'),`/estratto-fluidi.pdf#page=${i+1}`);
          evidence.push(await links.nth(i).innerText());
        }
        const size=await page.evaluate(()=>({scroll:document.documentElement.scrollWidth,viewport:innerWidth}));
        assert.ok(size.scroll<=size.viewport+1);
        await context.close();return {links:evidence,...size};
      });
    }
    await check('No page errors or outside requests', async () => {
      assert.deepEqual(report.errors,[]);assert.deepEqual(report.externalRequests,[]);
      return {errors:0,externalRequests:0};
    });
  }
} finally {
  await browser.close();
  if(server) await new Promise(resolve=>server.close(resolve));
  report.finishedAt=new Date().toISOString();
  report.passed=report.checks.filter(row=>row.status==='PASS').length;
  report.failed=report.checks.filter(row=>row.status==='FAIL').length;
  await fs.writeFile(path.join(output,'report.json'),JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({passed:report.passed,failed:report.failed,failures:report.checks.filter(row=>row.status==='FAIL'),output}));
}
process.exitCode=report.failed?1:0;
