import { createRequire } from 'node:module';
import fs from 'node:fs/promises';
import path from 'node:path';
import http from 'node:http';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';

const require = createRequire((process.env.CRIC_PLAYWRIGHT_MODULES || process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES) + '/');
const { chromium, firefox, webkit } = require('playwright');
const root = path.resolve(process.argv[2]);
const out = path.resolve(process.argv[3]);
await fs.mkdir(out, { recursive: true });
const mime = { '.html':'text/html; charset=utf-8','.css':'text/css','.js':'application/javascript','.png':'image/png','.webp':'image/webp','.svg':'image/svg+xml','.woff2':'font/woff2','.pdf':'application/pdf' };
const server = http.createServer(async (req, res) => {
  try {
    let url = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
    if(url.endsWith('/')) url += 'index.html';
    const file = path.resolve(root, '.' + url);
    if (!file.startsWith(root + '/')) throw new Error('Invalid path');
    const data = await fs.readFile(file);
    res.writeHead(200, {'Content-Type':mime[path.extname(file)] || 'application/octet-stream'});res.end(data);
  } catch {res.writeHead(404);res.end('Not found');}
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const origin = 'http://127.0.0.1:' + server.address().port;
const digest = data => crypto.createHash('sha256').update(data).digest('hex');
const report = {startedAt:new Date().toISOString(), timezone:'Europe/Rome', sourceSHA256:digest(await fs.readFile(path.join(root,'diario/index.html'))), checks:[], errors:[], screenshots:[], notChecked:['Physical devices','Assistive technologies used by a person','Learning outcomes','Personal notebook persistence'], scope:'Local static public demonstration; synthetic examples; no account or external request.'};
async function check(label, run) {try {report.checks.push({label,status:'PASS',evidence:await run()});}catch(e){report.checks.push({label,status:'FAIL',message:e.message});}}
try {
  for (const [name, engine, widths] of [['chromium',chromium,[1440,768,390,320]],['webkit',webkit,[1440,320]],['firefox',firefox,[1440,320]]]) {
    let browser;
    try {browser=await engine.launch({headless:true});}catch(e){report.checks.push({label:name+' available',status:'NOT_RUN',message:e.message.split('\n')[0]});continue;}
    report[name+'Version']=browser.version();
    for (const width of widths) {
      const context=await browser.newContext({viewport:{width,height:1000},locale:'it-IT',reducedMotion:'reduce'});
      const page=await context.newPage();
      page.on('pageerror',e=>report.errors.push({engine:name,width,message:e.message}));
      await context.route('**/*',route=>{const r=route.request();const u=new URL(r.url());if(u.origin!==origin||!['GET','HEAD'].includes(r.method())){report.errors.push({request:u.pathname,method:r.method()});return route.abort();}return route.continue();});
      await page.goto(origin+'/diario/',{waitUntil:'networkidle'});await page.evaluate(()=>document.fonts.ready);
      await page.locator('#diario-esempio').scrollIntoViewIfNeeded();
      await check(name+' '+width+' readable chronological evidence',async()=>{
        const content=await page.locator('main').innerText();
        assert.match(content,/dati inventati/i);assert.match(content,/Nessun aiuto registrato/);assert.doesNotMatch(content,/In autonomia|Hai risolto da solo/);
        const dates=await page.locator('.timeline time').evaluateAll(nodes=>nodes.map(n=>n.getAttribute('datetime')));
        assert.deepEqual(dates,['2026-12-02','2026-12-04','2026-12-06','2026-12-09']);assert.equal((Date.parse(dates[3])-Date.parse(dates[2]))/86400000,3);
        assert.match(content,/non dimostra, da solo/);assert.match(content,/aiuti esterni/);
        const dimensions=await page.evaluate(()=>({viewport:innerWidth,document:document.documentElement.scrollWidth,body:document.body.scrollWidth}));
        assert.ok(dimensions.document<=width+1&&dimensions.body<=width+1,JSON.stringify(dimensions));
        const boxes=await page.locator('.diary-demo h4,.diary-demo p').evaluateAll(nodes=>nodes.map(n=>({text:n.textContent,overflow:n.scrollWidth>n.clientWidth+1})));
        assert.ok(boxes.every(b=>!b.overflow),'Text exceeds its container');return {dates,dimensions,paragraphs:boxes.length};
      });
      await check(name+' '+width+' relevant destination and return',async()=>{
        const link=page.getByRole('link',{name:'Prova la differenza di pressione →'});await link.focus();await Promise.all([page.waitForURL('**/prove/c2/'),page.keyboard.press('Enter')]);
        assert.equal(new URL(page.url()).pathname,'/prove/c2/');
        await page.locator('.sample-answer summary').click();assert.ok(await page.locator('.sample-answer[open]').isVisible());
        await page.goto(origin+'/diario/');await Promise.all([page.waitForURL('**/#c2'),page.getByRole('link',{name:'Vedi C2, durata e costo →'}).click()]);
        assert.equal(new URL(page.url()).hash,'#c2');assert.match(await page.locator('#c2').innerText(),/39 €/);return {sample:'/prove/c2/',return:'/#c2'};
      });
      if(name==='chromium'&&[1440,390,320].includes(width)) {
        await page.goto(origin+'/diario/');await page.evaluate(()=>document.fonts.ready);await page.locator('#diario-esempio').scrollIntoViewIfNeeded();
        const filename='figure-'+width+'.png';await page.locator('#diario-esempio').screenshot({path:path.join(out,filename)});
        report.screenshots.push({file:filename,sha256:digest(await fs.readFile(path.join(out,filename))),box:await page.locator('#diario-esempio').boundingBox()});
      }
      await context.close();
    }
    if(name==='chromium') {
      for(const width of [320,1440]) {
        const context=await browser.newContext({viewport:{width,height:900},javaScriptEnabled:false});const page=await context.newPage();await page.goto(origin+'/diario/');
        await check('no JavaScript '+width,async()=>{assert.equal(await page.locator('.timeline li').count(),4);assert.ok(await page.locator('.demo-boundary').isVisible());assert.match(await page.locator('#dimostrazione').innerText(),/36 − 14 = 22 mL\/s/);return {visible:true,calculation:36-840/60};});await context.close();
      }
    }
    await browser.close();
  }
  await check('physical assumptions and independent arithmetic',async()=>{
    const html=await fs.readFile(path.join(root,'diario/index.html'),'utf8');for(const assumption of ['incomprimibile','regime stazionario','senza fughe'])assert.ok(html.includes(assumption));
    assert.equal(840/60,14);assert.equal(36-840/60,22);assert.equal(14+22,36);return {inlet_ml_s:36,outlet1_ml_s:14,outlet2_ml_s:22};
  });
  assert.ok(report.chromiumVersion, 'Chromium checks did not execute');
  assert.equal(report.errors.length,0,JSON.stringify(report.errors));
} catch(e) {report.errors.push({fatal:e.message});}
finally {report.finishedAt=new Date().toISOString();report.summary={passed:report.checks.filter(c=>c.status==='PASS').length,failed:report.checks.filter(c=>c.status==='FAIL').length,notRun:report.checks.filter(c=>c.status==='NOT_RUN').length};await fs.writeFile(path.join(out,'report.json'),JSON.stringify(report,null,2)+'\n');server.close();}
console.log(JSON.stringify({summary:report.summary,errors:report.errors,screenshots:report.screenshots}));
if(report.errors.length||report.summary.failed)process.exitCode=1;
