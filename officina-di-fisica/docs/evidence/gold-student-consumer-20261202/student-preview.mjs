// Real native student consumer against an explicitly synthetic, disposable editorial fixture.
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import {createHash,randomBytes} from 'node:crypto';
import {spawn,spawnSync} from 'node:child_process';
import {once} from 'node:events';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';

const out=path.dirname(fileURLToPath(import.meta.url));
const root=path.join(out,'.runtime-3c31/officina-di-fisica');
const source=path.resolve(out,'../gold-complete-20261202');
const {chromium}=createRequire('/workspace/scratch/4b0b9a73354c/ardesia-cric/officina-di-fisica/package.json')('playwright');
const hash=raw=>createHash('sha256').update(raw).digest('hex');
const candidateRaw=await fs.readFile(path.join(out,'input/candidate-Q071.json'));
assert.equal(hash(candidateRaw),'0d254a9c33389b90b3c409838d39d561dff3fee7c9a0e21a60c062131a74c0a5');
const candidate=JSON.parse(candidateRaw),assets=JSON.parse(await fs.readFile(path.join(out,'input/candidate-assets.json'),'utf8'));
const data=await fs.mkdtemp(path.join(out,'temporary-data-'));
const env={...process.env,ASTRA_DATA:data,ASTRA_HOSTED:'0',ASTRA_HTTPS:'0',PYTHONDONTWRITEBYTECODE:'1'};
const report={status:'RUNNING',startedAt:new Date().toISOString(),scope:'Native student practice after a real UI attempt, using one explicitly local synthetic editorial fixture',candidateSha256:hash(candidateRaw),humanApproval:'NOT_RUN',publicOrPersistentPublication:'NONE',fixtureEditorialAction:'IMPORT_AND_PROMOTE_ONLY_IN_DISPOSABLE_SQLITE',requests:[],apiCalls:[],externalRequests:[],errors:[],findings:[],snapshots:[],measurements:[],steps:[],threshold:{figureMinimumFontCssPx:14,status:'local criterion, not a normative certification'}};
const runtimeFiles=['app.py','server/store.py','server/editor.py','server/web.py','server/application/publication.py','server/adapters/publication.py','server/application/study.py','server/learning.py','static/js/app.js','static/js/practice.js','static/js/ui.js','static/js/lettura.js','static/js/preferenze-lettura.js','static/style.css','static/index.html','multidiscipline/frontend.py','multidiscipline/web.py','multidiscipline/resource_frontend.py','content/C2.json'];
const sourceManifest=JSON.parse(await fs.readFile(path.join(source,'manifest.json'),'utf8'));
async function fingerprints(){return {runtime:Object.fromEntries(await Promise.all(runtimeFiles.map(async f=>[f,hash(await fs.readFile(path.join(root,f)))]))),frozenSource:Object.fromEntries(await Promise.all([...sourceManifest.files.map(f=>f.path),'manifest.json'].map(async f=>[f,hash(await fs.readFile(path.join(source,f)))])))};}
function snapshot(stage){
 const code=`import json,hashlib
from server import store
def digest(v):return hashlib.sha256(store.encode(v).encode()).hexdigest()
with store.connect() as db:
 names=[r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
 tables={}
 for name in names:
  rows=[list(r) for r in db.execute('SELECT * FROM '+name+' ORDER BY rowid')]
  tables[name]={'count':len(rows),'sha256':digest(rows)}
 published=store.published(db)
 result={'tables':tables,'headsExceptQ071Sha256':digest([list(r) for r in db.execute("SELECT id,live,draft FROM heads WHERE id!='C2-Q071' ORDER BY id")]),'versionsExceptQ071Sha256':digest([list(r) for r in db.execute("SELECT id,v,payload FROM versions WHERE id!='C2-Q071' ORDER BY id,v")]),'publishedExceptQ071Sha256':digest([r for r in published if r['id']!='C2-Q071']),'publishedCount':len(published),'q071Head':dict(db.execute("SELECT * FROM heads WHERE id='C2-Q071'").fetchone()),'q071Versions':[{'v':r[0],'payloadSha256':hashlib.sha256(r[1].encode()).hexdigest()} for r in db.execute("SELECT v,payload FROM versions WHERE id='C2-Q071' ORDER BY v")],'audit':[dict(r) for r in db.execute('SELECT actor,event,target,detail FROM audit ORDER BY seq')]}
 print(json.dumps(result))`;
 const r=spawnSync('python3',['-c',code],{cwd:root,env,encoding:'utf8'});assert.equal(r.status,0,r.stderr);const value={stage,...JSON.parse(r.stdout)};report.snapshots.push(value);return value;
}
let service,browser,base;
const logs=[];
async function api(context,route,payload){const r=payload===undefined?await context.request.get(base+route):await context.request.post(base+route,{headers:{'X-Astra-Request':'1'},data:payload});report.apiCalls.push({method:payload===undefined?'GET':'POST',path:route,status:r.status(),...(route==='/api/author/import'?{commit:payload.commit}:{})});assert.equal(r.status(),200,route+': '+await r.text());return r.json();}
function stableEditorial(a,b){for(const key of ['headsExceptQ071Sha256','versionsExceptQ071Sha256','publishedExceptQ071Sha256','publishedCount'])assert.deepEqual(a[key],b[key],key);assert.deepEqual(a.q071Versions[0],b.q071Versions[0],'Original v1 immutable');}
function sameLearning(a,b){for(const table of ['attempts','runs','reads','lab_events','exposed'])assert.deepEqual(a.tables[table],b.tables[table],table);}
async function pace(page,button){const response=page.waitForResponse(r=>new URL(r.url()).pathname==='/api/v1/me/reading-preferences'&&r.request().method()==='POST');await button.click();assert.equal((await response).status(),200);}
function stepView(){const feedback=document.querySelector('.feedback'),copy=feedback.querySelector('.copy');return {status:feedback.querySelector('.lettura-stato').textContent,visible:[...copy.children].flatMap((node,i)=>node.hidden?[]:[i]),totalBlocks:copy.children.length,firstVisibleText:[...copy.children].find(n=>!n.hidden)?.textContent,route:location.hash};}

