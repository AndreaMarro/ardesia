import assert from 'node:assert/strict';
import { confrontaScale } from './varianti-di-scala.mjs';
import { spawn, execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { once } from 'node:events';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import path from 'node:path';

const [project, destination, verification = 'integrato'] = process.argv.slice(2);
assert.ok(project && destination && ['base', 'integrato'].includes(verification),
  'node banco-e-coppie.mjs /percorso/officina-di-fisica /cartella/ricevute [base|integrato]');
const root = path.resolve(project);
const out = path.resolve(destination);
const { chromium, webkit } = createRequire(path.join(root, 'package.json'))('playwright');
const archive = await mkdtemp(path.join(tmpdir(), 'cric-f3-coppie-'));
const env = {PATH: process.env.PATH, LANG: 'en_US.UTF-8', PYTHONIOENCODING: 'utf-8',
  PYTHONDONTWRITEBYTECODE: '1', ASTRA_DATA: archive, ASTRA_HOSTED: '0'};
const boot = 'from server.store import initialize; from http.server import ThreadingHTTPServer; from multidiscipline.web import Handler; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
const server = spawn('python3', ['-uc', boot], {cwd: root, env, stdio: ['ignore','pipe','inherit']});
const report = { utc: new Date().toISOString(), product: execFileSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).trim(),
  verifica: verification, banco: [], prove: [], lettore: [], figure: [], screenshots: [] };
const browsers = [];
const hash = data => createHash('sha256').update(data).digest('hex');
let host;

