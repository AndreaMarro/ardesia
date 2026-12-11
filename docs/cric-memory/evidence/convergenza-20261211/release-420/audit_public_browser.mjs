import fs from 'node:fs';
import {createRequire} from 'node:module';
import path from 'node:path';
const require=createRequire(import.meta.url);
const {chromium}=require('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/deps/node_modules/playwright');
const OUT=path.dirname(new URL(import.meta.url).pathname);
const startedAt=new Date().toISOString();
const checks=[];const errors=[];const writes=[];
const expect=(name,ok,details)=>{checks.push({name,pass:!!ok,details});};
const expected=[
'https://openstax.org/books/college-physics-2e/pages/11-4-variation-of-pressure-with-depth-in-a-fluid',
'https://openstax.org/books/college-physics-2e/pages/11-6-gauge-pressure-absolute-pressure-and-pressure-measurement',
'https://openstax.org/books/college-physics-2e/pages/11-5-pascals-principle'];
let browser;
try{
 browser=await chromium.launch();
 for(const width of [1440,320]){
  const context=await browser.newContext({viewport:{width,height:900},reducedMotion:'reduce'});
  const page=await context.newPage();page.on('pageerror',e=>errors.push(String(e)));
  page.on('request',r=>{if(!['GET','HEAD'].includes(r.method()))writes.push({method:r.method(),url:r.url()});});
  const response=await page.goto('https://cric.studio/materiali/',{waitUntil:'networkidle'});
  const links=await page.locator('.source-list a').evaluateAll(xs=>xs.map(x=>({href:x.href,text:x.textContent.trim()})));
  expect('six-labelled-source-links-'+width,response.status()===200&&links.length===6&&links.every(x=>x.text)&&expected.every(x=>links.some(l=>l.href===x)),{status:response.status(),links});
  const dims=await page.evaluate(()=>({viewport:innerWidth,scroll:document.documentElement.scrollWidth}));
  expect('no-horizontal-overflow-'+width,dims.scroll<=dims.viewport,dims);
  await page.locator('.source-list a').first().focus();
  let focus=true;
  for(let i=1;i<6;i++){await page.keyboard.press('Tab');focus=focus&&await page.locator('.source-list a').nth(i).evaluate(el=>document.activeElement===el);}
  expect('six-links-keyboard-sequence-'+width,focus,{links:6});
  await page.screenshot({path:path.join(OUT,'public-materiali-'+width+'.png'),fullPage:true});
  await context.close();
 }
 const context=await browser.newContext({javaScriptEnabled:false,viewport:{width:320,height:900}});
 const page=await context.newPage();
 const response=await page.goto('https://cric.studio/materiali/',{waitUntil:'load'});
 expect('no-js-six-source-links',response.status()===200&&await page.locator('.source-list a').count()===6&&await page.locator('.source-list a').last().isVisible(),{status:response.status()});
 await context.close();
 expect('no-page-errors',errors.length===0,errors);expect('no-service-writes',writes.length===0,writes);
}catch(e){expect('execution',false,String(e));}
finally{
 if(browser)await browser.close();
 const report={schema:'cric.public-materials-focused-browser/v1',startedAt,finishedAt:new Date().toISOString(),timestamps:'UTC; user timezone Europe/Rome',sourceMerge:'8f51c8ec3e029f6947c2b43ec51c1e7bbc09da60',deploymentId:'dpl_91R7EcqsKVUedpARkeeW4eBJX9NH',checks,status:checks.length===9&&checks.every(x=>x.pass)?'PASS':'FAIL',limitations:['External destinations were reviewed separately before merge; this pass verifies their public anchors, keyboard order, narrow layout and no-JavaScript availability.']};
 fs.writeFileSync(path.join(OUT,'public-browser-audit.json'),JSON.stringify(report,null,2)+'\n');
 console.log(JSON.stringify({status:report.status,checks:checks.length,passed:checks.filter(x=>x.pass).length}));
 if(report.status!=='PASS')process.exitCode=1;
}
