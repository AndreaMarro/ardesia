// Real review UI + native API, synthetic participants, isolated local database.
// No production URL, shared access token, human feedback or stored credentials.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {mkdir,readFile,writeFile,mkdtemp} from 'node:fs/promises';
import {spawn} from 'node:child_process';
import {createInterface} from 'node:readline';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {flattenCatalog,expandCorpus,progressIndex,PAGE_SIZE} from '../preview/daiana/review-model.js';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const {chromium}=createRequire(path.join(root,'package.json'))('playwright');
const output=process.env.CRIC_REVIEW_WORKSPACE_EVIDENCE||path.join(root,'var/review-v3-workspace');
const catalog=JSON.parse(await readFile(path.join(root,'preview/daiana/catalogo.json'),'utf8'));
const corpus=JSON.parse(await readFile(path.join(root,'preview/corpus/catalog.json'),'utf8'));
const manifest=JSON.parse(await readFile(path.join(root,'preview/daiana/manifest.json'),'utf8'));
const version=manifest.codeCommit||manifest.version||'unknown';
const descriptor=catalog.sections.flatMap(section=>section.items).find(item=>item.children?.format==='cric-corpus-index-v1');
const allItems=flattenCatalog(catalog,expandCorpus(corpus.records,descriptor));
const allNative=allItems.filter(item=>item.id.startsWith('native:'));
const quick=allItems.filter(item=>item.quick);
// Imported points normalize an omitted optional label to the empty string.
const normalizedShapes=shapes=>shapes.map(shape=>shape.type==='point'?{...shape,label:shape.label||''}:shape);
let server,origin=process.env.CRIC_REVIEW_WORKSPACE_ORIGIN,browser,offline=false;
let corpusRequests=0;
await mkdir(output,{recursive:true});
const report={schema:'cric-review-workspace-browser/1',startedAt:new Date().toISOString(),humanParticipants:0,
  sourceVersion:version,sourceFingerprint:catalog.sourceFingerprint,checks:[],pageErrors:[],httpErrors:[],
  failedRequests:[],expectedOfflineFailures:0,status:'RUNNING'};

if(!origin){
  const data=await mkdtemp(path.join(os.tmpdir(),'cric-review-workspace-'));
  server=spawn('python3',['tools/revision_preview.py','--port','0','--data-dir',data],{
    cwd:root,env:{...process.env,PYTHONDONTWRITEBYTECODE:'1',ASTRA_LOG:'0'},stdio:['ignore','pipe','pipe'],
  });
  let serverErrors='';server.stderr.on('data',chunk=>{serverErrors=(serverErrors+chunk).slice(-6000);});
  const reader=createInterface({input:server.stdout});
  origin=await new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(Error('Local preview startup timeout: '+serverErrors)),30000);
    reader.on('line',line=>{const match=line.match(/http:\/\/127\.0\.0\.1:\d+/);if(match){clearTimeout(timer);resolve(match[0]);}});
    server.once('error',error=>{clearTimeout(timer);reject(error);});
    server.once('exit',code=>{clearTimeout(timer);reject(Error('Local preview exited '+code+': '+serverErrors));});
  });
}
assert.match(origin,/^http:\/\/127\.0\.0\.1:\d+$/,'Use an isolated local preview, never a deployment.');
report.origin=origin;