async function post(context, route, data) {
  const response = await context.request.post(host + '/api/' + route, {headers:{'X-Astra-Request':'1'}, data});
  assert.equal(response.status(), 200, route); return response.json();
}
async function get(context, route) {
  const response = await context.request.get(host + '/api/' + route);
  assert.equal(response.status(), 200, route); return response.json();
}
async function capture(locator, file) {
  const png = await locator.screenshot({path: path.join(out,file), timeout:30000, animations:'disabled'});
  report.screenshots.push({file, sha256:hash(png), width:png.readUInt32BE(16), height:png.readUInt32BE(20)});
}
async function instrument(browser) {
  const ctx = await browser.newContext({viewport:{width:1140,height:840}});
  try {
    await post(ctx, 'demo', {}); const page = await ctx.newPage();
    const id = 'SIM-C2-L004-03', record = await get(ctx,'item/'+id);
    await page.goto(host+'/#materiale/C2-E007/C2');
    await page.locator('.reader a[href="#laboratori/C2/C2-L004"]').click();
    await page.locator('a[href^="#banco/'+id+'/"]').click();
    await page.getByRole('radio',{name:'Aumenta',exact:true}).click();
    await page.locator('[data-predict] button').click();
    await page.locator('[data-readings]').waitFor();
    await page.locator('[data-compare]').click();
    const slider = page.locator('[data-controls] input[name=x]');
    for (const density of [800,900]) {
      const began = performance.now();
      while (Number(await slider.inputValue()) < density) await slider.press('ArrowRight');
      assert.equal(Number(await slider.inputValue()),density);
      const measured = await page.locator('[data-readings]').innerText();
      const fraction = Number(measured.match(/Frazione immersa in equilibrio\s*([\d.,]+)\s*%/i)?.[1]);
      const change = measured.match(/Variazione dal riferimento\s*([\d.,+−-]+)\s*(punti percentuali|%)/i);
      assert.ok(change, measured);
      const [referenceDensity, referenceFraction] = record.references[0];
      assert.equal(fraction, density / 10); assert.equal(Number(change[1]), fraction-referenceFraction);
      assert.equal(change[2], verification==='base' ? '%' : 'punti percentuali', measured);
      await capture(page.locator('[data-readings]'),'banco-'+density+'.png');
      report.banco.push({id,revision:record.version,referenceDensity,referenceFraction,density,percentage:fraction,
        difference:Number(change[1]),differenceUnit:change[2],readings:measured,elapsedMs:Math.round(performance.now()-began)});
    }
    const [a,b] = report.banco;
    assert.equal(b.percentage-a.percentage,10); assert.equal((b.percentage-a.percentage)/a.percentage*100,12.5);
    // Exercise the same served engine on ordinary units and on a reference of zero.
    const extra = await page.evaluate(async () => {
      const {esperienza} = await import('/js/banchi/voci/esperimento.js');
      const output = [];
      for(const id of ['SIM-C2-L004-03','SIM-C2-L005-01','SIM-C1-L001-02']) {
        const record = await (await fetch('/api/item/'+id)).json();
        const {model} = await esperienza(record);
        for(const [x] of record.references) {
          const state = {x}; const rows = model.readings(state,model.solve(state));
          output.push({id,x,measure:record.measure,rows});
        }
      }
      return output;
    });
    const ordinary = extra.filter(r=>r.id==='SIM-C2-L005-01');
    assert.ok(ordinary.length===2 && ordinary.every(r=>r.rows[2][2]===r.measure.unit && r.rows[2][1]===r.rows[1][1]-ordinary[0].rows[1][1]));
    assert.ok(extra.filter(r=>r.id==='SIM-C1-L001-02').every(r=>r.rows[2][0]==='Area di una faccia' && r.rows[2][2]==='cm²'));
    report.altriStrumenti = extra;
  } finally {await ctx.close();}
}
const exercises = [
  ['C1-Q027',2,'2','Area con segno (+3 × 4) + (−2 × 5) = +2 m. La distanza è 12 + 10 = 22 m.'],
  ['C1-Q029',1,'2','Accelerazione media [1 − (−3)] / 2 = 2 m/s². Il grafico fra gli estremi non è assegnato.'],
  ['C3-Q019',1,'Quella del volume V','A moli e volume costanti p/T = nR/V. Raddoppiare V dimezza la pendenza del grafico p–T, con T in kelvin e pressione assoluta.'],
  ['C4-Q091',2,'3','Bₙ = 0,30 cos 60° = 0,15 T. Il flusso è +3,0 mWb. Invertendo la sola normale vale −3,0 mWb.'],
  ['C4-Q096',1,'0.10','Con la normale solidale alla spira il mezzo giro cambia il flusso da +5 a −5 mWb. |ΔΦ|/Δt vale 0,10 V.'],
  ['C5-Q039',2,'10','Area normale al fascio 4 cos 60° = 2 m². Il sensore raccoglie 10 W. A incidenza normale ne raccoglie 20.'],
  ['C5-Q037',1,'0.8','Energia per impulso 4 W × 0,002 s = 0,008 J. In 0,010 s la potenza media è 0,8 W.'],
  ['C6-AQ01',1,'4','Dalla potenza alla portata massica 8 /(4000 × 0,50) = 0,004 kg/s. In acqua sono 4 mL/s.'],
];
const figureNames = { 'C1-Q027':'C1-aree.svg', 'C3-Q019':'C3-prova-pT.svg', 'C4-Q091':'C4-Q091-flusso-v2.svg', 'C5-Q039':'C5-sensore-inclinato.svg' };
async function measure(page,id) {
  const name=figureNames[id];
  const area=id==='C3-Q019'?'.question-shell':'.feedback';
  const img=page.locator(area+' img[src$="/'+name+'"]').first();
  await img.waitFor();
  const result = await img.evaluate(async (el,id) => {
    await el.decode();
    const res = await fetch(el.currentSrc); if(!res.ok) throw Error(res.status);
    const raw = await res.text(), doc = new DOMParser().parseFromString(raw,'image/svg+xml');
    const extent = el.getBoundingClientRect();
    const obj = {id, asset:new URL(el.currentSrc).pathname, alt:el.alt,title:doc.querySelector('title')?.textContent,
      description:doc.querySelector('desc')?.textContent,viewBox:doc.documentElement.getAttribute('viewBox'),
      rendered:[extent.width,extent.height],viewport:innerWidth,documentWidth:document.documentElement.scrollWidth,
      sha256:Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(raw))),i=>i.toString(16).padStart(2,'0')).join('')};
    if(id==='C1-Q027') {
      obj.rectangles = Array.from(doc.querySelectorAll('rect[x]'),r=>['x','y','width','height'].map(k=>Number(r.getAttribute(k))));
      obj.labels = Array.from(doc.querySelectorAll('text'),t=>t.textContent);
    } else if(id==='C3-Q019') {
      obj.lines=Array.from(doc.querySelectorAll('svg > path'),el=>el.getAttribute('d').match(/[-\d.]+/g).map(Number));
      obj.slopes=obj.lines.map(([x0,y0,x1,y1])=>(y0-y1)/(x1-x0));
    } else {
      const line=id==='C4-Q091'?doc.querySelector('path[stroke="#086461"][stroke-width="4"]'):doc.getElementById('sensore');
      const [x0,y0,x1,y1]=line.getAttribute('d').match(/[-\d.]+/g).map(Number);
      obj.vector=[x1-x0,y0-y1]; obj.vectorLength=Math.hypot(...obj.vector);
      obj.verticalProjection=Math.abs(obj.vector[1])/obj.vectorLength;
      if(id==='C5-Q039'){
        const [,,yEnd]=doc.getElementById('proiezione').getAttribute('d').match(/[-\d.]+/g).map(Number);
        const [,yStart]=doc.getElementById('proiezione').getAttribute('d').match(/[-\d.]+/g).map(Number);
        obj.drawnProjection=Math.abs(yEnd-yStart);
      }
    }
    return obj;
  },id);
  assert.ok(result.alt.length>14 && result.viewport===320 && result.documentWidth===320);
  if(id==='C1-Q027'){
    const [a,b]=result.rectangles;
    assert.equal(a[0]+a[2],b[0]); assert.equal(a[1]+a[3],b[1]);
    assert.equal(a[2]/4,b[2]/5); assert.equal(a[3]/3,b[3]/2);
    assert.ok(result.labels.includes('t (s)')&&result.labels.includes('v (m/s)'));
  }else if(id==='C3-Q019'){
    assert.equal(result.lines.length,2);
    assert.deepEqual(result.lines[0].slice(0,2),result.lines[1].slice(0,2));
    assert.ok(Math.abs(result.slopes[0]/result.slopes[1]-2)<0.004);
    assert.doesNotMatch(result.alt,/double|doppia|pendenza maggiore/i);
  }else{
    assert.ok(Math.abs(result.verticalProjection-0.5)<0.001);
    if(id==='C5-Q039') assert.ok(Math.abs(result.drawnProjection/result.vectorLength-0.5)<0.001);
  }
  await capture(img,id+'-figura-320.png');
  report.figure.push(result);
}
async function questions(browser) {
  for(const [id,revision,answer,reason] of exercises) {
    const ctx=await browser.newContext({viewport:{width:320,height:780},hasTouch:true});
    try {
      await post(ctx,'demo',{}); const began=performance.now();
      const open=await post(ctx,'runs',{course:id.slice(0,2),item:id,mode:'practice',requestId:'f3-coppie-'+id});
      const run='run/'+open.id; const before=await get(ctx,run);
      assert.ok(['key','solution','correct'].every(k=>!(k in before.items[0])));
      const page=await ctx.newPage(); await page.goto(host+'/#prova/'+open.id);
      await page.locator('.question-shell').waitFor();
      assert.equal(await page.locator('.feedback').count(),0);
      if(id==='C3-Q019'){
        await measure(page,id);
        await page.getByRole('radio',{name:answer}).check();
      }else await page.locator('#response [name=value]').fill(answer);
      await page.getByRole('button',{name:'Verifica risposta',exact:true}).click();
      await page.locator('.feedback').waitFor();
      if (figureNames[id] && id!=='C3-Q019') await measure(page,id);
      await page.reload(); await page.locator('.feedback').waitFor();
      const item=(await get(ctx,run)).items[0];
      assert.ok(item.id===id && item.version===revision && item.correct && !item.aided && item.hints===0 && 'key' in item);
      report.prove.push({id,revision,run:open.id,submitted:answer,reasonInProtocol:reason,stored: {correct:item.correct,aided:item.aided,hints:item.hints},
        beforeFeedback:0,routeAfterReload:new URL(page.url()).hash,elapsedMs: Math.round(performance.now()-began)});
    } finally {await ctx.close();}
  }
}
async function read(browser) {
  for (const id of ['C2-E007','C3-E003']) {
    const ctx=await browser.newContext({viewport:{width:320,height:780},hasTouch:true});
    try {
      await post(ctx,'demo',{}); const record=await get(ctx,'item/'+id);
      const page=await ctx.newPage(); await page.goto(host+'/#materiale/'+id+'/'+id.slice(0,2));
      const blocks=page.locator('.lettura-contenuto .copy').first();
      const all=page.getByRole('button',{name:'Mostra tutto',exact:true});
      const steps=page.getByRole('button',{name:'Un passaggio alla volta',exact:true});
      await steps.waitFor();
      const count=()=>blocks.locator(':scope > :visible').count();
      const initial=await count(); assert.equal(initial,record.blocks.length);
      await steps.press('Enter');
      const next=page.getByRole('button',{name:'Avanti',exact:true});
      const states = [];
      do {
        states.push(await blocks.locator(':scope > *').evaluateAll(nodes=>nodes.flatMap((e,i)=>e.hidden?[]:[i])));
        if(await next.isDisabled()) break;
        assert.ok(states.length < record.blocks.length); await next.press('Enter');
      } while(true);
      assert.deepEqual(states.flat(),record.blocks.map((_,i)=>i));
      await all.press('Enter'); assert.equal(await count(),initial);
      const book=await get(ctx,'studio');
      assert.equal(Object.keys(book.skills).length,0); assert.equal(book.lastRuns.length,0);
      report.lettore.push({id,revision:record.version,initial,steps:states,afterAll:await count(),runs:book.lastRuns.length,skills:Object.keys(book.skills).length,reads:book.reads.length});
    } finally {await ctx.close();}
  }
}
try {
  await mkdir(out,{recursive:true});
  const [addr]=await Promise.race([once(server.stdout,'data'),once(server,'exit').then(()=>{throw Error('Server terminato prima dello startup');})]);
  host='http://127.0.0.1:'+Number(String(addr));
  for (const engine of [chromium,webkit]){
    const browser=await engine.launch(); browsers.push(browser); report[engine.name()]=browser.version();
  }
  await instrument(browsers[0]); await questions(browsers[1]); await read(browsers[1]);
  report.variantiDiScala=await confrontaScale(browsers[1],host,get,post);
  await writeFile(path.join(out,'ricevuta.json'),JSON.stringify(report,null,2)+'\n');
  console.log(report.product,report.verifica,report.prove.length,'prove,',report.figure.length,'figure,',report.lettore.length,'letture,',report.banco.length,'misure');
} finally {
  for(const browser of browsers) await browser.close();
  server.kill(); await rm(archive,{recursive:true,force:true});
}
