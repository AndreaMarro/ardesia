/* Node 22+, Python 3, Playwright del prodotto, Poppler. Tutti i dati personali
   e gli oggetti editoriali sono in un archivio temporaneo su localhost. */
import assert from 'node:assert/strict';
import {spawn, execFileSync} from 'node:child_process';
import {createHash, randomBytes} from 'node:crypto';
import {once} from 'node:events';
import {mkdtemp, mkdir, readFile, writeFile, rm, readdir} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {createRequire} from 'node:module';

const [appArg, examplesArg, pressureArg, outArg]=process.argv.slice(2);
assert.ok(outArg, 'Uso: node prova-editoriale.mjs ROOT_PRODOTTO DUE_ESEMPI.astra.json Q071.astra.json RISULTATI');
const app=path.resolve(appArg), out=path.resolve(outArg), examples=path.resolve(examplesArg), pressure=path.resolve(pressureArg);
const {chromium, webkit}=createRequire(path.join(app,'package.json'))('playwright');
const hash=raw=>createHash('sha256').update(raw).digest('hex');
const temp=await mkdtemp(path.join(tmpdir(),'officina-f3-scienza-'));
const env={PATH:process.env.PATH,HOME:process.env.HOME,TMPDIR:tmpdir(),LANG:'en_US.UTF-8',PYTHONIOENCODING:'utf-8',PYTHONDONTWRITEBYTECODE:'1',ASTRA_DATA:temp,ASTRA_HOSTED:'0',ASTRA_HTTPS:'0',ASTRA_CHROME:process.env.F3_CHROME||chromium.executablePath()};
const python=process.env.F3_PYTHON||'python3';
const py=(code,args=[])=>execFileSync(python,['-c',code,...args],{cwd:app,env,encoding:'utf8'});
const boot='from server.store import initialize; from http.server import ThreadingHTTPServer; from multidiscipline.web import Handler; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
const server=spawn(python,['-uc',boot],{cwd:app,env,stdio:['ignore','pipe','pipe']});
const browserProcesses=[];
const cases=['C2-E007','C3-E003','C2-Q071'];
const report={iniziatoUTC:new Date().toISOString(),ambito:'Archivio sintetico temporaneo inizializzato con i dati v1 del prodotto. Web handler multidiscipline, autore locale e studente demo separati.',prodotto:execFileSync('git',['rev-parse','HEAD'],{cwd:app,encoding:'utf8'}).trim(),lotti:{},editor:[],lettore:[],carta:[],erroriBrowser:[],richiesteEsterne:[],sha256File:{}};
let base;
await mkdir(out,{recursive:true});
const record=async(ctx,route,payload)=>{
  const res=payload===undefined?await ctx.request.get(base+'/api/'+route):await ctx.request.post(base+'/api/'+route,{headers:{'X-Astra-Request':'1'},data:payload});
  const body=await res.json();assert.equal(res.status(),200,route+' '+JSON.stringify(body));return body;
};
const monitor=ctx=>{ctx.on('page',p=>p.on('pageerror',err=>report.erroriBrowser.push(err.message)));ctx.on('request',req=>{const u=new URL(req.url());if(u.protocol.startsWith('http')&&u.origin!==base)report.richiesteEsterne.push(u.origin+u.pathname);});};
const snap=()=>JSON.parse(py(`from server.store import connect
import hashlib,json
with connect(readonly=True) as db:
 def digestrows(rows): return hashlib.sha256(json.dumps([list(r) for r in rows],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
 live=db.execute('SELECT heads.id,live,payload FROM heads JOIN versions USING(id) WHERE v=live ORDER BY id').fetchall()
 print(json.dumps({'numeroLive':len(live),'improntaCatalogoLive':digestrows(live),'head':dict((r[0],{'live':r[1],'draft':r[2]}) for r in db.execute("SELECT id,live,draft FROM heads WHERE id IN ('C2-E007','C3-E003','C2-Q071') ORDER BY id")),'auditEditoriale':[list(row) for row in db.execute("SELECT event,target,detail FROM audit WHERE event IN ('pubblicazione','salvataggio bozza') ORDER BY seq")]},ensure_ascii=False))`));
