const {webkit,chromium,devices}=require('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/deps/node_modules/playwright');
const fs=require('fs');const path=require('path');const crypto=require('crypto');
const out=path.join(__dirname,'visual-confirmation');fs.mkdirSync(out,{recursive:true});const origin='https://cric.studio';
const now=()=>new Date().toISOString();
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
(async()=>{const result={startedAt:now(),role:'unauthenticated public visitor',profile:'iPhone 13 user agent, 390x844 viewport, DPR3',isPhysicalDevice:false,credentialsSubmitted:false,commercialFormsSubmitted:false,visualCaptureNotes:'Follow-up waits for visible lazy images and scrolls the observed book viewer into view before capturing; screenshot disables finite animations at capture only.',sourceExpected:'4e1102b246f793ec2f5bfe6250ffebd2dedb9335',runs:[]};
for(const engine of ['webkit','chromium']){
 const run={engine,startedAt:now(),steps:[],pageErrors:[],consoleErrors:[],externalRequests:[],httpErrors:[]};result.runs.push(run);
 const browser=await ({webkit,chromium}[engine]).launch({headless:true});const context=await browser.newContext({...devices['iPhone 13'],viewport:{width:390,height:844},reducedMotion:'no-preference'});const page=await context.newPage();page.setDefaultTimeout(10000);
 page.on('pageerror',e=>run.pageErrors.push(String(e)));page.on('console',m=>{if(m.type()==='error')run.consoleErrors.push(m.text())});page.on('request',req=>{if(!req.url().startsWith(origin+'/')&&!req.url().startsWith('data:'))run.externalRequests.push({method:req.method(),url:req.url()})});page.on('response',resp=>{if(resp.status()>=400)run.httpErrors.push({status:resp.status(),url:resp.url()})});
 async function snap(name,shot=false){if(/page72|page73|return-book|original-book/.test(name)){await page.locator('[data-book-viewer]').scrollIntoViewIfNeeded();}await page.waitForFunction(()=>[...document.querySelectorAll('[data-book-page]:not([hidden]) img')].every(i=>i.complete&&i.naturalWidth>0));await page.evaluate(()=>document.fonts.ready);const state=await page.evaluate(()=>({url:location.href,title:document.title,scrollY:Math.round(scrollY),overflow:document.documentElement.scrollWidth>innerWidth+1,viewport:{width:innerWidth,height:innerHeight},bookStatus:document.querySelector('[data-book-status]')?.textContent,bookOpen:document.querySelector('[data-book-open]')?.getAttribute('aria-expanded'),visibleBookPages:[...document.querySelectorAll('[data-book-page]')].filter(el=>getComputedStyle(el).display!=='none'&&!el.hidden).map(el=>({title:el.querySelector('.reader-page-title')?.textContent,hidden:el.hidden,classes:el.className,rect:el.getBoundingClientRect().toJSON(),imgLoaded:el.querySelector('img')?.complete&&el.querySelector('img')?.naturalWidth>0})),solutionOpen:document.querySelector('.sample-answer')?.open,storageKeys:{local:Object.keys(localStorage),session:Object.keys(sessionStorage)}}));const step={name,at:now(),...state};if(shot){const file=engine+'-'+name+'.png';await page.screenshot({path:path.join(out,file),animations:'disabled'});step.screenshot=file;}run.steps.push(step);return step;}
 try {
  const response=await page.goto(origin+'/',{waitUntil:'networkidle'});run.home={status:response.status(),sha256:digest(await response.body())};await snap('01-landing',true);
  await page.getByRole('link',{name:'Sfoglia il libro',exact:true}).tap();await page.locator('#libro').waitFor({state:'visible'});await snap('02-book-section');
  await page.getByRole('button',{name:'Apri il libro',exact:true}).tap();await page.locator('[data-book-open][aria-expanded="true"]').waitFor({state:'attached'});await page.locator('[data-book-page]').first().locator('img').scrollIntoViewIfNeeded();await snap('03-page72',true);
  await page.getByRole('button',{name:'Pagina successiva',exact:true}).tap();await page.getByText('Pagina 73 · Due colonne per misurare la pressione',{exact:true}).waitFor({state:'visible'});await snap('04-page73',true);
  await page.getByRole('button',{name:'Pagina precedente',exact:true}).tap();await page.getByText('Pagina 72 · Stevino e la scelta dello zero',{exact:true}).waitFor({state:'visible'});await snap('05-page72-before-exercise');
  await page.getByRole('link',{name:'Apri la prova sui fluidi',exact:true}).tap();await page.waitForURL(origin+'/prove/c2/');await snap('06-c2-exercise',true);
  run.question=await page.locator('.question').innerText();run.persistenceNotice=await page.locator('.trial-question .smallprint').innerText();
  await page.getByText('Apri la spiegazione completa',{exact:true}).tap();await page.waitForFunction(()=>document.querySelector('.sample-answer')?.open);run.solution=await page.locator('.solution-steps').innerText();await snap('07-c2-solution',true);
  await page.getByRole('link',{name:'Sfoglia le tre pagine del libro →',exact:true}).tap();await page.waitForURL(origin+'/#libro');await snap('08-link-return-book',true);
  await page.goBack({waitUntil:'networkidle'});await page.waitForURL(origin+'/prove/c2/');await snap('09-browser-back-exercise',true);
  await page.goBack({waitUntil:'networkidle'});await page.waitForURL(origin+'/#libro');await snap('10-browser-back-original-book',true);
  run.status='COMPLETED';
 } catch(e){run.status='FAILED';run.error=String(e);try{await snap('failure',true)}catch{}}
 run.cookiesCount=(await context.cookies()).length;run.finishedAt=now();await browser.close();
 fs.writeFileSync(path.join(out,'journey-receipt.json'),JSON.stringify(result,null,2)+'\n');
}
result.finishedAt=now();fs.writeFileSync(path.join(out,'journey-receipt.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
})().catch(e=>{console.error(e);process.exitCode=1;});
