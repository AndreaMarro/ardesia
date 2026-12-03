import assert from 'node:assert/strict';
import {execFileSync, spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
import {once} from 'node:events';
import {mkdtemp, rm, writeFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import path from 'node:path';

const [runtime, output] = process.argv.slice(2);
assert.ok(runtime && output, 'Uso: node prova-ritmo.mjs RADICE_PRODOTTO RICEVUTA.json');
const app = path.resolve(runtime);
const target = path.resolve(output);
const sha = execFileSync('git', ['rev-parse', 'HEAD'], {cwd:app, encoding:'utf8'}).trim();
assert.equal(sha, '63fe9b69b9684defb8cb6aa7ffeaa810a8856233');
const {webkit} = createRequire(path.join(app, 'package.json'))('playwright');
const tmp = await mkdtemp(path.join(path.dirname(target), '.archivio-'));
const env = {PATH:process.env.PATH, LANG:'en_US.UTF-8', PYTHONDONTWRITEBYTECODE:'1', ASTRA_DATA:tmp, ASTRA_HOSTED:'0', ASTRA_HTTPS:'0'};
const boot = 'from server.store import initialize; from http.server import ThreadingHTTPServer; from multidiscipline.web import Handler; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
const service = spawn(process.env.F3_PYTHON || 'python3', ['-Bu', '-c', boot], {cwd:app,env,stdio:['ignore','pipe','pipe']});
const prefs = '/api/v1/me/reading-preferences';
const asset = '/js/preferenze-lettura.js';
const startText = 'Un passaggio alla volta';
const completionText = 'Mostra tutto';
const start = page => page.getByRole('button',{name:startText,exact:true});
const complete = page => page.getByRole('button',{name:completionText,exact:true});
const prefPost = response => new URL(response.url()).pathname === prefs && response.request().method()==='POST';
let browser, allowModule;
const trace = {prodotto:sha, inizioUTC:new Date().toISOString(), sistema:process.platform,
  richiesteDiPreferenze:[], scrittureVerificate:[], aperture:[]};

async function observe(page) {
  const view = page.locator('.lettura-contenuto').first();
  const geometry = await view.evaluate(el=>{
    const blocks = [...el.querySelector('.copy').children];
    return {blocchi:blocks.length, blocchiVisibili:blocks.filter(b=>!b.hidden).length,
      barreMontate:el.querySelectorAll('.lettura-strumenti').length,
      pulsanteMontato:el.querySelectorAll('.lettura-inizia').length,
      pannelloPersonale:el.hasAttribute('data-lettore')};
  });
  return {...geometry, controlloIniziaVisibile:await start(page).count(), controlloMostraTuttoVisibile:await complete(page).count()};
}

try {
  const [msg] = await Promise.race([once(service.stdout,'data',{signal:AbortSignal.timeout(30000)}),
    once(service,'exit').then(()=>{throw Error('Servizio concluso prima dell’ascolto');})]);
  const host = 'http://127.0.0.1:'+Number(String(msg).trim());
  browser = await webkit.launch();
  trace.webkit = browser.version();
  const ctx = await browser.newContext({locale:'it-IT',viewport:{width:320,height:780},reducedMotion:'reduce'});
  const read = async url => {
    const r=await ctx.request.get(host+url);
    assert.equal(r.status(),200,url);
    return r.json();
  };
  const demo = await ctx.request.post(host+'/api/demo',{data:{},headers:{'X-Astra-Request':'1'}});
  assert.equal(demo.status(),200);
  const state = await read('/api/state');
  assert.equal(state.user.role,'lettore');
  trace.diritto = {};
  const titles = {};
  for (const id of ['C2-E007','C3-E003']) {
    const r=await read('/api/item/'+id);
    assert.equal(r.version,1);
    titles[id]=r.title;
    trace.diritto[id]={statoHTTP:200,revisione:r.version,numeroBlocchi:r.blocks.length};
  }
  const initial = await read(prefs);
  assert.equal(initial.pace,'continuous');
  trace.profiloIniziale = initial.pace;
  ctx.on('request',req=>{
    if(new URL(req.url()).pathname === prefs && req.method()==='POST') trace.richiesteDiPreferenze.push(req.postDataJSON().pace);
  });
  async function open(page,id) {
    await page.goto(host+'/#materiale/'+id+'/'+id.slice(0,2),{waitUntil:'domcontentloaded'});
    await page.getByRole('heading',{name:titles[id],exact:true}).first().waitFor();
    await page.locator('.lettura-contenuto .copy').first().waitFor();
  }
  async function setPace(page,button,pace) {
    const [response] = await Promise.all([page.waitForResponse(prefPost),button.press('Enter')]);
    assert.equal(response.status(),200);
    const request = response.request().postDataJSON();
    const returned = await response.json();
    const reread = await read(prefs);
    assert.deepEqual(request,{pace});
    assert.equal(returned.pace,pace);
    assert.deepEqual(returned,reread);
    trace.scrittureVerificate.push({materiale:'C2-E007',endpoint:prefs,metodo:'POST',richiesta:request,
      statoHTTP:response.status(),ritorno:returned.pace,riletturaGET:reread.pace});
  }
  const main = await ctx.newPage();
  main.setDefaultTimeout(15000);
  await open(main,'C2-E007');
  await start(main).waitFor();
  trace.aperture.push({caso:'E007 all’apertura',...(await observe(main))});
  await setPace(main,start(main),'steps');
  await complete(main).waitFor();
  const afterSteps = await observe(main);
  assert.equal(afterSteps.controlloIniziaVisibile,0);
  assert.equal(afterSteps.pulsanteMontato,1);
  trace.aperture.push({caso:'E007 dopo steps',...afterSteps});

  // Seconda pagina autorizzata dello stesso quaderno, mentre steps è già salvata.
  const withSteps = await ctx.newPage();
  await open(withSteps,'C3-E003');
  await complete(withSteps).waitFor();
  const savedSteps = await observe(withSteps);
  assert.equal(savedSteps.controlloIniziaVisibile,0);
  assert.equal(savedSteps.pulsanteMontato,1);
  assert.equal(savedSteps.pannelloPersonale,true);
  trace.aperture.push({caso:'E003 con steps già salvata',...savedSteps});
  await withSteps.close();
  await setPace(main,complete(main),'continuous');
  await start(main).waitFor();
  trace.aperture.push({caso:'E007 dopo continuous',...(await observe(main))});

  // Come nel copione originale, un documento nuovo dello stesso browser.
  // Il solo modulo delle preferenze attende. continue() consegna la vera risorsa.
  await main.goto('about:blank');
  const hold = new Promise(resolve=>{allowModule=resolve;});
  let intercepted=0;
  await main.route(url=>url.pathname===asset,async route=>{
    intercepted++;
    await hold;
    await route.continue();
  });
  const received = main.waitForRequest(req=>new URL(req.url()).pathname===asset);
  await Promise.all([open(main,'C3-E003'),received]);
  const before = await observe(main);
  const stable = await read(prefs);
  assert.equal(stable.pace,'continuous');
  assert.deepEqual([before.blocchi,before.blocchiVisibili,before.barreMontate,before.pulsanteMontato,before.controlloIniziaVisibile],[4,4,0,0,0]);
  trace.aperture.push({caso:'E003 con il solo modulo trattenuto',preferenzaServer:stable.pace,...before});
  const responsePromise = main.waitForResponse(r=>new URL(r.url()).pathname===asset);
  allowModule();
  const assetResponse = await responsePromise;
  assert.equal(assetResponse.status(),200);
  await start(main).waitFor();
  const after = await observe(main);
  assert.deepEqual([after.blocchi,after.blocchiVisibili,after.barreMontate,after.pulsanteMontato,after.controlloIniziaVisibile],[4,4,1,1,1]);
  trace.aperture.push({caso:'E003 dopo rilascio del modulo',preferenzaServer:(await read(prefs)).pace,...after});
  trace.moduloRitardato={url:asset,richieste:intercepted,statoHTTP:assetResponse.status(),
    sha256:createHash('sha256').update(await assetResponse.body()).digest('hex')};
  assert.equal(intercepted,1);
  assert.deepEqual(trace.richiesteDiPreferenze,['steps','continuous']);
  const notebook=await read('/api/studio');
  trace.evidenzeDiApprendimento={lettureSegnate:notebook.reads.length,competenze:Object.keys(notebook.skills).length};
  assert.deepEqual(trace.evidenzeDiApprendimento,{lettureSegnate:0,competenze:0});
  trace.fineUTC=new Date().toISOString();
  await writeFile(target,JSON.stringify(trace,null,2)+'\n');
  console.log('Verificati due POST e due cause distinguibili del conteggio zero.');
} finally {
  allowModule?.();
  await browser?.close();
  if(service.exitCode===null){const exited=once(service,'exit');service.kill();await exited;}
  await rm(tmp,{recursive:true,force:true});
}
