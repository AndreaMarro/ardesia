import { chromium } from '/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/deps/node_modules/playwright/index.mjs';
import fs from 'node:fs/promises';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
const root='/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211/offer-20261211';
const origin='http://127.0.0.1:3184';
const report={startedAt:new Date().toISOString(),timezone:'Europe/Rome',scope:'Targeted retry of the sole failed image decode wait plus heading accessible-name verification. Application bytes unchanged.',checks:[],requests:[],errors:[]};
const browser=await chromium.launch({headless:true});
const width=Number(process.argv[2]||1440);
const context=await browser.newContext({viewport:{width,height:width===390?844:1000},locale:'it-IT'});
report.viewport={width,height:width===390?844:1000};
await context.route('**/*',route=>new URL(route.request().url()).origin===origin?route.continue():route.abort());
const page=await context.newPage();
page.on('pageerror',error=>report.errors.push(error.message));
page.on('response',response=>{if(response.url().includes('/assets/estratto-'))report.requests.push({url:response.url(),status:response.status()});});
try{
  const response=await page.goto(origin+'/',{waitUntil:'networkidle'});
  assert.equal(response.status(),200);
  const manifest=JSON.parse(await fs.readFile(root+'/manifest.json','utf8'));
  report.manifestSHA256=crypto.createHash('sha256').update(await fs.readFile(root+'/manifest.json')).digest('hex');
  assert.equal(crypto.createHash('sha256').update(await response.body()).digest('hex'),manifest.files['index.html']);
  await page.locator('#libro').scrollIntoViewIfNeeded();
  await page.locator('[data-book-open]').click();
  for(let n=0;n<3;n++){
    if(n===1)await page.locator('[data-book-next]').click();
    if(n===2)await page.keyboard.press('ArrowRight');
    await page.waitForFunction(()=>{const img=document.querySelector('[data-book-page]:not([hidden]) img');return img?.complete&&img.naturalWidth>0;});
    const image=await page.locator('[data-book-page]:not([hidden]) img').evaluate(async img=>{await img.decode();return{src:new URL(img.src).pathname,width:img.naturalWidth,height:img.naturalHeight};});
    assert.match(await page.locator('[data-book-status]').innerText(),new RegExp('Pagina '+(72+n)));
    report.checks.push({page:72+n,status:'PASS',image});
  }
  assert.equal(await page.evaluate(()=>document.activeElement?.hasAttribute('data-book-prev')),true);
  await page.waitForFunction(()=>getComputedStyle(document.querySelector('.reader-cover')).opacity==='0');
  await page.locator('[data-book-viewer]').evaluate(element=>Promise.all(element.getAnimations({subtree:true}).map(animation=>animation.finished.catch(()=>{}))));
  const filename=root+'/browser/book-'+width+'-verified.png';
  await page.locator('[data-book-viewer]').screenshot({path:filename});
  report.screenshot={name:'book-'+width+'-verified.png',sha256:crypto.createHash('sha256').update(await fs.readFile(filename)).digest('hex'),visuallyReviewed:false};
  await page.keyboard.press('ArrowLeft');
  assert.match(await page.locator('[data-book-status]').innerText(),/Pagina 73/);
  await page.locator('[data-book-close]').click();
  assert.equal(await page.evaluate(()=>document.activeElement?.hasAttribute('data-book-open')),true);
  report.boundaryFocus='PASS';
  report.headings=[];
  for(const heading of await page.locator('h1,h2').all()){
    const name=(await heading.innerText()).replace(/\s+/g,' ').trim();
    assert.ok(await page.getByRole('heading',{name,exact:true}).count()>0,name);
    report.headings.push({name,accessibleNameMatches:true});
  }
  assert.deepEqual(report.errors,[]);
  report.status='PASS';
}catch(error){report.status='FAIL';report.failure=error.message;process.exitCode=1;}
finally{await browser.close();report.finishedAt=new Date().toISOString();await fs.writeFile(root+'/browser/book-recheck-'+width+'.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));}
