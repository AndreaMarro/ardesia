import assert from 'node:assert/strict';
import { spawn, execFileSync } from 'node:child_process';
import { once } from 'node:events';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';
import { createHash } from 'node:crypto';

const [productPath, outputPath] = process.argv.slice(2);
assert.ok(productPath && outputPath, 'Uso: node prova-lettore.mjs /percorso/officina-di-fisica ricevuta.json');
const root = path.resolve(productPath);
const { chromium, webkit } = createRequire(path.join(root, 'package.json'))('playwright');
const hash = (value) => createHash('sha256').update(value).digest('hex');
const temp = await mkdtemp(path.join(tmpdir(), 'cric-f2-lettore-'));
const env = { PATH: process.env.PATH, LANG: 'en_US.UTF-8', PYTHONIOENCODING: 'utf-8', PYTHONDONTWRITEBYTECODE: '1', ASTRA_DATA: temp, ASTRA_HOSTED: '0' };
const boot = 'from server.store import initialize; from http.server import ThreadingHTTPServer; from multidiscipline.web import Handler; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
const server = spawn('python3', ['-uc', boot], {cwd: root, env, stdio: ['ignore', 'pipe', 'pipe']});
const browsers = [];
const data = {dateUtc: new Date().toISOString(), product: execFileSync('git', ['rev-parse', 'HEAD'], {cwd: root, encoding:'utf8'}).trim(), app: 'multidiscipline.web.Handler, archivio temporaneo locale', cases: [], assets: {}, engines: {}};
const tasks = {
  'C2-E007': { end: 3, model: 2, result: 3, short: '90 cm³ emersi', basis: '450 cm³ e 800 kg/m³', check: 'a 900 kg/m³: 405 cm³ immersi, 45 emersi' },
  'C3-E003': { end: 3, model: 1, result: 3, short: '0,499 L', basis: '0,0200 mol, 300 K e 100 kPa assoluti', check: 'la metà del volume a 200 kPa assoluti, a n e T costanti' }
};
const renderRole = (page, role, name) => page.getByRole(role, {name, exact:true});
async function post(context, host, route, body) {
  const reply=await context.request.post(host+'/api/'+route, {headers:{'X-Astra-Request':'1'},data:body});
  assert.equal(reply.status(),200,route); return reply.json();
}
async function state(context, host, route) {
  const reply=await context.request.get(host+'/api/'+route); assert.equal(reply.status(),200,route);
  return reply.json();
}
async function worksheet(page, action, callback) {
  await callback(); action.push(new URL(page.url()).hash || '#home');
}
async function addTrustedLastRead(page) {
  return page.evaluate(async () => {
    const study = await fetch('/api/studio');
    if (!study.ok) return;
    const notebook=await study.json();
    const latest=notebook.reads[0];
    if(!latest) return;
    const authorized=await fetch('/api/item/'+encodeURIComponent(latest.id));
    if(!authorized.ok) return;
    const item=await authorized.json();
    if(item.version!==latest.v) return;
    const a=document.createElement('a');
    a.href='#materiale/'+encodeURIComponent(latest.id);
    a.textContent='Riprendi '+item.title; a.setAttribute('data-prototipo-riprendi','');
    document.querySelector('.hero-actions').prepend(a);
  });
}
async function counterexamples(browser, host) {
  const cases={};
  for (const kind of ['anonimo','quadernoVuoto','ultimaLetturaDiversaDalCompito']) {
    const ctx=await browser.newContext();
    try {
      if(kind!=='anonimo') await post(ctx,host,'demo',{});
      if(kind==='ultimaLetturaDiversaDalCompito'){
        await post(ctx,host,'read',{id:'C2-E007'});
        // The ledger uses seconds. Wait for a separate timestamp, as real sequential work would.
        await new Promise(resolve=>setTimeout(resolve,1100));
        await post(ctx,host,'read',{id:'C3-E003'});
      }
      const page=await ctx.newPage(); await page.goto(host);
      await page.locator('.hero-actions').waitFor();
      await addTrustedLastRead(page);
      const shortcut=page.locator('[data-prototipo-riprendi]');
      const target=await shortcut.count()?await shortcut.getAttribute('href'):null;
      assert.equal(target,kind==='ultimaLetturaDiversaDalCompito'?'#materiale/C3-E003':null);
      cases[kind]={destinazione:target,...(kind==='ultimaLetturaDiversaDalCompito'?{compitoAssegnatoNelProtocollo:'C2-E007',coincide:false}:{})};
    } finally {await ctx.close();}
  }
  return cases;
}
async function exercise(browser, host) {
  const checked=[];
  for(const kind of ['senzaAiuto','conIndizio','svolgimentoRichiesto','esameInCorso']){
    const ctx=await browser.newContext();
    try {
      await post(ctx,host,'demo',{});
      const exam=kind==='esameInCorso'; const params=exam?{course:'C6',mode:'exam',exam:1,minutes:50}:{course:'C2',item:'C2-Q036',mode:'practice'};
      const opened=await post(ctx,host,'runs',{...params,requestId:'fase2-didattica-'+kind});
      const run='run/'+opened.id;
      const before=await state(ctx,host,run);
      assert.ok(before.items.every(item=>!('key' in item)&&!('solution' in item)&&!('correct' in item)));
      const page=await ctx.newPage(); await page.goto(host+'/#prova/'+opened.id);
      await page.locator('.question-shell').waitFor();
      assert.equal(await page.locator('.feedback').count(),0);
      if(exam){
        assert.ok(before.sealed);
        const hidden=await page.getByRole('button',{name:'Leggi lo svolgimento',exact:true}).count();
        assert.equal(hidden,0);
        const errors=await ctx.request.post(host+'/api/'+run,{headers:{'X-Astra-Request':'1'},data:{action:'reveal',idx:0}});
        assert.equal(errors.status(),400);
        const current=await state(ctx,host,'studio');
        checked.push({tipo:kind,quesiti:before.items.length,feedbackPrima:0,azioneMostraSoluzionePrimaDellaConsegna:errors.status(),competenze:Object.keys(current.skills).length}); continue;
      }
      if(kind==='conIndizio'){
        await page.getByRole('button',{name:'Leggi un suggerimento'}).click();
        await page.locator('.notice').first().waitFor();
      }
      if(kind==='svolgimentoRichiesto') await page.getByRole('button',{name:'Leggi lo svolgimento'}).click();
      else {
        await page.locator('#response [name=value]').fill('13');
        await page.getByRole('button',{name:'Verifica risposta',exact:true}).click();
      }
      await page.locator('.feedback').waitFor();
      const last=(await state(ctx,host,run)).items[0];
      const book=await state(ctx,host,'studio');
      assert.equal(last.aided,kind!=='senzaAiuto'); assert.equal(last.correct,kind==='svolgimentoRichiesto'?null:true);
      checked.push({tipo:kind,id:last.id,versione:last.version,feedbackPrima:0,aiuti:last.hints,assistito:last.aided,corretto:last.correct,
                    chiaveDopo:last.key,competenzeStorico:book.skills});
    } finally {await ctx.close();}
  }
  return checked;
}
async function evaluateCase(browser, device, host, variant, id) {
  const ctx=await browser.newContext({ viewport: device==='desktop'?{width:1280,height:800}:{width:320,height:780}, hasTouch:device==='mobile' });
  try {
    await post(ctx,host,'demo',{});
    const rec=await state(ctx,host,'item/'+id);
    await post(ctx,host,'read',{id});  // persistent setup through the same endpoint used by “Segna come letta”.
    const before=await state(ctx,host,'studio');
    assert.equal(before.reads.length,1); assert.equal(before.reads[0].v,rec.version);
    const page=await ctx.newPage(); page.setDefaultTimeout(7500);
    await page.goto(host);
    const home=renderRole(page,'link','Riprendi lo studio'); await home.waitFor();
    const actions=[];
    if(variant==='C') {
      // Read the same authorized personal receipt the actual notebook uses. No alternate store.
      await addTrustedLastRead(page);
      await worksheet(page,actions,()=>page.locator('[data-prototipo-riprendi]').click());
    } else {
      await worksheet(page,actions,()=>home.click());
      const target=page.locator('a[href="#materiale/'+id+'"]').first();
      await worksheet(page,actions,()=>target.click());
    }
    await renderRole(page,'heading',rec.title).waitFor();
    const text=page.locator('.lettura-contenuto .copy').first();
    await text.waitFor();
    const controls=renderRole(page,'button','Un passaggio alla volta');
    await controls.waitFor();
    const spans=await page.evaluate(async rec=>(await import('/js/lettura.js')).passaggi(rec.kind,rec.blocks),rec);
    const initial=await text.locator(':scope > :visible').count();
    const flow={};
    if(variant==='B') {
      // Local disclosure-only sketch. All actual scientific blocks are kept intact in the existing reader.
      // The short numerical answer is a study-example summary, never fetched from unopened questions.
      await page.evaluate(({short,basis})=>{
        const target=document.querySelector('.lettura-contenuto');
        const details=document.createElement('details');
        const summary=document.createElement('summary'); summary.textContent='Modello e passaggi';
        details.append(summary); target.before(details); details.append(target);
        const brief=document.createElement('p'); brief.textContent=short+' · '+basis;
        details.before(brief);
      },tasks[id]);
      flow.blocksOnEntry=await text.locator(':scope > :visible').count();
      await worksheet(page,actions,()=>page.locator('summary').filter({hasText:'Modello e passaggi'}).press('Enter'));
      flow.blocksAfterDepth=await text.locator(':scope > :visible').count();
    } else {
      flow.blocksOnEntry=initial; flow.blocksAfterDepth=initial;
    }
    assert.equal(await text.locator(':scope > :visible').count(),rec.blocks.length);
    await worksheet(page,actions,()=>controls.press('Enter'));
    const next=renderRole(page,'button','Avanti');
    const all=renderRole(page,'button','Mostra tutto');
    const displays=[];
    for(let i=0;i<spans.length;i++){
      const visible=await text.locator(':scope > *').evaluateAll(nodes=>nodes.map((node,j)=>!node.hidden?j:null).filter(j=>j!==null));
      displays.push(visible);
      assert.deepEqual(visible,Array.from({length:spans[i][1]-spans[i][0]},(_,j)=>j+spans[i][0]));
      if(i+1<spans.length) await worksheet(page,actions,()=>next.press('Enter'));
    }
    await worksheet(page,actions,()=>all.press('Enter'));
    assert.equal(await text.locator(':scope > :visible').count(),rec.blocks.length);
    const viewport=await page.evaluate(()=>({viewport:innerWidth, document:document.documentElement.scrollWidth}));
    const after=await state(ctx,host,'studio');
    assert.deepEqual(after.reads,before.reads); assert.deepEqual(after.skills,before.skills); assert.deepEqual(after.lastRuns,before.lastRuns);
    return {device,variant,id,version:rec.version,title:rec.title,homeGestureToMaterial:variant==='C'?1:2,routeTrace:actions,
      nativeGroups:displays, ...flow, solutionBlock:tasks[id].result, viewport,
      marksBeforeAndAfter:before.reads.length, skillsBeforeAndAfter:Object.keys(before.skills).length, runsBeforeAndAfter:before.lastRuns.length};
  } finally {await ctx.close();}
}
try {
  const [message]=await Promise.race([once(server.stdout,'data',{signal:AbortSignal.timeout(60000)}),once(server,'exit').then(()=>{throw Error('Server terminato');})]);
  const host='http://127.0.0.1:'+Number(String(message));
  for (const [device,engine] of [['desktop',chromium],['mobile',webkit]]) {
    const browser=await engine.launch(); browsers.push(browser); data.engines[device]=engine.name()+' '+browser.version();
    for(const id of Object.keys(tasks)){
      for(const variant of ['A','B','C']) data.cases.push(await evaluateCase(browser,device,host,variant,id));
    }
  }
  data.controesempiC=await counterexamples(browsers[0],host);
  data.esercitazione=await exercise(browsers[0],host);
  for(const name of ['/multidiscipline/js/app.js','/multidiscipline/js/account.js','/js/lettura.js','/js/preferenze-lettura.js']){
    const reply=await fetch(host+name); assert.ok(reply.ok,name); data.assets[name]=hash(Buffer.from(await reply.arrayBuffer()));
  }
  await writeFile(outputPath,JSON.stringify(data,null,2)+'\n');
  console.log(data.product,data.engines,data.cases.length);
} finally {
  for(const browser of browsers) await browser.close();
  server.kill(); await rm(temp,{recursive:true,force:true});
}
