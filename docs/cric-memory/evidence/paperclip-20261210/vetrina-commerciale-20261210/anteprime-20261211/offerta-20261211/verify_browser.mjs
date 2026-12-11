import { chromium } from '/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/deps/node_modules/playwright/index.mjs';
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';

const root = '/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211/offer-20261211';
const output = path.join(root, 'browser');
const origin = 'http://127.0.0.1:3184';
await fs.mkdir(output, { recursive: true });
const manifest = JSON.parse(await fs.readFile(path.join(root, 'manifest.json'), 'utf8'));
const report = { startedAt: new Date().toISOString(), timezone: 'Europe/Rome', canonicalOrigin: manifest.canonicalOrigin,
  baseSourceCommit: manifest.baseSourceCommit, manifestSHA256: crypto.createHash('sha256').update(await fs.readFile(path.join(root, 'manifest.json'))).digest('hex'),
  scope: 'Fresh isolated Chromium; local static candidate; four viewport sizes; actual navigation, sample solutions, original book, scroll reveal, reduced motion and no JavaScript. No account, external contact, payment or hosted-browser claim.',
  checks: [], screenshots: [], errors: [], externalRequests: [] };
const browser = await chromium.launch({ headless: true });
report.browserVersion = browser.version();
const digest = data => crypto.createHash('sha256').update(data).digest('hex');
const check = async (label, run) => {
  try { const evidence = await run(); report.checks.push({ label, status: 'PASS', evidence }); }
  catch (error) { report.checks.push({ label, status: 'FAIL', message: error.message }); }
};
const contextFor = async (viewport, extra = {}) => {
  const context = await browser.newContext({ viewport, locale: 'it-IT', ...extra });
  await context.route('**/*', route => {
    const url = new URL(route.request().url());
    if (url.origin === origin || url.protocol === 'data:') return route.continue();
    report.externalRequests.push(url.origin + url.pathname);
    return route.abort();
  });
  const page = await context.newPage();
  page.on('pageerror', error => report.errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') report.errors.push(message.text()); });
  return { context, page };
};
const noOverflow = async page => {
  const dimensions = await page.evaluate(() => ({ viewport: window.innerWidth, document: document.documentElement.scrollWidth, body: document.body.scrollWidth }));
  assert.ok(dimensions.document <= dimensions.viewport + 1 && dimensions.body <= dimensions.viewport + 1, JSON.stringify(dimensions));
  return dimensions;
};
const open = async (page, route) => {
  const response = await page.goto(origin + route, { waitUntil: 'networkidle' });
  assert.equal(response.status(), 200);
  const file = route === '/' ? 'index.html' : route.replace(/^\//, '') + 'index.html';
  assert.equal(digest(await response.body()), manifest.files[file], file);
  await page.evaluate(() => document.fonts.ready);
  return { route, status: response.status(), sha256: manifest.files[file] };
};
const reveal = async (page, selector) => {
  await page.locator(selector).scrollIntoViewIfNeeded();
  await page.waitForFunction(selector => getComputedStyle(document.querySelector(selector)).opacity === '1', selector);
};
const screenshot = async (page, name, selector = null) => {
  const filename = path.join(output, name + '.png');
  if (selector) await page.locator(selector).screenshot({ path: filename });
  else await page.screenshot({ path: filename });
  report.screenshots.push({ name: name + '.png', sha256: digest(await fs.readFile(filename)), visuallyReviewed: false });
};

try {
  for (const viewport of [{ width: 1440, height: 1000 }, { width: 768, height: 1024 }, { width: 390, height: 844 }, { width: 320, height: 720 }]) {
    const { context, page } = await contextFor(viewport);
    const prefix = String(viewport.width);
    await check(prefix + ' home HTTP/hash/heading', async () => {
      const evidence = await open(page, '/');
      assert.equal(await page.locator('h1').count(), 1);
      assert.match(await page.locator('h1').innerText(), /Fisica per\s+Medicina/);
      return evidence;
    });
    await check(prefix + ' price and duration visible in first screen', async () => {
      const text = await page.locator('.hero-prices').innerText();
      assert.match(text, /39 € per corso/); assert.match(text, /55 €/);
      const box = await page.locator('.hero-prices').boundingBox();
      assert.ok(box.y + box.height <= viewport.height, JSON.stringify(box));
      return { text, bottom: box.y + box.height, viewportHeight: viewport.height };
    });
    await check(prefix + ' home no horizontal overflow or spoken media', async () => {
      assert.equal(await page.locator('video,audio').count(), 0);
      return noOverflow(page);
    });
    await screenshot(page, 'hero-' + prefix);
    await check(prefix + ' six specific course destinations and offers', async () => {
      await reveal(page, '#programma .section-heading');
      for (let n = 1; n <= 6; n++) {
        const card = page.locator('#c' + n);
        await reveal(page, '#c' + n);
        assert.equal(await card.locator('.btn').getAttribute('href'), '/prove/c' + n + '/');
        assert.equal((await card.locator('.price').innerText()).replace(/\s/g, ''), (n === 6 ? '55' : '39') + '€');
        assert.match(await card.locator('.offer-duration').innerText(), n === 6 ? /6 incontri da 90 minuti · 9 ore/ : /4 incontri da 90 minuti · 6 ore/);
      }
      return noOverflow(page);
    });
    if (viewport.width === 1440) await screenshot(page, 'courses-desktop', '.course-grid');
    if (viewport.width === 390) await screenshot(page, 'course-mobile', '#c1');
    if ([1440,390].includes(viewport.width)) {
      await check(prefix + ' original book and boundary focus', async () => {
        await reveal(page, '#libro');
        await page.locator('[data-book-open]').click();
        await page.locator('[data-book-next]').click();
        await page.keyboard.press('ArrowRight');
        assert.match(await page.locator('[data-book-status]').innerText(), /Pagina 74/);
        assert.equal(await page.evaluate(() => document.activeElement?.hasAttribute('data-book-prev')), true);
        await page.waitForFunction(() => {
          const image = document.querySelector('[data-book-page]:not([hidden]) img');
          return image?.complete && image.naturalWidth > 0;
        });
        await page.locator('[data-book-page]:not([hidden]) img').evaluate(async image => { await image.decode(); });
        await page.waitForFunction(() => getComputedStyle(document.querySelector('.reader-cover')).opacity === '0');
        await page.locator('[data-book-viewer]').evaluate(element => Promise.all(element.getAnimations({subtree:true}).map(animation => animation.finished.catch(() => {}))));
        if (viewport.width === 390) await screenshot(page, 'book-mobile', '[data-book-viewer]');
        await page.keyboard.press('ArrowLeft');
        assert.match(await page.locator('[data-book-status]').innerText(), /Pagina 73/);
        await page.locator('[data-book-close]').click();
        assert.equal(await page.evaluate(() => document.activeElement?.hasAttribute('data-book-open')), true);
        return { page74ImageDecoded: true, keyboardBoundaryFocus: true };
      });
    }
    await check(prefix + ' book destinations explicit', async () => {
      await reveal(page, '.book-links');
      assert.equal(await page.locator('.book-link-list li').count(), 3);
      const refs = await page.locator('.book-link-list a').evaluateAll(anchors => anchors.map(a => ({ href: a.getAttribute('href'), text: a.innerText })));
      assert.equal(refs.filter(a => a.href.startsWith('/estratto-fluidi.pdf#page=')).length, 3);
      assert.equal(refs.filter(a => a.href.startsWith('https://pressbooks.bccampus.ca/') && /inglese/.test(a.text)).length, 3);
      return refs;
    });
    if ([1440,320].includes(viewport.width)) {
      for (let n = 1; n <= 6; n++) {
        await check(prefix + ' C' + n + ' sample route and complete explanation', async () => {
          const evidence = await open(page, '/prove/c' + n + '/');
          await page.locator('.sample-answer summary').click();
          assert.equal(await page.locator('.sample-answer[open] .solution-steps li').count(), 4);
          assert.match(await page.locator('.trial-aside').innerText(), n === 6 ? /55 €/ : /39 €/);
          await noOverflow(page);
          if (viewport.width === 1440 && n === 3) await screenshot(page, 'sample-c3-desktop', '.trial-layout');
          if (viewport.width === 320 && n === 4) await screenshot(page, 'sample-c4-mobile', '.trial-question');
          return evidence;
        });
      }
      await check(prefix + ' materials route, sample scope and public sources', async () => {
        const evidence = await open(page, '/materiali/');
        assert.equal(await page.locator('.source-list a').count(), 3);
        assert.match(await page.locator('main').innerText(), /il notebook completo non è navigabile qui/);
        await noOverflow(page);
        if (viewport.width === 320) await screenshot(page, 'materials-mobile');
        return evidence;
      });
      await check(prefix + ' diary four dated demonstrations', async () => {
        const evidence = await open(page, '/diario/');
        assert.match(await page.locator('.diary-hero').innerText(), /dati inventati/);
        await reveal(page, '#esempio');
        assert.equal(await page.locator('.timeline li').count(), 4);
        assert.match(await page.locator('#dimostrazione').innerText(), /36 − 14 = 22 mL\/s/);
        await noOverflow(page);
        if (viewport.width === 1440) await screenshot(page, 'diary-desktop', '.timeline');
        return evidence;
      });
    }
    await context.close();
  }
  {
    const { context, page } = await contextFor({ width:1440, height:1000 });
    await check('focus reveals the nested section and every reveal ancestor', async () => {
      await open(page, '/');
      const link = page.locator('.book-links a').first();
      await link.evaluate(element => element.focus({preventScroll:true}));
      const ancestors = await link.evaluate(element => {
        const result=[];
        let current=element.closest('[data-reveal]');
        while(current){result.push({id:current.id,classes:current.className,revealed:current.classList.contains('is-revealed')});current=current.parentElement?.closest('[data-reveal]');}
        return result;
      });
      assert.equal(ancestors.length,2);
      assert.ok(ancestors.every(ancestor => ancestor.revealed));
      return ancestors;
    });
    await context.close();
  }
  {
    const { context, page } = await contextFor({ width:390, height:844 }, { reducedMotion:'reduce' });
    await check('reduced motion initial and book', async () => {
      await open(page, '/');
      assert.equal(await page.locator('.reveal-pending').count(), 0);
      await page.locator('[data-book-open]').click();
      const style = await page.locator('.reader-cover').evaluate(element => ({ transition:getComputedStyle(element).transitionDuration, animation:getComputedStyle(element).animationName }));
      assert.equal(style.transition, '0s');
      assert.equal(style.animation, 'none');
      return style;
    });
    await context.close();
  }
  {
    const { context, page } = await contextFor({ width:390, height:844 });
    await check('reduced motion changed during visit reveals remaining content', async () => {
      await open(page, '/');
      assert.ok(await page.locator('.reveal-pending:not(.is-revealed)').count() > 0);
      await page.emulateMedia({ reducedMotion:'reduce' });
      await page.waitForFunction(() => document.querySelectorAll('.reveal-pending').length === 0);
      return { pendingAfterPreferenceChange:0 };
    });
    await context.close();
  }
  {
    const { context, page } = await contextFor({ width:320, height:720 }, { javaScriptEnabled:false });
    await check('without JavaScript home content and original pages visible', async () => {
      await open(page, '/');
      assert.equal(await page.locator('.reveal-pending').count(), 0);
      assert.equal(await page.locator('[data-book-page]:visible').count(), 3);
      assert.equal(await page.locator('[data-book-open]:visible').count(), 0);
      assert.equal(await page.locator('.course-card').count(), 6);
      return noOverflow(page);
    });
    await check('without JavaScript native sample explanation opens', async () => {
      await open(page, '/prove/c3/');
      await page.locator('.sample-answer summary').click();
      assert.equal(await page.locator('.sample-answer[open] .solution-steps li').count(), 4);
      return noOverflow(page);
    });
    await context.close();
  }
  await check('original three-page PDF and no full manual route', async () => {
    const { context } = await contextFor({ width:1440, height:1000 });
    const pdf = await context.request.get(origin + '/estratto-fluidi.pdf');
    assert.equal(pdf.status(), 200); assert.equal(digest(await pdf.body()), manifest.files['estratto-fluidi.pdf']);
    const absent = await context.request.get(origin + '/fisica-per-medicina.pdf');
    assert.equal(absent.status(), 404);
    await context.close();
    return { excerpt:200, fullManual:404, excerptSHA256:manifest.files['estratto-fluidi.pdf'] };
  });
  await check('no page errors or external account/contact requests', async () => {
    assert.deepEqual(report.errors, []); assert.deepEqual(report.externalRequests, []);
    return { errors:0, externalRequests:0 };
  });
} finally {
  await browser.close();
  report.finishedAt = new Date().toISOString();
  report.passed = report.checks.filter(c => c.status === 'PASS').length;
  report.failed = report.checks.filter(c => c.status === 'FAIL').length;
  await fs.writeFile(path.join(output, 'report.json'), JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({ passed:report.passed, failed:report.failed, failures:report.checks.filter(c=>c.status==='FAIL'), screenshots:report.screenshots.length, output }));
}
process.exitCode = report.failed ? 1 : 0;
