const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
(async()=>{
 const cases=require('./casi.json');
 const browser=await chromium.launch({executablePath:process.env.CRIC_CHROMIUM, args:['--no-sandbox']});
 try{
 const page=await browser.newPage({viewport:{width:320,height:760},acceptDownloads:true});
 const errors=[];const network=[];
 page.on('pageerror',err=>errors.push(String(err)));
 page.on('request',req=>{if(/^https?:/.test(req.url())) network.push(req.url());});
 await page.goto(pathToFileURL(path.join(__dirname,'CRIC-sei-prototipi-R2.html')).href);
 for (const [i,c] of cases.entries()){
 await page.selectOption('#course',c.id);
 assert.equal(await page.locator('#transfer-value').count(),0);
 await page.getByRole('button',{name:'Consegna previsione e mostra svolgimento'}).click();
 assert.equal(await page.locator('#transfer-value').count(),0);
 await page.locator('input[name=forecast][value="'+(i===0?'b':'a')+'"]').check();
 await page.getByRole('button',{name:'Consegna previsione e mostra svolgimento'}).click();
 assert.equal(await page.locator('#transfer-value').count(),1);
 assert.equal(await page.evaluate(()=>document.activeElement?.tagName),'H2');
 await page.locator('input[name=judgment][value="'+(i===0?'b':'a')+'"]').check();
 await page.locator('#reason').fill('Melograno: nota che non deve essere esportata');
 await page.locator('#transfer-value').fill('numero errato');
 await page.getByRole('button',{name:'Consegna trasferimento'}).click();
 assert.equal(await page.getByRole('heading',{name:'Esito e confronto'}).count(),0);
 await page.locator('#transfer-value').fill(String(c.transfer.answer).replace('.',',').replace('-','−'));
 await page.getByRole('button',{name:'Consegna trasferimento'}).click();
 assert.equal(await page.getByText('Valore numerico: corretto.',{exact:true}).count(),1);
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth),true);
 assert.equal(await page.evaluate(()=>document.activeElement?.textContent),'Esito e confronto');
 assert.equal(await page.locator('#print-body').innerText({timeout:2000}).then(s=>s.includes('Soluzione del trasferimento')),true);
 }
 await page.selectOption('#course','C1');
 assert.equal(await page.getByText(/Scelta del modello: da rivedere. Il segno/).count(),1);
 const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('button',{name:'Esporta diario JSON'}).click()]);
 const raw=await fs.readFile(await d.path(),'utf8');const diary=JSON.parse(raw);
 assert.equal(await page.getByText(/Previsione da rivedere.*C1-L003.*C1-Q025/).count(),1);
 assert.equal(diary.entries[0].forecast.correct,false);
 assert.equal(diary.entries.length,6);assert.equal(diary.entries.every(e=>e.transfer.numericCorrect),true);
 assert.equal(diary.entries[0].transfer.judgmentCorrect,false);
 assert.equal(raw.includes('Melograno'),false);assert.deepEqual(errors,[]);assert.deepEqual(network,[]);
 for (const c of cases){
 await page.reload();
 await page.selectOption('#course',c.id);
 await page.locator('input[name=forecast][value=b]').check();
 await page.getByRole('button',{name:'Consegna previsione e mostra svolgimento'}).click();
 assert.equal(await page.getByText('Previsione da rivedere. '+c.forecast.feedback.b,{exact:true}).count(),1);
 await page.locator('input[name=judgment][value=b]').check();
 await page.locator('#transfer-value').fill(String(c.transfer.answer));
 await page.getByRole('button',{name:'Consegna trasferimento'}).click();
 assert.equal(await page.getByText('Scelta del modello: da rivedere. '+c.transfer.judgment.feedback.b,{exact:true}).count(),1);
 }
 console.log('PASS 12 riscontri specifici per risposte sbagliate, con valore corretto e giudizio separato.');
 console.log('PASS Chromium reale, file offline, 320 CSS px, C1–C6, previsione e trasferimento, controllo separato e diario; zero richieste HTTP.');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exit(1)});
