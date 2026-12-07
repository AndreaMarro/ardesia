// Real local consumer workflow; feedback is synthetic and kept in an isolated browser.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {mkdir,readFile,writeFile,mkdtemp} from 'node:fs/promises';
import {spawn} from 'node:child_process';
import {createInterface} from 'node:readline';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const {chromium}=createRequire(path.join(root,'package.json'))('playwright');
let server;
let origin=process.env.CRIC_REVIEW_ORIGIN;
if(!origin){
  const data=await mkdtemp(path.join(os.tmpdir(),'cric-daiana-session-'));
  server=spawn('python3',['tools/revision_preview.py','--port','0','--data-dir',data],{cwd:root,env:{...process.env,PYTHONDONTWRITEBYTECODE:'1'},stdio:['ignore','pipe','inherit']});
  const reader=createInterface({input:server.stdout});
  origin=await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('Preview startup timeout')),30000);reader.on('line',line=>{const match=line.match(/http:\/\/127\.0\.0\.1:\d+/);if(match){clearTimeout(timer);resolve(match[0]);}});server.once('error',reject);server.once('exit',code=>reject(Error('Preview exited '+code)));});
}
assert.match(origin,/^http:\/\/127\.0\.0\.1:\d+$/,'Use an isolated local preview, never production.');
const output=process.env.CRIC_REVIEW_EVIDENCE||path.join(root,'var/review-v2-session');
await mkdir(output,{recursive:true});
const report={schema:'cric-daiana-session-browser/1',startedAt:new Date().toISOString(),origin,humanParticipants:0,checks:[],pageErrors:[],status:'RUNNING'};
const protocol=JSON.parse(await readFile(path.join(root,'preview/daiana/percorso.json'),'utf8'));
const browser=await chromium.launch({...(process.env.ASTRA_CHROME?{executablePath:process.env.ASTRA_CHROME}:{}),args:['--enable-unsafe-swiftshader']});
const context=await browser.newContext({viewport:{width:1280,height:900},locale:'it-IT',reducedMotion:'reduce',acceptDownloads:true});
context.on('page',p=>p.on('pageerror',error=>report.pageErrors.push(error.message)));
const page=await context.newPage();page.setDefaultTimeout(15000);
const check=async(name)=>{assert.deepEqual(report.pageErrors,[]);report.checks.push(name);console.log('PASS '+name);await writeFile(path.join(output,'report.json'),JSON.stringify(report,null,2)+'\n');};
try{
  await page.goto(origin+'/daiana/quaderno-precedente.html');
  await page.locator('#first-impression').fill('PROVA AUTOMATICA — impressione precedente da conservare.');
  await page.locator('#save-first').click();
  await page.getByRole('link',{name:/Inizia la revisione guidata/}).click();
  await page.locator('#task-content h1').waitFor();
  const first=protocol.steps[0],firstText=(first.questions||[]).find(q=>q.type==='textarea'||q.type==='text');
  assert.ok(firstText,'The unprompted first step has an open response');
  const answer='PROVA AUTOMATICA — cerco un caso spiegato. <script>alert("not-executable")</script>';
  await page.locator(`#answer-${first.id}-${firstText.id}`).fill(answer);
  await page.locator('#next-step').click();
  await page.reload();
  await page.locator(`[data-step="${first.id}"]`).click();
  assert.equal(await page.locator(`#answer-${first.id}-${firstText.id}`).inputValue(),answer);
  await check('neutral first response persists across navigation and reload; old feedback preserved');
  await page.screenshot({path:path.join(output,'questionario-desktop.png'),animations:'disabled'});

  const c1=protocol.steps.find(s=>s.courseId==='C1'||(s.kind==='task'&&/C1/.test(s.title)));
  assert.ok(c1);await page.locator(`[data-step="${c1.id}"]`).click();
  const taskLink=page.locator('.task-links a').first();
  const href=await taskLink.getAttribute('href');assert.ok(new URL(href).searchParams.get('cric_review'));
  const popupPromise=context.waitForEvent('page');await taskLink.click();const native=await popupPromise;native.setDefaultTimeout(15000);
  await native.waitForLoadState('domcontentloaded');
  await native.locator('#cric-review-toggle').waitFor();
  const state=await context.request.get(origin+'/api/state').then(r=>r.json());assert.equal(state.mode,'verifica');
  const demo=await context.request.post(origin+'/api/demo',{headers:{'X-Astra-Request':'1'},data:{}});assert.equal(demo.status(),200);
  await native.reload();await native.locator('#cric-review-toggle').click();
  await native.locator('[data-annotation-field="observed"]').fill('PROVA AUTOMATICA — osservazione sul corso con prova visiva.');
  await native.locator('[data-annotation-field="expected"]').fill('Ritrovare il caso dopo una pausa.');
  await native.locator('[data-annotation-field="impact"]').fill('Da verificare con una persona, non una conclusione didattica.');
  await native.getByRole('button',{name:'Area',exact:true}).click();
  await native.mouse.move(80,230);await native.mouse.down();await native.mouse.move(360,335,{steps:10});await native.mouse.up();
  await native.getByRole('button',{name:'Naviga',exact:true}).click();
  const screenshot=path.join(output,'native-c1-sample.png');
  await native.getByRole('button',{name:'Chiudi pannello',exact:true}).click();await native.screenshot({path:screenshot,animations:'disabled'});
  await native.locator('#cric-review-toggle').click();await native.locator('[data-annotation-action="image-upload"]').setInputFiles(screenshot);
  await native.locator('.ann-image').waitFor({state:'visible'});
  await native.getByRole('button',{name:'Sull’immagine allegata',exact:true}).click();
  await native.getByRole('button',{name:'Punto',exact:true}).click();
  await native.locator('.ann-image').scrollIntoViewIfNeeded();
  const box=await native.locator('.ann-image').boundingBox();await native.mouse.click(box.x+box.width*.35,box.y+box.height*.4);
  await native.getByRole('button',{name:'Naviga',exact:true}).click();
  await native.getByRole('button',{name:'Conserva l’osservazione',exact:true}).click();
  await native.locator('.ann-status').filter({hasText:/conservata|salvata/i}).waitFor();
  await native.reload();await native.locator('#cric-review-toggle').click();
  const archive=await native.evaluate(async()=>{const m=await import('/daiana/annotazioni.js');return m.exportArchive();});
  const annotation=archive.entries.find(a=>a.kind==='annotation'&&a.observation.observed.startsWith('PROVA AUTOMATICA'));
  assert.ok(annotation);assert.equal(annotation.task.id,c1.id);assert.equal(annotation.shapes.length,1);assert.equal(annotation.imageShapes.length,1);assert.ok(annotation.image.dataUrl.startsWith('data:image/png;base64,'));assert.equal(annotation.page.uri.includes('cric_review'),false);
  await check('native task opens with original access, page marks and annotated image survive reload');

  await page.bringToFront();await page.reload();
  const radios=page.locator('.answer-options input[type="radio"]');if(await radios.count())await radios.first().check();
  await page.locator('#skip-step').click();
  await page.locator('#open-export').click();
  let downloadPromise=page.waitForEvent('download');await page.locator('#dossier-json').click();let file=await downloadPromise;
  const jsonPath=path.join(output,'synthetic-backup.json');await file.saveAs(jsonPath);
  const backup=JSON.parse(await readFile(jsonPath,'utf8'));
  assert.equal(backup.schema,'cric-review-dossier/2');assert.ok(backup.legacyFeedback.notes.some(n=>n.text.includes('impressione precedente')));assert.ok(backup.answersArchive.items.some(a=>a.value===answer));assert.ok(backup.coverage.skipped.includes(c1.id));assert.ok(backup.annotationsArchive.entries.some(a=>a.image?.dataUrl));
  downloadPromise=page.waitForEvent('download');await page.locator('#dossier-html').click();file=await downloadPromise;
  const htmlPath=path.join(output,'synthetic-dossier.html');await file.saveAs(htmlPath);const html=await readFile(htmlPath,'utf8');
  assert.ok(html.includes('impressione precedente'));assert.ok(html.includes('&lt;script&gt;'));assert.equal(html.includes('<script>'),false);assert.ok(html.includes('data:image/png;base64,'));assert.ok(html.includes('Non provato / saltato'));
  await check('complete JSON and self-contained HTML include old notes, questionnaire, untried status and actual image bytes; text escaped');

  const fresh=await browser.newContext({viewport:{width:390,height:844},locale:'it-IT',reducedMotion:'reduce',acceptDownloads:true});
  const restored=await fresh.newPage();restored.on('pageerror',error=>report.pageErrors.push(error.message));
  // The serverless fixture can share storage between browser contexts. A second
  // origin, explicitly checked empty, proves restoration without inherited data.
  const restoreOrigin=origin.replace('127.0.0.1','localhost');report.restoreOrigin=restoreOrigin;
  await restored.goto(restoreOrigin+'/daiana/sessione.html');await restored.waitForFunction(()=>!document.querySelector('#next-step').disabled);
  assert.equal(await restored.evaluate(()=>localStorage.getItem('cric:daiana:feedback:v1')),null);
  assert.equal(await restored.evaluate(async()=>(await (await import('/daiana/annotazioni.js')).exportArchive()).entries.length),0);
  assert.equal(await restored.locator(`#answer-${first.id}-${firstText.id}`).inputValue(),'');
  await restored.locator('#open-export').click();await restored.locator('#import-backup').setInputFiles(jsonPath);await restored.locator('#export-status').filter({hasText:/Backup importato/}).waitFor();
  await restored.locator('#close-export').click();await restored.reload();
  await restored.waitForFunction(()=>!document.querySelector('#next-step').disabled);
  if(!(await restored.locator('.step-navigation').getAttribute('open')))await restored.locator('.step-navigation summary').click();await restored.locator(`[data-step="${first.id}"]`).click();
  assert.equal(await restored.locator(`#answer-${first.id}-${firstText.id}`).inputValue(),answer);
  const restoredArchive=await restored.evaluate(async()=>{const m=await import('/daiana/annotazioni.js');return m.exportArchive();});
  assert.ok(restoredArchive.entries.some(a=>a.image?.dataUrl===annotation.image.dataUrl));
  assert.ok(await restored.evaluate(()=>JSON.parse(localStorage.getItem('cric:daiana:feedback:v1')).notes.some(n=>n.text.includes('impressione precedente'))));
  for(const width of [390,320]){await restored.setViewportSize({width,height:844});assert.ok(await restored.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth)<=2);await restored.screenshot({path:path.join(output,`questionario-${width}.png`),animations:'disabled'});}
  await check('backup restores answers, legacy notes and identical image bytes on a second origin verified empty; no horizontal overflow at 390/320 CSS px');
  const badPath=path.join(output,'invalid-backup.json');await writeFile(badPath,JSON.stringify({...backup,annotationsArchive:{schema:'wrong'}}));
  await restored.locator('#open-export').click();await restored.locator('#import-backup').setInputFiles(badPath);await restored.locator('#export-status[data-error="true"]').waitFor();
  assert.ok(await restored.evaluate(()=>localStorage.getItem('cric:daiana:feedback:v1').includes('impressione precedente')));
  await check('invalid import is rejected without erasing existing feedback');
  // The serverless Chromium fixture uses one process: close all contexts together.
  await context.request.post(origin+'/api/logout',{headers:{'X-Astra-Request':'1'},data:{}});
  report.status='PASS';report.finishedAt=new Date().toISOString();
}catch(error){report.status='FAIL';report.error=error.stack;throw error;}
finally{await writeFile(path.join(output,'report.json'),JSON.stringify(report,null,2)+'\n');await browser.close();server?.kill();}