async function check(name){
  assert.deepEqual(report.pageErrors,[],name+': unhandled page errors');
  assert.deepEqual(report.httpErrors,[],name+': unsuccessful HTTP responses');
  assert.deepEqual(report.failedRequests,[],name+': unexpected failed requests');
  report.checks.push(name);console.log('PASS '+name);
  await writeFile(path.join(output,'report.json'),JSON.stringify(report,null,2)+'\n');
}
async function contextAt(width,height=900){
  const context=await browser.newContext({viewport:{width,height},locale:'it-IT',reducedMotion:'reduce',acceptDownloads:true});
  context.on('request',request=>{if(new URL(request.url()).pathname==='/corpus-revisione/catalog.json')corpusRequests++;});
  context.on('response',response=>{
    if(response.status()>=400 && !offline)report.httpErrors.push({status:response.status(),url:new URL(response.url()).pathname});
  });
  context.on('requestfailed',request=>{
    if(offline){report.expectedOfflineFailures++;return;}
    const error=request.failure()?.errorText||'request failed';
    // Aborting a document while deliberately reloading does not indicate a product failure.
    if(error.includes('ERR_ABORTED'))return;
    report.failedRequests.push({url:new URL(request.url()).pathname,error});
  });
  context.on('page',page=>{page.setDefaultTimeout(15000);page.on('pageerror',error=>report.pageErrors.push(error.message));});
  return context;
}
async function json(context,route){
  const response=await context.request.get(origin+route);
  assert.equal(response.status(),200,route);
  return response.json();
}
async function records(context){
  const result=[];let cursor=null;
  do{
    const data=await json(context,'/api/v1/review/records'+(cursor?'?cursor='+encodeURIComponent(cursor):''));
    assert.ok(Array.isArray(data.records));result.push(...data.records);cursor=data.nextCursor;
    assert.ok(result.length<=50000,'Review pagination terminates');
  }while(cursor);
  return result;
}
async function remoteUntil(context,predicate,label){
  const deadline=Date.now()+15000;let result=[];
  do{result=await records(context);if(predicate(result))return result;await new Promise(resolve=>setTimeout(resolve,150));}while(Date.now()<deadline);
  assert.fail('Remote persistence not observed: '+label);
}
async function waitSynced(page){
  await page.waitForFunction(()=>document.querySelector('#save-state')?.dataset.state==='synced');
  assert.match(await page.locator('#save-state').innerText(),/Salvato online/);
}
async function join(page,name,role,{navigate=true}={}){
  if(navigate)await page.goto(origin+'/daiana/');
  await page.locator('#join-form button:not([disabled])').waitFor();
  await page.locator('#reviewer-name').fill(name);
  await page.locator('#reviewer-role').selectOption({label:role});
  await page.getByRole('button',{name:'Inizia la revisione',exact:true}).click();
  await page.locator('#device-dialog[open] #personal-code').waitFor();
  const code=await page.locator('#personal-code').inputValue();assert.ok(code.length>24);
  await page.getByRole('button',{name:'Chiudi cambio dispositivo',exact:true}).click();
  await waitSynced(page);return code;
}
async function closeResource(page){
  if(await page.locator('#resource-dialog').evaluate(dialog=>dialog.open)){
    await page.locator('#close-resource').click();
    await page.locator('#resource-dialog').waitFor({state:'hidden'});
  }
}
async function openResource(page,id){
  await closeResource(page);
  let button=page.locator(`[data-resource-open="${id}"]`);
  if(!(await button.count())){
    await page.locator('#reset-filters').click();
    await page.locator('#search').fill(id);
    button=page.locator(`[data-resource-open="${id}"]`);
  }
  await button.click();await page.locator('#resource-dialog[open]').waitFor();
}
async function noOverflow(page,width,name){
  await page.setViewportSize({width,height:844});
  const sizes=await page.evaluate(()=>{
    const doc=document.documentElement,dialog=document.querySelector('dialog[open]');
    return {viewport:innerWidth,document:doc.scrollWidth,client:doc.clientWidth,
      dialog:dialog?{scroll:dialog.scrollWidth,client:dialog.clientWidth}:null};
  });
  assert.equal(sizes.viewport,width);
  assert.ok(sizes.document-sizes.client<=2,`${name} at ${width}: ${JSON.stringify(sizes)}`);
  if(sizes.dialog)assert.ok(sizes.dialog.scroll-sizes.dialog.client<=2,`${name} dialog at ${width}: ${JSON.stringify(sizes)}`);
  await page.screenshot({path:path.join(output,`${name}-${width}.png`),animations:'disabled'});
}

