/* Public subset of ripresa-libro-20261211/audit.cjs, pinned to PR #425.
 * Run only after root publishes the supplied deployment:
 * node public-journey.cjs https://cric.studio/ dpl_... ASSET_SHA256 MERGE_SHA
 */
const {webkit,chromium,devices}=require('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/deps/node_modules/playwright');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const [rawOrigin,deploymentId,expectedAssetSHA256,sourceCommit]=process.argv.slice(2);
assert.equal(rawOrigin,'https://cric.studio/','A supplied exact public URL is required');
assert.match(deploymentId||'',/^dpl_[A-Za-z0-9]+$/,'Root must supply the published deployment');
assert.match(expectedAssetSHA256||'',/^[a-f0-9]{64}$/,'Root must supply the expected asset hash');
assert.match(sourceCommit||'',/^[a-f0-9]{40}$/,'Root must supply the merged source commit');
assert.equal(expectedAssetSHA256,'d9375b6c1c8a7297b3af3f419cdb4857716cfcf58a637264b5721b0ff28005bc');
const origin=rawOrigin.replace(/\/$/,''),out=__dirname,stamp=()=>new Date().toISOString();
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const report={startedAt:stamp(),url:rawOrigin,expectedDeploymentId:deploymentId,sourceCommit,expectedAssetSHA256,sourceProtocol:'ripresa-libro-20261211/audit.cjs @35356d8c3074e18f081c13b43b0a3d35a2469d83',sourceProtocolSHA256:'a9b165537728dd993c401c5049fef7973c41ee9814327595bdd91506fa52141e',profile:{width:390,height:844,deviceScaleFactor:3,physicalPhone:false},scope:'Public guest journey after root publication. Deployment identity supplied by root; browser independently verifies the served controller hash and journey.',profiles:[]};
async function journey(engine){
 const browser=await ({webkit,chromium}[engine]).launch();const result={engine,browserVersion:browser.version(),startedAt:stamp(),observations:[],errors:[],httpErrors:[],externalRequests:[],nonGetRequests:[],assetResponses:[],assetRedirects:[]};
 report.profiles.push(result);
 const ctx=await browser.newContext({...devices['iPhone 13'],viewport:{width:390,height:844},reducedMotion:'no-preference',locale:'it-IT'});
 const page=await ctx.newPage();page.setDefaultTimeout(15000);const pending=[];
 page.on('pageerror',e=>result.errors.push(String(e)));
 page.on('console',m=>{if(m.type()==='error')result.errors.push(m.text())});
 page.on('request',r=>{if(!['GET','HEAD'].includes(r.method()))result.nonGetRequests.push({method:r.method(),url:r.url()});if(!r.url().startsWith(origin+'/')&&!r.url().startsWith('data:'))result.externalRequests.push(r.url())});
 page.on('response',r=>{if(r.status()>=400)result.httpErrors.push({status:r.status(),url:r.url()});if(r.url()===origin+'/assets/anteprima.js'){if(r.status()>=300&&r.status()<400){const location=r.headers()['location'];let safeLocation=null;if(location){try{const u=new URL(location,origin);safeLocation=u.origin+u.pathname;}catch{safeLocation='unparseable';}}result.assetRedirects.push({url:r.url(),status:r.status(),location:safeLocation});return;}pending.push((async()=>{const body=await r.body();result.assetResponses.push({url:r.url(),status:r.status(),bytes:body.length,sha256:sha(body)});})().catch(error=>{result.errors.push('asset body capture: '+String(error));}));}});
 async function read(label,screenshot=false){
  await page.waitForFunction(()=>[...document.querySelectorAll('[data-book-page]:not([hidden]) img')].every(i=>i.complete&&i.naturalWidth>0));
  const state=await page.evaluate(()=>({url:location.pathname+location.hash,bookOpen:document.querySelector('[data-book-open]')?.getAttribute('aria-expanded'),status:document.querySelector('[data-book-status]')?.textContent,pageTitles:[...document.querySelectorAll('[data-book-page]:not([hidden]) .reader-page-title')].map(e=>e.textContent),solutionOpen:document.querySelector('.sample-answer')?.open,overflow:document.documentElement.scrollWidth>innerWidth+1}));
  result.observations.push({label,at:stamp(),...state});assert.equal(state.overflow,false);
  if(screenshot){await page.locator('[data-book-viewer]').scrollIntoViewIfNeeded();const file=engine+'-'+label+'.png';await page.screenshot({path:path.join(out,file),animations:'disabled'});result.observations.at(-1).screenshot=file;}
  return state;
 }
 try{
  await page.goto(origin+'/',{waitUntil:'networkidle'});
  await page.getByRole('link',{name:'Sfoglia il libro',exact:true}).tap();
  await page.getByRole('button',{name:'Apri il libro',exact:true}).tap();
  await page.waitForFunction(()=>document.querySelector('[data-book-open]').getAttribute('aria-expanded')==='true');
  await page.getByRole('button',{name:'Pagina successiva',exact:true}).tap();
  assert.equal((await read('before73',true)).status,'Pagina 73 · 2 di 3');
  await Promise.all(pending);assert.ok(result.assetResponses.length>=1);
  assert.ok(result.assetResponses.every(x=>x.status===200&&x.sha256===expectedAssetSHA256),'Initial served asset must equal root expected hash');
  await page.getByRole('link',{name:'Apri la prova sui fluidi',exact:true}).tap();
  await page.waitForURL(origin+'/prove/c2/');
  await page.getByText('Apri la spiegazione completa',{exact:true}).tap();
  assert.equal(await page.locator('.sample-answer').evaluate(e=>e.open),true);
  await read('exercise-explanation');
  await page.getByRole('link',{name:'Sfoglia le tre pagine del libro →',exact:true}).tap();
  await page.waitForURL(origin+'/#libro');
  const linkReturn=await read('link-return73',true);
  assert.equal(linkReturn.bookOpen,'true');assert.equal(linkReturn.status,'Pagina 73 · 2 di 3');
  await page.goBack({waitUntil:'networkidle'});await page.waitForURL(origin+'/prove/c2/');
  await read('back-exercise');
  await page.goBack({waitUntil:'networkidle'});await page.waitForURL(origin+'/#libro');
  const back=await read('back-return73',true);
  assert.equal(back.bookOpen,'true');assert.equal(back.status,'Pagina 73 · 2 di 3');
  await Promise.all(pending);
  assert.ok(result.assetResponses.every(x=>x.status===200&&x.sha256===expectedAssetSHA256));
  assert.deepEqual(result.errors,[]);assert.deepEqual(result.httpErrors,[]);assert.deepEqual(result.externalRequests,[]);assert.deepEqual(result.nonGetRequests,[]);
  result.status='PASS';
 }catch(error){result.status='FAIL';result.error=String(error.stack||error);result.pageUrl=page.url();result.mainText=await page.locator('main').innerText().catch(()=>null);}
 finally{
  await Promise.allSettled(pending);result.finishedAt=stamp();
  await ctx.close();await browser.close();
  fs.writeFileSync(path.join(out,'public-report.json'),JSON.stringify(report,null,2)+'\n');
 }
 return result.status;
}
(async()=>{for(const engine of ['webkit','chromium'])if(await journey(engine)!=='PASS')break;report.finishedAt=stamp();report.summary={passed:report.profiles.filter(x=>x.status==='PASS').length,total:report.profiles.length,planned:2};fs.writeFileSync(path.join(out,'public-report.json'),JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report.summary));process.exitCode=report.summary.passed===2&&report.summary.total===2?0:1;})().catch(error=>{console.error(error);process.exit(1);});
