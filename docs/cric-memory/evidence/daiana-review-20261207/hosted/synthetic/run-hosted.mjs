// Isolated candidate-only HTTPS test. No execution without explicit root authorization.
import assert from 'node:assert/strict';
import * as fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {createRequire} from 'node:module';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import os from 'node:os';
import {nativeRecovery} from './reused-native-recovery.mjs';
import {reviewR12} from './reused-r12.mjs';
import {reviewHub} from './reused-hub.mjs';
import {reviewC2Prototype} from './reused-c2-prototype.mjs';

const here=path.dirname(fileURLToPath(import.meta.url));
const app=process.env.CRIC_APP_ROOT || '/workspace/scratch/85e1051e6e7d/ardesia/officina-di-fisica';
const output=process.env.CRIC_EVIDENCE_DIR || path.join(here,'runs',new Date().toISOString().replaceAll(':','-'));
const expected=process.env.CRIC_EXPECTED_COMMIT || '';
const target=process.env.CRIC_TARGET_ORIGIN || '';
const sha256=bytes=>createHash('sha256').update(bytes).digest('hex');
const report={schema:'cric-hosted-candidate-check/1',status:'NOT_RUN',startedAt:new Date().toISOString(),
  expectedCommit:expected,origin:null,stage:'authorization',checks:[],requestsFailed:[],pageErrors:[],
  externalRequestsBlocked:[],humanParticipants:0,scope:'Isolated synthetic Chromium session on one explicitly authorized candidate; no production requests or scientific/human acceptance'};
