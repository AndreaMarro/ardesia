// Only the added voluntary-report journey; isolated browser and temporary SQLite store.
import {grantTestAccess} from './grant-test-access.mjs';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { mkdtemp, mkdir, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { once } from 'node:events';
import net from 'node:net';

const require = createRequire(import.meta.url);
let playwright;
try { playwright = require('playwright'); }
catch {
  const modulePath = process.env.CRIC_PLAYWRIGHT_MODULE || (process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES && path.join(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES,'playwright'));
  if (!modulePath) throw Error('Use an already installed Playwright module.');
  playwright = require(modulePath);
}
const root = fileURLToPath(new URL('../', import.meta.url));
const scratch = await mkdtemp(path.join(tmpdir(),'cric-external-report-browser-'));
const output = process.env.ASTRA_SHOTS || path.join(scratch,'evidence');
await mkdir(output,{recursive:true});
const socket = net.createServer(); socket.listen(0,'127.0.0.1'); await once(socket,'listening');
const port = socket.address().port; socket.close(); await once(socket,'close');
const origin = 'http://127.0.0.1:' + port;
const app = spawn('python3',['app.py','serve','--port',String(port)],{
  cwd:root,env:{...process.env,ASTRA_DATA:path.join(scratch,'data'),ASTRA_HOSTED:'0',PYTHONDONTWRITEBYTECODE:'1'},stdio:['ignore','pipe','pipe'],
});
let browser, page;
const results=[], errors=[], stderr=[];
app.stderr.on('data', chunk=>stderr.push(chunk.toString()));
const record = name => { results.push({name,status:'PASS'}); console.log('PASS',name); };
try {
  await Promise.race([once(app.stdout,'data'),new Promise((_,reject)=>setTimeout(()=>reject(Error('Server startup failed: '+stderr.join(''))),15000))]);
  browser=await playwright.chromium.launch({headless:true,...(process.env.ASTRA_CHROME ? {executablePath:process.env.ASTRA_CHROME}:{channel:'chrome'})});
  const context=await browser.newContext({viewport:{width:390,height:900}});
  page=await context.newPage();
  page.on('pageerror', e=>errors.push(e.message));
  page.on('dialog', async dialog=>{ errors.push('Unexpected dialog: '+dialog.message()); await dialog.dismiss(); });
  const api=async (route,data,expected=200)=>{
    let scope;
    if(data!==undefined) scope=(await (await context.request.get(origin+'/api/state')).json()).draftSession;
    const response=await context.request.fetch(origin+'/api'+route,{method:data===undefined?'GET':'POST',
      ...(data===undefined?{}:{data}),headers:{Origin:origin,'X-Astra-Request':'1',...(scope?{'X-Officina-Session':scope}:{})}});
    assert.equal(response.status(),expected,route+' '+await response.text());
    return response.json();
  };
  const openNotebook=async()=>{
    await page.goto(origin+'/studente.html#quaderno');
    await page.locator('[data-external-course]').waitFor();
    await page.locator('[data-external-course]').selectOption('C2');
    await page.locator('[data-external-form] select[name=skill] option[value="C2-L005"]').waitFor({state:'attached'});
    await page.locator('[data-external-form]').waitFor({state:'attached'});
  };
  await page.goto(origin+'/studente.html#microcorsi');
  await page.locator('[data-notebook-pilot]').first().waitFor();
  assert.equal(await page.locator('[data-notebook-pilot]').count(),6);
  const links=await page.locator('[data-notebook-pilot]').evaluateAll(nodes=>nodes.map(node=>({course:node.dataset.notebookPilot,url:node.href,rel:node.rel})));
  assert.equal(new Set(links.map(x=>x.url)).size,6);
  for(const item of links){
    assert.match(item.url,/^https:\/\/notebook\.google\.com\/notebook\/[a-f0-9-]+$/);
    assert.equal(item.rel,'noopener noreferrer');
  }
  await page.setViewportSize({width:320,height:900});
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'pilot catalog overflow');
  await page.screenshot({path:path.join(output,'catalog-pilot-links-320.png'),fullPage:true});
  record('Six real notebook links are visibly marked as pilot drafts; provider pages are not opened');
  await page.setViewportSize({width:390,height:900});
  await api('/demo',{});
  await grantTestAccess(context.request,origin,path.join(scratch,'data'),['C2']);
  await openNotebook();
  await page.getByText('Aggiungi una segnalazione volontaria',{exact:true}).click();
  const form=page.locator('[data-external-form]');
  await form.locator('[name=skill]').selectOption('C2-L005');
  await form.locator('[name=outcome]').selectOption('correct');
  assert.equal(await form.locator('[name=aided]').inputValue(),'unknown');
  await form.locator('[name=sourceUrl]').fill('https://notebooklm.google.com/notebook/synthetic?invite=removed#secret');
  await form.locator('[name=originalResponse]').fill('  9\n');
  const note='<img src=x onerror="window.__externalXss=1"> annotazione personale';
  await form.locator('[name=note]').fill(note);
  await form.locator('[name=confirmed]').check();
  await form.getByRole('button',{name:'Salva la segnalazione',exact:true}).click();
  const card=page.locator('[data-external-report]');
  await card.waitFor();
  assert.match(await card.textContent(),/Segnalazione personale · non verificata/);
  assert.match(await card.textContent(),/Aiuti dichiarati: Non ricordo/);
  assert.match(await card.textContent(),/non attesta correttezza, autonomia o padronanza/);
  assert.equal(await card.locator('img').count(),0);
  assert.equal(await page.evaluate(()=>window.__externalXss),undefined);
  assert.ok((await card.textContent()).includes(note));
  assert.equal(await card.getByRole('link',{name:'Apri la fonte'}).getAttribute('href'),'https://notebooklm.google.com/notebook/synthetic');
  assert.equal(await card.getByRole('link',{name:'Apri la fonte'}).getAttribute('rel'),'noopener noreferrer');
  const saved=(await api('/v1/courses/C2/external-reports')).items[0];
  assert.equal(saved.aided,null); assert.equal(saved.originalResponse,'  9\n');
  assert.equal(saved.evidence.verifiedCorrectness,null);
  for(const key of ['masteryEligible','transferEligible','delayedTransferEligible']) assert.equal(saved.evidence[key],false);
  assert.equal((await api('/v2/courses/C2/error-diary?page=1&minutes=5')).total,0);
  record('Voluntary form preserves unknown aids, escapes note, strips URL secrets and gives no native credit');
  for(const width of [390,320]){
    await page.setViewportSize({width,height:900});
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'report overflow at '+width);
    await page.screenshot({path:path.join(output,'external-report-'+width+'.png'),fullPage:true});
  }
  await openNotebook();
  await card.waitFor();
  assert.ok((await card.textContent()).includes(note));
  record('Declaration reopens after reload in the same authenticated notebook');
  await card.getByRole('button',{name:'Ritira la segnalazione',exact:true}).click();
  await page.getByText('Segnalazione ritirata. La risposta e l’annotazione sono state rimosse da questo registro.',{exact:true}).waitFor();
  assert.equal(await page.locator('[data-external-report]').count(),0);
  assert.equal((await api('/v1/courses/C2/external-reports')).total,0);
  const replay={confirmed:true};
  for(const key of ['schemaVersion','reportId','provider','sourceUrl','course','skill','occurredAt','outcome','aided','originalResponse','note']) replay[key]=saved[key];
  const receipt=await api('/v1/courses/C2/external-reports',replay);
  assert.equal(receipt.report.status,'withdrawn');
  assert.equal((await api('/v1/courses/C2/external-reports')).total,0);
  await page.screenshot({path:path.join(output,'external-report-withdrawn-320.png'),fullPage:true});
  record('Withdrawal disappears immediately and an idempotent replay cannot reactivate it');
  await api('/logout',{});
  // The API helper bypasses the UI's session-change broadcast; same-URL goto may be a no-op.
  await page.reload();
  await page.locator('#auth').waitFor();
  assert.equal(await page.locator('[data-external-report]').count(),0);
  await api('/v1/courses/C2/external-reports',undefined,401);
  record('Logout removes the private report view and denies the endpoint');
  assert.deepEqual(errors,[]);
  await writeFile(path.join(output,'external-report-browser-receipt.json'),JSON.stringify({status:'PASS',results,pageErrors:errors,browser:browser.version(),viewports:[390,320],synthetic:true,limitations:['Only the added voluntary-report flow','No provider login or provider data imported','No human acceptance','No real student outcome']},null,2)+'\n');
} catch(error){
  await page?.screenshot({path:path.join(output,'external-report-failure.png'),fullPage:true}).catch(()=>{});
  if(page) await writeFile(path.join(output,'external-report-failure.html'),await page.content().catch(()=>''));
  await writeFile(path.join(output,'external-report-browser-receipt.json'),JSON.stringify({status:'FAILED',results,error:String(error),pageErrors:errors},null,2)+'\n');
  throw error;
} finally {
  await browser?.close(); app.kill('SIGTERM');
  await rm(path.join(scratch,'data'),{recursive:true,force:true});
  console.log('Evidence directory:',output);
}
