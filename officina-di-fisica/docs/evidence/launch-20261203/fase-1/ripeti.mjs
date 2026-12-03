// Eseguire contro un checkout Git del prodotto. Solo loopback e archivio temporaneo.
import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { createHash, randomBytes } from 'node:crypto';
import { once } from 'node:events';
import fs from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';
import { performance } from 'node:perf_hooks';

const [productPath, outputPath] = process.argv.slice(2);
assert.ok(productPath && outputPath, 'Uso: node ripeti.mjs /percorso/officina-di-fisica /directory-output-vuota');
const root = path.resolve(productPath);
const out = path.resolve(outputPath);
await fs.mkdir(out, { recursive: true });
assert.equal((await fs.readdir(out)).length, 0, 'Usare una nuova directory di output.');
const screens = path.join(out, 'schermate');
await fs.mkdir(screens);
const { chromium, webkit } = createRequire(path.join(root, 'package.json'))('playwright');
const secret = () => randomBytes(24).toString('base64url');
const tutor = { email:'tutor-c2@example.invalid', password:secret() };
const studente = { email:'studente-c2@example.invalid', password:secret() };
const external = { email:'esterno-c2@example.invalid', password:secret() };
const benchID = 'SIM-C2-L004-03';
const materialTitle = { 'C2-E001':'Dal campione al materiale', 'C2-L001':'Distribuire massa e forza', 'C2-L004':'Guardare il volume spostato', 'C2-E007':'La parte che emerge' };
const title = 'Fluidi · Il blocco che galleggia';
const instruction = 'Hai ottenuto 360 cm³: indica sulla figura la parte che sposta acqua. Al bilancio peso–spinta corrisponde il volume immerso. Per rispondere alla domanda sottrailo al totale. Riapri «La parte che emerge» (C2-E007) e la simulazione «Condizioni di galleggiamento e immersione» della lezione C2-L004. Con V = 450 cm³ e acqua a 1000 kg/m³, distingui volume immerso ed emerso per 800 e 900 kg/m³. Scrivi quale cresce e perché. Salva la tua osservazione nel quaderno.';
const wrong = 'Prima risposta a C2-E007. Il blocco è di 450 cm³. Calcolo 0,80 × 450 = 360 cm³ e consegno 360 cm³ come volume emerso.';
const corrected = 'C2-E007, correzione. A 800 kg/m³ il rapporto 0,80 riguarda il volume immerso. Su 450 cm³ sono immersi 360 cm³ ed emersi 90 cm³. A 900 kg/m³ il peso cresce a parità di volume. La spinta lo equilibra spostando più acqua: 405 cm³ immersi, 45 cm³ emersi.';
const h = (s) => createHash('sha256').update(s).digest('hex');
const now = () => new Date().toISOString();
function git(...args) {
  const r = spawnSync('git', args, {cwd:root, encoding:'utf8'});
  assert.equal(r.status, 0, r.stderr);
  return r.stdout.trim();
}
const head = git('rev-parse', 'HEAD');
const historical=head==='ac3084e015fea78e346527952bf7ecad6b064c0a';
const touched = git('status', '--porcelain', '--untracked-files=no', '--', '.');
assert.equal(touched, '', 'Il package deve corrispondere al commit dichiarato.');
const data = await fs.mkdtemp(path.join(tmpdir(), 'cric-incontro-c2-'));
const env = { PATH:process.env.PATH, LANG:'en_US.UTF-8', PYTHONIOENCODING:'utf-8', PYTHONDONTWRITEBYTECODE:'1', ASTRA_DATA:data, ASTRA_HOSTED:'0', OFFICINA_COMMIT:head };
const report = {startedUtc:now(), product:{sha:head,tree:git('rev-parse','HEAD^{tree}')}, mode:'verifica', persistence:'SQLite locale inizialmente vuoto', steps:[], readings:{}, access:{}, snapshots:{}, pageErrors:[], physics:[], screenshots:[]};
let server, browser, otherBrowser, base, studentId, materialUrl, teacherTask;
report.readerPath=historical?'base originale: indice E007 → L004 → banco':'richiesto dopo #375: E007 → simulazioni di L004 → banco';
const names = new WeakMap();
let current;
function tier(p) { return names.get(p) || 'fixture'; }
function safeRoute(page) {
  return new URL(page.url()).hash.replace(/(#raccolta\/).*/, '$1[locale]');
}
async function step(p, action, callback) {
  const t = performance.now();
  console.log('Passaggio', report.steps.length+1, action);
  const event = {n:report.steps.length+1, utc:now(), actor:tier(p), action, gestures:[], waitMs:0};
  report.steps.push(event); current=event;
  try { await callback(); event.result='osservato'; }
  catch (e) { event.result='interrotto'; throw e; }
  finally { event.durationMs=Math.round(performance.now()-t); event.route=safeRoute(p); current=null; }
}
async function wait(loc) {
  const t=performance.now();
  await loc.waitFor({state:'visible'});
  if(current)current.waitMs+=Math.round(performance.now()-t);
}
async function act(type, label, action) {
  const t=performance.now();
  await action();
  if(current) current.gestures.push({type,label,ms:Math.round(performance.now()-t)});
}
const click = (loc,label) => act('clic',label,()=>loc.click());
const fill = (loc,value,label) => act('immissione',label,()=>loc.fill(value));
const press = (loc,key,label) => act('tasto',label,()=>loc.press(key));
const nav = (p,route,label) => act('apertura',label,()=>p.goto(base+'/#'+route));
const button=(p,name)=>p.getByRole('button',{name,exact:true});
const link=(p,name)=>p.getByRole('link',{name,exact:true});
const ready=(p,id)=>wait(p.getByRole('heading',{name:materialTitle[id],exact:true}));
const status=(p,t)=>wait(p.getByText(t,{exact:true}));
async function shot(p, name, target) {
  await p.evaluate(()=>document.fonts.ready);
  if (!historical && !['05-esempio-e-percorso','05b-simulazioni-di-l004','11-banco-tutor-900','15-lavoro-su-secondo-contesto'].includes(name)) return;
  const file=path.join(screens,name+'.png');
  if (target) { await target.screenshot({path:file, animations:'disabled'}); }
  else { await p.screenshot({path:file, animations:'disabled'}); }
  const bytes=await fs.readFile(file);
  report.screenshots.push({file:'schermate/'+name+'.png',step:report.steps.at(-1).n,actor:tier(p),sha256:h(bytes),width:bytes.readUInt32BE(16),height:bytes.readUInt32BE(20)});
}
async function newPage(engine, actor, options={}) {
  const c=await engine.newContext({locale:'it-IT',timezoneId:'Europe/Rome',viewport:{width:1366,height:900},reducedMotion:'reduce',...options});
  const p=await c.newPage(); p.setDefaultTimeout(30000); names.set(p,actor);
  p.on('pageerror',()=>report.pageErrors.push({actor,step:report.steps.at(-1)?.n}));
  return p;
}
async function http(p, suffix) {
  const res=await p.context().request.get(base+'/api/'+suffix);
  return {status:res.status(),body:await res.json()};
}
async function account(p, person, register=false) {
  await nav(p,'accedi/'+(register?'nuovo':'entra')+'/studio','Ingresso personale dal quaderno');
  await wait(p.locator('#auth')); await fill(p.getByLabel('Email',{exact:true}),person.email,'Email sintetica');
  await fill(p.getByLabel('Password',{exact:true}),person.password,'Password effimera');
  await click(button(p,register?'Crea account':'Accedi'),register?'Crea account':'Accedi');
  await wait(button(p,'Aggiorna il quaderno'));
}
async function access(p, key, expected) {
  const map={};
  for(const [id,code] of Object.entries(expected)) {
    const response=await http(p,'item/'+id); assert.equal(response.status,code,id);
    map[id]={http:response.status,...(code===200?{v:response.body.version,kind:response.body.kind}:{})};
  }
  report.access[key]=map;
}
async function snap(p, label) {
  const r=await http(p,'studio'); assert.equal(r.status,200);
  const s=r.body;
  const snap={reads:s.reads.map(x=>[x.id,x.v]).sort(),notes:s.notes.map(x=>({lab:x.lab,note:x.note,prediction:x.prediction,parameters:JSON.parse(x.parameters),fields:Object.keys(x).sort()})).sort((a,b)=>a.note.localeCompare(b.note)),labCount:s.labCount,runs:s.lastRuns.length,skills:Object.keys(s.skills).sort(),orders:s.orders.map(o=>({course:o.course,offer:o.offer,mode:o.mode,cents:o.cents,state:o.state}))};
  report.snapshots[label]=snap; return snap;
}
async function mark(p) {
  await click(button(p,'Segna come letta'),'Segna come letta');
  await wait(button(p,'Lettura registrata'));
}
async function lookup(p,id) {
  await nav(p,'percorsi/cerca','Cerca nel catalogo');
  const search=p.locator('form [name=q]'); await wait(search); await fill(search,id,'ID assegnato '+id);
  await act('invio','Cerca '+id,()=>search.press('Enter'));
  const result=p.locator('[data-result="'+id+'"]'); await wait(result); await click(result,'Risultato '+id);
}
async function openBenchFromLesson(p) {
  const a=p.locator('.reader a[href^="#banco/'+benchID+'/"]');
  const all=button(p,'Mostra tutto');
  if(await all.isVisible())await click(all,'Mostra tutta la lezione per raggiungere il banco nella seconda parte');
  await wait(a); await click(a,'Condizioni di galleggiamento e immersione');
  await wait(p.locator('[data-predict]'));
}
async function openBenchFromExample(p) {
  const subject=p.locator('.reader a[href="#laboratori/C2/C2-L004"]');
  const other=p.locator('.reader a[href="#lab/LAB-C2/C2"]');
  if(historical) {
    assert.equal(await subject.count(),0); assert.equal(await other.count(),1);
    const indexLink=p.locator('.index a[href="#materiale/C2-L004/C2"]');
    if(!await indexLink.isVisible())await click(p.locator('.index summary'),'Apri l’indice del modulo');
    await click(indexLink,'L004 dall’indice di E007'); await ready(p,'C2-L004');
    await openBenchFromLesson(p);
  } else {
    assert.equal(await other.count(),0); await wait(subject); await click(subject,'Simulazioni 3D della lezione di E007');
    const experiment=p.locator('a[href^="#banco/'+benchID+'/"]'); await wait(experiment);
    if(!report.screenshots.some(x=>x.file.endsWith('/05b-simulazioni-di-l004.png'))) await shot(p,'05b-simulazioni-di-l004',p.locator('main'));
    await click(experiment,'Condizioni di galleggiamento e immersione');
    await wait(p.locator('[data-predict]'));
  }
}
async function startBench(p,choice) {
  await click(p.getByRole('radio',{name:choice,exact:true}),'Previsione '+choice);
  await click(p.locator('[data-predict] button'),'Confronta con il banco');
  await wait(p.locator('[data-readings]'));
}
async function setDensity(p, target) {
  const slider=p.locator('[data-controls] input[name=x]'); await wait(slider);
  if(target===800) await click(p.locator('[data-compare]'),'Seconda misura');
  while(Number(await slider.inputValue())<target) await press(slider,'ArrowRight','Aumenta la densità di 50 kg/m³');
  while(Number(await slider.inputValue())>target) await press(slider,'ArrowLeft','Riduci la densità di 50 kg/m³');
  assert.equal(Number(await slider.inputValue()),target);
  const readings=await p.locator('[data-readings]').innerText();
  assert.match(readings,new RegExp('(?:^|\\D)'+target+'\\s*kg/m³'));
  const percentage=Number(readings.match(/Frazione immersa in equilibrio\s*(\d+)\s*%/i)?.[1]);
  assert.equal(percentage,target/10,readings);
  const immersed=450*percentage/100, emerged=450-immersed;
  assert.deepEqual([immersed,emerged],target===800?[360,90]:[405,45]);
  report.physics.push({actor:tier(p),densityKgM3:target,display:readings,totalCm3:450,calculatedImmersedCm3:immersed,calculatedEmergedCm3:emerged});
}
async function saveNote(p, note) {
  const form=p.locator('.bench-note');
  await fill(form.locator('textarea'),note,'Osservazione personale');
  const saved=p.waitForResponse(r=>new URL(r.url()).pathname==='/api/observation' && r.request().method()==='POST');
  await click(form.getByRole('button',{name:'Salva nel quaderno'}),'Salva nel quaderno');
  assert.equal((await saved).status(),200);
  await wait(form.getByText('Osservazione salvata nel quaderno.',{exact:true}));
}
async function showNotes(p) {
  const summary=p.getByText('Rileggi le tue osservazioni',{exact:true}); await click(summary,'Rileggi le tue osservazioni');
  const details=p.locator('details[open]').filter({has:summary});
  const text=await details.innerText(); assert.ok(text.includes(wrong)); assert.ok(text.includes(corrected)); assert.ok(text.includes(teacherTask));
  return details;
}
async function study(p) {
  const menu=p.locator('header a[href="#studio"],nav a[href="#studio"]').first();
  if(await menu.isVisible())await click(menu,'Il mio studio'); else await nav(p,'studio','Apri Il mio studio');
  await wait(button(p,'Aggiorna il quaderno'));
}
try {
  // Il comando ufficiale inizializza l’autore soltanto nel nuovo archivio di questa prova.
  const setup=spawnSync('python3',['-c',`import app, json, sys
from unittest.mock import patch
email,pwd=json.load(sys.stdin)
sys.argv=['app.py','password-autore']
with patch('builtins.input',return_value=email),patch('getpass.getpass',return_value=pwd): app.main()`],{cwd:root,env,input:JSON.stringify([tutor.email,tutor.password]),encoding:'utf8'});
  assert.equal(setup.status,0,setup.stderr);
  const boot='from server.store import initialize; from http.server import ThreadingHTTPServer; from multidiscipline.web import Handler; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
  server=spawn('python3',['-uc',boot],{cwd:root,env,stdio:['ignore','pipe','ignore']});
  const [port]=await Promise.race([once(server.stdout,'data',{signal:AbortSignal.timeout(60000)}),once(server,'exit').then(()=>{throw Error('Il server locale si è chiuso.');})]);
  base='http://127.0.0.1:'+Number(String(port));
  browser=await chromium.launch({args:['--enable-unsafe-swiftshader']});
  otherBrowser=await webkit.launch();
  report.engines={desktop:{name:'Chromium',version:browser.version(),viewport:'1366 × 900'},secondo:{name:'WebKit',version:otherBrowser.version(),viewport:'390 × 844',emulation:'viewport touch, nuovo archivio browser'}};
  const s=await newPage(browser,'studente · desktop'), t=await newPage(browser,'tutor · desktop');
  const clean=await newPage(otherBrowser,'studente · secondo contesto',{viewport:{width:390,height:844},hasTouch:true,deviceScaleFactor:1});
  const outsider=await newPage(browser,'controllo · account senza C2');
  const publicAccess={'C2-E001':200,'C2-L001':200,'C2-L004':403,'C2-E007':403,[benchID]:403};
  const granted=Object.fromEntries(Object.keys(publicAccess).map(id=>[id,200]));
  await step(s,'Apertura del campione dal link della guida; massa del liquido e unità',async()=>{
    const health=await http(s,'health'); assert.equal(health.status,200); assert.equal(health.body.product,'officina-di-fisica'); assert.equal(health.body.commit,undefined); report.product.health=health.body;
    report.product.composedAssets={};
    for (const pathname of ['/multidiscipline/js/app.js','/multidiscipline/js/account.js','/js/lettura.js','/js/banchi/banco.js','/js/banchi/voci/modelli/C2.js']) {
      const response=await s.context().request.get(base+pathname); assert.equal(response.status(),200,pathname); report.product.composedAssets[pathname]=h(await response.body());
    }
    const guest=(await http(s,'state')).body; assert.equal(guest.user,null); assert.equal(guest.mode,'verifica');
    await access(s,'visitatore',publicAccess);
    await nav(s,'materiale/C2-E001/C2','Campione pubblico della guida'); await ready(s,'C2-E001');
    const reader=s.locator('.reader'); assert.match(await reader.innerText(),/0,850 g\/mL/); assert.match(await reader.innerText(),/25,5/);
    await shot(s,'01-campione-gratuito',reader);
  });
  await step(s,'Passaggio dal campione alla lezione pubblica e poi al cancello di L004',async()=>{
    await click(s.locator('.index a[href="#materiale/C2-L001/C2"]'),'Distribuire massa e forza'); await ready(s,'C2-L001');
    await click(s.locator('.index a[href="#materiale/C2-L004/C2"]'),'Guardare il volume spostato');
    await wait(s.getByRole('heading',{name:'Accesso al materiale'})); await shot(s,'02-l004-senza-diritto');
  });
  await step(s,'Creazione dello studente e richiesta di accesso nella sola modalità verifica',async()=>{
    await account(s,studente,true); const st=(await http(s,'state')).body; studentId=st.user.id;
    await access(s,'account_prima_diritto',publicAccess);
    await nav(s,'acquisto/C2','Accesso al percorso C2'); await wait(s.locator('#order select'));
    await act('scelta','Materiali e incontri di verifica',()=>s.locator('#order select').selectOption('combinata'));
    await click(s.locator('#order [name=accepted]'),'Accetto il riepilogo di verifica');
    await click(button(s,'Crea ordine di verifica'),'Crea ordine di verifica');
    await wait(button(s,'Aggiorna il quaderno'));
    const a=await snap(s,'ordine_in_attesa'); assert.equal(a.orders[0].state,'in attesa'); assert.equal(a.orders[0].cents,100); assert.equal(a.orders[0].mode,'verifica');
    await access(s,'ordine_ancora_in_attesa',publicAccess);
  });
  await step(t,'Il tutor accede al registro autore locale e conferma il movimento sintetico',async()=>{
    await account(t,tutor); assert.notEqual((await http(t,'state')).body.user.id,studentId);
    await nav(t,'amministrazione','Registro dei bonifici locale'); const form=t.locator('.check-order'); await wait(form);
    await fill(form.locator('[name=amount]'),'1,00','Importo di verifica di 1 euro');
    await click(form.locator('[name=verified]'),'Ho verificato il movimento di prova');
    await click(form.locator('button'),'Conferma accredito di verifica');
    await wait(t.locator('article.order .stamp').filter({hasText:'confermato'}));
  });
  await step(s,'Rilettura del diritto e del materiale nel quaderno accreditato',async()=>{
    await click(button(s,'Aggiorna il quaderno'),'Aggiorna il quaderno'); await wait(s.locator('main a[href="#corso/C2"]').first());
    await access(s,'studente_con_C2',granted);
    const a=await snap(s,'diritto_confermato'); assert.equal(a.orders[0].state,'confermato'); assert.equal(a.reads.length,0);
    await shot(s,'03-accesso-confermato',s.locator('main'));
  });
  await step(s,'Dal corso alla prima lezione; il lettore segna L001 e L004 e apre il primo esempio',async()=>{
    await click(s.locator('main a[href="#corso/C2"]').first(),'Fluidi dal quaderno');
    await click(s.locator('.tabs a[href="#corso/C2/lezioni"]'),'Lezioni');
    await click(s.locator('main a[href="#materiale/C2-L001/C2"]').first(),'L001 dal sommario'); await ready(s,'C2-L001'); await mark(s);
    await click(s.locator('.index a[href="#materiale/C2-L004/C2"]'),'L004 dall’indice del modulo'); await ready(s,'C2-L004');
    await mark(s); await shot(s,'04-lezione-e-forze',s.locator('.reader'));
    await click(link(s,'Segui un esempio'),'Segui un esempio'); await ready(s,'C2-E007');
    const r=s.locator('.reader'); assert.match(await r.innerText(),/450 cm³/); assert.equal(await r.locator('input[name=value], textarea').count(),0);
    report.readings.e007={heading:await r.locator('h1').innerText(),prompt:await r.locator('.exercise-prompt').innerText(),links:await r.locator('a').evaluateAll(nodes=>nodes.map(a=>[a.innerText.trim(),a.getAttribute('href')])),answerFields:0};
    await mark(s); await shot(s,'05-esempio-e-percorso',r);
    const before=await snap(s,'sole_letture'); assert.equal(before.reads.length,3); assert.equal(before.runs,0); assert.equal(before.skills.length,0); assert.equal(before.labCount,0);
  });
  await step(s,'Lo studente rende visibile il proprio errore nel quaderno del banco',async()=>{
    await openBenchFromExample(s); await startBench(s,'Diminuisce'); await setDensity(s,800);
    await click(s.locator('[data-phase="4"]'),'Verifica sul banco');
    const q=s.locator('[data-check="0"]'); assert.match(await q.innerText(),/800 kg\/m³/);
    await fill(q.locator('[name=answer]'),'20','Percentuale immersa erroneamente scambiata con l’emersa');
    await click(q.getByRole('button',{name:'Verifica',exact:true}),'Verifica della risposta 20%');
    const result=q.locator('[role=status]'); await wait(result); assert.match(await result.innerText(),/Rivedi il calcolo/); report.readings.feedbackPercent=await result.innerText();
    await saveNote(s,wrong); await shot(s,'06-risposta-e-nota-studente',s.locator('[data-assess]'));
  });
  await step(t,'Il tutor ritorna a figura e bilancio di forze e separa i due passaggi di E007',async()=>{
    await lookup(t,'C2-L004'); await ready(t,'C2-L004');
    const fig=t.locator('.reader figure').filter({hasText:'In galleggiamento libero'}); await wait(fig);
    await fig.scrollIntoViewIfNeeded();
    await fig.locator('img').evaluate(async img=>{await img.decode(); if(!img.naturalWidth)throw Error('Figura non decodificata');});
    await t.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
    await shot(t,'07-peso-e-spinta',fig);
    await click(link(t,'Segui un esempio'),'Segui un esempio'); await ready(t,'C2-E007');
    await click(button(t,'Un passaggio alla volta'),'Un passaggio alla volta');
    const stepText=t.locator('.lettura-stato'); const next=button(t,'Avanti');
    const sequence=[];
    for(;;) {
      const la=await t.locator('.copy > :visible').evaluateAll(xs=>xs.map(e=>({label:e.tagName,text:e.innerText,math:e.querySelector('annotation')?.textContent || null})));
      sequence.push({label:await stepText.innerText(),blocks:la});
      if(la.some(x=>x.math?.includes('360')&&!x.math?.includes('450-360'))) await shot(t,'08-calcolo-immerso',t.locator('.reader'));
      if(la.some(x=>x.math?.includes('450-360'))) await shot(t,'09-calcolo-emerso',t.locator('.reader'));
      if(await next.isDisabled())break;
      await click(next,'Passaggio successivo di E007');
    }
    report.readings.tutorSteps=sequence; materialUrl=t.url(); assert.equal(new URL(materialUrl).hash,'#materiale/C2-E007/C2');
    const formulas=sequence.flatMap(x=>x.blocks.map(b=>b.math||''));
    assert.ok(formulas.some(x=>x.includes('=360'))); assert.ok(formulas.some(x=>x.includes('450-360=90')));
  });
  await step(t,'Il tutor cambia in diretta solo la densità del blocco da 800 a 900',async()=>{
    await openBenchFromExample(t); await startBench(t,'Aumenta');
    await setDensity(t,800); await click(t.locator('[data-view="diagram"]'),'Tavola 2D'); await wait(t.locator('[data-drawing] svg'));
    const instrument=t.locator('.bench-instrument'); await shot(t,'10-banco-tutor-800',instrument);
    await setDensity(t,900); await shot(t,'11-banco-tutor-900',instrument);
  });
  await step(t,'Il tutor salva la sua consegna e verifica il limite della condivisione nativa',async()=>{
    await nav(t,'risorse','Risorse'); await click(link(t,'Le mie raccolte'),'Le mie raccolte');
    const form=t.locator('[data-new-collection]'); await wait(form);
    await fill(form.locator('[name=title]'),title,'Titolo della consegna'); await fill(form.locator('[name=note]'),instruction,'Richiamo alla figura e consegna per il problema di uscita');
    await click(button(t,'Crea raccolta'),'Crea raccolta'); await wait(t.getByRole('heading',{name:title,exact:true}));
    const req=t.waitForResponse(r=>new URL(r.url()).pathname.endsWith('/share') && r.request().method()==='POST');
    await click(button(t,'Attiva collegamento alla raccolta'),'Prova la condivisione del foglio con istruzioni');
    const share=await req; const payload=await share.json(); assert.equal(share.status(),400);
    report.sharing={status:share.status(),reason:payload.error};
    await wait(t.getByText('Aggiungi almeno un caso prima di condividere la raccolta.',{exact:true}));
    const specs=await http(t,'v1/resource-cases/spec/'+benchID); assert.equal(specs.status,404); report.sharing.floatingBenchSpec=specs.status;
    await shot(t,'12a-limite-raccolta',t.locator('main'));
    await act('ricarica','Ricarica la consegna privata',()=>t.reload()); await wait(t.locator('[data-collection-edit] textarea'));
    teacherTask=await t.locator('[data-collection-edit] textarea').inputValue(); assert.equal(teacherTask,instruction);
  });
  await step(s,'Il tutor indica il link del lettore e detta la consegna; lo studente ne conserva una copia nel proprio quaderno',async()=>{
    // Passaggio simulato in lezione: URL del lettore del tutor e testo privato letto dopo ricarica.
    // Nessun messaggio esterno; nessun ruolo del tutor scrive nell’account dello studente.
    await act('apertura','Collegamento E007 indicato dal tutor',()=>s.goto(materialUrl)); await ready(s,'C2-E007'); await wait(button(s,'Lettura registrata'));
    await openBenchFromExample(s); await startBench(s,'Aumenta');
    await click(s.locator('[data-phase="4"]'),'Verifica e osservazione personale'); await saveNote(s,'Consegna ricevuta dal tutor. '+teacherTask);
    await shot(s,'12b-consegna-nel-quaderno',s.locator('.bench-note'));
    await lookup(s,'C2-E007'); await ready(s,'C2-E007'); await wait(button(s,'Lettura registrata'));
  });
  await step(s,'Lo studente esegue il problema di uscita e registra una correzione motivata',async()=>{
    await openBenchFromExample(s); await startBench(s,'Aumenta'); await setDensity(s,800); await setDensity(s,900);
    await click(s.locator('[data-phase="4"]'),'Verifica sul banco');
    const q=s.locator('[data-check="0"]'); await fill(q.locator('[name=answer]'),'80','Nuova risposta alla verifica a 800 kg/m³');
    await click(q.getByRole('button',{name:'Verifica',exact:true}),'Verifica della risposta 80%'); assert.match(await q.locator('[role=status]').innerText(),/^Corretto/);
    await saveNote(s,corrected); await shot(s,'13-correzione-registrata',s.locator('[data-assess]'));
  });
  await step(s,'Riapertura delle osservazioni dopo ricarica completa del quaderno',async()=>{
    await study(s); await act('ricarica','Ricarica completa del quaderno',()=>s.reload()); await wait(button(s,'Aggiorna il quaderno'));
    const details=await showNotes(s); await shot(s,'14-quaderno-dopo-ricarica',details);
    const a=await snap(s,'dopo_ricarica'); assert.equal(a.labCount,3); assert.equal(a.skills.length,0); assert.equal(a.runs,0);
    assert.equal(a.notes.length,3); assert.equal(a.notes.filter(x=>x.lab===benchID).length,3);
    await click(s.locator('main a[href="#materiale/C2-E007"]'),'Riapertura dalla lettura segnata v1'); await ready(s,'C2-E007'); await wait(button(s,'Lettura registrata'));
  });
  await step(clean,'Nuovo WebKit mobile vuoto, autenticazione indipendente e confronto delle ricevute',async()=>{
    assert.equal((await clean.context().cookies()).length,0);
    assert.equal((await http(clean,'state')).body.user,null); await access(clean,'nuovo_contesto_anonimo',publicAccess);
    await account(clean,studente);
    assert.equal((await http(clean,'state')).body.user.id,studentId); const a=await snap(clean,'secondo_contesto'); assert.deepEqual(a,report.snapshots.dopo_ricarica);
    const details=await showNotes(clean); await shot(clean,'15-lavoro-su-secondo-contesto',details);
    await click(clean.locator('main a[href="#materiale/C2-E007"]'),'Riapri E007 v1 da Letture segnate'); await ready(clean,'C2-E007'); await wait(button(clean,'Lettura registrata'));
    await clean.locator('main h1').scrollIntoViewIfNeeded(); await shot(clean,'16-lettore-su-secondo-contesto');
    await openBenchFromExample(clean); await startBench(clean,'Aumenta');
    const slider=clean.locator('[data-controls] input[name=x]'); await wait(slider);
    const saved=a.notes.find(n=>n.note===corrected); assert.equal(saved.parameters.x,900);
    const reopened=Number(await slider.inputValue()); assert.equal(reopened,250);
    report.reopen={savedDensity:saved.parameters.x,defaultAfterReopening:reopened,display:await clean.locator('[data-readings]').innerText(),observationsAfter:(await http(clean,'studio')).body.labCount};
  });
  await step(outsider,'Controllo di isolamento della consegna, del diritto C2 e delle note',async()=>{
    await account(outsider,external,true); await access(outsider,'altro_account',publicAccess);
    const a=await snap(outsider,'account_estraneo'); assert.equal(a.reads.length,0); assert.equal(a.notes.length,0); assert.equal(a.orders.length,0);
    const ts=await snap(t,'tutor'); assert.equal(ts.notes.length,0); assert.equal(ts.reads.length,0);
    await act('apertura','Stesso collegamento E007 in un account estraneo',()=>outsider.goto(materialUrl)); await wait(outsider.getByRole('heading',{name:'Accesso al materiale'}));
    const taskList=await http(outsider,'v1/resource-cases/me'); assert.equal(taskList.body.totalCollections,0);
    const tsCases=await http(t,'v1/resource-cases/me'); assert.equal(tsCases.body.totalCollections,1); assert.equal(tsCases.body.collections[0].shared,false);
    await shot(outsider,'17-link-in-account-estraneo');
    const readsEnd=await snap(clean,'finale'); assert.deepEqual(readsEnd,report.snapshots.dopo_ricarica);
  });
  assert.equal(git('rev-parse','HEAD'),head); assert.equal(git('status','--porcelain','--untracked-files=no','--','.'),'');
  assert.equal(report.pageErrors.length,0);
  report.verdict='Completato nella fixture';
} catch(e) {
  report.verdict='Interrotto'; report.failure=String(e.message).split('Call log:')[0].slice(0,600);
  console.error('Step',report.steps.at(-1)?.n,report.failure); process.exitCode=1;
} finally {
  report.finishedUtc=now();
  await fs.writeFile(path.join(out,'ricevuta.json'),JSON.stringify(report,null,2)+'\n');
  await otherBrowser?.close(); await browser?.close(); if(server) { const finished=once(server,'exit'); server.kill(); await finished; }
  await fs.rm(data,{recursive:true,force:true});
  console.log(report.verdict,report.steps.length,'passaggi',report.screenshots.length,'schermate');
}
