import {createRequire} from 'node:module';
import path from 'node:path';
import {writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const [product,out]=process.argv.slice(2);
assert.ok(product && out,'Uso: node prova-phet.mjs /percorso/officina-di-fisica ricevuta-phet.json');
const {chromium}=createRequire(path.resolve(product,'package.json'))('playwright');
const browser=await chromium.launch({args:['--enable-unsafe-swiftshader']});
const link='https://phet.colorado.edu/sims/html/buoyancy-basics/latest/buoyancy-basics_en.html';
const proof={utc:new Date().toISOString(),url:link,engine:browser.version(),accesso:'Pagina pubblica, profilo effimero, sola tastiera, un blocco e acqua',cases:[]};
try{
 const page=await browser.newPage(); page.setDefaultTimeout(25000);
 const response=await page.goto(link,{waitUntil:'domcontentloaded',timeout:45000}); assert.equal(response.status(),200);
 proof.http=response.status(); proof.documentSha256=createHash('sha256').update(await response.body()).digest('hex');
 const button=name=>page.getByRole('button',{name,exact:true});
 await button('Explore Screen').press('Enter');
 await button('% Submerged').press('Enter');
 await button('Density Comparison').press('Enter');
 const rho=page.getByRole('slider',{name:'Density'}), volume=page.getByRole('slider',{name:'Volume'});
 proof.volume={value:await volume.getAttribute('aria-valuenow'),min:await volume.getAttribute('min'),max:await volume.getAttribute('max')};
 const number=async()=>Number(await rho.getAttribute('aria-valuenow'));
 const output=page.getByRole('region',{name:'% Submerged'}).getByText(/Block A:/);
 const read=async()=>Number((await output.textContent()).match(/([\d.]+)%/)[1]);
 await rho.press('ArrowRight'); assert.ok(Math.abs((await number())-.9)<1e-4);
 for(const target of [.9,.8]) {
   const gestures=[];
   for(let j=0;j<20&&Math.abs((await number())-target)>.001;j++){
     const before=await number();
     const key=before>target?'Shift+ArrowLeft':'Shift+ArrowRight';
     await rho.press(key); gestures.push({key,from:before,to:await number()});
   }
   assert.ok(Math.abs((await number())-target)<.001, JSON.stringify(gestures));
   const water=await page.getByRole('region',{name:'Density Comparison'}).textContent();
   assert.ok(water.includes('Water: 1.00 kg/L'),water);
   const times=[],t=Date.now(); let count=0;
   while(Date.now()-t<28000&&count<4) {
       const percent=await read(); times.push(percent);
       count=Math.abs(percent-100*target)<=.4?count+1:0;
       if(count<4) await new Promise(resolve=>setTimeout(resolve,220));
   }
   assert.equal(count,4,JSON.stringify(times));
   proof.cases.push({rhoKgL:target,readout:water,keyboardChanges:gestures,stablePercent:times.slice(-4),thresholdPP:.4,initialPercent:times[0],waitMs:Date.now()-t});
 }
 await writeFile(out,JSON.stringify(proof,null,2)+'\n'); console.log(proof);
}finally{await browser.close();}