try{
 report.head=spawnSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).stdout.trim();assert.equal(report.head,'3c31fe930efe7ab6cc62a15d8894df9735bdc234');
 report.worktreeStatusBefore=spawnSync('git',['status','--short'],{cwd:root,encoding:'utf8'}).stdout;assert.equal(report.worktreeStatusBefore,'');
 report.fingerprintsBefore=await fingerprints();report.scriptSha256=hash(await fs.readFile(fileURLToPath(import.meta.url)));
 const boot='from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
 service=spawn('python3',['-uc',boot],{cwd:root,env,stdio:['ignore','pipe','pipe']});service.stderr.on('data',x=>logs.push(String(x)));
 const [port]=await Promise.race([once(service.stdout,'data'),once(service,'exit').then(()=>{throw Error('Local server exited before port')})]);base='http://127.0.0.1:'+Number(String(port).trim());
 const seed=snapshot('seed_initialized');
 browser=await chromium.launch({executablePath:process.env.ASTRA_CHROME||'/tmp/chromium',args:['--enable-unsafe-swiftshader']});report.browser=browser.version();
 const author=await browser.newContext({locale:'it-IT'}),student=await browser.newContext({locale:'it-IT',viewport:{width:320,height:844},reducedMotion:'reduce'});
 const ticket=randomBytes(32).toString('base64url');
 const setup=spawnSync('python3',['-c',"from server.store import *;import sys\nwith connect() as db:db.execute('INSERT INTO tickets VALUES(?,?)',(sys.argv[1],NOW()+180))",hash(ticket)],{cwd:root,env,encoding:'utf8'});assert.equal(setup.status,0,setup.stderr);
 report.fixtureSetup={author:'owner seeded only in disposable local application; not a human approval identity',ticket:'one temporary hashed ticket inserted with normal local owner contract, consumed at /api/owner',sourceEdition:1,candidateUnversioned:true,assetCount:2};
 snapshot('local_ticket_created');await api(author,'/api/owner',{ticket});snapshot('local_author_authenticated');
 const authorState=await api(author,'/api/state');assert.equal(authorState.user.role,'autore');
 const original=await api(author,'/api/author/item/C2-Q071');assert.equal(original.base,1);assert.equal(original.head.live,1);assert.equal(original.head.draft,null);
 const pkg={schema:'astra/1',records:[{...candidate,baseVersion:original.base}],assets};
 report.fixtureImport=await api(author,'/api/author/import',{package:pkg,commit:true});assert.deepEqual(report.fixtureImport,{errors:[],count:1,saved:true});
 const imported=await api(author,'/api/author/item/C2-Q071');assert.equal(imported.head.live,1);assert.equal(imported.head.draft,2);const draft=snapshot('candidate_imported_as_fixture_draft');stableEditorial(seed,draft);
 report.fixturePromotion=await api(author,'/api/author/publish',{targets:{'C2-Q071':imported.head.draft}});assert.equal(report.fixturePromotion.count,1);
 const promoted=snapshot('fixture_candidate_promoted_in_temporary_database');assert.equal(promoted.q071Head.live,2);assert.equal(promoted.q071Head.draft,null);stableEditorial(seed,promoted);
 assert.deepEqual(promoted.audit.map(a=>[a.event,a.target,a.detail]),[['salvataggio bozza','C2-Q071','2'],['pubblicazione','C2-Q071','2']]);
 await api(student,'/api/demo',{});const studentState=await api(student,'/api/state');assert.equal(studentState.user.role,'lettore');assert.notEqual(studentState.user.id,authorState.user.id);assert.equal(studentState.user.email,'Quaderno di prova');report.student={role:studentState.user.role,distinctAccount:studentState.user.id!==authorState.user.id,demoAccountLabel:studentState.user.email,distinctContext:true,usesNormalDemoEndpoint:true,identityVerifiedThrough:'/api/state'};
 const beforeStart=snapshot('distinct_demo_student_created');
 const page=await student.newPage();page.setDefaultTimeout(15000);page.on('pageerror',e=>report.errors.push(e.message));
 student.on('request',r=>{const u=new URL(r.url());if(u.origin===base&&u.pathname.startsWith('/api/'))report.requests.push({method:r.method(),path:u.pathname});else if(u.protocol.startsWith('http')&&u.origin!==base)report.externalRequests.push(u.origin+u.pathname);});
 await page.goto(base+'/#materiale/C2-Q071/C2');await page.getByRole('button',{name:'Inizia il quesito',exact:true}).click();
 await page.locator('#response [name=value]').waitFor();report.practiceRoute=new URL(page.url()).hash;const runId=report.practiceRoute.split('/')[1];
 const started=await api(student,'/api/run/'+runId);assert.equal(started.items[0].id,'C2-Q071');assert.equal(started.items[0].version,2);assert.equal(started.items[0].type,'numeric');assert.equal(started.items[0].solution,undefined);assert.equal(started.items[0].key,undefined);assert.equal(await page.locator('.feedback').count(),0);
 const afterStart=snapshot('practice_started_no_answer');assert.equal(afterStart.tables.runs.count,beforeStart.tables.runs.count+1);assert.equal(afterStart.tables.attempts.count,beforeStart.tables.attempts.count);
 await page.locator('#response [name=value]').fill('4,2');await page.getByRole('button',{name:'Verifica risposta',exact:true}).click();
 await page.locator('.feedback').getByRole('heading',{name:'Rivediamo il ragionamento',exact:true}).waitFor();await page.locator('.feedback .lettura-strumenti').waitFor();
 const answered=await api(student,'/api/run/'+runId);const q=answered.items[0];assert.equal(q.sent,true);assert.equal(q.correct,false);assert.equal(q.answer,'4,2');assert.deepEqual(q.solution,candidate.blocks);assert.equal(q.error.target,'C2-L008');
 report.studentPayload={version:q.version,type:q.type,answer:q.answer,correct:q.correct,sent:q.sent,solutionSha256:hash(JSON.stringify(q.solution)),errorTarget:q.error.target};
 const afterAnswer=snapshot('one_real_ui_answer_recorded');assert.equal(afterAnswer.tables.attempts.count,beforeStart.tables.attempts.count+1);stableEditorial(promoted,afterAnswer);
 assert.equal(await page.locator('.feedback .copy > *').count(),candidate.blocks.length);assert.equal(await page.locator('.feedback .katex-error').count(),0);
 const items=assets.map(a=>({file:a.name,src:'/asset/'+a.id,svg:Buffer.from(a.data,'base64').toString('utf8')}));
 for(const width of[320,390]){
  await page.setViewportSize({width,height:844});await page.evaluate(()=>document.fonts.ready);
  const entry=await page.locator('.feedback').evaluate(el=>({width:innerWidth,pageOverflow:document.documentElement.scrollWidth-document.documentElement.clientWidth,feedbackOverflow:el.scrollWidth-el.clientWidth,feedbackWidth:el.getBoundingClientRect().width,formulas:[...el.querySelectorAll('.copy .math')].map(e=>({width:e.getBoundingClientRect().width,clientWidth:e.clientWidth,scrollWidth:e.scrollWidth,overflow:e.scrollWidth-e.clientWidth})),formulaCount:el.querySelectorAll('.copy .katex').length,firstText:el.querySelector('.copy').firstElementChild.textContent}));
  assert.equal(entry.formulaCount,candidate.blocks.filter(b=>b.type==='formula').length);assert.equal(entry.formulas.length,entry.formulaCount);assert.equal(entry.pageOverflow,0);assert.ok(entry.feedbackOverflow<=1);entry.figures=[];
  for(const item of items){
   const img=page.locator('.feedback img[src="'+item.src+'"]');await img.scrollIntoViewIfNeeded();await img.evaluate(el=>el.decode());
   const metric=await img.evaluate((el,{svg,file})=>{
    const r=el.getBoundingClientRect(),css=getComputedStyle(el),figure=el.closest('figure'),fr=figure.getBoundingClientRect();
    const num=v=>parseFloat(v)||0;
    const border={left:num(css.borderLeftWidth),right:num(css.borderRightWidth),top:num(css.borderTopWidth),bottom:num(css.borderBottomWidth)};
    const padding={left:num(css.paddingLeft),right:num(css.paddingRight),top:num(css.paddingTop),bottom:num(css.paddingBottom)};
    if(css.transform!=='none')throw Error('Image transform requires an additional measurement');
    const cw=r.width-border.left-border.right-padding.left-padding.right,ch=r.height-border.top-border.bottom-padding.top-padding.bottom;
    const xml=new DOMParser().parseFromString(svg,'image/svg+xml');if(xml.querySelector('parsererror'))throw Error('Invalid SVG XML');
    const root=xml.documentElement,vb=root.getAttribute('viewBox').split(/\s+/).map(Number),preserve=root.getAttribute('preserveAspectRatio')||'xMidYMid meet';
    if(preserve!=='xMidYMid meet')throw Error('Unexpected SVG preserveAspectRatio');
    for(const n of xml.querySelectorAll('[transform]'))if(!/^rotate\([^)]*\)$/.test(n.getAttribute('transform')))throw Error('Unexpected non-rotational SVG transform');
    let ow=cw,oh=ch;
    if(css.objectFit!=='fill'){
     const contain=Math.min(cw/el.naturalWidth,ch/el.naturalHeight),cover=Math.max(cw/el.naturalWidth,ch/el.naturalHeight);
     const k=css.objectFit==='contain'?contain:css.objectFit==='cover'?cover:css.objectFit==='none'?1:css.objectFit==='scale-down'?Math.min(1,contain):NaN;
     if(!Number.isFinite(k))throw Error('Unsupported object-fit');ow=el.naturalWidth*k;oh=el.naturalHeight*k;
    }
    const scale=Math.min(ow/vb[2],oh/vb[3]);
    const texts=[...xml.querySelectorAll('text')].map(n=>({text:n.textContent,fontSizeSvgUnits:Number(n.getAttribute('font-size')),fontFamily:n.getAttribute('font-family'),transform:n.getAttribute('transform'),effectiveFontCssPx:Number(n.getAttribute('font-size'))*scale}));
    if(texts.some(t=>!Number.isFinite(t.effectiveFontCssPx)||t.effectiveFontCssPx<=0))throw Error('Explicit font size required for this measurement');
    return {file,src:el.getAttribute('src'),alt:el.alt,caption:figure.querySelector('figcaption').textContent,image:{x:r.x,y:r.y,width:r.width,height:r.height,naturalWidth:el.naturalWidth,naturalHeight:el.naturalHeight,clientWidth:el.clientWidth,clientHeight:el.clientHeight,computedWidth:css.width,computedHeight:css.height,objectFit:css.objectFit,objectPosition:css.objectPosition,cssAspectRatio:css.aspectRatio,renderedAspectRatio:r.width/r.height,intrinsicAspectRatio:el.naturalWidth/el.naturalHeight,border,padding},svg:{viewBox:vb,preserveAspectRatio:preserve,objectWidth:ow,objectHeight:oh,paintedWidth:vb[2]*scale,paintedHeight:vb[3]*scale,letterboxX:(ow-vb[2]*scale)/2,letterboxY:(oh-vb[3]*scale)/2,effectiveScale:scale},figure:{width:fr.width,left:fr.left,right:fr.right,overflow:figure.scrollWidth-figure.clientWidth},texts,minimumEffectiveFontCssPx:Math.min(...texts.map(t=>t.effectiveFontCssPx)),method:'Measured real image content box plus object-fit and SVG viewBox meet transform; source XML read without insertion. Internal text DOM/getScreenCTM is not exposed by img. All text font sizes are explicit; only a rotation is present.'};
   },{svg:item.svg,file:item.file});
   entry.figures.push(metric);
  }
  entry.screenshot='feedback-'+width+'.png';await page.locator('.feedback').screenshot({path:path.join(out,entry.screenshot),animations:'disabled'});
  report.measurements.push(entry);
  for(const f of entry.formulas)if(f.overflow>1)report.findings.push({kind:'FORMULA_HORIZONTAL_SCROLL',width,overflow:f.overflow});
  for(const f of entry.figures)if(f.minimumEffectiveFontCssPx<14)report.findings.push({kind:'FIGURE_LOCAL_FONT_CRITERION',width,file:f.file,actual:f.minimumEffectiveFontCssPx});
  const controls=page.locator('.feedback .lettura-strumenti');await pace(page,controls.getByRole('button',{name:'Un passaggio alla volta',exact:true}));
  const states=[await page.evaluate(stepView)];
  if(width===320){while(!(await controls.getByRole('button',{name:'Avanti',exact:true}).isDisabled())){await controls.getByRole('button',{name:'Avanti',exact:true}).click();states.push(await page.evaluate(stepView));}}
  else{await controls.getByRole('button',{name:'Avanti',exact:true}).click();states.push(await page.evaluate(stepView));}
  const covered=states.flatMap(s=>s.visible);if(width===320)assert.deepEqual(covered,Array.from({length:candidate.blocks.length},(_,i)=>i),'Each original block is accessible exactly once across all steps');
  report.steps.push({width,states});await page.locator('.feedback').screenshot({path:path.join(out,'steps-'+width+'.png'),animations:'disabled'});
  await pace(page,controls.getByRole('button',{name:'Mostra tutto',exact:true}));assert.equal((await page.evaluate(stepView)).visible.length,candidate.blocks.length);
 }
 const afterReading=snapshot('reading_modes_used');sameLearning(afterAnswer,afterReading);
 const controls=page.locator('.feedback .lettura-strumenti');await pace(page,controls.getByRole('button',{name:'Un passaggio alla volta',exact:true}));await controls.getByRole('button',{name:'Avanti',exact:true}).click();
 report.beforeRecovery=await page.evaluate(stepView);
 const recovery=page.getByRole('link',{name:'Rileggi la spiegazione',exact:true});report.recoveryHref=await recovery.getAttribute('href');assert.equal(report.recoveryHref,'#materiale/C2-L008');await recovery.click();
 await page.getByRole('heading',{name:'Perché il raggio conta quattro volte',exact:true}).waitFor();
 report.lessonRoute=new URL(page.url()).hash;report.directReturnLinks=await page.locator('a').evaluateAll((nodes,route)=>nodes.filter(a=>a.getAttribute('href')===route).map(a=>a.textContent),report.practiceRoute);
 if(!report.directReturnLinks.length)report.findings.push({kind:'NO_EXPLICIT_PRACTICE_RETURN_LINK',from:report.practiceRoute,recovery:report.lessonRoute,observation:'Recovery opens the correct lesson without carrying a return route; no link to this practice run was found. Browser history was tested separately.'});
 await page.screenshot({path:path.join(out,'recovery-lesson-390.png'),animations:'disabled'});snapshot('recovery_lesson_opened');
 await page.goBack();await page.locator('.feedback .lettura-stato').waitFor();report.afterHistoryBack=await page.evaluate(stepView);assert.equal(new URL(page.url()).hash,report.practiceRoute);
 const returned=await api(student,'/api/run/'+runId);assert.deepEqual(returned.items[0],answered.items[0]);
 if(report.afterHistoryBack.status!==report.beforeRecovery.status)report.findings.push({kind:'STEP_POSITION_RESTARTS_ON_RETURN',before:report.beforeRecovery.status,after:report.afterHistoryBack.status,observation:'Reading mode persists; the position inside this solution does not. Recorded answer and full solution are preserved.'});
 await page.reload();await page.locator('.feedback .lettura-stato').waitFor();report.afterReload=await page.evaluate(stepView);assert.deepEqual((await api(student,'/api/run/'+runId)).items[0],answered.items[0]);
 await page.locator('.feedback').screenshot({path:path.join(out,'returned-feedback-390.png'),animations:'disabled'});
 const afterReturn=snapshot('browser_history_and_reload_completed');sameLearning(afterAnswer,afterReturn);stableEditorial(promoted,afterReturn);
 report.fingerprintsAfter=await fingerprints();assert.deepEqual(report.fingerprintsAfter,report.fingerprintsBefore);assert.deepEqual(report.errors,[]);
 report.databaseDeltas=report.snapshots.slice(1).map((snapshot,i)=>({from:report.snapshots[i].stage,to:snapshot.stage,changedTables:Object.keys(snapshot.tables).filter(name=>snapshot.tables[name].sha256!==report.snapshots[i].tables[name]?.sha256).map(name=>({table:name,before:report.snapshots[i].tables[name]?.count??0,after:snapshot.tables[name].count}))}));
 report.status=report.findings.length?'OBSERVED_WITH_FINDINGS':'OBSERVED';
 console.log(JSON.stringify({status:report.status,browser:report.browser,measurements:report.measurements.map(x=>({width:x.width,formulas:x.formulaCount,formulaOverflow:x.formulas.map(f=>f.overflow),figureMinimum:x.figures.map(f=>f.minimumEffectiveFontCssPx)})),stepStates:report.steps.map(s=>({width:s.width,count:s.states.length})),findings:report.findings},null,2));
}catch(error){report.status='ERROR';report.failure=error.stack;try{snapshot('failure_boundary')}catch{};console.error(error.stack);process.exitCode=1;}
finally{
 if(browser)await browser.close();if(service){service.kill('SIGTERM');await once(service,'exit').catch(()=>{});}
 await fs.rm(data,{recursive:true,force:true});report.temporaryDatabaseRemoved=true;report.completedAt=new Date().toISOString();
 await fs.writeFile(path.join(out,'report.json'),JSON.stringify(report,null,2)+'\n');await fs.writeFile(path.join(out,'server.log'),logs.join(''));
}
