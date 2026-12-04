import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {mkdir, writeFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {core, host, digest} from './fixture.mjs';

const [project, expected, phase, destination] = process.argv.slice(2);
assert.ok(['base','lavorazione','head','merge'].includes(phase));
const app=path.resolve(project), out=path.resolve(destination);
const git=(...args)=>execFileSync('git',args,{cwd:app,encoding:'utf8'}).trim();
assert.equal(git('rev-parse','HEAD'),expected);
if (phase !== 'lavorazione') assert.equal(git('status','--porcelain','--','.'),'');
const require=createRequire(path.join(path.resolve(process.env.PACKAGE_PLAYWRIGHT || app),'package.json'));
const hostModules=createRequire(new URL('./host/package.json',import.meta.url));
const {Client}=require('@modelcontextprotocol/sdk/client/index.js');
const {StdioClientTransport}=require('@modelcontextprotocol/sdk/client/stdio.js');
const {chromium,webkit,request}=require('playwright');
const baseline=phase==='base', mime='text/html;profile=mcp-app', uri='ui://cric/lettore-v1.html', bank='SIM-C2-L004-03';
const endpoint='/api/v1/resource-cases', email='destinatario-c2@example.test', password='solo-archivio-sintetico-1';
const instruction='Confronta i due volumi emersi con lo stesso blocco in acqua.';
const privateValues=['Preparazione di domani','Nota personale arancione','Prima parte privata','Seconda parte privata',email];
const report={sha:expected,tree:git('rev-parse','HEAD^{tree}'),fase:phase,utc:new Date().toISOString(),sdk:'@modelcontextprotocol/sdk',sdkHost:'@modelcontextprotocol/ext-apps@2.0.4',motori:[],providerChiamati:0};
await mkdir(out,{recursive:true});
const service=await core(app), clients=[], hosts=[], contexts=[];
let delivery, cases=[];
async function mcp(visual) {
  const relevant=visual?{extensions:{'io.modelcontextprotocol/ui':{mimeTypes:[mime]}}}:{};
  const client=new Client({name:'host-c2-autorizzato',version:'1.0'}, {capabilities:relevant});
  clients.push(client);
  const transport=new StdioClientTransport({command:service.py, cwd:app, env:service.env,
    args:['-m','tools.assistente_editoriale','mcp','--library',service.library,'--course','C2','--allow','search','--allow','read',
          ...(baseline?[]:['--reader-origin',service.origin])]});
  await client.connect(transport);
  const tools=(await client.listTools()).tools;
  assert.deepEqual(tools.map(t=>t.name),['search','read']);
  const lookup=await client.callTool({name:'search',arguments:{query:'Archimede'}});
  const matches=JSON.parse(lookup.content[0].text);
  const edition=matches.find(entry=>entry.id==='C2-L004');
  assert.ok(edition,matches.map(m=>m.title).join(', '));
  const result=await client.callTool({name:'read',arguments:{id:edition.id}});
  assert.equal(Boolean(result.isError),false);
  const lesson=JSON.parse(result.content[0].text);
  assert.equal(lesson.version,edition.version); assert.equal(lesson.title,edition.title);
  assert.ok(lesson.passages.length);
  const readTool=tools.find(t=>t.name==='read');
  let resource=null;
  if (visual && !baseline) {
    assert.equal(readTool._meta?.ui?.resourceUri,uri);
    assert.deepEqual(client.getServerCapabilities().resources,{});
    const listing=await client.listResources();assert.equal(listing.resources[0].uri,uri);
    resource=(await client.readResource({uri})).contents[0];
    assert.equal(resource.mimeType,mime);assert.ok(resource.text.includes('ui/open-link'));
  } else assert.equal(readTool._meta?.ui,undefined);
  if (!baseline) {
    assert.deepEqual(result.structuredContent,lesson);assert.equal(lesson.reader.source,'Biblioteca esportata');
    assert.equal(lesson.reader.collectionsUrl,service.origin+'/#raccolte');
  } else assert.equal(lesson.reader,undefined);
  const exposed=JSON.stringify({result,tools,resource,lookup});
  for (const token of [...privateValues,instruction,delivery?.id,...cases.map(item=>item.id)].filter(Boolean)) assert.ok(!exposed.includes(token),token);
  return {result,resource,lesson,toolNames:tools.map(t=>t.name),rank:matches.findIndex(m=>m.id===edition.id)+1};
}
async function api(ctx, name, data, status=200) {
  const url=service.origin+name;
  const response=data===undefined?await ctx.get(url):await ctx.post(url,{headers:{'X-Astra-Request':'1'},data});
  assert.equal(response.status(),status, name+' '+(response.status()===status?'':await response.text()));
  return response.json();
}
async function makeActor(address) {
  const ctx=await request.newContext(); contexts.push(ctx);
  await api(ctx,'/api/register',{email:address,password});service.grant(address);return ctx;
}
async function readView(page,density) {
  const values=page.locator('[data-readings]');
  await values.waitFor();
  assert.equal(Number(await page.locator('[data-controls] input[name=x]').inputValue()),density);
  assert.equal(Number(await page.locator('[data-controls] input[name=volume]').inputValue()),450);
  assert.equal(await page.locator('[data-view][aria-pressed=true]').getAttribute('data-view'),'diagram');
  const readout=await values.innerText(), immersed=density*450/1000, emerged=450-immersed;
  assert.ok(readout.replace(/\s+/gu,' ').includes('Volume immerso '+immersed+' cm³'),readout);
  assert.ok(readout.replace(/\s+/gu,' ').includes('Volume emerso '+emerged+' cm³'),readout);
  return {density,total:450,immersed,emerged,view:'diagram'};
}
async function run() {
  report.esportazione={lezioni:service.exported,sha256:await service.hash()};
  const tutor=await makeActor('tutor-c2@example.test');const recipient=await makeActor(email);
  const expectedLesson=await api(recipient,'/api/item/C2-L004');
  if(baseline) {
    await api(recipient,endpoint+'/spec/'+bank,undefined,404);
    await api(recipient,endpoint+'/deliveries',undefined,404);
  } else {
    const spec=await api(tutor,endpoint+'/spec/'+bank);
    for(const [idx,density] of [900,800].entries()) {
      const c=structuredClone(spec.initialCase);c.parameters={x:density,volume:450};c.view='diagram';c.time=0;
      const item=await api(tutor,endpoint+'/cases',{requestId:'caso-'+density,title:privateValues[idx+2],note:privateValues[1],case:c});
      assert.deepEqual(item.case,c);cases.push(item);
    }
    const collection=await api(tutor,endpoint+'/collections',{requestId:'collezione-1',title:privateValues[0],note:privateValues[1],caseIds:cases.map(i=>i.id)});
    delivery=await api(tutor,endpoint+'/collections/'+collection.id+'/deliver',{requestId:'lezione-1',revision:collection.revision,recipient:email,instruction});
    const independent=await request.newContext();contexts.push(independent);
    await api(independent,'/api/login',{email,password});
    const reopened=await api(independent,endpoint+'/deliveries/'+delivery.id);
    assert.deepEqual(reopened.cases.map(item=>item.case),cases.map(item=>item.case));assert.equal(reopened.instruction,instruction);
    for(const marker of privateValues) assert.ok(!JSON.stringify(reopened).includes(marker));
    report.secondoConsumer={tipo:'Client HTTP con seconda login del destinatario',consegna:delivery.id,ricevutaCreata:delivery.created,
      riferimentoCoincidente:true,istruzione:reopened.instruction,casi:reopened.cases.map(item=>item.case)};
  }
  const before=baseline?null:service.ledger();
  const visual=await mcp(true), plain=await mcp(false);
  assert.deepEqual(visual.lesson,plain.lesson);assert.equal(plain.lesson.version,expectedLesson.version);assert.equal(plain.lesson.title,expectedLesson.title);
  report.ricerca={query:'Archimede',posizione:plain.rank,id:plain.lesson.id,versione:plain.lesson.version,titolo:plain.lesson.title,
    strumenti:plain.toolNames,passaggi:plain.lesson.passages.length,html:visual.resource?digest(visual.resource.text):null,
    linkTestuale:!!plain.result.content[1],datiPersonaliNelProtocollo:0};
  if(baseline) {report.esito='Biblioteca consultabile; widget, raccordo e consegna assenti.';return;}
  const bundle=await hostModules('esbuild').build({entryPoints:[fileURLToPath(new URL('./host/ponte.mjs',import.meta.url))],platform:'browser',bundle:true,format:'iife',write:false,logLevel:'silent'});
  for(const [name,engine] of [['chromium',chromium],['webkit',webkit]]) {
    const browser=await engine.launch({...(name==='chromium' && process.env.ASTRA_CHROME?{executablePath:process.env.ASTRA_CHROME}: {})});
    try {
      for(const mode of ['widget','testo']) {
        const sample=mode==='widget'?visual:plain;
        const surface=await host({result:sample.result,resource:sample.resource,allowed:service.origin+'/#raccolte'},bundle.outputFiles[0].text);
        hosts.push(surface);
        const context=await browser.newContext({locale:'it-IT',viewport:{width:980,height:720}});
        try {
          await api(context.request,'/api/login',{email,password});
          const page=await context.newPage();page.setDefaultTimeout(11000);
          const operations=[];page.on('request',req=>{if(req.url().startsWith(service.origin)&&!['GET','HEAD'].includes(req.method())) operations.push(req.method()+' '+new URL(req.url()).pathname);});
          await page.goto(surface.origin+(mode==='widget'?'/app':'/plain'));
          let action;
          if(mode==='widget') {
            const frame=page.frameLocator('iframe'); await frame.getByText('Biblioteca esportata · C2-L004 · v'+plain.lesson.version).waitFor();
            await frame.getByRole('heading',{name:plain.lesson.title}).waitFor();action=frame.getByRole('button',{name:'Apri le raccolte ricevute in CRIC'});
          } else action=page.getByRole('link',{name:'Apri le raccolte ricevute in CRIC'});
          await page.screenshot({path:path.join(out,name+'-'+mode+'.png')});
          const start=performance.now();await action.click();await page.waitForURL(service.origin+'/#raccolte');
          await page.getByRole('link',{name:instruction}).click();
          await page.getByRole('link',{name:'Apri il caso 1'}).click();
          const restored=await readView(page,900), elapsed=Math.round(performance.now()-start);
          await surface.close();hosts.pop();
          await assert.rejects(fetch(surface.origin+'/app'));
          await page.reload();const after=await readView(page,900);assert.deepEqual(after,restored);
          const result=await api(context.request,endpoint+'/deliveries/'+delivery.id);assert.equal(result.cases[0].case.parameters.x,900);
          assert.deepEqual(operations,['POST '+endpoint+'/validate','POST '+endpoint+'/validate']);
          assert.equal(service.ledger(),before);
          report.motori.push({motore:name,versione:browser.version(),modo:mode,gestiDallaSchedaAlBanco:3,ms:elapsed,ricopiature:0,
            alBanco:restored,reloadDopoArrestoHost:after,validazioniSenzaScrittura:operations.length,registriCoreInvariati:true});
        } finally {await context.close();}
      }
    } finally {await browser.close();}
  }
  report.registriCore=JSON.parse(before);
  const hash=await service.hash();assert.equal(hash,report.esportazione.sha256);
  await service.stop();await assert.rejects(fetch(service.origin+'/api/state'));
  const disconnected=await mcp(false);assert.deepEqual(disconnected.lesson,plain.lesson);
  report.coreSpento={hostStdioSeparato:true,lezioneEsportataDisponibile:disconnected.lesson.id,raccoltaPersonaleRaggiungibile:false};
  report.esito='PASS';
}
try {await run();await writeFile(path.join(out,'mcp.json'),JSON.stringify(report,null,2)+'\n');console.log(phase,report.esito,report.motori.length);}
finally {for(const client of clients) await client.close();for(const surface of hosts) await surface.close();for(const context of contexts) await context.dispose();await service.close();}
