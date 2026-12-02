// One ephemeral author preview. No draft save, publication, runtime patch or mock transport.
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import {createHash,randomBytes} from 'node:crypto';
import {spawn,spawnSync} from 'node:child_process';
import {once} from 'node:events';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';

const out=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(out,'../.runtime-3c31/officina-di-fisica');
const proposal=path.resolve(out,'../source-gold');
const candidate=JSON.parse(await fs.readFile(path.resolve(out,'../candidate-Q071.json'),'utf8'));
const candidateAssets=JSON.parse(await fs.readFile(path.resolve(out,'../candidate-assets.json'),'utf8'));
const {chromium}=createRequire('/workspace/scratch/4b0b9a73354c/ardesia-cric/officina-di-fisica/package.json')('playwright');
const data=await fs.mkdtemp(path.join(out,'temporary-data-'));
const env={...process.env,ASTRA_DATA:data,ASTRA_HOSTED:'0',ASTRA_HTTPS:'0',PYTHONDONTWRITEBYTECODE:'1'};
const report={status:'RUNNING',startedAt:new Date().toISOString(),mode:'ephemeral local author preview, unsaved working copy',measurements:[],errors:[],requests:[],threshold:{minimumEffectiveFontCssPx:14,status:'local proposal criterion, not a WCAG certification'},scope:'Full unversioned candidate in real author UI; not saved, adopted, scientifically approved or published; no inherited corpus CI',commands:{run:'ASTRA_CHROME=/tmp/chromium node review/gold-complete-20261202/preview/preview.mjs'}};
const runtimeFiles=['app.py','static/js/editor.js','static/js/ui.js','static/js/lettura.js','static/js/app.js','static/js/account.js','static/style.css','static/index.html','server/editor.py','server/web.py','server/store.py','server/domain/authoring.py','server/application/publication.py','multidiscipline/frontend.py','multidiscipline/web.py','multidiscipline/resource_frontend.py','multidiscipline/static/discipline.css','content/C2.json'];
const sourceFiles=['README.md','generate.py','q071-sezioni.svg','q071-pressione.svg','q071-sezioni.png','q071-pressione.png','calculation.json','q071-pressione.csv'];
const hash=b=>createHash('sha256').update(b).digest('hex');
async function fingerprints(){return {runtime:Object.fromEntries(await Promise.all(runtimeFiles.map(async file=>[file,hash(await fs.readFile(path.join(root,file)))]))),proposal:Object.fromEntries(await Promise.all(sourceFiles.map(async file=>[file,hash(await fs.readFile(path.join(proposal,file)))])))};}
function dbSnapshot(){
  const script="import json,hashlib\nfrom server.store import connect\nwith connect() as db:\n heads=[list(r) for r in db.execute('SELECT id,live,draft FROM heads ORDER BY id')]\n versions=[list(r) for r in db.execute('SELECT id,v,payload FROM versions ORDER BY id,v')]\n target=[{'version':r[0],'payloadSha256':hashlib.sha256(r[1].encode()).hexdigest()} for r in db.execute(\"SELECT v,payload FROM versions WHERE id='C2-Q071' ORDER BY v\")]\n result={'head':dict(db.execute(\"SELECT * FROM heads WHERE id='C2-Q071'\").fetchone()),'versions':target,'headsSha256':hashlib.sha256(json.dumps(heads).encode()).hexdigest(),'allVersionsSha256':hashlib.sha256(json.dumps(versions).encode()).hexdigest(),'assets':db.execute('SELECT count(*) FROM assets').fetchone()[0],'counts':{t:db.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in ['attempts','runs','reads','lab_events']}}\n print(json.dumps(result))";
  const r=spawnSync('python3',['-c',script],{cwd:root,env,encoding:'utf8'});assert.equal(r.status,0,r.stderr);return JSON.parse(r.stdout);
}
function layoutRead(){
 const p=document.querySelector('#edit-preview'),r=p.getBoundingClientRect();
 return {viewport:{width:innerWidth,height:innerHeight},page:{clientWidth:document.documentElement.clientWidth,scrollWidth:document.documentElement.scrollWidth,overflow:document.documentElement.scrollWidth-document.documentElement.clientWidth},preview:{width:r.width,height:r.height,left:r.left,right:r.right,clientWidth:p.clientWidth,scrollWidth:p.scrollWidth,overflow:p.scrollWidth-p.clientWidth},route:location.hash};
}
async function api(context,base,route){const r=await context.request.get(base+route);assert.equal(r.status(),200,route);return r.json();}
let service,browser,base;
const serviceLog=[];
try{
 report.head=spawnSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).stdout.trim();
 assert.equal(report.head,'3c31fe930efe7ab6cc62a15d8894df9735bdc234');
 report.nativeBaseline='3c31fe930efe7ab6cc62a15d8894df9735bdc234';
 const unchanged=spawnSync('git',['diff','--exit-code',report.nativeBaseline,'--',...runtimeFiles],{cwd:root,encoding:'utf8'});assert.equal(unchanged.status,0,unchanged.stdout);
 report.worktreeStatusAtStart=spawnSync('git',['status','--short'],{cwd:root,encoding:'utf8'}).stdout;
 report.note='Dedicated detached checkout of the exact canonical commit. Actual runtime file bytes and clean baseline diff are bound here; no prior CI is inherited.';
 report.fingerprintsBefore=await fingerprints();
 report.scriptSha256=hash(await fs.readFile(fileURLToPath(import.meta.url)));
 const boot='from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
 service=spawn('python3',['-uc',boot],{cwd:root,env,stdio:['ignore','pipe','pipe']});
 service.stderr.on('data',x=>serviceLog.push(String(x)));
 const [port]=await once(service.stdout,'data');base='http://127.0.0.1:'+Number(String(port).trim());
 browser=await chromium.launch({executablePath:process.env.ASTRA_CHROME||'/tmp/chromium',args:['--enable-unsafe-swiftshader']});
 report.browser=browser.version();
 const context=await browser.newContext({viewport:{width:390,height:844},locale:'it-IT',reducedMotion:'reduce'});
 const page=await context.newPage();page.setDefaultTimeout(15000);
 page.on('pageerror',e=>report.errors.push(e.message));
 context.on('request',r=>{const u=new URL(r.url());if(u.origin===base&&u.pathname.startsWith('/api/'))report.requests.push({method:r.method(),path:u.pathname,...(u.pathname==='/api/author/import'?{commit:r.postDataJSON()?.commit}: {})});});
 const ticket=randomBytes(32).toString('base64url');
 const prepared=spawnSync('python3',['-c',"from server.store import *;import sys\nwith connect() as db:db.execute('INSERT INTO tickets VALUES(?,?)',(sys.argv[1],NOW()+180))",hash(ticket)],{cwd:root,env,encoding:'utf8'});
 assert.equal(prepared.status,0,prepared.stderr);
 await page.goto(base+'/#autore-accesso/'+ticket);await page.waitForURL('**/#autore');
 await page.goto(base+'/#autore/modifica/C2-Q071');await page.locator('#show-preview').waitFor();
 await page.waitForFunction(()=>!document.querySelector('main').hasAttribute('aria-busy'));
 const original=await api(context,base,'/api/author/item/C2-Q071');
 report.reference={id:original.record.id,title:original.record.title,base:original.base,head:original.head,blocks:original.record.blocks.map(b=>b.type)};
 report.databaseBefore=dbSnapshot();assert.equal(original.head.live,1);assert.equal(original.head.draft,null);
 await page.getByRole('button',{name:'Anteprima',exact:true}).click();
 report.baseline=[];
 for(const width of[320,390]){await page.setViewportSize({width,height:844});await page.evaluate(()=>document.fonts.ready);report.baseline.push(await page.evaluate(layoutRead));}
 await page.locator('[data-close-preview]').click();
 // Schema preflight is the real canonical importer with commit:false.
 const preflightPackage={schema:'astra/1',records:[{...candidate,baseVersion:original.base}],assets:candidateAssets};
 const preflight=await context.request.post(base+'/api/author/import',{headers:{'X-Astra-Request':'1'},data:{package:preflightPackage,commit:false}});
 assert.equal(preflight.status(),200,await preflight.text());report.preflight=await preflight.json();
 report.requests.push({method:'POST',path:'/api/author/import',commit:false,transport:'Playwright APIRequestContext, actual HTTP'});
 assert.deepEqual(report.preflight,{errors:[],count:1,saved:false});
 report.previewBase=original.base;report.proposalAssignedVersion=null;
 const fill=async(key,value)=>{const field=page.locator('[data-key="'+key+'"]');await field.fill(value);await field.blur();};
 await fill('prompt',candidate.prompt);
 await fill('error.message',candidate.error.message);
 await fill('error.target',candidate.error.target);
 while(await page.locator('[data-path^="blocks."][data-op="remove"]').count())
   await page.locator('[data-path^="blocks."][data-op="remove"]').last().click();
 const items=[];report.uploads=[];
 for(let index=0;index<candidate.blocks.length;index++){
  const block=candidate.blocks[index];
  await page.locator('[data-type-for="blocks"]').selectOption(block.type);
  await page.locator('[data-add-block="blocks"]').click();
  if(block.type==='figure'){
   const asset=candidateAssets.find(a=>'/asset/'+a.id===block.src);assert.ok(asset);
   const response=page.waitForResponse(r=>r.url()===base+'/api/author/upload'&&r.request().method()==='POST');
   await page.locator('[data-upload="blocks.'+index+'"]').setInputFiles(path.join(proposal,asset.name));
   const uploaded=await response;assert.equal(uploaded.status(),200,await uploaded.text());const payload=await uploaded.json();
   await page.getByText('File collegato alla copia di lavoro.',{exact:true}).waitFor();
   const raw=await fs.readFile(path.join(proposal,asset.name));assert.equal(payload.src,block.src);
   const fetched=await context.request.get(base+payload.src);assert.equal(fetched.status(),200);assert.equal(hash(await fetched.body()),hash(raw));
   report.uploads.push({file:asset.name,src:payload.src,sha256:hash(raw),bytes:raw.length,caption:block.text});
   items.push({file:asset.name,src:payload.src,svg:raw.toString('utf8')});
  }
  await fill('blocks.'+index+'.text',block.text);
 }
 const workingCopy=await page.evaluate(()=>Object.entries(localStorage).filter(([key])=>key.startsWith('astra-autore|')&&key.includes('|C2-Q071|')).map(([key,value])=>JSON.parse(value)));
 assert.equal(workingCopy.length,1);const actual={...workingCopy[0].record};report.inheritedEditorialMetadata={version:actual.version,review:actual.review};delete actual.version;delete actual.review;
 assert.deepEqual(actual,candidate,'All student-facing fields and all candidate blocks must reach the native author working copy');
 report.workingCopySha256=hash(JSON.stringify(actual));report.blockCounts={total:candidate.blocks.length,formulas:candidate.blocks.filter(b=>b.type==='formula').length,figures:items.length};
 await fs.writeFile(path.join(out,'observed-working-copy.json'),JSON.stringify(actual,null,2)+'\n');
 await page.getByRole('button',{name:'Anteprima',exact:true}).click();
 await page.locator('#edit-preview .reader.preview').waitFor();
 assert.equal(await page.locator('#edit-preview .figure img').count(),2);
 assert.equal(await page.locator('#edit-preview .katex-error').count(),0);
 assert.equal(await page.locator('#edit-preview .lettura-contenuto .katex').count(),candidate.blocks.filter(b=>b.type==='formula').length);
 assert.equal(await page.locator('#edit-preview .lettura-strumenti').count(),0,'This author preview has no step selector; the student consumer of this new solution remains NOT_RUN');
 report.formulasRendered=await page.locator('#edit-preview .lettura-contenuto .katex').count();
 report.plainText=await page.locator('#edit-preview').innerText();
 // Let the real upload toast expire so screenshots do not cover the diagram.
 await page.waitForFunction(()=>document.querySelector('#toast')?.textContent==='');
 for(const width of[320,390]){
  await page.setViewportSize({width,height:844});await page.evaluate(()=>document.fonts.ready);
  const entry={...await page.evaluate(layoutRead),figures:[]};
  for(const item of items){
   const img=page.locator('#edit-preview img[src="'+item.src+'"]');await img.scrollIntoViewIfNeeded();
   await img.evaluate(async el=>{if(!el.complete)await new Promise((ok,no)=>{el.addEventListener('load',ok,{once:true});el.addEventListener('error',no,{once:true});});await el.decode();});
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
   metric.meetsLocal14pxCriterion=metric.minimumEffectiveFontCssPx>=13.9;entry.figures.push(metric);
  }
  entry.screenshots={preview:'preview-'+width+'.png',viewport:'viewport-'+width+'-graph.png'};
  await page.screenshot({path:path.join(out,entry.screenshots.viewport),animations:'disabled'});
  await page.locator('#edit-preview').screenshot({path:path.join(out,entry.screenshots.preview),animations:'disabled'});
  entry.formulaBoxes=await page.locator('#edit-preview .lettura-contenuto .math').evaluateAll(nodes=>nodes.map(el=>({width:el.getBoundingClientRect().width,scrollWidth:el.scrollWidth,clientWidth:el.clientWidth,overflow:el.scrollWidth-el.clientWidth})));
  assert.ok(entry.page.overflow<=1,'No horizontal overflow of full page');assert.ok(entry.preview.overflow<=1,'No horizontal overflow of full preview');
  assert.equal(entry.formulaBoxes.length,candidate.blocks.filter(b=>b.type==='formula').length,'All candidate formulas must have measured native math boxes');
  assert.ok(entry.formulaBoxes.every(f=>f.overflow<=1),'Every displayed formula fits without horizontal scrolling');
  report.measurements.push(entry);
 }
 await page.locator('[data-close-preview]').click();
 assert.equal(await page.locator('#edit-preview').isVisible(),false);
 assert.equal(await page.locator('[data-key="prompt"]').inputValue(),candidate.prompt);
 assert.equal(await page.locator('[data-key="blocks.'+(candidate.blocks.length-1)+'.text"]').inputValue(),candidate.blocks.at(-1).text);
 assert.equal(await page.locator('#show-preview').evaluate(el=>el===document.activeElement),true);
 await page.getByRole('button',{name:'Anteprima',exact:true}).click();
 assert.equal(await page.locator('#edit-preview .lettura-contenuto .katex').count(),candidate.blocks.filter(b=>b.type==='formula').length);
 report.returnToWorkingCopy=true;
 const current=await api(context,base,'/api/author/item/C2-Q071');assert.deepEqual(current,original);
 report.databaseAfter=dbSnapshot();
 for(const field of['head','versions','headsSha256','allVersionsSha256','counts'])assert.deepEqual(report.databaseAfter[field],report.databaseBefore[field]);
 assert.equal(report.databaseAfter.assets,report.databaseBefore.assets+2);
 assert.ok(!report.requests.some(r=>r.method==='POST'&&/^\/api\/author\/(save|publish|restore|withdraw)$/.test(r.path)));
 assert.ok(!report.requests.some(r=>r.path==='/api/author/import'&&r.commit!==false));
 assert.equal(report.requests.filter(r=>r.path==='/api/author/import').length,1);
 report.fingerprintsAfter=await fingerprints();assert.deepEqual(report.fingerprintsAfter,report.fingerprintsBefore);
 report.previewWorkingCopyOnly=true;report.savedDraft=false;report.published=false;report.v1Unchanged=true;
 report.findings=report.measurements.flatMap(v=>v.figures.filter(f=>!f.meetsLocal14pxCriterion).map(f=>({width:v.viewport.width,file:f.file,minimumEffectiveFontCssPx:f.minimumEffectiveFontCssPx,criterionCssPx:14})));
 report.status=report.findings.length?'OBSERVED_WITH_READABILITY_FINDING':'OBSERVED';
 console.log(JSON.stringify({status:report.status,browser:report.browser,measurements:report.measurements.map(v=>({width:v.viewport.width,pageOverflow:v.page.overflow,previewOverflow:v.preview.overflow,figures:v.figures.map(f=>({file:f.file,width:f.image.width,height:f.image.height,minimumEffectiveFontCssPx:f.minimumEffectiveFontCssPx,letterboxX:f.svg.letterboxX,letterboxY:f.svg.letterboxY}))})),v1Unchanged:report.v1Unchanged},null,2));
}catch(error){report.status='ERROR';report.failure=error.stack;console.error(error.stack);process.exitCode=1;}
finally{
 if(browser)await browser.close();if(service){service.kill('SIGTERM');await once(service,'exit').catch(()=>{});}
 await fs.rm(data,{recursive:true,force:true});report.temporaryDataRemoved=true;report.completedAt=new Date().toISOString();
 await fs.writeFile(path.join(out,'report.json'),JSON.stringify(report,null,2)+'\n');
 await fs.writeFile(path.join(out,'server.log'),serviceLog.join(''));
}