function authenticPrint(id,v){
  const target=path.join(out,id+(v===2?'-bozza':'')+'-v'+v+'-A4.pdf');
  const result=py(`import json,shutil,sys,tempfile
from pathlib import Path
from server.store import connect,record
from server.printing import generate
key,v,dest=sys.argv[1:]; course=key[:2]; book='esercizi' if '-Q' in key else 'dispensa'
with connect(readonly=True) as db:
 scope=[record(db,course),record(db,key,int(v))]
with tempfile.TemporaryDirectory() as tmp:
 stamp=generate(scope,course,book,Path(tmp)); shutil.copyfile(Path(tmp)/(course+'-'+book+'.pdf'),dest)
print(stamp)`,[id,String(v),target]).trim();
  const info=execFileSync('pdfinfo',[target],{encoding:'utf8'});
  const plain=execFileSync('pdftotext',['-layout',target,'-'],{encoding:'utf8'});
  const body=plain.split('\f').filter(p=>p.trim());
  const normalized=plain.replaceAll('\u200b','').replace(/\s+/g,' ');
  const expected=id==='C2-E007'?(v===1?['360','90']:['360','90','405','45','10 punti']):id==='C3-E003'?(v===1?['0,499']:['0,49884','0,24942','0,598608']):(v===1?['5,06']:['81','16','pression']);
  for(const s of expected)assert.ok(normalized.includes(s),`A4 ${id} v${v}: ${s}`);
  const size=info.match(/^Page size:\s+([\d.]+) x ([\d.]+) pts \(A4\)/m);
  assert.ok(size&&Math.abs(Number(size[1])-595.28)<1&&Math.abs(Number(size[2])-841.89)<1,'A4 nominale entro un punto tipografico');
  const typography=execFileSync('pdftotext',['-bbox',target,'-'],{encoding:'utf8'});
  const lines=typography.match(/<word\b[^>]+>[^<]+<\/word>/g)||[];
  const width=Number(size[1]),height=Number(size[2]);
  const wordsOutside=lines.filter(word=>Number(word.match(/xMin="([\d.\-]+)"/)[1])<0||Number(word.match(/xMax="([\d.\-]+)"/)[1])>width+1||Number(word.match(/yMin="([\d.\-]+)"/)[1])<0||Number(word.match(/yMax="([\d.\-]+)"/)[1])>height+1);
  assert.equal(wordsOutside.length,0,'Parole esterne ai margini fisici');
  return {id,revisione:v,provenienza:'server.printing.generate, snapshot privato di corso e record letto in sola lettura dal database; nessuna richiesta di pubblicazione',file:path.basename(target),improntaRenderer:result,pagine:body.length,formato:info.match(/^Page size:\s+(.*)$/m)[1],pdfTaggato:info.match(/^Tagged:\s+(.*)$/m)?.[1],paroleEstratte:lines.length,paroleFuoriPagina:wordsOutside.length,testiEstrattiAttesi:expected,pagineConLaConsegna:body.flatMap((p,i)=>p.includes(id)?[i+1]:[])};
}
async function pacing(view, title, personal = false){
  const copy=view.locator('.lettura-contenuto .copy').first();
  const start=view.getByRole('button',{name:'Un passaggio alla volta',exact:true});
  const entered=performance.now();
  await start.waitFor({state:'visible'});
  const attesaComandoMs=Math.round(performance.now()-entered);
  assert.equal(await start.count(),1,title);
  const confermeCore=[];
  async function choose(button, pace){
    if (!personal) {
      await button.press('Enter');
      return;
    }
    const [response]=await Promise.all([
      view.page().waitForResponse(response=>{
        const request=response.request();
        return new URL(response.url()).pathname==='/api/v1/me/reading-preferences'
          && request.method()==='POST' && request.postDataJSON()?.pace===pace;
      }),
      button.press('Enter'),
    ]);
    assert.equal(response.status(),200,title);
    assert.equal((await response.json()).pace,pace,title);
    await view.getByText('Preferenza salvata nel quaderno.',{exact:true}).waitFor({state:'attached'});
    confermeCore.push({pace,http:response.status()});
  }
  const total=await copy.locator(':scope > *').count();
  const visible=()=>copy.locator(':scope > *').evaluateAll(nodes=>nodes.flatMap((node,i)=>!node.hidden?[i]:[]));
  assert.equal((await visible()).length,total);
  await choose(start,'steps');
  const next=view.getByRole('button',{name:'Avanti',exact:true});
  const groups=[];
  while(true){groups.push(await visible());if(await next.isDisabled())break;assert.ok(groups.length<=total);await next.press('Enter');}
  await choose(view.getByRole('button',{name:'Mostra tutto',exact:true}),'continuous');
  assert.deepEqual(groups.flat(),Array.from({length:total},(_,i)=>i));
  assert.equal((await visible()).length,total);
  return {tuttoAllApertura:total,gruppiDaTastiera:groups.map(g=>g.map(i=>i+1)),mostraTutto:total,attesaComandoMs,confermeCore};
}
async function metrics(view,page){
  await view.locator('img').evaluateAll(async imgs=>{for(const img of imgs){img.loading='eager';await img.decode();}});
  await page.evaluate(()=>document.fonts.ready);
  return view.evaluate(async el=>{
    const figures=[];
    for(const img of el.querySelectorAll('figure img')){
      const response=await fetch(img.currentSrc);const raw=await response.text();
      const svg=new DOMParser().parseFromString(raw,'image/svg+xml');const box=svg.documentElement.getAttribute('viewBox').split(/\s+/).map(Number);
      const css=getComputedStyle(img), bounds=img.getBoundingClientRect();const value=k=>parseFloat(css[k])||0;
      const contentWidth=bounds.width-value('borderLeftWidth')-value('borderRightWidth')-value('paddingLeft')-value('paddingRight');
      const contentHeight=bounds.height-value('borderTopWidth')-value('borderBottomWidth')-value('paddingTop')-value('paddingBottom');
      let ow=contentWidth,oh=contentHeight;const contain=Math.min(ow/img.naturalWidth,oh/img.naturalHeight),cover=Math.max(ow/img.naturalWidth,oh/img.naturalHeight);
      if(css.objectFit!=='fill'){const k=css.objectFit==='cover'?cover:css.objectFit==='contain'?contain:css.objectFit==='scale-down'?Math.min(1,contain):1;ow=img.naturalWidth*k;oh=img.naturalHeight*k;}
      const scale=Math.min(ow/box[2],oh/box[3]);if(css.transform!=='none'||(svg.documentElement.getAttribute('preserveAspectRatio')||'xMidYMid meet')!=='xMidYMid meet')throw Error('Trasformazione SVG da verificare');
      const labels=[...svg.querySelectorAll('text')].map(t=>{let node=t;while(node&&!node.getAttribute('font-size'))node=node.parentElement;return {testo:t.textContent,pxA320:node?+(parseFloat(node.getAttribute('font-size'))*scale).toFixed(2):null};});
      const rects=Array.from(svg.querySelectorAll('rect[id]')).map(r=>Object.fromEntries(['id','x','y','width','height'].map(k=>[k,r.getAttribute(k)])));
      figures.push({src:new URL(img.src).pathname,width:bounds.width,contentWidth,contentHeight,scalaSVG:scale,alt:img.alt,rispostaImmagine:response.status,coordinate:rects,superficie:svg.querySelector('#superficie')?.getAttribute('d'),etichette:labels});
    }
    const math=Array.from(el.querySelectorAll('.math')).map(n=>({client:n.clientWidth,scroll:n.scrollWidth,errori:n.querySelectorAll('.katex-error').length,mathml:!!n.querySelector('math')}));
    const tables=Array.from(el.querySelectorAll('mtable')).map(t=>Array.from(t.querySelectorAll('mtr')).map(row=>Array.from(row.querySelectorAll('mtd')).map(cell=>cell.textContent)));
    return {viewport:innerWidth,larghezzaPagina:document.documentElement.scrollWidth,larghezzaLettura:el.getBoundingClientRect().width,figure:figures,formule:math,tabelleMathML:tables};
  });
}
async function shot(page,loc,name){
  await loc.scrollIntoViewIfNeeded();await page.screenshot({path:path.join(out,name),animations:'disabled'});return name;
}
async function imports(page,filename){
  await page.goto(base+'/#autore/lotti');await page.locator('#batch-file').setInputFiles(filename);
  const action=async(id)=>{const wait=page.waitForResponse(r=>new URL(r.url()).pathname==='/api/author/import');await page.locator('#'+id).click();const res=await wait;assert.equal(res.status(),200);const data=await res.json();assert.deepEqual(data.errors,[]);return data;};
  const check=await action('check-batch');assert.equal(check.saved,false);const save=await action('commit-batch');assert.equal(save.saved,true);
  await page.locator('#batch-report').getByText(/importat/).first().waitFor();return {controllo:check,salvataggio:save,pagina:'#autore/lotti',testo:(await page.locator('#batch-report').innerText()).trim()};
}
async function sessionStudent(engine,authorCtx,name){
  const ctx=await engine.newContext({locale:'it-IT',viewport:{width:320,height:780},reducedMotion:'reduce'});monitor(ctx);
  const st=await record(ctx,'demo',{});const state=await record(ctx,'state');assert.equal(state.user.role,'lettore');
  const roleAuthor=(await record(authorCtx,'state')).user;assert.equal(roleAuthor.role,'autore');assert.notEqual(state.user.id,roleAuthor.id);
  const p=await ctx.newPage();p.setDefaultTimeout(11000);
  for(const id of cases){
    const reported=await record(ctx,'item/'+id);assert.equal(reported.version,1);
    await p.goto('about:blank');await p.goto(base+'/#materiale/'+id+'/'+id.slice(0,2));if(id!=='C2-Q071')await p.getByRole('heading',{name:reported.title,exact:true}).first().waitFor();
    if(id==='C2-Q071'){
      assert.equal(await p.locator('.feedback').count(),0);await p.getByRole('button',{name:'Inizia il quesito',exact:true}).click();
      await p.locator('#response [name=value]').waitFor();const run=p.url().split('#prova/')[1];const before=await record(ctx,'run/'+run);assert.equal(before.items[0].version,1);assert.ok(!('key' in before.items[0])&&!('solution' in before.items[0]));
      await p.locator('#response [name=value]').fill('5.0625');await p.getByRole('button',{name:'Verifica risposta',exact:true}).click();const feedback=p.locator('.feedback');await feedback.waitFor();const item=(await record(ctx,'run/'+run)).items[0];assert.equal(item.correct,true);assert.equal(item.aided,false);assert.equal(item.hints,0);assert.ok(item.solution);const screenshot=name==='Chromium'?await shot(p,feedback,'C2-Q071-v1-esito-320.png'):null;
      const facts=await metrics(feedback,p);report.lettore.push({browser:name,id,revisione:item.version,chiavePrima:'assente',soluzionePrima:'assente',input:'5.0625',corretto:item.correct,aiuti:item.hints,assistito:item.aided,chiaveDopo:item.key,blocchiSoluzione:item.solution.length,misure:facts,schermata:screenshot});
    }else{
      const view=p.locator('.lettura-contenuto').first();await view.waitFor();const parent=view.locator('..');const facts=await metrics(parent,p);const progression=await pacing(parent,id,true);const file=name==='Chromium'?await shot(p,(await view.locator('figure').count())?view.locator('figure').first():view,id+'-v1-320.png'):null;
      report.lettore.push({browser:name,id,revisione:reported.version,misure:facts,progressione:progression,schermata:file});
    }
  }
  const restricted=await ctx.request.get(base+'/api/author/item/C2-E007');assert.ok([401,403].includes(restricted.status()));await ctx.close();return {ruoliDistinti:true,lettoreAccedeAEditor:restricted.status()};
}
async function tutorChoice(view,id,engineName){
  const names=id==='C2-E007'?['Via delle forze.','Via della misura.']:['Via dell’equazione di stato.','Via del confronto.'];
  const order=engineName==='Chromium'?names:[...names].reverse();
  const blocks=view.locator('.lettura-contenuto .copy').first();
  await view.getByRole('button',{name:'Un passaggio alla volta',exact:true}).press('Enter');
  const initially=await blocks.locator(':scope > :visible').count();
  await view.getByRole('button',{name:'Mostra tutto',exact:true}).press('Enter');
  const trace=[];
  for(const name of order){
    const paragraph=blocks.locator(':scope > p').filter({hasText:name}).first();
    await paragraph.scrollIntoViewIfNeeded();
    assert.ok(await paragraph.isVisible());
    trace.push({inizio:name,inViewport:await paragraph.evaluate(p=>{const r=p.getBoundingClientRect();return r.top<innerHeight&&r.bottom>0;})});
  }
  assert.ok(trace.every(t=>t.inViewport));
  return {azione:'Dal primo passaggio, una attivazione nativa di Mostra tutto riapre tutti i blocchi. Il tutor raggiunge con scorrimento il primo e il secondo percorso nell’ordine scelto.',blocchiPrimoPassaggio:initially,blocchiDopoMostraTutto:await blocks.locator(':scope > :visible').count(),ordine:trace};
}
async function draftViews(engine,authorState,name){
  const ctx=await engine.newContext({locale:'it-IT',viewport:{width:320,height:780},storageState:authorState,reducedMotion:'reduce'});monitor(ctx);const p=await ctx.newPage();p.setDefaultTimeout(11000);
  for(const id of cases){
    const data=await record(ctx,'author/item/'+id);assert.equal(data.head.live,1);assert.equal(data.head.draft,2);await p.goto('about:blank');await p.goto(base+'/#autore/modifica/'+id);await p.locator('#show-preview').click();
    const view=p.locator('#edit-preview .reader.preview');await view.waitFor();let steps=null,libertaTutor=null;if(id!=='C2-Q071'){steps=await pacing(view,id);libertaTutor=await tutorChoice(view,id,name);}
    const facts=await metrics(view,p);assert.ok(facts.formule.every(f=>f.errori===0&&f.mathml),id+' KaTeX');assert.equal(facts.figure.length,id==='C2-Q071'?2:1);assert.ok(facts.figure.every(f=>f.alt&&f.rispostaImmagine===200));
    if(id!=='C2-Q071'){
      assert.equal(facts.tabelleMathML.length,1);
      const rows=facts.tabelleMathML[0].slice(1).map(row=>row.map(cell=>cell.replaceAll(' ','').replaceAll(' ','').replaceAll(' ','')));
      const expected=id==='C2-E007'?[['800','360','90'],['900','405','45']]:[['100','300','0,49884'],['200','300','0,24942'],['100','360','0,598608']];
      assert.deepEqual(rows,expected);
      const rects=facts.figure[0].coordinate;
      if(id==='C2-E007'){const y=Number(facts.figure[0].superficie.match(/^M5 (\d+)H205$/)[1]);assert.deepEqual(rects.map(r=>(Number(r.y)+Number(r.height)-y)/Number(r.height)),[.8,.9]);}
      else assert.deepEqual(rects.map(r=>Number(r.width)/Number(rects[0].width)),[1,.5,1.2]);
    }
    const file=name==='Chromium'?await shot(p,view.locator('figure').first(),id+'-bozza-v2-320.png'):null;
    const tabella=name==='Chromium'&&id!=='C2-Q071'?await shot(p,view.locator('.math').filter({has:view.page().locator('mtable')}).first(),id+'-tabella-bozza-320.png'):null;
    report.editor.push({browser:name,id,head:data.head,revisioneAnteprima:data.record.version,route:'#autore/modifica/'+id,misure:facts,progressione:steps,libertaTutor,schermata:file,schermataTabella:tabella});
  }
  await ctx.close();
}
try{
  const [msg]=await Promise.race([once(server.stdout,'data',{signal:AbortSignal.timeout(60000)}),once(server,'exit').then(()=>{throw Error('Server terminato prima dell’ascolto');})]);base='http://127.0.0.1:'+Number(String(msg).trim());
  report.python=py('import sys,pyexpat;print(sys.version.split()[0],pyexpat.EXPAT_VERSION)').trim();report.prima=snap();const browser=await chromium.launch();browserProcesses.push(browser);
  const author=await browser.newContext({locale:'it-IT'});monitor(author);const ticket=randomBytes(32).toString('base64url');
  py('from server.store import connect,NOW\nimport sys\nwith connect() as db: db.execute("INSERT INTO tickets VALUES(?,?)",(sys.argv[1],NOW()+150))',[hash(ticket)]);
  await record(author,'owner',{ticket});assert.equal((await record(author,'state')).user.role,'autore');const page=await author.newPage();page.setDefaultTimeout(11000);
  for(const name of [examples,pressure]){report.lotti[path.basename(name)]={sha256:hash(await readFile(name)),...await imports(page,name)};}
  report.dopoImport=snap();for(const id of cases)assert.deepEqual(report.dopoImport.head[id],{live:1,draft:2});assert.equal(report.prima.improntaCatalogoLive,report.dopoImport.improntaCatalogoLive);
  const storage=await author.storageState();const safari=await webkit.launch();browserProcesses.push(safari);
  report.motori={Chromium:browser.version(),WebKit:safari.version(),stampa:path.basename(env.ASTRA_CHROME)};
  for(const [engine,name] of [[browser,'Chromium'],[safari,'WebKit']]){
    await draftViews(engine,storage,name);console.log(name,'anteprime completate');const role=await sessionStudent(engine,author,name);report.ruoli=role;console.log(name,'lettore e Q071 completati');
  }
  for(const id of cases)for(const v of [1,2]){report.carta.push(authenticPrint(id,v));console.log('A4',id,'v'+v);}
  report.dopoTutteLeProve=snap();assert.deepEqual(report.dopoTutteLeProve,report.dopoImport);assert.equal(report.dopoImport.auditEditoriale.filter(row=>row[0]==='pubblicazione').length,0);
  assert.deepEqual(report.richiesteEsterne,[]);assert.deepEqual(report.erroriBrowser,[]);
  for(const file of (await readdir(out)).filter(f=>/\.(png|pdf)$/.test(f)).sort())report.sha256File[file]=hash(await readFile(path.join(out,file)));
  report.esito='eseguito';report.finitoUTC=new Date().toISOString();await writeFile(path.join(out,'ricevuta-editoriale.json'),JSON.stringify(report,null,2)+'\n');
  console.log('Completate',report.editor.length,'anteprime,',report.lettore.length,'letture e',report.carta.length,'prove A4; SHA',report.prodotto);
}finally{
  for(const b of browserProcesses)await b.close();server.kill();await rm(temp,{recursive:true,force:true});
}
