// R1.1: real browser against the isolated preview, not production.
// Run from officina-di-fisica: node tests/browser-review-r11.mjs
import assert from 'node:assert/strict';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { createInterface } from 'node:readline';
import { mkdtemp, mkdir, rm, writeFile } from 'node:fs/promises';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const {chromium}=createRequire(path.join(root,'package.json'))('playwright');
const data=await mkdtemp(path.join(os.tmpdir(),'cric-r11-browser-'));
const server=spawn('python3',['tools/revision_preview.py','--port','0','--data-dir',data],
  {cwd:root,env:{...process.env,PYTHONDONTWRITEBYTECODE:'1'},stdio:['ignore','pipe','inherit']});
const report={humanParticipants:0,scope:'R1.2 candidate local synthetic browser, no production or editorial approval',observed:[]};
let browser;
try{
  const reader=createInterface({input:server.stdout});
  const url=await new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(Error('Preview startup timeout')),30000);
    reader.on('line',line=>{const match=line.match(/http:\/\/127\.0\.0\.1:\d+\/revisione\/index\.html/);if(match){clearTimeout(timer);resolve(match[0]);}});
    server.once('error',error=>{clearTimeout(timer);reject(error);});
    server.once('exit',code=>{clearTimeout(timer);reject(Error('Preview exited: '+code));});
  });
  browser=await chromium.launch({...(process.env.ASTRA_CHROME?{executablePath:process.env.ASTRA_CHROME}:{}),args:['--enable-unsafe-swiftshader']});
  const context=await browser.newContext({viewport:{width:1200,height:850},reducedMotion:'reduce'});
  const page=await context.newPage();page.setDefaultTimeout(15000);
  await page.goto(url);
  await page.locator('#start-demo').click();await page.locator('#reading-layout').waitFor({state:'visible'});
  assert.match(await page.locator('.preview-strip').innerText(),/R1\.2/);
  const checkOrder=async()=>{
    const order=await page.evaluate(()=>{
      const eq=document.querySelector('#equilibrio'),calc=document.querySelector('#calcolo');
      const p=Array.from(eq.querySelectorAll('p')).find(x=>x.textContent.includes('liquido spostato'));
      const a=Array.from(eq.querySelectorAll('p')).find(x=>x.textContent.includes('l’accelerazione è nulla'));
      const num=Array.from(calc.querySelectorAll('p')).find(x=>x.textContent.includes('320 + 40 = 360'));
      const force=eq.querySelector('[data-diagram="forces"]'),figure=calc.querySelector('[data-diagram="result"]');
      const precedes=(x,y)=>Boolean(x&&y&&(x.compareDocumentPosition(y)&Node.DOCUMENT_POSITION_FOLLOWING));
      return precedes(p,force)&&precedes(a,force)&&precedes(num,figure);
    });
    assert.equal(order,true);
  };
  await checkOrder();
  await page.locator('[data-force="0.5"]').click();
  assert.match(await page.locator('#force-caption').innerText(),/peso prevale/);
  await page.locator('[data-force="0.8"]').click();
  assert.match(await page.locator('#force-caption').innerText(),/posizione di equilibrio/);
  await page.locator('[data-force="1"]').click();
  assert.match(await page.locator('#force-caption').innerText(),/spinta prevale/);
  report.observed.push('A: conceptual prerequisites precede the experiment; all three static positions give the expected direction; result diagram follows calculation');
  await page.locator('#design-choice').selectOption('affiancata');
  await page.waitForFunction(()=>document.body.dataset.variant==='affiancata');
  await checkOrder();
  const reveal=async(query)=>{
    const summary=page.locator('summary').filter({hasText:query});
    await summary.click();
    assert.equal(await summary.evaluate(el=>el.parentElement.open),true);
  };
  await reveal('Da dove viene la spinta');
  await reveal('Come si tiene fermo un galleggiante');
  await page.locator('summary').filter({hasText:'Come si tiene fermo un galleggiante'}).evaluate(el=>el.scrollIntoView({block:'start'}));
  await page.waitForFunction(()=>document.querySelector('#companion-canvas').closest('figure').hidden);
  assert.equal(await page.locator('#companion-values').isVisible(),false);
  report.observed.push('B: the distinct submerged-body example withholds the unrelated main-case diagram and values');
  await reveal('Stesso blocco, liquido meno denso');
  assert.match(await page.locator('#equilibrio details').nth(1).innerText(),/0,8 N verso il basso/);
  assert.match(await page.locator('#variazione details').first().innerText(),/400 cm³/);
  for(const width of [390,320]){
    await page.setViewportSize({width,height:844});
    await page.waitForFunction(()=>document.fonts.status==='loaded');
    assert.equal(await page.locator('.katex-error').count(),0);
    const horizontal=await page.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+2);
    assert.equal(horizontal,false,'horizontal document overflow at '+width);
    report.observed.push('B: optional explanations open and no document horizontal overflow at '+width+' CSS px; not a physical phone');
  }
  await page.setViewportSize({width:1200,height:850});
  await page.locator('#answer').fill('450');
  await page.locator('#answer-form button[type=submit]').click();
  assert.match(await page.locator('#answer-feedback').innerText(),/volume immerso/);
  await page.locator('#hint-button').click();
  await page.locator('#answer').fill('50');
  await page.locator('#answer-form button[type=submit]').click();
  assert.match(await page.locator('#answer-feedback').innerText(),/con un aiuto/);
  for(const [choice,expected] of [['fraction-doubles',/non il rapporto/],['nothing',/una parte del totale/],['volume-doubles',/Esatto/]]){
    await page.locator('[data-volume-answer="'+choice+'"]').click();
    assert.match(await page.locator('#volume-feedback').innerText(),expected);
  }
  await page.locator('[data-force="1"]').click();
  const note='R1.2 prova sintetica: stesso peso, volume immerso maggiore nel liquido meno denso.';
  await page.locator('#personal-note').fill(note);
  await page.locator('#save-note').click();
  await page.locator('#reopen-saved').waitFor({state:'visible'});
  await page.locator('#answer').fill('450');
  await page.locator('#answer-form button[type=submit]').click();
  assert.equal(await page.locator('#answer-feedback').evaluate(el=>el.classList.contains('error')),true);
  await page.locator('#reopen-saved').click();
  await page.getByRole('button',{name:'Riapri la traccia salvata',exact:true}).click();
  await page.waitForFunction(()=>document.querySelector('#answer').value==='50');
  assert.equal(await page.locator('#answer-feedback').evaluate(el=>el.classList.contains('error')),false);
  assert.equal(await page.locator('[data-force="1"]').getAttribute('aria-pressed'),'true');
  report.observed.push('Correct saved answer reopened after an unsaved error: text, color and force position agree');
  await page.reload();
  await page.locator('.resume-latest').click();
  await page.waitForFunction(n=>document.querySelector('#personal-note')?.value===n,note);
  assert.equal(await page.locator('#answer').inputValue(),'50');
  assert.equal(await page.locator('[data-force="1"]').getAttribute('aria-pressed'),'true');
  assert.match(await page.locator('#volume-feedback').innerText(),/Esatto/);
  assert.match(await page.locator('#answer-feedback').innerText(),/dopo feedback o aiuto/);
  report.observed.push('Both structures; wrong answer, hint, assisted correction, three specific feedback messages, real Core save and reload/resume');
  if(process.env.CRIC_R11_EVIDENCE){
    const output=path.resolve(process.env.CRIC_R11_EVIDENCE);await mkdir(output,{recursive:true});
    await page.locator('#calcolo').scrollIntoViewIfNeeded();
    await page.screenshot({path:path.join(output,'r11-calcolo.png')});
    await writeFile(path.join(output,'r11-browser.json'),JSON.stringify({...report,status:'PASS',browser:browser.version()},null,2)+'\n');
  }
  console.log(JSON.stringify({...report,status:'PASS',browser:browser.version()},null,2));
  await context.close();
}finally{
  await browser?.close();
  server.kill();
  if(server.exitCode===null&&server.signalCode===null)await new Promise(resolve=>server.once('exit',resolve));
  await rm(data,{recursive:true,force:true});
}
