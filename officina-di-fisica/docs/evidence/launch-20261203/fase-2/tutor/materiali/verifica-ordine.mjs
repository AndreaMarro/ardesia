import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import fs from 'node:fs/promises';
import path from 'node:path';
const require=createRequire(path.join(path.resolve(process.argv[2]),'package.json'));
const {chromium,webkit}=require('playwright');const results=[];
for(const [engine,browserType] of [['chromium',chromium],['webkit',webkit]]){
  const browser=await browserType.launch();
  try {for(const modo of ['campo','passo','margine']){
    const page=await browser.newPage({viewport:{width:390,height:844},reducedMotion:'reduce'});
    const url=new URL('confronto.html',import.meta.url);url.search=new URLSearchParams({modo});await page.goto(url.href);await page.locator('#figura').evaluate(e=>e.decode());
    const layout=await page.evaluate(()=>[...document.querySelectorAll('#lettore .experiment,#lettore .reason')].map(e=>({oggetto:e.className,y:Math.round(e.getBoundingClientRect().top)})));
    await page.locator('#lettore').focus();await page.keyboard.press('Tab');const focus=await page.evaluate(()=>({name:document.activeElement.name,id:document.activeElement.id,oggetto:document.activeElement.closest('.experiment,.reason')?.className}));
    const visuale=[...layout].sort((a,b)=>a.y-b.y).map(x=>x.oggetto);
    results.push({engine,version:browser.version(),modo,viewport:390,ordineDOM:layout.map(x=>x.oggetto),posizioniPrimaDelFocus:layout,ordineVisuale:visuale,focusPrimoTabDalLettore:focus,primoFocusNelPrimoGruppo:visuale[0]===focus.oggetto});
    await page.close();
  }}finally{await browser.close();}
}
assert.equal(results.length,6);assert.ok(results.every(r=>r.focusPrimoTabDalLettore.oggetto));
await fs.writeFile(process.argv[3],JSON.stringify(results,null,2)+'\n');
