const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const binary=process.env.CRIC_CHROMIUM;
const scratch=fs.mkdtempSync('/tmp/cric-c2-font-');
fs.writeFileSync(path.join(scratch,'fonts.conf'),'<fontconfig><dir>/usr/share/fonts/truetype/dejavu</dir><cachedir>'+scratch+'/cache</cachedir></fontconfig>');
const env={...process.env,FONTCONFIG_FILE:path.join(scratch,'fonts.conf'),FONTCONFIG_PATH:scratch,LD_LIBRARY_PATH:[path.join(path.dirname(binary),'al2023','lib'),path.dirname(binary),process.env.LD_LIBRARY_PATH||''].join(':')};
(async()=>{
const browser=await chromium.launch({executablePath:binary,args:['--single-process','--no-zygote','--no-sandbox','--disable-dev-shm-usage','--disable-gpu'],env});
const report={browser:browser.version(),source:'77ce411db3b95afd45cb2a3ebe51588cbdded07c / C2-Q044 v1 / C2-L005',results:[]};
try{
const c=await browser.newContext({locale:'it-IT'});
 const page=await c.newPage(); const errors=[];const network=[];
 page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith('file:'))network.push(r.url())});
 for(const width of [320,390]){
 await page.setViewportSize({width,height:800});
 const load=()=>page.goto(pathToFileURL(path.join(__dirname,'C2-recupero-portate.html')).href);
 await load();
 assert.equal(await page.locator('#transfer').isVisible(),false);
 async function initial(number,reason) {
   await page.locator('#number').fill(number);await page.locator('[name=how][value='+reason+']').check();
   await page.getByRole('button',{name:'Verifica i due passaggi'}).press('Enter');
   return page.locator('#origin-result').textContent();
 }
 assert.match(await initial('18','half'),/non che i due rami/);
 assert.match(await initial('18','units'),/intervalli diversi/);
 assert.match(await initial('18','unknown'),/Dal solo numero non posso dire/);
 assert.match(await initial('22','half'),/^Valore corretto.*ripartizione uguale/);
 assert.match(await initial('21','balance'),/^Valore da rivedere.*controlla il conto/);
 assert.match(await initial('22,00','balance'),/^Valore corretto/);
 assert.equal(await page.locator('#try-result').isVisible(),false);
 assert.equal(await page.locator('#next').isVisible(),false);
 const variants=[];
 for(let i=0;i<12;i++){
   const prompt=await page.locator('#problem').textContent();
   const [q,U,a,V]=prompt.match(/Entrano (\d+) mL\/(s|min);.* (\d+) mL\/(s|min)\./).slice(1);
   const answer=Number(q)/(U==='s'?1:60)-Number(a)/(V==='s'?1:60);
   if(i===0){
     await page.locator('#retry').fill('12x'); await page.locator('#method').selectOption('sum');
     await page.getByRole('button',{name:'Controlla la riprova'}).press('Enter');
     assert.match(await page.locator('#try-result').textContent(),/Inserisci un numero/);
     assert.equal(await page.locator('#next').isVisible(),false);
   }
   await page.locator('#retry').fill(String(i===1?answer+1:answer));
   await page.locator('#method').selectOption(i===0?'same':'sum');
   await page.getByRole('button',{name:'Controlla la riprova'}).press('Enter');
   const out=await page.locator('#try-result').textContent();
   assert.match(out,i===0?/^Valore corretto\. Il controllo scelto non giustifica/:i===1?/^Valore da rivedere\. Controllo coerente/:/^Valore corretto\. Controllo coerente/);
   assert.ok(out.includes('= '+answer+' mL/s.'));
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth===innerWidth));
   variants.push({prompt,answer,out});
   await page.locator('#next').press('Enter');
   assert.equal(await page.locator('#try-result').isVisible(),false);
   assert.equal(await page.locator('#retry').inputValue(),'');
   assert.equal(await page.evaluate(()=>document.activeElement.id),'transfer-title');
 }
 assert.equal(new Set(variants.map(x=>x.prompt)).size,12);
 await page.reload();assert.equal(await page.locator('#transfer').isVisible(),false);
 assert.deepEqual(errors,[]);assert.deepEqual(network,[]);
 report.results.push({width,variants,independentNumberAndMethod:true,keyboard:true,networkRequests:0,overflow:false});
}
 await c.close();
report.status='PASS';fs.writeFileSync(path.join(__dirname,'browser-receipt.json'),JSON.stringify(report,null,2)+'\n');
console.log(report.browser,report.status,report.results.map(x=>x.width+':'+x.variants.length).join(', '));
}finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
