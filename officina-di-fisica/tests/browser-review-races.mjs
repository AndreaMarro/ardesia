// Deterministic async UI races against the real Core, with synthetic local data.
// A test-only module wrapper pauses one feedback save; production files are intact.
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
const output=process.env.CRIC_REVIEW_RACES_EVIDENCE||path.join(root,'var/review-v3-races');
await mkdir(output,{recursive:true});
const report={schema:'cric-review-races-browser/1',startedAt:new Date().toISOString(),humanParticipants:0,checks:[],pageErrors:[],status:'RUNNING'};
const data=await mkdtemp(path.join(os.tmpdir(),'cric-review-races-'));
const server=spawn('python3',['tools/revision_preview.py','--port','0','--data-dir',data],{cwd:root,env:{...process.env,PYTHONDONTWRITEBYTECODE:'1',ASTRA_LOG:'0'},stdio:['ignore','pipe','pipe']});
let errors='';server.stderr.on('data',chunk=>errors=(errors+chunk).slice(-6000));
const lines=createInterface({input:server.stdout});
const origin=await new Promise((resolve,reject)=>{
  const timeout=setTimeout(()=>reject(Error('Preview startup timeout: '+errors)),30000);
  lines.on('line',line=>{const match=line.match(/http:\/\/127\.0\.0\.1:\d+/);if(match){clearTimeout(timeout);resolve(match[0]);}});
  server.once('exit',code=>{clearTimeout(timeout);reject(Error('Preview exited '+code+': '+errors));});
  server.once('error',reject);
});
assert.match(origin,/^http:\/\/127\.0\.0\.1:\d+$/);report.origin=origin;
let browser;
try{
  browser=await chromium.launch({...(process.env.ASTRA_CHROME?{executablePath:process.env.ASTRA_CHROME}:{}),args:['--enable-unsafe-swiftshader']});
  const context=await browser.newContext({viewport:{width:1280,height:900},locale:'it-IT',reducedMotion:'reduce'});
  const original=await readFile(path.join(root,'preview/daiana/review-client.js'),'utf8');
  assert.ok(original.includes('export function createReviewClient(options={})'));
  const wrapped=original.replace('export function createReviewClient(options={})','function createActualReviewClient(options={})')+`
export function createReviewClient(options={}) {
  const client=createActualReviewClient(options),put=client.put.bind(client);
  client.put=async(...args)=>{
    const hold=globalThis.__reviewRace;
    if(hold&&!hold.entered&&args[0].startsWith('feedback:')){
      hold.entered=true;
      await new Promise(resolve=>{globalThis.__releaseReviewRace=resolve;});
    }
    return put(...args);
  };
  globalThis.__reviewTestClient=client;
  return client;
}
`;
  await context.route('**/daiana/review-client.js',route=>route.fulfill({status:200,contentType:'text/javascript',body:wrapped}));
  const page=await context.newPage();page.setDefaultTimeout(20000);
  page.on('pageerror',error=>report.pageErrors.push(error.message));
  const check=async name=>{assert.deepEqual(report.pageErrors,[]);report.checks.push(name);console.log('PASS '+name);await writeFile(path.join(output,'report.json'),JSON.stringify(report,null,2)+'\n');};
  const pause=async()=>page.evaluate(()=>{globalThis.__reviewRace={entered:false};});
  const release=async()=>page.evaluate(()=>globalThis.__releaseReviewRace());
  async function remoteRecords(){
    const rows=[];let cursor=null;
    do{const response=await context.request.get(origin+'/api/v1/review/records'+(cursor?'?cursor='+encodeURIComponent(cursor):''));assert.equal(response.status(),200);const value=await response.json();rows.push(...value.records);cursor=value.nextCursor;}while(cursor);
    return rows;
  }
  await page.goto(origin+'/daiana/');
  await page.locator('#reviewer-name').fill('SYNTHETIC async reviewer');
  await page.locator('#reviewer-role').selectOption({label:'Docente o tutor'});
  await page.locator('#join-form button').click();
  await page.locator('#device-dialog[open]').waitFor();
  await page.locator('[data-close="device-dialog"]').click();
  const firstId=await page.locator('[data-resource-open]').first().getAttribute('data-resource-open');
  await page.locator('[data-resource-open]').first().click();
  await page.locator('#feedback-text').fill('SYNTHETIC first submitted text');
  await pause();await page.locator('#save-feedback').click();
  await page.waitForFunction(()=>globalThis.__reviewRace?.entered);
  await page.locator('#feedback-text').fill('SYNTHETIC later characters typed during save Ω');
  await release();await page.waitForFunction(()=>!document.querySelector('#save-feedback').disabled);
  assert.equal(await page.locator('#feedback-text').inputValue(),'SYNTHETIC later characters typed during save Ω');
  await page.waitForFunction(id=>globalThis.__reviewTestClient.get('draft:'+id)?.value.text==='SYNTHETIC later characters typed during save Ω',firstId);
  await page.evaluate(()=>globalThis.__reviewTestClient.sync());
  let rows=await remoteRecords();
  assert.equal(rows.find(row=>row.key==='draft:'+firstId).value.text,'SYNTHETIC later characters typed during save Ω');
  assert.ok(rows.some(row=>row.value.type==='feedback'&&row.value.text==='SYNTHETIC first submitted text'));
  await check('typing during awaited feedback submit preserves newer input and confirms both records in Core');

  await page.locator('#feedback-text').fill('SYNTHETIC resource A submitted');
  await pause();await page.locator('#save-feedback').click();
  await page.waitForFunction(()=>globalThis.__reviewRace?.entered);
  await page.locator('#next-resource').click();
  await page.waitForFunction(id=>decodeURIComponent(location.hash.slice(1))!==id,firstId);
  const secondId=await page.evaluate(()=>decodeURIComponent(location.hash.slice(1)));
  assert.notEqual(firstId,secondId);
  await page.locator('#feedback-text').fill('SYNTHETIC resource B private draft');
  await release();await page.waitForFunction(()=>!document.querySelector('#save-feedback').disabled);
  assert.equal(await page.locator('#feedback-text').inputValue(),'SYNTHETIC resource B private draft');
  await page.waitForFunction(id=>globalThis.__reviewTestClient.get('draft:'+id)?.value.text==='SYNTHETIC resource B private draft',secondId);
  await page.evaluate(()=>globalThis.__reviewTestClient.sync());rows=await remoteRecords();
  const secondDraft=rows.find(row=>row.key==='draft:'+secondId);
  assert.equal(secondDraft.value.resourceId,secondId);assert.equal(secondDraft.value.text,'SYNTHETIC resource B private draft');
  assert.ok(rows.some(row=>row.value.type==='feedback'&&row.value.resourceId===firstId&&row.value.text==='SYNTHETIC resource A submitted'));
  await check('changing resource during awaited submit cannot clear or relabel the next resource draft');

  await page.locator('#close-resource').click();
  await page.locator('#switch-person').click();
  await page.locator('#welcome').waitFor({state:'visible'});
  assert.equal((await context.request.get(origin+'/api/v1/review/me').then(response=>response.json())).profile,null);
  await check('changing person after opening and editing a resource flushes pending work and reaches the logged-out form');
  report.status='PASS';report.finishedAt=new Date().toISOString();
}catch(error){report.status='FAIL';report.error=error.stack;throw error;}
finally{await writeFile(path.join(output,'report.json'),JSON.stringify(report,null,2)+'\n');await browser?.close();server.kill();}
