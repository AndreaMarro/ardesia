import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import { createHash, randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdir, mkdtemp, readFile, rename, rm, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import path from 'node:path';

const [appArg, outArg] = process.argv.slice(2);
assert.ok(appArg && outArg, 'Uso: node prova-diario.mjs /percorso/officina-di-fisica /cartella-di-uscita');
const app = path.resolve(appArg), out = path.resolve(outArg);
const { chromium } = createRequire(path.join(app, 'package.json'))('playwright');
const sha = value => createHash('sha256').update(value).digest('hex');
const archived = await mkdtemp(path.join(tmpdir(), 'ardesia-f3-diario-'));
await mkdir(path.join(out, 'schermate'), { recursive: true });
const clockFile = path.join(archived, 'ora-studio');
const initial = Math.floor(Date.now() / 1000), day = 86400, transfer = 600;
const clock = async offset => {
  await writeFile(clockFile + '.next', String(initial + offset));
  await rename(clockFile + '.next', clockFile);
};
await clock(0);
const env = { PATH: process.env.PATH, LANG: 'en_US.UTF-8', PYTHONDONTWRITEBYTECODE: '1',
  PYTHONIOENCODING: 'utf-8', ASTRA_DATA: archived, ASTRA_HOSTED: '0' };
const boot = `
import sys
from pathlib import Path
from http.server import ThreadingHTTPServer
from multidiscipline.web import Handler
from server.adapters.study_repository import SQLiteStudy
from server.store import initialize
initialize()
clock = Path(sys.argv[1])
SQLiteStudy.now = lambda self: int(clock.read_text())
server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
print(server.server_port, flush=True)
server.serve_forever()
`;
const server = spawn('python3', ['-uc', boot, clockFile], { cwd: app, env, stdio: ['ignore', 'pipe', 'pipe'] });
let serverError = '';
server.stderr.on('data', chunk => { serverError = (serverError + chunk).slice(-6000); });
const started = new Date();
const receipt = {
  esecuzioneInizioUtc: started.toISOString(),
  prodotto: execFileSync('git', ['rev-parse', 'HEAD'], { cwd: app, encoding: 'utf8' }).trim(),
  applicazione: 'multidiscipline.web.Handler su loopback, Core su un nuovo archivio ASTRA_DATA eliminato dopo la prova',
  orologio: { t0: initial, t0Utc: new Date(initial * 1000).toISOString(),
    oggetto: 'Solo SQLiteStudy.now viene letto da un file sostituibile. Navigazione, persistenza, algoritmo, login, diritti e browser usano il prodotto. Gli scarti sono secondi di calendario sintetico.' },
  azioni: 'POST /api/runs seleziona ID e corso. Risposte, aiuti, lettore, recupero, ricarica e consegna passano dalla UI. Le letture di API confrontano la ricevuta dello stesso utente.',
  profili: {}, risposte: [], osservazioni: [], confini: {}, ritorni: [], schermate: {},
};
const identities = new Set();
const contexts = [];
let browser, host;
const requestHeaders = {'X-Astra-Request':'1'};
const button = (page, name) => page.getByRole('button', {name, exact:true});
async function post(context, route, data) {
  const reply = await context.request.post(host + '/api/' + route, {headers:requestHeaders, data});
  assert.equal(reply.status(), 200, route + ' ' + (await reply.text()).slice(0,230));
  return reply.json();
}
async function get(context, route) {
  const reply = await context.request.get(host + '/api/' + route);
  assert.equal(reply.status(), 200, route + ' ' + (await reply.text()).slice(0,200));
  return reply.json();
}
async function status(context, route) {
  return (await context.request.get(host + '/api/' + route)).status();
}
async function profile(name, type='demo') {
  const context = await browser.newContext({locale:'it-IT', timezoneId:'Europe/Rome', viewport:{width:1100,height:840}});
  contexts.push(context);
  if (type === 'demo') await post(context, 'demo', {});
  else await post(context, 'register', {email:randomUUID()+'@diario.invalid',password:randomUUID()});
  const state = await get(context, 'state');
  assert.ok(state.user.id && !identities.has(state.user.id), 'Identità distinta per '+name);
  identities.add(state.user.id);
  const page = await context.newPage();
  page.setDefaultTimeout(7500);
  const outbound = new Set();
  await page.route('**/*', route => {
    const url = new URL(route.request().url());
    if (url.origin !== host && /^https?:/.test(url.protocol)) {
      outbound.add(url.hostname);
      return route.abort();
    }
    return route.continue();
  });
  receipt.profili[name] = {ruolo:state.user.role, diritti:state.courses.filter(x=>x.owned).map(x=>x.id)};
  return {name,context,page,uid:state.user.id,outbound};
}
async function screenshot(page, name, surface, scope='diario') {
  const file='schermate/'+name+'.png';
  const options={path:path.join(out,file),animations:'disabled'};
  let png;
  if (scope==='testata-esame') {
    // Limit the real capture to status and navigation above the unreleased question.
    const box=await page.locator('.question-shell').boundingBox();
    const prompt=await page.locator('.exercise-prompt').boundingBox();
    await page.evaluate(()=>window.scrollTo(0,0));
    const top=await page.locator('.question-shell').boundingBox();
    const title=await page.locator('.exercise-prompt').boundingBox();
    assert.ok(box && prompt && top && title);
    png=await page.screenshot({...options,clip:{x:top.x,y:top.y,width:top.width,height:Math.floor(title.y-top.y)}});
  } else {
    png=await page.locator('.diary-page').screenshot(options);
  }
  receipt.schermate[file]={sha256:sha(png),superficie:surface,viewport:page.viewportSize(),inquadratura:scope};
}
async function sleepUntilResponse(page, route, action) {
  const [response] = await Promise.all([
    page.waitForResponse(r => r.url() === host + '/api/' + route && r.request().method()==='POST'),
    action(),
  ]);
  assert.equal(response.status(),200);
}
const tasks = {
  'C2-Q034': {value:'Nell’acqua',expected:false,procedure:'Confronto qualitativo a peso costante. Errore interpretato nel copione: scambio la densità maggiore per maggiore volume spostato.',reason:'Penso che l’acqua più densa richieda più immersione.'},
  'C2-Q036': {value:'13',expected:true,procedure:'La massa totale sostenibile è 1000 × 0,018 = 18 kg. Tolgo i 5 kg del pontone.',reason:'Il vincolo è il massimo volume spostabile; 18 kg comprende anche il pontone.'},
  'C2-Q033': {value:'0,8',expected:true,procedure:'Spinta su tutto il volume 2 N verso l’alto, peso 1,2 N verso il basso. Per equilibrio aggiungo 0,8 N verso il basso.',reason:'L’immersione completa fissa il volume spostato; il peso da solo non bilancia la spinta.'},
  'C2-Q038': {value:'92',expected:true,procedure:'Sommo i contributi 60 × 1,0 e 40 × 0,8, in grammi. Ottengo 92 g.',reason:'Entrambi i liquidi esercitano una spinta; non posso usare la densità di uno solo.'},
};
async function attempt(person, id, offset, {hint=false, course='C2', task=tasks[id]}={}) {
  const wallStart = Date.now();
  await clock(offset);
  const {context,page,name} = person;
  const run = await post(context,'runs',{course, item:id,mode:'practice',requestId:randomUUID()});
  const route='run/'+run.id;
  const before=await get(context,route), item=before.items[0];
  assert.equal(item.id,id); assert.equal(item.version,task.version ?? 1); assert.ok(!before.sealed && !('solution' in item) && !('key' in item) && !('correct' in item));
  await page.goto(host+'/#prova/'+run.id);
  await page.waitForFunction(prompt=>document.querySelector('main:not([aria-busy]) h1.exercise-prompt')?.textContent===prompt,item.prompt);
  assert.equal(await page.locator('.feedback').count(),0);
  if (hint) {
    await sleepUntilResponse(page,route,()=>button(page,'Leggi un suggerimento').click());
    await page.locator('.question-shell .notice').first().waitFor();
  }
  const input = page.locator('#response [name=value]');
  if (await input.first().getAttribute('type') === 'radio') await page.getByRole('radio',{name:task.value,exact:false}).check();
  else await input.fill(task.value);
  const writeInputs=await page.locator('#response input:not([type=hidden]),#response textarea').evaluateAll(nodes=>[...new Set(nodes.map(n=>n.name))]);
  await sleepUntilResponse(page,route,()=>button(page,'Verifica risposta').click());
  await page.locator('.feedback').waitFor();
  const after=(await get(context,route)).items[0];
  assert.equal(after.id,id); assert.equal(after.sent,true); assert.equal(after.correct,task.expected); assert.equal(after.aided,hint);
  assert.ok('key' in after && Array.isArray(after.solution));
  const result={profilo:name,corso:course,id,revisione:after.version,inizioRealeUtc:new Date(wallStart).toISOString(),millisecondiEsecuzione:Date.now()-wallStart,scartoSecondi:offset,dataStudioUtc:new Date((initial+offset)*1000).toISOString(),risposta:after.answer,
    esito:after.correct,assistita:after.aided,indizi:after.hints,esitoUi:await page.locator('.feedback > h3').first().innerText(),
    campiRisposta:writeInputs,proceduraDelCopione:task.procedure,motivazioneDelCopione:task.reason};
  receipt.risposte.push(result);
  return {run:run.id,route,item:after,result};
}
const diaryUrl=(course,minutes=5)=>'v1/courses/'+course+'/error-diary?page=1&minutes='+minutes;
async function observe(person,label,offset, expected, minutes=5, course='C2') {
  await clock(offset);
  const diary = await get(person.context,diaryUrl(course,minutes));
  assert.equal(diary.now,initial+offset);
  assert.equal(diary.total,expected.total ?? 1);
  const first=diary.items[0];
  const entry = first && {id:first.question?.id ?? null,revisione:first.question?.version ?? null,risposta:first.question?.response ?? null,indiziErrore:first.hints,
    oraErrore:first.at,osservato:first.observed,passo:first.next.step,motivo:first.next.reason,risorsa:first.explanation?.id??null,fonte:first.source};
  if(first) {
    for(const [k,v] of Object.entries(expected)) if(k !== 'total') {
      if(k === 'step') assert.equal(first.next.step,v,label);
      else assert.equal(first.observed[k],v,label+' '+k);
    }
  }
  const book=await get(person.context,'studio');
  receipt.osservazioni.push({profilo:person.name,caso:label,corso:course,minuti:minutes,scartoSecondi:offset,oraServizio:diary.now,
    totaleErrori:diary.total,scheda:entry??null,letture:book.reads.map(r=>({id:r.id,v:r.v})),competenze:book.skills,
    attivitaRegistrate:book.lastRuns.length});
  return first;
}
async function diarySurface(person,course='C2') {
  await person.page.goto(host+'/#studio/diario/'+course+'/1/5');
  await person.page.locator('.diary-page').waitFor();
}
async function showHistory(page) {
  const open = page.locator('.diary-entry[open]').first();
  const history=open.getByText('Tentativi e aiuti',{exact:true});
  if(!(await history.locator('..').getAttribute('open') === '')) await history.click();
  return open.locator('.diary-steps[open] ul').innerText();
}
async function readingOnly() {
  const person=await profile('sola-apertura'), {page,context}=person;
  await clock(0);
  const id='C2-E007', record=await get(context,'item/'+id);
  await page.goto(host+'/#materiale/'+id+'/C2');
  const copy=page.locator('.lettura-contenuto .copy').first();
  await button(page,'Un passaggio alla volta').waitFor();
  const visible=()=>copy.locator(':scope > :visible').count();
  const all=await visible();
  assert.equal(all,record.blocks.length);
  const spans=await page.evaluate(async r=>(await import('/js/lettura.js')).passaggi(r.kind,r.blocks),record);
  const positions=[];
  await button(page,'Un passaggio alla volta').click();
  for(let n=0;n<spans.length;n++) {
    const expected=Array.from({length:spans[n][1]-spans[n][0]},(_,j)=>j+spans[n][0]);
    const seen=await copy.locator(':scope > *').evaluateAll(nodes=>nodes.map((node,j)=>!node.hidden?j:null).filter(j=>j!==null));
    assert.deepEqual(seen,expected); positions.push(seen);
    if(n+1<spans.length) await button(page,'Avanti').click();
  }
  await button(page,'Mostra tutto').click(); assert.equal(await visible(),all);
  const studyBefore=await get(context,'studio');
  assert.equal(studyBefore.reads.length,0); assert.equal(studyBefore.lastRuns.length,0); assert.deepEqual(studyBefore.skills,{});
  await observe(person,'apertura e lettore, ricevuta ancora assente',0,{total:0});
  await sleepUntilResponse(page,'read',()=>button(page,'Segna come letta').click());
  const study=await get(context,'studio');
  assert.equal(study.reads.length,1); assert.deepEqual(study.skills,{});
  assert.equal(study.reads[0].id,id); assert.equal(study.reads[0].v,record.version);
  receipt.confini.lettore={id,revisione:record.version,blocchiContinui:all,indiciBlocchiPerPassaggio:positions,
    blocchiDopoMostraTutto:await visible(),primaDellaRicevuta:{letture:0,tentativi:0,competenze:0},
    dopoMarcaturaEsplicita:{letture:1,tentativi:study.lastRuns.length,competenze:Object.keys(study.skills).length}};
  await observe(person,'lettura marcata esplicitamente',0,{total:0});
  return person;
}
async function scenarios() {
  const only=await readingOnly(), error=await profile('errore'), assisted=await profile('assistito'), autonomous=await profile('autonomo'),
    delayed=await profile('differito'), falsePositive=await profile('richiamo-assistito');
  const due=initial+transfer+3*day, next=transfer+3*day;
  const errored=await attempt(error,'C2-Q034',0);
  await observe(error,'appena errato, cinque minuti',0,{transferAt:null,delayedAt:null,reviewedAt:null,due:initial+day,step:'explanation'});
  await observe(error,'stesso errore, quindici minuti',0,{step:'retry'},15);
  await observe(error,'24 h meno un secondo',day-1,{step:'explanation'});
  await observe(error,'24 h esatte',day,{step:'retry'});
  await observe(error,'24 h più un secondo',day+1,{step:'retry'});
  await diarySurface(error);
  const steps=error.page.locator('.diary-entry[open]').getByText('Passaggi del recupero',{exact:true});
  await steps.click();
  const procedureText=await steps.locator('..').innerText();
  assert.ok(procedureText.includes('A voce o su carta, indica quale grandezza controlli e perché.'));
  receipt.confini.procedura={istruzioneUi:'A voce o su carta, indica quale grandezza controlli e perché.',campiPerUnaSpiegazioneScritta:await steps.locator('..').locator('input,textarea').count()};
  await steps.click();
  await showHistory(error.page);
  await error.page.locator('.diary-entry[open]').getByText('Rivedi la tua risposta',{exact:true}).click();
  await screenshot(error.page,'01-errore','Diario Fisica C2 dopo 24 ore sintetiche, risposta iniziale e cronologia');
  await attempt(assisted,'C2-Q034',0); await attempt(assisted,'C2-Q036',transfer,{hint:true});
  await observe(assisted,'Q036 corretta dopo un indizio, cinque minuti',transfer,{assistedAfter:1,transferAt:null,delayedAt:null,reviewedAt:null,step:'explanation'});
  await observe(assisted,'stesso tentativo, quindici minuti',transfer,{step:'retry'},15);
  await attempt(autonomous,'C2-Q034',0); await attempt(autonomous,'C2-Q036',transfer);
  await observe(autonomous,'Q036 corretta autonoma, nuovo problema',transfer,{assistedAfter:0,transferAt:initial+transfer,reviewedAt:null,delayedAt:null,due,step:'review'});
  await observe(autonomous,'72 h dal trasferimento meno un secondo',next-1,{step:'review'});
  await observe(autonomous,'72 h dal trasferimento esatte, nessuna nuova risposta',next,{step:'retry',reviewedAt:null,delayedAt:null});
  await attempt(delayed,'C2-Q034',0); await attempt(delayed,'C2-Q036',transfer); await attempt(delayed,'C2-Q033',next-1);
  await observe(delayed,'terza famiglia autonoma un secondo prima della soglia',next-1,{transferAt:initial+transfer,delayedAt:null,reviewedAt:null,step:'review'});
  await attempt(delayed,'C2-Q038',next);
  await observe(delayed,'ulteriore famiglia autonoma esattamente dopo 72 h',next,{transferAt:initial+transfer,reviewedAt:due,delayedAt:due,assistedAfter:0,step:'representation'});
  await diarySurface(delayed); const delayedDOM=await showHistory(delayed.page);
  assert.ok(delayedDOM.includes('Un’ulteriore famiglia risolta autonomamente a distanza'));
  await screenshot(delayed.page,'02-differita','Scheda del richiamo autonomo a 72 ore sintetiche, sezione Tentativi e aiuti');
  await attempt(falsePositive,'C2-Q034',0); await attempt(falsePositive,'C2-Q036',transfer); await attempt(falsePositive,'C2-Q033',next,{hint:true});
  await observe(falsePositive,'controllo del falso positivo, risposta assistita esattamente dopo 72 h',next,{transferAt:initial+transfer,reviewedAt:due,delayedAt:null,assistedAfter:1,step:'representation'});
  await diarySurface(falsePositive); const assistedDOM=await showHistory(falsePositive.page);
  assert.ok(assistedDOM.includes('Ripasso con risposta corretta') && !assistedDOM.includes('Un’ulteriore famiglia risolta autonomamente a distanza'));
  receipt.confini.etichette={richiamoAutonomo:delayedDOM,richiamoAssistito:assistedDOM};
  assert.equal(await status(only.context,errored.route),404);
  assert.equal((await get(only.context,diaryUrl('C2'))).total,0);
  receipt.confini.isolamento={diarioAltraIdentita:0,runAltraIdentita:404};
}
async function fullHelp() {
  const p=await profile('svolgimento-richiesto'), {context,page}=p;
  await clock(0);
  const opened=await post(context,'runs',{course:'C2',item:'C2-Q036',mode:'practice',requestId:randomUUID()});
  const route='run/'+opened.id, before=await get(context,route), original=before.items[0];
  await page.goto(host+'/#prova/'+opened.id);
  const reveal=button(page,'Leggi lo svolgimento');
  await reveal.waitFor();
  assert.ok(!('key' in original) && !('solution' in original));
  await sleepUntilResponse(page,route,()=>reveal.click());
  const title=page.locator('.feedback > h3').first(); await title.waitFor();
  const after=(await get(context,route)).items[0], book=await get(context,'studio');
  assert.equal(after.id,'C2-Q036'); assert.equal(after.version,1); assert.equal(after.aided,true);
  assert.equal(after.answer,null); assert.equal(after.correct,null); assert.equal(after.key,13);
  assert.ok(Array.isArray(after.solution) && after.solution.length>0);
  assert.deepEqual(book.skills,{});
  assert.equal((await get(context,diaryUrl('C2'))).total,0);
  receipt.confini.svolgimentoRichiesto={id:after.id,revisione:after.version,chiavePrima:false,
    esitoUi:await title.innerText(),chiaveDopo:after.key,blocchiSvolgimentoDopo:after.solution.length,
    risposta:after.answer,correttezza:after.correct,assistito:after.aided,competenzaRegistrata:false};
}
async function returnPath(person, course, id, task) {
  const {page,context}=person;
  const result=await attempt(person,id,0,{course,task});
  const first=(await get(context,result.route)).items[0];
  const book=await get(context,'studio');
  const recover=page.getByRole('link',{name:'Rileggi la spiegazione',exact:true});
  await recover.waitFor();
  await recover.click();
  const back=page.getByRole('link',{name:'Torna al quesito',exact:true});
  await back.waitFor();
  const lesson=new URL(page.url()).hash;
  assert.ok(lesson.endsWith('/'+course),lesson);
  assert.equal(await back.count(),1);
  await page.reload(); await back.waitFor();
  assert.equal(new URL(page.url()).hash,lesson);
  const successfulReads=[];
  const onResponse=r=>{if(r.url()===host+'/api/'+result.route && r.request().method()==='GET') successfulReads.push(r.status());};
  page.on('response',onResponse); await back.click(); await page.locator('.feedback > h3').first().waitFor();
  page.off('response',onResponse);
  const expectedRoute='#prova/'+result.run+'/0';
  assert.equal(new URL(page.url()).hash,expectedRoute); assert.ok(successfulReads.includes(200));
  const recovered=await get(context,result.route), fresh=await get(context,'studio');
  assert.equal(recovered.course,course);
  assert.deepEqual(recovered.items[0],first);
  assert.deepEqual(fresh.skills,book.skills); assert.deepEqual(fresh.lastRuns,book.lastRuns);
  await diarySurface(person,course);
  await page.locator('.diary-entry[open] .diary-body').first().waitFor();
  await page.reload(); await page.locator('.diary-entry[open] .diary-body').first().waitFor();
  const card=page.locator('.diary-entry[open]').first();
  assert.ok((await card.innerText()).includes(id));
  assert.equal(await page.locator('#diary-course').inputValue(),course);
  const diary=await get(context,diaryUrl(course));
  assert.equal(diary.items[0].question.id,id); assert.equal(diary.items[0].question.version,first.version);
  receipt.ritorni.push({profilo:person.name,contenitore:course,quesito:id,revisione:first.version,
    spiegazione:lesson,azione:'Rileggi la spiegazione → ricarica → Torna al quesito → diario del corso → ricarica',
    stessoQuesitoDopoRientro:true,richiestaRunDopoRientro:successfulReads,stessaRisposta:recovered.items[0].answer,
    ricevuteInvariate:true,diarioDopoRicarica:{corso:diary.course,id:diary.items[0].question.id,revisione:diary.items[0].question.version}});
  if(course==='C6') await screenshot(page,'03-ritorno-c6','Risposta di un quesito C2 nel diario aggregato C6 dopo ricarica');
}
async function returnsAndRights() {
  const person=await profile('diritto-individuale','registered');
  const noRight=await status(person.context,diaryUrl('C2'));
  assert.equal(noRight,403);
  const seed='import sys\nfrom server.store import connect\nfrom server.adapters.orders import SQLiteOrders\nwith connect() as db: SQLiteOrders(db).grant(sys.argv[1],"C2","verifica")';
  execFileSync('python3',['-c',seed,person.uid],{cwd:app,env});
  const state=await get(person.context,'state');
  const owned=state.courses.filter(c=>c.owned).map(c=>c.id);
  assert.deepEqual(owned,['C2']); receipt.profili[person.name].dirittiDopoFixture=owned;
  await returnPath(person,'C2','C2-Q034',tasks['C2-Q034']);
  const c6=await status(person.context,diaryUrl('C6'));
  assert.equal(c6,403);
  const anon=await browser.newContext(); contexts.push(anon);
  const anonymous=await status(anon,diaryUrl('C2')); assert.equal(anonymous,401);
  receipt.confini.diritti={ospite:anonymous,accountRegistratoSenzaDiritto:noRight,unicoDirittoSeed:owned,
    metodo:'Concessione solo in fixture temporanea mediante SQLiteOrders.grant, mode verifica. Nessun ordine o pagamento.',
    individualeC2:await status(person.context,diaryUrl('C2')),individualeRichiedeC6:c6};
  for (const course of ['C1','C3','C4','C5','C6']) {
    const p=await profile('ritorno-'+course);
    const id=course==='C6'?'C2-Q034':course+'-Q003';
    const records=JSON.parse(await readFile(path.join(app,'content',id.slice(0,2)+'.json'),'utf8'));
    const record=records.find(r=>r.id===id);
    assert.ok(record && !record.exam);
    const wrong=record.answer.type==='choice'?record.answer.options.find(o=>o!==record.answer.value):'987654321';
    await returnPath(p,course,id,course==='C6'?tasks['C2-Q034']:{value:wrong,expected:false,version:record.version,procedure:'Errore strumentale intenzionale per rendere disponibile il recupero.',reason:'Verifica di navigazione; nessuna inferenza didattica per questa risposta.'});
    if(course==='C6') {
      const expected=(await get(p.context,diaryUrl('C6'))).items[0];
      const switches=[];
      for(const to of ['C2','C6']) {
        await p.page.locator('#diary-course').selectOption(to);
        await button(p.page,'Aggiorna diario').click();
        await p.page.waitForURL('**/#studio/diario/'+to+'/1/5');
        await p.page.reload(); await p.page.locator('.diary-entry[open]').waitFor();
        const actual=(await get(p.context,diaryUrl(to))).items[0];
        assert.equal(actual.run,expected.run); assert.equal(actual.index,expected.index);
        assert.equal(actual.question.response,expected.question.response);
        assert.equal(await p.page.locator('#diary-course').inputValue(),to);
        switches.push({corso:to,id:actual.question.id,v:actual.question.version,stessaOrigine:true,risposta:actual.question.response});
      }
      receipt.confini.cambioDiarioConRicarica=switches;
    }
  }
}
function sealedItems(items) {
  return items.every(q=>['key','solution','correct','error','hintTexts'].every(field=>!(field in q)));
}
async function inspectSealedPages(p,opened,pre,exam) {
  const {context,page}=p;
  assert.equal(pre.items.length,31);
  assert.ok(pre.sealed && !pre.finished && sealedItems(pre.items));
  assert.equal(pre.result,null);
  await page.goto(host+'/#prova/'+opened.id);
  await page.locator('.question-shell .pager').waitFor();
  assert.equal(await page.locator('[data-jump]').count(),31);
  let visited=0;
  for(let index=0;index<pre.items.length;index++) {
    await page.locator('[data-jump="'+index+'"]').click();
    await page.waitForFunction(i=>document.querySelector('.pager [aria-current=step]')?.dataset.jump===String(i),index);
    assert.equal(await page.locator('.feedback,#hint,#reveal').count(),0);
    assert.equal(await page.locator('h1.exercise-prompt').textContent(),pre.items[index].prompt);
    visited++;
  }
  const route='run/'+opened.id, statuses={};
  for(const action of ['hint','reveal']) {
    const reply=await context.request.post(host+'/api/'+route,{headers:requestHeaders,data:{action,idx:0}});
    statuses[action]=reply.status(); assert.equal(reply.status(),400);
  }
  const ordinaryView=await context.request.get(host+'/api/item/'+pre.items[0].id);
  const individualShape=ordinaryView.status()===200?await ordinaryView.json():{};
  const protectedFields=['key','correct','solution','blocks','answer'].filter(k=>k in individualShape);
  assert.deepEqual(protectedFields,[]);
  const fresh=await get(context,route), book=await get(context,'studio');
  assert.equal(fresh.items.filter(q=>q.sent).length,0);
  assert.deepEqual(book.skills,{});
  (receipt.confini.treSimulazioni??=[]).push({fascicolo:exam,quesiti:pre.items.length,sceltaMultipla:pre.items.filter(q=>q.type==='choice').length,
    completamento:pre.items.filter(q=>q.type!=='choice').length,schermateQuesitoVisitate:visited,chiaviSoluzioniEsitiInAnteprima:!sealedItems(fresh.items),
    aiutiOFeedbackVisibili:0,azioneInCorso:statuses,risorseIndividuali:{status:ordinaryView.status(),campiProtetti:protectedFields},
    risposteInviateDallaSolaNavigazione:0,competenzePerNavigazione:0});
}
async function otherSealedExams() {
  for(const exam of [2,3]) {
    const p=await profile('esame-C6-'+exam);
    await clock(0);
    const opened=await post(p.context,'runs',{course:'C6',mode:'exam',exam,minutes:50,requestId:randomUUID()});
    const pre=await get(p.context,'run/'+opened.id);
    await inspectSealedPages(p,opened,pre,exam);
  }
}
async function examCheck() {
  const p=await profile('esame-C6'), {context,page}=p;
  await clock(0);
  const opened=await post(context,'runs',{course:'C6',mode:'exam',exam:1,minutes:50,requestId:randomUUID()});
  const route='run/'+opened.id, pre=await get(context,route);
  assert.equal(pre.sealed,true); assert.equal(pre.finished,null); assert.ok(sealedItems(pre.items)); assert.equal(pre.result,null);
  const index=pre.items.findIndex(q=>q.type!=='choice');
  assert.ok(index>=0); const selected=pre.items[index];
  await inspectSealedPages(p,opened,pre,1);
  await page.goto(host+'/#prova/'+opened.id+'/'+index);
  await page.waitForFunction(i=>document.querySelector('.pager [aria-current=step]')?.dataset.jump===String(i),index);
  await page.locator('.question-shell').waitFor();
  assert.equal(await page.locator('.feedback').count(),0);
  assert.equal(await button(page,'Leggi un suggerimento').count()+await button(page,'Leggi lo svolgimento').count(),0);
  const statuses={};
  for(const action of ['hint','reveal']) {
    const reply=await context.request.post(host+'/api/'+route,{headers:requestHeaders,data:{action,idx:index}});
    statuses[action]=reply.status(); assert.equal(reply.status(),400);
  }
  await page.locator('#response [name=value]').fill('987654');
  await sleepUntilResponse(page,route,()=>button(page,'Registra risposta').click());
  await page.getByText('Risposta registrata.',{exact:false}).first().waitFor();
  await page.reload(); await page.locator('.question-shell').waitFor();
  assert.equal(await page.locator('.feedback').count(),0);
  const saved=await get(context,route);
  assert.equal(saved.items[index].sent,true); assert.ok(sealedItems(saved.items)); assert.equal(saved.result,null);
  const before=await get(context,diaryUrl('C6')); assert.equal(before.total,0);
  const beforeBook=await get(context,'studio'); assert.deepEqual(beforeBook.skills,{});
  await screenshot(page,'04-esame-sigillato','C6, risposta sintetica già registrata e pagina ricaricata, prima della consegna. Riquadro del timer e degli stati dei quesiti.','testata-esame');
  page.once('dialog',async dialog=>dialog.accept());
  await sleepUntilResponse(page,route,()=>button(page,'Consegna l’attività').click());
  await page.locator('.feedback > h3').first().waitFor();
  const finished=await get(context,route);
  assert.ok(finished.finished); assert.equal(finished.result.wrong,1);
  assert.equal(finished.items[index].correct,false);
  assert.ok(finished.items.every(q=>'key' in q && Array.isArray(q.solution) && 'correct' in q));
  const feedback=await page.locator('.feedback > h3').first().innerText();
  await page.reload(); await page.locator('.feedback > h3').first().waitFor();
  assert.equal(await page.locator('.feedback > h3').first().innerText(),feedback);
  await diarySurface(p,'C6'); await page.reload(); await page.locator('.diary-entry[open]').waitFor();
  const after=await get(context,diaryUrl('C6'));
  assert.equal(after.total,1); const entry=after.items[0];
  assert.equal(entry.source,'esame consegnato'); assert.equal(entry.question,null); assert.ok(!('key' in entry)&&!('solution' in entry));
  const card=page.locator('.diary-entry[open]');
  assert.equal(await card.getByText('Rivedi la tua risposta',{exact:true}).count(),0);
  assert.ok((await card.innerText()).includes('Recupero da una simulazione d’esame consegnata.'));
  assert.ok(!(await card.innerText()).includes(selected.prompt));
  await screenshot(page,'05-esame-in-diario','Diario personale dopo la consegna, senza contenuto né chiavi della domanda d’esame');
  receipt.confini.esame={corso:pre.course,numeroProva:1,quesiti:pre.items.length,tempoSecondi:pre.deadline-pre.serverTime,formatoControllato:selected.type,
    quesitoControllato:selected.id,versione:selected.version,indiceBaseZero:index,prima:{sigillato:pre.sealed,esito:pre.result,chiaviSoluzioniEsiti:!sealedItems(pre.items),pulsantiAiuto:0,azioniProtocollo:statuses},
    dopoRegistrazioneERicarica:{rispostaSalvata:saved.items[index].sent,chiaviSoluzioniEsiti:!sealedItems(saved.items),totaleErroriDiario:before.total,competenze:Object.keys(beforeBook.skills).length},
    dopoConsegnaERicarica:{errate:finished.result.wrong,corrette:finished.result.right,omesse:finished.result.omitted,chiaviSoluzioniDisponibiliInRunPersonale:finished.items.filter(q=>'key' in q&&Array.isArray(q.solution)).length,feedback},
    diario:{totaleErrori:after.total,fonte:entry.source,quesito:entry.question,diagnosi:entry.diagnosis,chiaveInScheda:'key' in entry,soluzioneInScheda:'solution' in entry,testoOriginarioInPagina:false},
    ambito:'Simulazione 1, non una certificazione o una prova della prestazione umana.'};
}
try {
  const port=Number(String((await once(server.stdout,'data'))[0]).trim()); assert.ok(port);
  host='http://127.0.0.1:'+port;
  browser=await chromium.launch();
  receipt.browser={motore:'Chromium',versione:browser.version()};
  await scenarios();
  await fullHelp();
  await returnsAndRights();
  await examCheck();
  await otherSealedExams();
  receipt.identitaDistinte=identities.size;
  receipt.esecuzioneFineUtc=new Date().toISOString();
  receipt.secondiEffettivi=Number(((Date.now()-started.getTime())/1000).toFixed(2));
  receipt.esito='Verifiche eseguite e asserzioni soddisfatte';
  await writeFile(path.join(out,'ricevuta-diario.json'),JSON.stringify(receipt,null,2)+'\n');
  process.stdout.write(JSON.stringify({osservazioni:receipt.osservazioni.length,risposte:receipt.risposte.length,ritorni:receipt.ritorni.length,schermate:Object.keys(receipt.schermate).length,secondi:receipt.secondiEffettivi})+'\n');
} catch(error) {
  process.stderr.write('Completati prima del punto di arresto: '+JSON.stringify({profili:Object.keys(receipt.profili),ultima:receipt.risposte.at(-1)?.id,ultimaOsservazione:receipt.osservazioni.at(-1)?.caso,ritorni:receipt.ritorni.length})+'\n');
  if(server.exitCode) process.stderr.write(serverError+'\n');
  throw error;
} finally {
  for(const ctx of contexts) await ctx.close();
  if(browser) await browser.close();
  server.kill();
  await rm(archived,{recursive:true,force:true});
}
