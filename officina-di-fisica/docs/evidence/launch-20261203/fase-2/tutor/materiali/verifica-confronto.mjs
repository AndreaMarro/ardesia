import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { createServer } from 'node:http';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const base=path.dirname(fileURLToPath(import.meta.url));
if(process.argv.length!==4) throw Error('Uso: node verifica-confronto.mjs PERCORSO_APP CARTELLA_ESITI');
const require=createRequire(path.join(path.resolve(process.argv[2]),'package.json'));
const {chromium,webkit}=require('playwright');
const axe=require.resolve('axe-core/axe.min.js');
const out=path.resolve(process.argv[3]);await fs.mkdir(out,{recursive:true});
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.woff2':'font/woff2'};
const server=createServer(async(req,res)=>{
 try {const reqPath=new URL(req.url,'http://localhost').pathname;
   if(!/^\/(confronto\.(html|css|js)|tavole\/[\w.-]+)$/.test(reqPath)){res.writeHead(404).end();return;}
   const file=path.join(base,reqPath.slice(1));res.writeHead(200,{'Content-Type':types[path.extname(file)]||'application/octet-stream'});res.end(await fs.readFile(file));
 }catch{res.end();}
});
await new Promise(r=>server.listen(0,'127.0.0.1',r));const root=`http://127.0.0.1:${server.address().port}/confronto.html`;
const browser=await chromium.launch();const second=await webkit.launch();
const report={data:new Date().toISOString(),contesto:'Prototipo locale. Tre direzioni #340 adattate al caso C2-E007. Seconda finestra isolata senza autenticazione. Tempi da script, non prove di uso umano.',motori:[browser.version(),second.version()],compiti:[],layout:[],contrastoEAccessibilita:[],file:[],latenza:[],offline:[],richiesteEsterne:[],errori:[]};
async function context(engine,size){const c=await engine.newContext({locale:'it-IT',viewport:size,reducedMotion:'reduce'});c.on('request',req=>{if(!req.url().startsWith('blob:')&&!req.url().startsWith(root.split('/confronto')[0])) report.richiesteEsterne.push(req.url());});c.on('page',p=>p.on('pageerror',e=>report.errori.push(e.message)));return c;}
async function audit(page,label){await page.addScriptTag({path:axe});const issues=await page.evaluate(async()=>{const r=await window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}});return r.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target)}));});report.contrastoEAccessibilita.push({label,issues});}
async function checkLayout(p,modo,width){await p.setViewportSize({width,height:width<600?844:900});await p.evaluate(()=>document.fonts.ready);const info=await p.evaluate(()=>({body:document.documentElement.scrollWidth,viewport:innerWidth,label:document.getElementById('figura').alt,larghezzaFigura:Math.round(document.getElementById('figura').getBoundingClientRect().width),dimensioneTesto:getComputedStyle(document.getElementById('domanda')).fontSize}));assert.ok(info.body<=width,`${modo} ${width}`);report.layout.push({modo,width,...info});}
try{for(const modo of ['campo','passo','margine']){
 const ctx=await context(browser,{width:1280,height:900});const p=await ctx.newPage();
 const actions=[];async function act(verb,fn){const t=performance.now();await fn();actions.push({azione:verb,ms:Math.round(performance.now()-t)});}
 await act('Richiama E007 dal riferimento preparato',()=>p.goto(root+'?modo='+modo));await p.evaluate(()=>document.fonts.ready);
 assert.equal(await p.locator('#bilancio').isVisible(),false);
 await act('Annota la previsione sintetica',()=>p.locator('#previsione').fill('Si immerge di più perché il peso cresce.'));
 await act('Scopri la spiegazione alla densità 800',()=>p.locator('#mostra').click());assert.match(await p.locator('#formula2').innerText(),/450 − 360 = 90/);
 await act('Varia la densità a 900',()=>p.locator('[name=densita][value="900"]').check());assert.match(await p.locator('#formula2').innerText(),/450 − 405 = 45/);
 await p.locator('#figura').evaluate(e=>e.decode());
 await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:path.join(out,modo+'-lettore-desktop.png')});
 await audit(p,modo+' desktop ragionamento aperto');await checkLayout(p,modo,1280);
 for(const width of [320,390]){await checkLayout(p,modo,width);}
 await p.locator('#lettore').evaluate(e=>e.scrollIntoView());await p.screenshot({path:path.join(out,modo+'-lettore-mobile.png')});
 await audit(p,modo+' mobile ragionamento aperto');
 await p.setViewportSize({width:1280,height:900});await p.locator('#offerta').screenshot({path:path.join(out,modo+'-offerta.png')});
 await act('Scrivi la nota privata',()=>p.locator('#promemoria').fill('PERSONALE-SOLO-TUTOR'));
 await act('Scrivi la sola annotazione da consegnare',()=>p.locator('#condivisa').fill('Cerchia il liquido spostato e giustifica perché aumenta.'));
 await act('Prepara riferimento e copia di testo',()=>p.locator('#prepara').click());const href=await p.locator('#riferimento').getAttribute('href');assert.ok(href.includes('rho=900')&&!href.includes('PERSONALE'));
 const copia=path.join(out,modo+'-consegna.txt');await act('Salva la copia da passare',async()=>{const dl=p.waitForEvent('download');await p.locator('#copia').click();await(await dl).saveAs(copia);});
 const student=await context(second,{width:390,height:844});const p2=await student.newPage();
 await act('Apri il riferimento in WebKit separato',()=>p2.goto(href));await p2.locator('#figura').evaluate(e=>e.decode());assert.ok(await p2.locator('[name=densita][value="900"]').isChecked());assert.equal(await p2.locator('#promemoria').count(),0);
 await act('Riapri la copia consegnata',()=>p2.locator('#ricevi').setInputFiles(copia));await p2.locator('#restituita').filter({hasText:'Cerchia il liquido'}).waitFor();assert.doesNotMatch(await p2.locator('body').innerText(),/PERSONALE-SOLO-TUTOR/);
 await act('Ricarica il riferimento con la densità scelta',()=>p2.reload());assert.ok(await p2.locator('[name=densita][value="900"]').isChecked());assert.equal(await p2.locator('#restituita').innerText(),'');
 report.compiti.push({modo,actions,esito:'800/900 e copia verificati. Il riferimento locale ricostruisce 900, la nota richiede riapertura del file. La previsione non viene trasmessa. Il destinatario ha una copia statica.'});
 const durations=await p.evaluate(async()=>{
   const times=[];
   for(let i=0;i<30;i++){
     const input=document.querySelector(`input[value="${i%2?900:800}"]`);const start=performance.now();input.click();
     await document.getElementById('figura').decode();await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));times.push(performance.now()-start);
   }
   return times.sort((a,b)=>a-b);
 });
 report.latenza.push({modo,n:durations.length,definizione:'Evento change fino a SVG decodificato e due callback requestAnimationFrame (Chrome locale, risorse già visitate).',p50Ms:Math.round(durations[14]),p95Ms:Math.round(durations[28]),maxMs:Math.round(durations[29])});
 const offline=await browser.newContext({offline:true});const local=await offline.newPage();
 const file=new URL('confronto.html',import.meta.url);file.searchParams.set('modo',modo);await local.goto(file.href);
 await local.locator('[name=densita][value="900"]').check();await local.locator('#mostra').click();await local.locator('#figura').evaluate(e=>e.decode());
 assert.match(await local.locator('#formula2').innerText(),/450 − 405 = 45/);report.offline.push({modo,esito:'File locale completo con rete disattivata, figura e responso 405/45.'});await offline.close();
 await p.emulateMedia({media:'print'});await p.pdf({path:path.join(out,modo+'-dispensa.pdf'),preferCSSPageSize:true,printBackground:true,tagged:true});
 if(modo==='margine'){
   await p.addStyleTag({content:'@media print{:root{--sans:Arial,sans-serif;--serif:Georgia,serif}}'});
   await p.pdf({path:path.join(out,'margine-stampa-compatibile.pdf'),preferCSSPageSize:true,printBackground:true,tagged:true});
 }
 await student.close();await ctx.close();
}}finally{await second.close();await browser.close();await new Promise(r=>server.close(r));}
for(const f of (await fs.readdir(out)).sort()){if(!/^(campo|passo|margine)-(consegna\.txt|dispensa\.pdf|lettore-(desktop|mobile)\.png|offerta\.png|stampa-compatibile\.pdf)$/.test(f))continue;const data=await fs.readFile(path.join(out,f));report.file.push({nome:f,bytes:data.length,sha256:createHash('sha256').update(data).digest('hex')});}
await fs.writeFile(path.join(out,'ricevuta-confronto.json'),JSON.stringify(report,null,2)+'\n');
assert.deepEqual(report.richiesteEsterne,[]);assert.deepEqual(report.errori,[]);assert.equal(report.contrastoEAccessibilita.flatMap(x=>x.issues).length,0);
console.log(`Verificati ${report.compiti.length} compiti, ${report.layout.length} layout e ${report.file.length} file.`);
