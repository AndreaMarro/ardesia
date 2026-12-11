/* Isolated public consumer check. No signed-in browser or student data. */
const fs=require('fs'),path=require('path'),http=require('http'),assert=require('node:assert/strict'),crypto=require('crypto');
const {chromium,firefox,webkit}=require('playwright');
const dir=path.resolve(process.argv[2]),out=path.resolve(process.argv[3]);fs.mkdirSync(out,{recursive:true});
const report={observedAt:new Date().toISOString(),scope:'Isolated anonymous synthetic browser; not physical-device or field-load certification',files:{},results:[]};
function inventory(folder,prefix=''){for(const e of fs.readdirSync(folder,{withFileTypes:true})){const n=path.join(prefix,e.name),p=path.join(folder,e.name);if(e.isDirectory())inventory(p,n);else report.files[n]=crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')}}inventory(dir);
function save(){fs.writeFileSync(path.join(out,'report.json'),JSON.stringify(report,null,2)+'\n')}
const server=http.createServer((q,s)=>{let n=decodeURIComponent(new URL(q.url,'http://a').pathname);if(n.endsWith('/'))n+='index.html';const f=path.resolve(dir,'.'+n);if(!f.startsWith(dir+'/')||!fs.existsSync(f)){s.writeHead(404);s.end();return}s.setHeader('content-type',({'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.pdf':'application/pdf','.webp':'image/webp','.png':'image/png','.woff2':'font/woff2','.svg':'image/svg+xml'})[path.extname(f)]||'application/octet-stream');s.end(fs.readFileSync(f))});
const geometry=p=>p.evaluate(()=>({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,overflow:document.documentElement.scrollWidth>innerWidth+1,brokenImages:[...document.images].filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src)}));
const ids=['onde-3d','prova-esame','laboratorio','esercizi','formule-grafici','lettura-guidata','fonti-notebook','letture','diretta'];
async function run(){
 await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port;
 const engines={chromium:[chromium,process.env.CRIC_CHROMIUM||'/tmp/cric-product-design/chromium'],firefox:[firefox,process.env.CRIC_FIREFOX||'/tmp/cric-product-design/browsers/firefox-1538/firefox/firefox'],webkit:[webkit,process.env.CRIC_WEBKIT||'/tmp/cric-product-design/browsers/webkit-2336/pw_run.sh']};
 for(const [engine,[type,executablePath]]of Object.entries(engines)){
  if(process.env.ONLY_ENGINE&&process.env.ONLY_ENGINE!==engine)continue;
  const b=await type.launch({headless:true,executablePath,...(engine==='chromium'?{args:['--no-sandbox']}:{})});
  try{
   for(const width of (engine==='chromium'?[1440,390,320]:[390])){
    const c=await b.newContext({viewport:{width,height:width===1440?1000:844},reducedMotion:'reduce'}),p=await c.newPage();p.setDefaultTimeout(10000);
    const row={engine,version:b.version(),width,js:true,checks:[],errors:[],httpErrors:[],egress:[]};report.results.push(row);
    p.on('pageerror',e=>row.errors.push(String(e)));p.on('response',r=>{if(r.status()>=400)row.httpErrors.push({url:r.url(),status:r.status()})});
    await c.route('**/*',r=>{if(!r.request().url().startsWith(base+'/')){row.egress.push(r.request().url());return r.abort()}return r.continue()});
    try{
     await p.goto(base+'/#diario',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
     assert.equal(await p.locator('.jb-track button').count(),10);assert.equal(await p.locator('[data-topic] option').count(),5);
     assert(await p.locator('.jb-toolbar').isVisible());assert(await p.locator('.jb-caption').isVisible());
     assert.equal(await p.locator('.jb [aria-current="date"]').getAttribute('data-day'),'2026-12-02');
     assert.match(await p.locator('.jb-writing').innerText(),/unità diverse/);
     row.typography=await p.locator('.jb-date').evaluate(e=>({font:getComputedStyle(e).fontFamily,style:getComputedStyle(e).fontStyle,italicLoaded:document.fonts.check('italic 32px Baskervville')}));assert(row.typography.italicLoaded);
     await p.locator('#diario').scrollIntoViewIfNeeded();await p.screenshot({path:path.join(out,`${engine}-${width}-diario-arrivo.png`)});
     if(engine==='chromium')await p.locator('.quaderno-campione').screenshot({path:path.join(out,`${engine}-${width}-quaderno.png`)});
     await p.locator('.jb-track [data-day="2026-12-04"]').click();assert.match(await p.locator('.jb-writing').innerText(),/Con aiuto/);
     await p.locator('.jb-follow').click();assert.match(await p.locator('.jb-writing').innerText(),/Senza aiuti registrati/);
     await p.locator('.jb-follow').click();assert.match(await p.locator('.jb-writing').innerText(),/Riuscito a distanza/);
     await p.locator('[data-topic]').selectOption('C5');await p.locator('[data-jump]').selectOption('2026-12-11');
     assert(await p.locator('.jb-future[aria-current="date"]').count());assert.match(await p.locator('.jb-right').innerText(),/Il prossimo ripasso/);
     await p.locator('[data-topic]').selectOption('');await p.locator('.jb-recall').click();assert.equal(await p.locator('[data-jump]').inputValue(),'2026-12-10');
     await p.locator('[data-latest]').click();assert.equal(await p.locator('[data-jump]').inputValue(),'2026-12-09');
     await p.locator('.jb-track [data-day="2026-12-02"]').click();await p.locator('.jb-practice>summary').click();await p.locator('.jb-practice details>summary').click();
     assert.match(await p.locator('.jb-practice').innerText(),/30 mL\/s.*20 mL\/s/);assert.match(await p.locator('.jb-practice').innerText(),/30 mL\./);
     row.checks.push('Complete4topic10day diary; 2→4→6→9 path; future11Dec; recall10Dec/latest9Dec; distinct30mL accumulation practice');
     for(const id of ids){assert.equal(await p.locator('#'+id).evaluate(e=>e.tagName),'ARTICLE');assert(await p.locator('#'+id+'>.tool-heading').isVisible());}
     assert.equal(await p.locator('.study-tool details[open]').count(),0);assert.equal(await p.locator('.prova-corso[open]').count(),6);assert.equal(await p.locator('.sample-answer[open]').count(),0);
     await p.locator('#onde-3d').scrollIntoViewIfNeeded();assert(await p.locator('.vista-alto').isVisible());
     await p.screenshot({path:path.join(out,`${engine}-${width}-materiali.png`)});
     await p.locator('#onde-alto').focus();await p.keyboard.press('ArrowRight');assert(await p.locator('.vista-lato').isVisible());assert(!(await p.locator('.vista-alto').isVisible()));
     await p.locator('.vista-lato img').scrollIntoViewIfNeeded();
     await p.locator('.vista-lato img').evaluate(i=>i.decode());assert(await p.locator('.vista-lato img').evaluate(i=>i.complete&&i.naturalWidth===645));
     await p.locator('#watt-venti').check();await p.locator('.scelta-quiz summary').click();assert(await p.locator('.quiz-ok').isVisible());
     await p.locator('#watt-due').check();assert(await p.locator('.quiz-rivedi').isVisible());assert(!(await p.locator('.quiz-ok').isVisible()));
     if(engine==='chromium')await p.locator('#prova-esame').screenshot({path:path.join(out,`${engine}-${width}-quiz.png`)});
     await p.locator('label[for="raggio-grande"]').click();assert(await p.locator('.esito-grande').isVisible());assert(!(await p.locator('.esito-medio').isVisible()));
     await p.locator('#formule-grafici summary').click();assert.match(await p.locator('#formule-grafici').innerText(),/0,20 m, cioè 20 cm/);
     const before=await p.locator('#brano-manometro').evaluate(e=>parseFloat(getComputedStyle(e).lineHeight));await p.locator('#lettura-ampia').check();assert((await p.locator('#brano-manometro').evaluate(e=>parseFloat(getComputedStyle(e).lineHeight)))>before);
     row.audio=await p.evaluate(()=>({supported:!!window.speechSynthesis,localItalian:window.speechSynthesis?.getVoices().filter(v=>v.localService&&/^it(?:[-_]|$)/i.test(v.lang)).length||0}));
     if(!row.audio.localItalian){assert(await p.locator('[data-voce-leggi]').isDisabled());assert.match(await p.locator('[data-voce-stato]').innerText(),/indisponibile/);}
     await p.locator('label[for="ripassa-ora"]').click();assert(await p.locator('.se-ora').isVisible());assert(!(await p.locator('.se-dopo').isVisible()));
     await p.locator('.cerca-corso input').fill('fluidi');assert.equal(await p.locator('.course-card:visible').count(),1);await p.locator('.cerca-corso input').fill('');assert.equal(await p.locator('.course-card:visible').count(),6);
     assert.equal(await p.locator('.course-offer .price').count(),6);assert.match(await p.locator('#c6 .course-offer').innerText(),/55.*6 incontri da 90 minuti/s);
     await p.locator('[data-book-open]').click();await p.locator('[data-book-next]').click();assert.match(await p.locator('[data-book-status]').innerText(),/73/);assert(await p.locator('[data-book-page]').nth(1).isVisible());
     row.checks.push('9 always-visible examples;6 course questions visible/answers closed; native3D view and quiz feedback; lab radius; graph; reading; local voice fallback; ripasso; search; prices; page73');
     row.geometry=await geometry(p);assert(!row.geometry.overflow);assert.equal(row.geometry.brokenImages.length+row.egress.length+row.errors.length+row.httpErrors.length,0);
     row.nav=await p.locator('.mast nav a').evaluateAll(a=>a.map(e=>({text:e.textContent,height:e.getBoundingClientRect().height})));assert(row.nav.every(a=>a.height>=44));row.status='PASS';
    }catch(e){row.status='FAIL';row.failure=String(e);await p.screenshot({path:path.join(out,`${engine}-${width}-failure.png`),fullPage:true}).catch(()=>{});}
    finally{save();await c.close();}
   }
   if(engine==='chromium'){
    const c=await b.newContext({viewport:{width:390,height:844},javaScriptEnabled:false}),p=await c.newPage(),row={engine,width:390,js:false};report.results.push(row);
    try{await p.goto(base+'/#diario',{waitUntil:'networkidle'});assert.match(await p.locator('.jb-book').innerText(),/9 dicembre/);for(const id of ids)assert(await p.locator('#'+id+'>.tool-heading').isVisible());await p.locator('#onde-lato').check();assert(await p.locator('.vista-lato').isVisible());await p.locator('#watt-venti').check();await p.locator('.scelta-quiz summary').click();assert(await p.locator('.quiz-ok').isVisible());assert(!(await p.locator('.ascolto').isVisible()));row.geometry=await geometry(p);assert(!row.geometry.overflow);row.status='PASS'}catch(e){row.status='FAIL';row.failure=String(e)}finally{await c.close();save()}
   }
  }finally{await b.close()}
 }
 report.finishedAt=new Date().toISOString();save();console.log(JSON.stringify(report.results.map(({engine,width,js,status,failure})=>({engine,width,js,status,failure})),null,2));server.close();if(report.results.some(r=>r.status!=='PASS'))process.exitCode=1;
}
run().catch(e=>{report.fatal=String(e);save();server.close();process.exitCode=1});
