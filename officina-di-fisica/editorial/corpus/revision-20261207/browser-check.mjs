// Actual catalogue UI against a bounded localhost fixture. No Core writes.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { createServer } from 'node:http';
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const here=path.dirname(fileURLToPath(import.meta.url));
const app=path.resolve(here,'../../..'),root=path.join(app,'preview/corpus');
const require=createRequire(path.join(app,'package.json'));
const {chromium}=require('playwright');
const sha=raw=>createHash('sha256').update(raw).digest('hex');
const server=createServer(async(req,res)=>{
  try{
    const url=new URL(req.url,'http://localhost');let file;
    if(url.pathname.startsWith('/corpus-revisione/'))file=path.join(root,url.pathname.slice('/corpus-revisione/'.length)||'index.html');
    else if(url.pathname.startsWith('/vendor/'))file=path.join(app,'static',url.pathname);
    else{res.writeHead(404).end();return;}
    if(!file.startsWith(root+path.sep)&&!file.startsWith(path.join(app,'static/vendor')+path.sep))throw Error('Traversal');
    const data=await readFile(file);const type={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json','.svg':'image/svg+xml','.woff2':'font/woff2','.woff':'font/woff','.ttf':'font/ttf'}[path.extname(file)]||'application/octet-stream';
    res.writeHead(200,{'Content-Type':type});res.end(data);
  }catch{res.writeHead(404).end();}
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const url=`http://127.0.0.1:${server.address().port}/corpus-revisione/`;
const report={schemaVersion:'1.0.0',humanParticipants:0,scope:'Local catalogue UI, immutable editorial records, no Core writes or scientific approval',cases:[],pageErrors:[],httpFailures:[]};
let browser;
try{
  browser=await chromium.launch({...(process.env.ASTRA_CHROME?{executablePath:process.env.ASTRA_CHROME}:{}),headless:true,args:['--no-sandbox']});
  const context=await browser.newContext({reducedMotion:'reduce'}),page=await context.newPage();
  page.on('pageerror',error=>report.pageErrors.push(error.message));
  page.on('response',response=>{if(response.status()>=400)report.httpFailures.push({status:response.status(),url:response.url()});});
  const manifestRaw=await readFile(path.join(root,'catalog.json')),manifest=JSON.parse(manifestRaw);
  report.catalogSha256=sha(manifestRaw);
  const all=[];for(const spec of manifest.courses){const raw=await readFile(path.join(root,spec.path));assert.equal(sha(raw),spec.sha256);all.push(...JSON.parse(raw).records);}
  const formulas=[...new Set(all.flatMap(e=>[...(e.record.blocks||[]),...(e.record.promptBlocks||[])].filter(b=>b.type==='formula').map(b=>b.text)))];
  for(const width of [1440,768,320]){
    await page.setViewportSize({width,height:900});await page.goto(url+'?course=C6&origin=SUPPLEMENTAL');
    await page.locator('#detail h2').waitFor();await page.waitForFunction(()=>window.katex&&document.fonts.status==='loaded');
    assert.equal(await page.locator('#list button').count(),5);
    for(const id of ['C6-TR02','C6-TR03','C6-TR04','C6-TR05','C6-TR06']){
      await page.locator(`button[data-id="${id}"]`).click();await page.waitForFunction(key=>document.querySelector('#detail .metadata')?.textContent.includes(key),id);
      await page.locator('#detail details').first().locator('summary').click();
      await page.waitForFunction(()=>Array.from(document.querySelectorAll('#detail img')).every(img=>img.complete&&img.naturalWidth>0));
      assert.equal(await page.locator('.formula-error').count(),0,'formula error '+id);
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1),false,'document overflow '+width);
      assert.match(await page.locator('#detail').innerText(),/DRAFT/);
      assert.match(await page.locator('#detail .answer').innerText(),/Risposta prevista/);
      report.cases.push({width,id,solutionVisible:true,figures:await page.locator('#detail img').count(),documentOverflow:false});
    }
    if(width===320)await page.screenshot({path:path.join(here,'catalog-mobile.png'),fullPage:true});
  }
  await page.setViewportSize({width:1440,height:1000});
  for(const id of ['AR-u1-area-conversion-01','C1-Q001','C6-Q013','SIM-C5-L02-01','C1']){
    await page.goto(url+'?id='+id);await page.waitForFunction(key=>document.querySelector('#detail .metadata')?.textContent.includes(key),id);
    assert.equal(await page.locator('#error:visible').count(),0);report.cases.push({width:1440,id,deepLink:true});
    if(id==='C6-Q013')assert.match(await page.locator('#detail .notice').innerText(),/prima esposizione/);
  }
  await page.locator('#query').fill('identificatore-che-non-esiste');assert.match(await page.locator('#result-count').innerText(),/^0 materiali/);
  await page.locator('#query').fill('');await page.locator('#origin').selectOption('RECOVERED');
  assert.equal(Number((await page.locator('#result-count').innerText()).split(' materiali')[0].replace(/\D/g,'')),1350);
  report.filters={noResults:true,recovered:1350,all:manifest.records.length};
  report.formulas=await page.evaluate(values=>{
    const failures=[];for(const text of values){try{window.katex.renderToString(text,{displayMode:true,throwOnError:true,trust:false,strict:'warn'});}catch(error){failures.push({text,error:error.message});}}
    return {unique:values.length,failures};
  },formulas);
  await page.goto(url+'?course=C6&origin=SUPPLEMENTAL');await page.locator('#detail h2').waitFor();await page.locator('#detail details').first().locator('summary').click();
  await page.addScriptTag({path:require.resolve('axe-core/axe.min.js')});
  const axe=await page.evaluate(()=>window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}}));
  report.accessibility={scope:'One expanded C6 practice page, automated axe only',violations:axe.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target)}))};
  report.browser=await browser.version();
  report.status=report.pageErrors.length||report.httpFailures.length||report.formulas.failures.length||report.accessibility.violations.length?'FAIL':'PASS';
  await writeFile(path.join(here,'browser-verification.json'),JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({...report,cases:report.cases.length,formulas:{unique:report.formulas.unique,failures:report.formulas.failures.length}},null,2));
  assert.equal(report.status,'PASS');
}finally{await browser?.close();await new Promise(resolve=>server.close(resolve));}