let browser,context,page,createdDemo=false,verificationMode=false;
let secrets=[];
function clean(value){
  let text=String(value || '');
  for(const secret of secrets)if(secret.length>3)text=text.replaceAll(secret,'[private-link]');
  return text.replace(/https?:\/\/[^\s"'<>]+/g,raw=>{try{const u=new URL(raw);return u.origin+u.pathname;}catch{return '[redacted-url]';}});
}
async function save(){
  report.recordedAt=new Date().toISOString();
  await fs.mkdir(output,{recursive:true});
  await fs.writeFile(path.join(output,'report.json'),JSON.stringify(report,null,2)+'\n');
}
function assertNoFaults(){
  assert.deepEqual(report.pageErrors,[],'Browser page errors encountered');
  assert.deepEqual(report.requestsFailed,[],'Failed same-origin resource requests encountered');
  assert.deepEqual(report.externalRequestsBlocked,[],'Unexpected external requests blocked');
}
async function mark(name,details={}){
  assertNoFaults();report.checks.push({name,...details});await save();
  console.log(JSON.stringify({stage:name,status:'PASS',origin:report.origin,commit:expected}));
}
async function json(route,options={}){
  assert.ok(route.startsWith('/')&&!route.startsWith('//'),'Only relative candidate routes are permitted');
  const response=await context.request.get(target+route,{...options,maxRedirects:0,timeout:30000});
  assert.equal(response.status(),200,'HTTP '+response.status()+' for '+route.split('?')[0]);
  return response.json();
}
async function capture(name){
  assert.equal(new URL(page.url()).origin,target,'Screenshot must belong to candidate');
  await page.evaluate(()=>document.fonts.ready);
  const excess=await page.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);
  assert.ok(excess<=2,'Horizontal overflow '+excess+'px in '+name);
  await page.screenshot({path:path.join(output,name+'.png'),animations:'disabled'});
}

try{
  assert.equal(process.env.CRIC_RUN_HOSTED,'AUTHORIZED','Prepared only: root authorization is required');
  assert.match(expected,/^[a-f0-9]{40}$/,'An exact expected commit is required');
  const origin=new URL(target);
  assert.equal(origin.protocol,'https:');assert.equal(origin.origin,target);
  assert.ok(origin.hostname==='cric-daiana-andreamarro.vercel.app' || /^officina-di-fisica-[a-z0-9-]+\.vercel\.app$/.test(origin.hostname),
    'Only the explicitly supplied Daiana alias or immutable candidate deployment is accepted');
  const privateFile=process.env.CRIC_SHARE_LINK_FILE;
  assert.ok(privateFile,'A private share-link file is required');
  const raw=(await fs.readFile(privateFile,'utf8')).trim();
  let share=raw;
  if(raw.startsWith('{')){const value=JSON.parse(raw);share=value.url||value.shareableUrl||value.shareableLink||value.link;}
  assert.equal(typeof share,'string','Private file must contain the authorized URL');
  const entry=new URL(share);assert.equal(entry.origin,target,'Share link must match the explicitly authorized candidate');
  secrets=[share,...Array.from(entry.searchParams.values()).flatMap(v=>[v,encodeURIComponent(v)])];
  report.origin=target;
  const preparation=JSON.parse(await fs.readFile(path.join(here,'preparation.json'),'utf8'));
  report.testSources=preparation.reused_sources;
  for(const [relative,source] of Object.entries(preparation.reused_sources))
    assert.equal(sha256(await fs.readFile(path.join(app,relative))),source.sha256,'Source changed since preparation: '+relative);
  for(const [relative,digest] of Object.entries(preparation.reused_module_sha256 || {}))
    assert.equal(sha256(await fs.readFile(path.join(here,relative))),digest,'Reused test module changed since preparation: '+relative);
  report.driverSha256=sha256(await fs.readFile(fileURLToPath(import.meta.url)));
  report.preparationSha256=sha256(await fs.readFile(path.join(here,'preparation.json')));
  const {releaseContract,assertStableRelease}=await import(pathToFileURL(path.join(app,'tests/https-release-contract.mjs')));
  Object.assign(report,releaseContract({OFFICINA_HTTPS_MODE:'release',OFFICINA_COMMIT_ATTESO:expected}));
  report.stage='browser';report.status='RUNNING';await save();
  const {chromium}=createRequire(path.join(app,'package.json'))('playwright');
  const executable=process.env.ASTRA_CHROME || '/workspace/scratch/224aa555e908/ardesia/officina-di-fisica/var/review-20261207/chromium-fixture';
  // Use the runtime's existing transport; preserve TLS checks and origin restrictions.
  const proxyValue=process.env.HTTPS_PROXY || process.env.https_proxy || process.env.HTTP_PROXY || process.env.http_proxy;
  let proxy;
  if(proxyValue){
    const parsedProxy=new URL(proxyValue);
    assert.ok(['http:','https:'].includes(parsedProxy.protocol),'Unsupported runtime HTTP proxy protocol');
    secrets.push(proxyValue);
    if(parsedProxy.username)secrets.push(parsedProxy.username,decodeURIComponent(parsedProxy.username));
    if(parsedProxy.password)secrets.push(parsedProxy.password,decodeURIComponent(parsedProxy.password));
    proxy={server:parsedProxy.protocol+'//'+parsedProxy.host,
      ...(parsedProxy.username?{username:decodeURIComponent(parsedProxy.username)}:{}),
      ...(parsedProxy.password?{password:decodeURIComponent(parsedProxy.password)}:{})};
    report.transport={runtimeProxyApplied:true,protocol:parsedProxy.protocol,credentialsPresent:Boolean(parsedProxy.username||parsedProxy.password),tlsVerification:'unchanged'};
  }else report.transport={runtimeProxyApplied:false,tlsVerification:'unchanged'};
  let browserEnv=process.env;
  const runtimeCa=process.env.SSL_CERT_FILE || process.env.NODE_EXTRA_CA_CERTS;
  if(proxy && runtimeCa){
    // Chromium 153 supports XDG_DATA_HOME for its NSS store. Import only the
    // runtime's already configured CA into a temporary, test-only store.
    // Certificate verification stays enabled; no leaf certificate is waived.
    const legacy=await fs.stat(path.join(os.homedir(),'.pki/nssdb')).then(s=>s.isDirectory()).catch(()=>false);
    assert.equal(legacy,false,'An existing legacy NSS store would override isolation; leave it untouched');
    const certificate=await fs.readFile(runtimeCa);
    assert.match(certificate.toString('utf8'),/-----BEGIN CERTIFICATE-----/);
    assert.equal(certificate.toString('utf8').includes('PRIVATE KEY'),false);
    const trustData=path.join(output,'private-runtime-trust');
    const db=path.join(trustData,'pki/nssdb');await fs.mkdir(db,{recursive:true});
    execFileSync('certutil',['-N','--empty-password','-d','sql:'+db],{stdio:'pipe'});
    execFileSync('certutil',['-A','-d','sql:'+db,'-n','Configured runtime CA','-t','C,,','-i',runtimeCa],{stdio:'pipe'});
    browserEnv={...process.env,XDG_DATA_HOME:trustData};
    report.transport.runtimeCaSha256=sha256(certificate);
    report.transport.trustStore='isolated NSS store containing the CA already configured by the runtime';
    report.transport.tlsVerification='enabled; no certificate-error bypass';
  }
  browser=await chromium.launch({executablePath:executable,headless:true,args:['--no-sandbox','--enable-unsafe-swiftshader'],env:browserEnv,...(proxy?{proxy}:{})});
  report.browser=browser.version();
  context=await browser.newContext({viewport:{width:1440,height:1000},reducedMotion:'reduce',locale:'it-IT',acceptDownloads:true,...(proxy?{proxy}:{})});
  await context.route('**/*',async route=>{
    const url=new URL(route.request().url());
    if(['data:','blob:','about:'].includes(url.protocol))return route.continue();
    if(url.origin!==target){report.externalRequestsBlocked.push({origin:url.origin,path:url.pathname});return route.abort('blockedbyclient');}
    return route.continue();
  });
  context.on('page',p=>{
    p.on('pageerror',error=>report.pageErrors.push(clean(error.message)));
    p.on('response',response=>{
      const url=new URL(response.url());
      if(url.origin===target&&response.status()>=400)report.requestsFailed.push({path:url.pathname,status:response.status()});
    });
  });
  page=await context.newPage();page.setDefaultTimeout(25000);
  report.stage='protected-access';await save();
  const initial=await page.goto(share,{waitUntil:'domcontentloaded',timeout:45000});
  assert.ok(initial&&initial.status()<400,'Protected candidate did not open');
  assert.equal(new URL(page.url()).origin,target,'Authentication left the authorized candidate');
  // The token is used only for the initial authorized navigation. Never persist it in output.
  await page.evaluate(()=>history.replaceState(null,'',location.pathname+location.hash));
  report.stage='health-and-verification-mode';
  const health=await json('/api/health');assert.equal(health.commit,expected,'Unexpected deployed commit');
  const state=await json('/api/state');assert.equal(state.mode,'verifica','Candidate is not in verification mode; no synthetic writes allowed');
  verificationMode=true;
  const manifest=await json('/daiana/manifest.json');
  assert.equal(manifest.codeCommit,expected);assert.equal(manifest.backend?.commit,expected);
  assert.equal(typeof manifest.verification?.status,'string');
  report.observedCommit=health.commit;
  await mark('health-and-verification-mode',{mode:state.mode,manifestStatus:manifest.verification.status});

  report.stage='synthetic-demo';
  const demo=await context.request.post(target+'/api/demo',{maxRedirects:0,headers:{'X-Astra-Request':'1'},data:{},timeout:30000});
  assert.equal(demo.status(),200,'Verification demo account could not be opened');createdDemo=true;
  const signed=await json('/api/state');assert.equal(signed.mode,'verifica');assert.ok(signed.user);
  for(let n=1;n<=6;n++)assert.equal(signed.courses.find(x=>x.id==='C'+n)?.owned,true,'Missing verification access C'+n);
  await mark('synthetic-demo',{coursesGranted:6});

  report.stage='native-six-courses';
  for(let n=1;n<=6;n++){
    const id='C'+n,data=await json('/api/course/'+id);
    assert.equal(data.course.id,id);assert.ok(data.items.length>0);assert.equal(data.owned,true);
    await page.goto(target+'/#corso/'+id,{waitUntil:'domcontentloaded'});
    await page.getByRole('heading',{name:data.course.title,exact:true}).first().waitFor();
    await page.setViewportSize({width:390,height:844});
    await capture(id+'-390');await page.setViewportSize({width:1440,height:1000});
    await mark('native-course-'+id,{heading:data.course.title,items:data.items.length,mobileWidth:390});
  }

  report.stage='native-pdf-delivery';
  const pdfs=[];
  for(const item of preparation.native_pdfs){
    assert.equal(sha256(await fs.readFile(path.join(app,'materials',item.name))),item.sha256,'Local PDF changed since preparation');
    const response=await context.request.get(target+item.route,{maxRedirects:0,timeout:45000});
    assert.equal(response.status(),200,'PDF unavailable: '+item.name);
    assert.match(response.headers()['content-type']||'',/application\/pdf/);
    const bytes=await response.body(),digest=sha256(bytes);
    assert.equal(digest,item.sha256,'Delivered PDF differs: '+item.name);
    pdfs.push({name:item.name,bytes:bytes.length,sha256:digest});
  }
  await mark('native-pdf-delivery',{count:pdfs.length,files:pdfs});

  report.stage='dots-review-pdf-delivery';
  const reviewPdfs=[];
  for(const item of preparation.review_pdfs){
    assert.equal(sha256(await fs.readFile(path.join(app,item.source_path))),item.sha256,'Local Dots PDF changed since preparation');
    const response=await context.request.get(target+item.route,{maxRedirects:0,timeout:45000});
    assert.equal(response.status(),200,'Dots PDF unavailable: '+item.name);
    assert.match(response.headers()['content-type']||'',/application\/pdf/);
    const bytes=await response.body(),digest=sha256(bytes);
    assert.equal(digest,item.sha256,'Delivered Dots PDF differs: '+item.name);
    reviewPdfs.push({name:item.name,bytes:bytes.length,sha256:digest,sourcePages:item.pages});
  }
  await mark('dots-review-pdf-delivery',{count:reviewPdfs.length,files:reviewPdfs});

  report.stage='draft-corpus';
  const catalog=await json('/corpus-revisione/catalog.json');
  assert.equal(catalog.status,'DRAFT');assert.equal(catalog.records.length,4913);
  assert.equal(catalog.counts.sourceQuestions,4606);assert.equal(catalog.counts.activities,302);assert.equal(catalog.counts.supplementalQuestions,5);
  assert.equal(catalog.humanApproval,'NOT_RUN');assert.equal(catalog.candidateScientificApproval,'NOT_RUN');
  const samples=[];
  for(let n=1;n<=6;n++){
    const course='C'+n,entry=catalog.records.find(x=>x.course===course&&x.kind==='question');assert.ok(entry,'Missing corpus sample '+course);
    await page.goto(target+'/corpus-revisione/?course='+course+'&id='+encodeURIComponent(entry.id),{waitUntil:'domcontentloaded'});
    await page.waitForFunction(id=>document.querySelector('#detail .metadata')?.textContent.includes(id),entry.id);
    assert.match(await page.locator('#detail .metadata').first().innerText(),/DRAFT/);
    const solution=page.locator('#detail summary').filter({hasText:'Apri svolgimento e risposta'});
    await solution.click();assert.equal(await page.locator('#detail .answer').isVisible(),true);
    assert.equal(await page.locator('.formula-error').count(),0);
    await page.setViewportSize({width:390,height:844});await capture('corpus-'+course+'-390');await page.setViewportSize({width:1440,height:1000});
    samples.push({course,id:entry.id});assertNoFaults();
  }
  await mark('draft-corpus',{records:catalog.records.length,samples,scientificReviewScope:'Six rendered examples only; not full corpus scientific review'});

  report.stage='dots-c2-prototype-feedback';
  const c2=await reviewC2Prototype({page,base:target,capture});
  await mark('dots-c2-prototype-feedback',c2);

  report.stage='reviewer-hub';
  await page.goto(target+'/daiana/index.html',{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>document.querySelector('#service-status')?.textContent.includes('raggiungibile'));
  const hub=await reviewHub({page,root:app});
  await page.setViewportSize({width:390,height:844});await capture('hub-390');await page.setViewportSize({width:1440,height:1000});
  await mark('reviewer-hub',hub);

  report.stage='native-quiz-feedback-resume';
  const recovery=await nativeRecovery({page,base:target,capture});
  await page.setViewportSize({width:390,height:844});await capture('native-quiz-resume-390');await page.setViewportSize({width:1440,height:1000});
  await mark('native-quiz-feedback-resume',recovery);

  report.stage='r12-core-resume';
  await page.goto(target+'/revisione/index.html',{waitUntil:'domcontentloaded'});
  await page.locator('#reading-layout').waitFor({state:'visible'});
  const r12=await reviewR12({page});await capture('r12-resumed');
  await mark('r12-core-resume',r12);
  report.stage='release-after-path';
  const final=await json('/api/health');assertStableRelease(health.commit,final.commit);assert.equal(final.commit,expected);
  report.finalCommit=final.commit;report.browser=browser.version();report.status='PASS';report.stage='complete';await save();
  console.log(JSON.stringify({status:'PASS',origin:target,commit:expected,checks:report.checks.length,report:path.join(output,'report.json')}));
}catch(error){
  report.status=report.stage==='authorization'?'NOT_RUN':'FAIL';
  report.failure=clean(error.message);
  if(verificationMode&&page&&new URL(page.url()).origin===target){
    await page.screenshot({path:path.join(output,'first-failure.png'),animations:'disabled'}).catch(()=>{});
  }
  await save();console.error(JSON.stringify({status:report.status,stage:report.stage,failure:report.failure,origin:report.origin,commit:expected,report:path.join(output,'report.json')}));
  process.exitCode=1;
}finally{
  if(createdDemo&&context){
    await context.request.post(target+'/api/logout',{maxRedirects:0,headers:{'X-Astra-Request':'1'},data:{},timeout:10000}).catch(()=>{});
  }
  await browser?.close();
}