try{
  const extraArgs=process.env.CRIC_REVIEW_CHROME_ARGS?JSON.parse(process.env.CRIC_REVIEW_CHROME_ARGS):[];
  browser=await chromium.launch({...(process.env.ASTRA_CHROME?{executablePath:process.env.ASTRA_CHROME}:{}),args:['--enable-unsafe-swiftshader',...extraArgs]});
  const contextA=await contextAt(1280),pageA=await contextA.newPage();
  await pageA.goto(origin+'/daiana/');
  await pageA.locator('#join-form button:not([disabled])').waitFor();
  assert.equal(await pageA.locator('script[src="/daiana/revisione.js"]').count(),1);
  assert.equal((await json(contextA,'/api/state')).mode,'verifica');
  await pageA.keyboard.press('Tab');
  assert.equal(await pageA.evaluate(()=>document.activeElement?.className),'skip');
  await pageA.keyboard.press('Enter');
  assert.equal(new URL(pageA.url()).hash,'#workspace');
  // The navigation target must not be mistaken for a catalog resource during join.
  const codeA=await join(pageA,'PROVA AUTOMATICA A','Docente o tutor',{navigate:false});
  const profileA=(await json(contextA,'/api/v1/review/me')).profile;
  assert.equal(profileA.name,'PROVA AUTOMATICA A');
  assert.equal(await pageA.locator('.resource-card').count(),quick.length);
  assert.equal(quick.length,20);
  assert.equal(corpusRequests,0,'The large editorial index is lazy in the initial quick view');
  assert.equal((await records(contextA)).some(record=>record.value?.type==='feedback'),false);
  await pageA.screenshot({path:path.join(output,'review-map-desktop.png'),animations:'disabled'});
  await check('v3 is the primary entry; keyboard skip works; identified quick review has 20 concrete cards and no eager corpus download');

  await openResource(pageA,'route:home');
  assert.equal(await pageA.locator('#seen-button').getAttribute('aria-pressed'),'false');
  assert.equal(await pageA.locator('#tried-button').getAttribute('aria-pressed'),'false');
  const popupPromise=contextA.waitForEvent('page');await pageA.locator('#open-resource').click();
  const native=await popupPromise;await native.waitForLoadState('domcontentloaded');
  await native.locator('#cric-review-dock[data-review-version="3"]').waitFor();
  await native.locator('#cric-review-toggle').click();
  await native.locator('[data-review-identity]').filter({hasText:profileA.name}).waitFor();
  let stored=await remoteUntil(contextA,rows=>!!progressIndex(rows,version).get('route:home')?.opened,'native page opening');
  assert.equal(progressIndex(stored,version).get('route:home').seen,false);
  assert.equal(progressIndex(stored,version).get('route:home').tried,false);
  assert.equal([...progressIndex(stored,version).values()].filter(value=>value.seen||value.tried).length,0);
  await native.close();await pageA.bringToFront();
  await pageA.locator('#seen-button').click();
  await pageA.locator('#tried-button').click();
  await pageA.locator('#defer-button').click();
  await pageA.locator('#defer-kind').selectOption('blocked');
  const deferred='PROVA AUTOMATICA — riprendere questo passaggio per verificarne il risultato.';
  await pageA.locator('#defer-note').fill(deferred);
  await pageA.getByRole('button',{name:'Conserva il punto da riprendere',exact:true}).click();
  stored=await remoteUntil(contextA,rows=>{const p=progressIndex(rows,version).get('route:home');return p?.seen&&p?.tried&&p?.deferred?.note===deferred;},'explicit seen, tried and deferred');
  assert.equal([...progressIndex(stored,version).keys()].filter(key=>key.startsWith('native:')).length,0,'Opening the map never covers course contents');
  await check('actual native opening is stored remotely but never implies seen/tried; explicit confirmations and a blocked continuation are separate');

  const feedback='PROVA AUTOMATICA — volevo ritrovare un caso. <script>window.__reviewInjected=true</script>';
  const expected='Un riferimento che renda riconoscibile lo stesso caso.';
  const impact='Nella prova sintetica registro il punto da ricontrollare, senza conclusioni su persone reali.';
  const proposal='Rendere riconoscibile il riferimento e verificare il ritorno con chi studia.';
  await pageA.locator('#feedback-category').selectOption('unclear');
  await pageA.locator('#feedback-text').fill(feedback);
  await pageA.locator('#feedback-details summary').click();
  await pageA.locator('#feedback-expected').fill(expected);
  await pageA.locator('#feedback-impact').fill(impact);
  await pageA.locator('#feedback-proposal').fill(proposal);
  await pageA.locator('#save-feedback').click();
  await pageA.locator('#saved-feedback .saved-note').filter({hasText:feedback}).waitFor();
  stored=await remoteUntil(contextA,rows=>rows.some(r=>r.value?.type==='feedback'&&r.value.text===feedback&&r.value.expected===expected&&r.value.impact===impact&&r.value.proposal===proposal),'detailed feedback');
  assert.equal(await pageA.evaluate(()=>!!window.__reviewInjected),false);
  assert.equal(await pageA.locator('#saved-feedback script').count(),0);
  const draft='PROVA AUTOMATICA — bozza ancora da approfondire dopo la pausa.';
  await pageA.locator('#feedback-text').fill(draft);
  await pageA.locator('#draft-status').filter({hasText:'Bozza salvata su questo dispositivo'}).waitFor();
  await remoteUntil(contextA,rows=>rows.some(r=>r.key==='draft:route:home'&&r.value.text===draft),'draft before reload');
  await pageA.reload();await pageA.locator('#resource-dialog[open]').waitFor();
  assert.equal(await pageA.locator('#feedback-text').inputValue(),draft);
  assert.equal(await pageA.locator('#seen-button').getAttribute('aria-pressed'),'true');
  assert.equal(await pageA.locator('#tried-button').getAttribute('aria-pressed'),'true');
  assert.ok((await pageA.locator('#resource-state').innerText()).includes(deferred));
  await check('detailed feedback is persisted with safe text rendering; an unfinished draft and explicit states survive reload');

  const offlineDraft=draft+' Annotazione scritta senza connessione.';
  offline=true;await contextA.setOffline(true);
  await pageA.locator('#feedback-text').fill(offlineDraft);
  await pageA.waitForFunction(()=>document.querySelector('#save-state')?.dataset.state==='offline');
  assert.match(await pageA.locator('#save-state').innerText(),/dispositivo|connessione/);
  assert.ok(!(await pageA.locator('#save-state').innerText()).includes('Salvato online'));
  await contextA.setOffline(false);offline=false;
  await remoteUntil(contextA,rows=>rows.some(r=>r.key==='draft:route:home'&&r.value.text===offlineDraft),'queued draft after reconnection');
  await waitSynced(pageA);
  assert.equal(await pageA.locator('#workspace-error').isVisible(),false,'A recovered sync must not keep an obsolete connection error visible');
  await check('offline edits are labelled local and queued, then actually reach the server after reconnection with no stale sync error');

  const screenshot=path.join(output,'synthetic-annotation-source.png');
  await pageA.screenshot({path:screenshot,animations:'disabled'});
  // Hold the real database's first success notification, without replacing storage.
  await pageA.evaluate(()=>{
    const open=indexedDB.open.bind(indexedDB);
    indexedDB.open=(name,...args)=>{
      const request=open(name,...args);
      if(String(name).startsWith('cric-daiana-annotations-v1--reviewer-')){
        indexedDB.open=open;
        request.addEventListener('success',event=>{
          event.stopImmediatePropagation();
          window.__releaseAnnotationStorage=()=>request.dispatchEvent(new Event('success'));
        },{once:true});
      }
      return request;
    };
  });
  await pageA.locator('#annotate-button').click();
  const annotator=pageA.locator('#hub-annotator');
  await pageA.waitForFunction(()=>typeof window.__releaseAnnotationStorage==='function');
  assert.equal(await annotator.locator('[data-annotation-field="observed"]').isEnabled(),false,'The first input is gated while its saved draft is being restored');
  assert.equal(await annotator.locator('.ann-panel').getAttribute('aria-busy'),'true');
  await pageA.evaluate(()=>{window.__releaseAnnotationStorage();delete window.__releaseAnnotationStorage;});
  await annotator.locator('[data-annotation-field="observed"]').fill('PROVA AUTOMATICA — punto sulla schermata da ritrovare nel dossier.');
  assert.equal(await annotator.locator('.ann-panel').getAttribute('aria-busy'),'false');
  await annotator.locator('[data-annotation-action="image-upload"]').setInputFiles(screenshot);
  await annotator.locator('.ann-image').waitFor({state:'visible'});
  await annotator.getByRole('button',{name:'Sull’immagine allegata',exact:true}).click();
  await annotator.getByRole('button',{name:'Punto',exact:true}).click();
  await annotator.locator('.ann-image').scrollIntoViewIfNeeded();
  const imageBox=await annotator.locator('.ann-image').boundingBox();
  await pageA.mouse.click(imageBox.x+imageBox.width*.5,imageBox.y+imageBox.height*.4);
  await annotator.getByRole('button',{name:'Naviga',exact:true}).click();
  await annotator.getByRole('button',{name:'Conserva l’osservazione',exact:true}).click();
  await remoteUntil(contextA,rows=>rows.some(r=>r.value?.type==='annotation'),'real image annotation receipt');
  await waitSynced(pageA);
  const originalAnnotation=await pageA.evaluate(async id=>{
    const module=await import('/daiana/annotazioni.js');
    const archive=await module.exportArchive({storageScope:id});
    return archive.entries.find(entry=>entry.kind==='annotation'&&entry.image?.dataUrl);
  },profileA.id);
  assert.ok(originalAnnotation);assert.equal(originalAnnotation.imageShapes.length,1);
  await closeResource(pageA);
  await check('the annotator gates the first input until draft recovery, then stores a real screenshot and a point with an annotation receipt in the backend');

  for(const cycle of [1,2]){
    await pageA.reload();await waitSynced(pageA);
    await openResource(pageA,'route:home');
    await pageA.locator('#annotate-button').click();
    await pageA.locator('#hub-annotator .ann-panel[aria-busy="false"]').waitFor();
    await closeResource(pageA);
    // Export awaits annotation hydration and its subsequent sync, avoiding an
    // early count while the server's copy is still being imported locally.
    await pageA.locator('#export-button').click();
    const roundTripDownload=pageA.waitForEvent('download');
    await pageA.locator('#export-json').click();
    const roundTripFile=await roundTripDownload;
    const roundTripPath=path.join(output,`synthetic-annotation-roundtrip-${cycle}.json`);
    await roundTripFile.saveAs(roundTripPath);
    const roundTrip=JSON.parse(await readFile(roundTripPath,'utf8'));
    assert.equal(roundTrip.warning,undefined,'The export must finish its real hydration and sync');
    const localAnnotations=roundTrip.annotations.entries.filter(entry=>entry.kind==='annotation');
    assert.equal(localAnnotations.length,1,`Reload ${cycle}: the saved hub observation must not duplicate during hydration`);
    assert.equal(localAnnotations[0].id,originalAnnotation.id);
    assert.equal(localAnnotations[0].page.uri,'','No target page must remain missing rather than become a placeholder origin');
    assert.equal(localAnnotations[0].image.dataUrl,originalAnnotation.image.dataUrl);
    assert.deepEqual(normalizedShapes(localAnnotations[0].imageShapes),normalizedShapes(originalAnnotation.imageShapes));
    await waitSynced(pageA);
    const remoteAnnotations=(await records(contextA)).filter(record=>record.value?.type==='annotation');
    assert.equal(remoteAnnotations.length,1,`Reload ${cycle}: the backend must retain one annotation`);
    assert.equal(remoteAnnotations[0].value.entry.id,originalAnnotation.id);
    await pageA.getByRole('button',{name:'Chiudi esportazione',exact:true}).click();
  }
  await check('two reloads and synchronized exports preserve one hub annotation with the same ID, empty page URI, image bytes and point locally and in the backend');

  await pageA.locator('[data-mode="complete"]').click();
  await pageA.waitForFunction(expected=>document.querySelector('#result-count')?.textContent.startsWith(expected),allItems.length.toLocaleString('it-IT'));
  assert.equal(corpusRequests,1,'The corpus index is loaded once when the full map is requested');
  assert.equal(await pageA.locator('.resource-card').count(),PAGE_SIZE);
  assert.equal(await pageA.locator('#section-filter option').count(),catalog.sections.length+1);
  for(const section of catalog.sections){
    await pageA.locator('#section-filter').selectOption(section.id);
    const expectedCount=allItems.filter(item=>item.sectionId===section.id).length;
    assert.ok((await pageA.locator('#result-count').innerText()).startsWith(expectedCount.toLocaleString('it-IT')),section.id);
  }
  await pageA.locator('#reset-filters').click();
  await pageA.locator('#course-filter').selectOption('C6');
  const c6=allItems.filter(item=>item.courseId==='C6'||item.courseIds?.includes('C6'));
  assert.ok((await pageA.locator('#result-count').innerText()).startsWith(c6.length.toLocaleString('it-IT')));
  assert.equal(allNative.filter(item=>item.courseIds.includes('C6')).length,985);
  for(const [cid,count] of Object.entries(catalog.counts.nativeCourseVisibleItems)){
    assert.equal((await json(contextA,'/api/course/'+cid)).items.length,count,cid+' actual native API');
  }
  await pageA.locator('#reset-filters').click();
  const draftRecord=corpus.records.find(row=>row.course==='C4'&&row.kind==='question');
  await pageA.locator('#search').fill('corpus:'+draftRecord.id);
  await pageA.locator(`[data-resource-open="corpus:${draftRecord.id}"]`).waitFor();
  await openResource(pageA,'corpus:'+draftRecord.id);
  const target=new URL(await pageA.locator('#open-resource').getAttribute('href'),origin);
  assert.equal(target.pathname,'/corpus-revisione/');
  assert.equal(target.searchParams.get('id'),draftRecord.id);
  assert.equal(target.searchParams.get('course'),draftRecord.course);
  assert.equal(corpusRequests,1);
  await check('every map section and lazy editorial record is searchable with truthful counts; C6 includes its reused native resources exactly once');

  await closeResource(pageA);await pageA.locator('#reset-filters').click();
  await pageA.locator('#search').fill('native:C1-L001');
  const keyboardCard=pageA.locator('[data-resource-open="native:C1-L001"]');
  await keyboardCard.focus();await pageA.keyboard.press('Enter');
  await pageA.locator('#resource-dialog[open]').waitFor();
  await pageA.keyboard.press('Tab');
  assert.equal(await pageA.evaluate(()=>document.activeElement?.closest('dialog')?.id),'resource-dialog');
  await pageA.keyboard.press('Escape');await pageA.locator('#resource-dialog').waitFor({state:'hidden'});
  assert.ok(await keyboardCard.isVisible());
  const keyboardReturn=await pageA.evaluate(()=>({id:document.activeElement?.id,resource:document.activeElement?.dataset.resourceOpen}));
  assert.ok(keyboardReturn.resource==='native:C1-L001'||['search','result-count','map-title'].includes(keyboardReturn.id),
    'After closing the dialog, keyboard focus must return to the resource or a useful map target: '+JSON.stringify(keyboardReturn));
  await check('a resource can be opened by keyboard; focus stays in the dialog and Escape closes after preserving the draft');

  const contextB=await contextAt(768),pageB=await contextB.newPage();
  await pageB.goto(origin+'/daiana/');await pageB.locator('#join-form button:not([disabled])').waitFor();
  assert.equal((await json(contextB,'/api/v1/review/me')).profile,null,'A new context has no inherited identity');
  await join(pageB,'PROVA AUTOMATICA B','Persona che scopre il progetto');
  const profileB=(await json(contextB,'/api/v1/review/me')).profile;
  assert.notEqual(profileB.id,profileA.id);
  await openResource(pageB,'route:home');
  assert.equal(await pageB.locator('#seen-button').getAttribute('aria-pressed'),'false');
  assert.equal(await pageB.locator('#tried-button').getAttribute('aria-pressed'),'false');
  assert.equal(await pageB.locator('#feedback-text').inputValue(),'');
  assert.equal(await pageB.locator('#saved-feedback .saved-note').count(),0);
  assert.equal((await records(contextB)).some(r=>['feedback','annotation'].includes(r.value?.type)),false);
  await noOverflow(pageB,768,'review-dialog');await closeResource(pageB);await noOverflow(pageB,768,'review-map');
  await waitSynced(pageB);await pageB.locator('#switch-person').click();
  await pageB.locator('#welcome').waitFor({state:'visible'});
  assert.equal((await json(contextB,'/api/v1/review/me')).profile,null);
  assert.equal(await pageB.locator('#reviewer-name').inputValue(),'');
  assert.equal((await json(contextA,'/api/v1/review/me')).profile.id,profileA.id);
  await check('a second participant has independent identity, feedback and progress; changing person clears that browser session without touching the first profile; tablet layout fits');

  await waitSynced(pageA);
  const resumedContext=await contextAt(390,844),resumed=await resumedContext.newPage();
  await resumed.goto(origin+'/daiana/');await resumed.locator('#join-form button:not([disabled])').waitFor();
  assert.equal((await json(resumedContext,'/api/v1/review/me')).profile,null);
  await resumed.locator('#resume-details summary').click();
  await resumed.locator('#resume-code').fill(codeA);
  await resumed.getByRole('button',{name:'Riprendi la mia revisione',exact:true}).click();
  await resumed.locator('#review-workspace').waitFor({state:'visible'});await waitSynced(resumed);
  assert.equal((await json(resumedContext,'/api/v1/review/me')).profile.id,profileA.id);
  assert.equal(await resumed.locator('#person-name').innerText(),profileA.name);
  assert.equal(await resumed.locator('#resume-code').inputValue(),'');
  assert.equal(resumed.url().includes(codeA),false);
  stored=await records(resumedContext);
  assert.ok(stored.some(r=>r.value?.type==='feedback'&&r.value.text===feedback));
  assert.ok(stored.some(r=>r.key==='draft:route:home'&&r.value.text===offlineDraft));
  const resumedProgress=progressIndex(stored,version).get('route:home');
  assert.equal(resumedProgress.seen,true);assert.equal(resumedProgress.tried,true);assert.equal(resumedProgress.deferred.note,deferred);
  await openResource(resumed,'route:home');
  assert.equal(await resumed.locator('#feedback-text').inputValue(),offlineDraft);
  assert.ok((await resumed.locator('#saved-feedback').innerText()).includes(feedback));
  for(const width of [390,320])await noOverflow(resumed,width,'review-dialog');
  await closeResource(resumed);
  for(const width of [390,320])await noOverflow(resumed,width,'review-map');
  await check('resume on a genuinely empty device restores the same server profile, feedback, draft and progress; mobile map and dialog fit 390/320 CSS px');

  await resumed.locator('#export-button').click();
  let downloadPromise=resumed.waitForEvent('download');await resumed.locator('#export-json').click();let file=await downloadPromise;
  const jsonPath=path.join(output,'synthetic-review-backup.json');await file.saveAs(jsonPath);
  const jsonText=await readFile(jsonPath,'utf8'),backup=JSON.parse(jsonText);
  assert.equal(backup.schema,'cric-review/3');assert.equal(backup.profile.id,profileA.id);
  assert.ok(backup.records.some(r=>r.value?.type==='feedback'&&r.value.text===feedback&&r.value.expected===expected&&r.value.impact===impact&&r.value.proposal===proposal));
  assert.ok(backup.records.some(r=>r.key==='draft:route:home'&&r.value.text===offlineDraft));
  const annotation=backup.annotations?.entries?.find(entry=>entry.kind==='annotation'&&entry.image?.dataUrl);
  assert.ok(annotation,'A real image must be available after server resume, not only a file reference');
  assert.ok(annotation.image.dataUrl.startsWith('data:image/png;base64,'));
  assert.equal(annotation.image.dataUrl,originalAnnotation.image.dataUrl,'Identical actual image bytes survive the server and a new device');
  assert.deepEqual(normalizedShapes(annotation.imageShapes),normalizedShapes(originalAnnotation.imageShapes));
  assert.equal(jsonText.includes(codeA),false);
  downloadPromise=resumed.waitForEvent('download');await resumed.locator('#export-html').click();file=await downloadPromise;
  const htmlPath=path.join(output,'synthetic-review-dossier.html');await file.saveAs(htmlPath);
  const html=await readFile(htmlPath,'utf8');
  assert.ok(html.includes('PROVA AUTOMATICA A'));assert.ok(html.includes('&lt;script&gt;'));
  assert.equal(html.includes('<script>'),false);assert.equal(html.includes(codeA),false);
  assert.ok(html.includes('data:image/png;base64,'));assert.ok(html.includes(deferred));
  await check('downloaded JSON and HTML preserve detailed feedback, unfinished draft, explicit progress and real image bytes after server resume, without the personal code');

  report.inventory={nativeUnique:catalog.counts.nativeResourcesUnique,editorialRecords:corpus.records.length,
    mapCards:catalog.counts.mapCards,uniqueExpandedCards:allItems.length,quickCards:quick.length};
  report.status='PASS';report.finishedAt=new Date().toISOString();
}catch(error){
  report.status='FAIL';report.error=error.stack;
  const failedPage=browser?.contexts().at(-1)?.pages().at(-1);
  if(failedPage&&!failedPage.isClosed()){
    report.visibleErrors=await failedPage.locator('#fatal,#identity-error,#workspace-error,#resource-error,#export-state,.ann-status[data-error="true"]').allTextContents().catch(()=>[]);
    await failedPage.screenshot({path:path.join(output,'failure.png'),animations:'disabled',mask:[failedPage.locator('#personal-code')]}).catch(()=>{});
  }
  throw error;
}
finally{
  await writeFile(path.join(output,'report.json'),JSON.stringify(report,null,2)+'\n');
  await browser?.close();server?.kill();
}
