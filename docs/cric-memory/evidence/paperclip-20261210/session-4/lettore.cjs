const {chromium}=require(process.env.HOME+'/.npm/_npx/e41f203b7505f1fb/node_modules/playwright-core');
const fs=require('node:fs');
const path=require('node:path');
const url=require('node:url');
(async()=>{
const b=await chromium.launch({headless:true,executablePath:process.env.HOME+'/Library/Caches/ms-playwright/chromium_headless_shell-1223/chrome-headless-shell-mac-arm64/chrome-headless-shell'});
try{
for(const [width,height] of [[375,812],[1280,850]]){
 const context=await b.newContext({viewport:{width,height},offline:true});
 const page=await context.newPage();
 const assert=require('node:assert/strict'),errors=[];
 page.setDefaultTimeout(3500);page.on('pageerror',e=>errors.push(String(e)));
 const file=url.pathToFileURL(path.resolve('../oggi/dist/Ardesia-CRIC.html')).href;
 await page.goto(file);
 const snap=async name=>page.screenshot({path:name+width+'.jpg',quality:60});
 await snap('indice');
 const summary=await page.evaluate(async()=>{
  const bad=await Promise.all(pages.filter(p=>p.image).map(async p=>{const m=new Image();m.src=p.image;await m.decode();return !m.naturalWidth}));
  const check=(b,m)=>{if(!b)throw Error(m)}
  check(!bad.some(Boolean)&&bad.length===57,'SVG');
  check(document.querySelectorAll('#list a').length===232,'index');
  check(DATA.pdf.startsWith('data:application/pdf;base64,JVBER'),'pdf')
  $('index').hidden=true;$('reader').hidden=false;
  const from=pages.filter(p=>p.source);
  check(from.length===184,'domande del libro: '+from.length);
  let math=0;
  for(const p of from){
   reader(p);
   check(!$('fromBook').hidden&&!$('sourceReveal').open&&$('sourceQuestion').textContent&&$('sourceAnswer').textContent,'testo '+p.id);
   $('sourceReveal').open=true;math+=$('fromBook').querySelectorAll('math').length;
   check(document.documentElement.scrollWidth<=innerWidth+1,'larghezza '+p.id);
   for(const a of $('fromBook').querySelectorAll('a'))check(index.has(a.hash.slice(1)),'riferimento')
  }
  check(math===546,'formule');
  let n=0;const list=[];
  for(const p of cards){
   reader(p);check($('feedback').hidden&&$('explain').textContent===''&&$('tips').textContent==='','spoiler');
   check($('original').href.endsWith('#page='+p.page),'ref');
   $('help').click();check($('tips').textContent&&!$('feedback').textContent.includes(p.card.spiega),'help');
   const answer=()=>[...document.querySelectorAll('#choices input')].find(e=>e.value===p.card.giusta);
   answer().click();$('submit').click();check(!$('feedback').hidden&&events.at(-1).help&&events.at(-1).ok,'aided');
   $('retry').click();answer().click();$('submit').click();check(!events.at(-1).help&&events.at(-1).ok,'retry');
   list.push(p.id);n++;
  }
  check(due().size===n,'riprova immediata');
  const stamp=Date.now(),id=list[0],before=events;
  events=[{id,ok:false,help:true,at:stamp},{id,ok:true,help:false,at:stamp+10}];check(due().size===1,'richiamo non cancellato');
  const tomorrow=new Date(stamp);tomorrow.setDate(tomorrow.getDate()+1);
  events.push({id,ok:true,help:false,at:tomorrow.getTime()});check(!due().size,'richiamo chiuso alla data');
  events=before;
  return {n,list}
 });
 console.log(width,'184 autoverifiche, 546 formule',summary.n,'schede',summary.list.join(' '));assert(summary.n>0);
 await page.goto(file+'#u2t3');await page.locator('#reader').waitFor({state:'visible'});
 await page.locator('#graph').evaluate(i=>i.decode());await snap('book');
 await page.click('#plot');await page.click('#scale');await page.click('#close');
 await page.click('#help');await page.locator('#choices input').first().check();await page.click('#submit');
 await page.click('#navD');await page.waitForSelector('#notes .entry');
 assert(await page.locator('#days button').count()>=2);await page.click('#forward');await page.waitForSelector('#notes a');await snap('diario');await page.click('#back');
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
 await page.locator('#days button').first().click();
 assert(await page.evaluate(()=>document.activeElement.getAttribute('aria-pressed')==='true'));
 await page.evaluate(()=>$('remember').click());
 const other=await page.context().newPage();
 await other.goto(file);
 const saved=await other.evaluate(()=>events.length);
 await page.evaluate(()=>{events.push({...events[0],at:Date.now()+100});save()});
 await other.evaluate(()=>{reader(cards.at(-1))});
 await page.reload();
 assert.equal(await page.evaluate(()=>events.length),saved+1);
 await page.evaluate(()=>$('remember').click());await other.close();
 await page.close();await context.close();assert.deepEqual(errors,[]);
 const q=await b.newPage({viewport:{width,height}});q.on('pageerror',e=>errors.push(String(e)));
 const o=path.resolve('../product/officina-di-fisica');
 await q.route('**/*',async r=>{
  const u=new URL(r.request().url());if(u.origin!=='http://127.0.0.1:53338')return r.abort();
  if(u.pathname==='/')return r.fulfill({contentType:'text/html',body:'<meta charset=utf-8><style>svg{width:100%;max-width:720px}</style><main></main>'});
  if(!u.pathname.startsWith('/static/js/'))return r.abort();
  return r.fulfill({path:o+u.pathname,contentType:'text/javascript'});
 });
 await q.goto('http://127.0.0.1:53338/');
 const problem=JSON.parse(fs.readFileSync(o+'/content/esperienze-C2.json')).find(x=>x.id==='SIM-C2-L005-05');
 const samples=await q.evaluate(async row=>{
  const {mountBook}=await import('/static/js/giornale.js');
  const m=document.querySelector('main'),t=Date.parse('2026-12-10T08:00:00Z')/1000;
  const rows=[{course:'C2',page:1,entry:{run:'a',index:0,at:t,skill:'C2-L005',title:'Portata',observed:{due:t+21600}}}];
  mountBook(m,{now:t+60,rows});
  m.querySelector('[data-latest]').click();if(!m.querySelector('[data-note="1"][aria-pressed=true]'))throw Error('ultima');
  m.querySelector('.jb-recall').click();if(!m.innerText.includes('Il prossimo ripasso'))throw Error('futuro');
  const {esperienza}=await import('/static/js/banchi/voci/esperimento.js');
  const {disegna2D}=await import('/static/js/banchi/voci/tavola.js');
  const app=await esperienza(row),shots=[];
  for(const x of [0,12,8]){
   m.innerHTML=disegna2D(app.elements(x,2),'Biforcazioni','bench-diagram',innerWidth);
   const arrows=[...m.querySelectorAll('path[stroke-width="2.7"]')];
   shots.push([arrows.length,arrows.some(p=>Math.abs(p.getTotalLength()-51.7)<0.02)]);
  }return shots;
 },problem);
 console.log(width,'timeline e frecce',JSON.stringify(samples));assert.deepEqual(samples,[[2,true],[2,true],[3,true]]);
 await q.locator('svg').first().screenshot({path:'flusso'+width+'.jpg'});assert.deepEqual(errors,[]);await q.close();
}
} finally{await b.close()}
})().catch(e=>{console.error(String(e).slice(0,480));process.exitCode=1})
