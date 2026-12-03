import assert from 'node:assert/strict';
import {readFile, writeFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import path from 'node:path';

const [app, base, expected, provider, out] = process.argv.slice(2);
const url = new URL(base);
assert.match(base,/^https:\/\/officina-di-fisica-[a-z0-9]+-andreas-projects-6d4e9791\.vercel\.app$/);
assert.match(expected,/^[a-f0-9]{40}$/);
const cookies = JSON.parse(await readFile(provider,'utf8'));
assert.deepEqual(cookies.origins,[]);
assert.equal(cookies.cookies.length,1);
assert.equal(cookies.cookies[0].name,'_vercel_jwt');
assert.equal(cookies.cookies[0].domain.replace(/^\./,''),url.hostname);
const drivers=createRequire(path.join(path.resolve(app),'package.json'))('playwright');
const report={expected,base,startedUTC:new Date().toISOString(),status:'FAIL',browsers:[]};
async function pin(context) {
  const response=await context.request.get(base+'/api/health',{maxRedirects:0});
  assert.equal(response.status(),200);
  assert.equal((await response.json()).commit, expected);
}
async function reachFormula(page) {
  const formula=page.locator('main .math[tabindex="0"]').first();
  await formula.waitFor();
  assert.ok(await formula.locator('math').count());
  await page.locator('main').focus();
  let tabs=0;
  while (tabs<55 && !await formula.evaluate(el=>document.activeElement===el)) {
    await page.keyboard.press('Tab');
    tabs++;
  }
  assert.ok(await formula.evaluate(el=>document.activeElement===el));
  for (let i=0;i<8;i++) await page.keyboard.press('ArrowRight');
  const metrics=await formula.evaluate(el=>({offset:el.scrollLeft,maximum:el.scrollWidth-el.clientWidth,outline:getComputedStyle(el).outlineStyle}));
  assert.ok(metrics.maximum>1 && metrics.offset>=metrics.maximum-1);
  assert.equal(metrics.outline,'solid');
  for (let i=0;i<8;i++) await page.keyboard.press('ArrowLeft');
  assert.ok(await formula.evaluate(el=>el.scrollLeft<=1));
  return {tabs,...metrics,returnedToStart:true};
}
try {
  for (const name of ['webkit','firefox','chromium']) {
    const browser=await drivers[name].launch();
    try {
      const context=await browser.newContext({storageState:cookies,viewport:{width:320,height:820},reducedMotion:'reduce'});
      await pin(context);
      const state=await (await context.request.get(base+'/api/state')).json();
      assert.equal(state.user,null);
      assert.equal(state.mode,'verifica');
      const page=await context.newPage();
      page.setDefaultTimeout(20000);
      for (const entry of ['/','/index.html']) {
        await page.goto(base+entry+'#corso/C2/lezioni');
        await page.getByRole('link',{name:'Leggi un’anteprima',exact:true}).press('Enter');
        await page.locator('main .math .katex').first().waitFor();
        const at320=await reachFormula(page);
        await page.setViewportSize({width:390,height:820});
        const at390=await reachFormula(page);
        await page.setViewportSize({width:1280,height:850});
        await page.waitForFunction(()=>document.querySelectorAll('main .math[tabindex="0"]').length===0);
        report.browsers.push({name,version:browser.version(),entry,at320,at390,extraDesktopTabStops:0});
        await page.setViewportSize({width:320,height:820});
      }
      await pin(context);
    } finally {await browser.close();}
  }
  report.status='PASS';
} catch(e) {report.error=e?.name==='TimeoutError'?'Timeout durante il percorso da tastiera':String(e.message).split('\n')[0];process.exitCode=1;}
report.finishedUTC=new Date().toISOString();
await writeFile(out,JSON.stringify(report,null,2)+'\n');
console.log(report.status,report.browsers.length);
