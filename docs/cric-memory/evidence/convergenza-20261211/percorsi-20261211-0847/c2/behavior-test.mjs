import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {createRequire} from 'node:module';
import path from 'node:path';
import {grantTestAccess} from './grant-test-access.mjs';
const require=createRequire('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/deps/package.json');
const {chromium,webkit}=require('playwright');
const out=path.dirname(new URL(import.meta.url).pathname);
const info=JSON.parse(await readFile(path.join(out,'server-info.json'),'utf8'));
const base='http://127.0.0.1:'+info.port;
const report={observedAt:new Date().toISOString(),sourceCommit:info.sourceCommit,syntheticFixture:true,productionWrites:false,profiles:[],limits:['Browser isolato su localhost; non un accesso di abbonato reale.','Contenuto dal backup storico delle 04:50, non una lettura live attuale.']};
const snapshot=run=>JSON.parse(execFileSync('python3',['-c',String.raw`
import sqlite3,json,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1])/'officina.sqlite3'
with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True) as db:
 db.row_factory=sqlite3.Row
 row=db.execute('SELECT id,course,mode,start,deadline,finished,items,signature FROM runs WHERE id=?',(sys.argv[2],)).fetchone()
 at=[dict(x) for x in db.execute('SELECT run,idx,id,v,skill,family,correct,aided,stamp FROM attempts WHERE run=? ORDER BY idx',(sys.argv[2],))]
s=dict(row)
print(json.dumps({'run':s,'attempts':at,'sha256':hashlib.sha256(json.dumps({'run':s,'attempts':at},sort_keys=True).encode()).hexdigest()}))
`,info.dataPath,run],{encoding:'utf8'}));
async function journey(engine,width,height){
 const browser=await engine.launch();
 const context=await browser.newContext({viewport:{width,height},locale:'it-IT',isMobile:width<500,hasTouch:width<500,reducedMotion:'reduce'});
 const page=await context.newPage();page.setDefaultTimeout(12000);
 const errors=[], external=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('request',r=>{if(!r.url().startsWith(base) && !r.url().startsWith('data:'))external.push(r.url().split('?')[0]);});
 const result={engine:engine.name(),browserVersion:browser.version(),width,height,steps:[],screenshots:[]};
 const shot=async label=>{const filename=engine.name()+'-'+width+'-'+label+'.png';await page.screenshot({path:path.join(out,filename),fullPage:true,animations:'disabled'});result.screenshots.push(filename);};
 try{
  await page.goto(base+'/studente.html#studio');
  await page.getByRole('button',{name:'Apri un quaderno di prova',exact:true}).click();
  await page.getByRole('button',{name:'Esci',exact:true}).waitFor();
  await grantTestAccess(context.request,base,info.dataPath,['C2']);
  await page.reload();await page.getByRole('button',{name:'Esci',exact:true}).waitFor();
  await page.goto(base+'/studente.html#materiale/C2-Q044/C2');
  await page.locator('#single').click();
  await page.locator('.exercise-prompt').waitFor();
  const originalId=decodeURIComponent(page.url().split('#prova/')[1].split('/')[0]);
  await page.locator('#response [name=value]').fill('18');
  await page.locator('#response').getByRole('button',{name:'Controlla il risultato',exact:true}).click();
  await page.getByRole('heading',{name:'Rivediamo il ragionamento',exact:true}).waitFor();
  const originalRun=await (await context.request.get(base+'/api/run/'+originalId)).json();
  assert.equal(originalRun.items[0].id,'C2-Q044');assert.equal(originalRun.items[0].version,1);assert.equal(originalRun.items[0].correct,false);
  const originalBefore=snapshot(originalId);
  result.original={id:'C2-Q044',version:1,response:18,correct:false,prompt:originalRun.items[0].prompt,run:originalId};
  result.helpChoices=await page.locator('[data-c2-help-panel] button').allTextContents();
  assert.equal(result.helpChoices.length,3);
  assert.match(await page.locator('[data-c2-help-panel]').innerText(),/Il numero da solo non rivela il procedimento/);
  await shot('wrong-answer');
  await page.getByRole('link',{name:'Torna al quaderno',exact:true}).click();
  await page.getByRole('heading',{name:'Il mio quaderno',exact:true}).waitFor();
  await page.getByRole('link',{name:'Apri il diario completo',exact:true}).click();
  const card=page.locator('.diary-entry[open]');await card.waitFor();
  const diary5=await (await context.request.get(base+'/api/v2/courses/C2/error-diary?page=1&minutes=5')).json();
  assert.equal(diary5.total,1);
  result.defaultRecommendation=diary5.items[0].next;
  result.defaultCardText=await card.innerText();
  assert.match(result.defaultCardText,/Per la sessione breve/);
  assert.match(result.defaultCardText,/non una causa accertata del tuo errore/);
  result.explicitSkipControl=await page.getByRole('button',{name:/Salta|Ignora|Non ora/}).count()+await page.getByRole('link',{name:/Salta|Ignora|Non ora/}).count();
  await shot('recommendation-5min');
  await page.getByRole('link',{name:'Torna al quaderno',exact:true}).click();
  await page.getByRole('heading',{name:'Il mio quaderno',exact:true}).waitFor();
  await page.reload();await page.getByRole('heading',{name:'Il mio quaderno',exact:true}).waitFor();
  const originalAfterSkip=snapshot(originalId);
  assert.deepEqual(originalAfterSkip,originalBefore);
  result.skip={action:'Torna al quaderno senza scegliere un aiuto o aprire il retest; poi ricarica',originalUnchanged:true,beforeSha256:originalBefore.sha256,afterSha256:originalAfterSkip.sha256,attemptCount:originalAfterSkip.attempts.length};
  result.steps.push('Risposta errata salvata; recupero lasciato senza seguire il consiglio; ricarica conserva risposta, aiuti, versione, timestamp e run.');
  await page.getByRole('link',{name:'Apri il diario completo',exact:true}).click();await card.waitFor();
  await page.getByLabel('Tempo disponibile').selectOption('15');
  await page.getByRole('button',{name:'Aggiorna diario',exact:true}).click();
  const retry=card.locator('.diary-body > [data-diario-retest]');await retry.waitFor();
  result.retryRecommendation=await card.locator('.diary-why').innerText();
  assert.match(result.retryRecommendation,/Hai scelto 15 minuti/);
  await retry.click();await page.locator('.exercise-prompt').waitFor();
  const retryId=decodeURIComponent(page.url().split('#prova/')[1].split('/')[0]);
  const next=await (await context.request.get(base+'/api/run/'+retryId)).json();
  assert.equal(next.items[0].id,'C2-Q041');assert.equal(next.items[0].version,1);
  result.next={id:next.items[0].id,version:next.items[0].version,prompt:next.items[0].prompt,run:retryId,reasoning:'Dal bilancio stazionario di un raccordo, Q₂ = Q_ingresso − Q₁, al bilancio con accumulo: ΔV = (Q_in − Q_out) Δt. Cambiano incognita, ruolo del tempo e ipotesi di assenza/presenza di accumulo.'};
  await shot('different-reasoning');
  const nextBefore=snapshot(retryId);
  await page.getByRole('link',{name:'Torna al quaderno',exact:true}).click();await page.getByRole('heading',{name:'Il mio quaderno',exact:true}).waitFor();
  await page.reload();await page.getByRole('heading',{name:'Il mio quaderno',exact:true}).waitFor();
  assert.deepEqual(snapshot(originalId),originalBefore);assert.deepEqual(snapshot(retryId),nextBefore);
  result.retestPause={originalUnchanged:true,newUnansweredRunUnchanged:true};
  await page.goto(base+'/studente.html#prova/'+encodeURIComponent(retryId));
  await page.locator('.exercise-prompt').waitFor();
  await page.locator('#response [name=value]').fill('3');
  await page.locator('#response').getByRole('button',{name:'Controlla il risultato',exact:true}).click();
  await page.getByRole('heading',{name:'Risposta corretta',exact:true}).waitFor();
  assert.deepEqual(snapshot(originalId),originalBefore);
  const finalDiary=await (await context.request.get(base+'/api/v2/courses/C2/error-diary?page=1&minutes=5')).json();
  assert.equal(finalDiary.total,1);assert.equal(finalDiary.items[0].question.response,'18');
  assert.ok(finalDiary.items[0].observed.transferAt!=null);
  result.finalEvidence={errorStillPresent:true,originalResponse:'18',transferAt:finalDiary.items[0].observed.transferAt,delayedAt:finalDiary.items[0].observed.delayedAt,claim:'Una risposta corretta successiva su famiglia diversa senza aiuti registrati; non prova generale di autonomia o trasferimento.'};
  result.steps.push('Il retest Q041 richiede volume accumulato, non altra portata di ramo; risposta 3 L registrata separatamente, tentativo originale identico.');
  result.noHorizontalOverflow=await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1);
  result.pageErrors=errors;result.externalRequests=external;
  assert.deepEqual(errors,[]);
  result.status='PASS';return result;
 }catch(error){result.status='FAIL';result.error=String(error.stack||error);result.pageUrl=page.url();result.mainText=await page.locator('main').innerText().catch(()=>null);result.pageErrors=errors;await shot('failed').catch(()=>{});return result;}
 finally{await context.close();await browser.close();}
}
for(const [e,w,h] of [[chromium,320,740],[webkit,390,844]]){report.profiles.push(await journey(e,w,h));if(report.profiles.at(-1).status!=='PASS')break;}
report.finishedAt=new Date().toISOString();
await writeFile(path.join(out,'behavior-report.json'),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({profiles:report.profiles.map(({engine,width,status,error,skip,next})=>({engine,width,status,error,skip,next})),out},null,2));
process.exitCode=report.profiles.every(x=>x.status==='PASS')?0:1;
