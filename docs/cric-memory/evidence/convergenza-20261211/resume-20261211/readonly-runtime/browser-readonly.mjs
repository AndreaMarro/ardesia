import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import {chromium} from '/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/deps/node_modules/playwright/index.mjs';
const root='/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211/resume-20261211/readonly-runtime';
const q='https://quaderni-ardesia-cric.vercel.app', l='https://cric.studio';
const report={schema:'cric.readonly-browser-audit/v1',startedAt:new Date().toISOString(),timezone:'Europe/Rome',reviewer:'/root/runtime_reconstruction',status:'RUNNING',checks:[],limitations:['Read-only subset, not the native publicAccessJourney suite; no synthetic demo account, POST or enrollment.','Chromium emulation at 1440 and 320 px; not physical devices or a complete accessibility audit.']};
const browser=await chromium.launch({headless:true});
try {
 for(const width of [1440,320]){
  const context=await browser.newContext({viewport:{width,height:900},reducedMotion:'reduce'});
  const blockedMethods=[];const externalRequests=[];
  await context.route('**/*',async r=>{
   const req=r.request(),url=new URL(req.url());
   if(!['GET','HEAD'].includes(req.method())){blockedMethods.push({method:req.method(),path:url.pathname});return r.abort();}
   if(![new URL(q).origin,new URL(l).origin].includes(url.origin)){externalRequests.push({host:url.hostname,path:url.pathname});return r.abort();}
   return r.continue();
  });
  const page=await context.newPage();const pageErrors=[];page.on('pageerror',e=>pageErrors.push(e.message));
  const initial=await context.request.get(q+'/api/health');const {commit}=await initial.json();assert.equal(commit,'194d0710532b583b89c3da008639741953efa427');
  await page.goto(q+'/studente.html#microcorsi');await page.locator('.student-course').first().waitFor();
  assert.equal(await page.locator('.student-course').count(),6);
  for(const course of ['C1','C2','C3','C4','C5','C6']){
   await page.goto(q+'/studente.html#microcorsi/'+course+'/prova');
   const sample=page.locator('[data-first-example="'+course+'"]');await sample.waitFor();
   assert.equal(await sample.locator('[data-step-choice] input[type=radio]').count(),3);
   report.checks.push({kind:'direct_sample_deeplink',width,course,radioChoices:3,pass:true});
  }
  const denied=await page.goto(q+'/manuale/fisica-per-medicina.pdf');assert.equal(denied.status(),403);
  await page.getByRole('link',{name:'Accedi al tuo account',exact:true}).click();
  await page.locator('#auth input[name=email]').waitFor();await page.locator('#auth input[name=password]').waitFor();
  assert.equal(await context.request.get(q+'/api/state').then(r=>r.json()).then(j=>j.user),null);
  report.checks.push({kind:'denial_to_account_form',width,credentialsSubmitted:false,pass:true});
  await page.goto(l+'/');await page.locator('h1').waitFor();
  const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);
  assert.equal(overflow,false);
  await page.getByText('Il diario di esempio è il mio diario personale?',{exact:true}).click();
  const body=await page.locator('body').innerText();assert.ok(body.includes('una risposta senza suggerimenti registrati e una ripresa a distanza.'));
  await page.locator('a[href="/prove/c2/"]').first().click();await page.waitForURL('**/prove/c2/');
  await page.getByText('Apri la spiegazione completa',{exact:true}).click();
  report.checks.push({kind:'landing_to_c2_solution',width,overflow,pass:true});
  assert.deepEqual(blockedMethods,[]);assert.deepEqual(pageErrors,[]);
  report.checks.push({kind:'readonly_no_page_errors',width,blockedMethods,externalRequests,pageErrors,pass:true});
  const final=await context.request.get(q+'/api/health');assert.equal((await final.json()).commit,commit);
  await context.close();
 }
 report.status='PASS';
} catch(e) {report.status='FAIL';report.error={message:e.message,stack:e.stack};process.exitCode=1;}
finally{await browser.close();report.finishedAt=new Date().toISOString();await fs.writeFile(root+'/browser-readonly.json',JSON.stringify(report,null,2)+'\n',{flag:'wx'});}
console.log(JSON.stringify({status:report.status,checks:report.checks.length,error:report.error?.message,finishedAt:report.finishedAt}));
