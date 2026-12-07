// Initial feedback assertions reused from the recovered Dots C2 check.cjs.
import assert from 'node:assert/strict';
export async function reviewC2Prototype({page,base,capture}) {
 await page.goto(base+'/materiali-revisione/c2-riprova-20261206.html',{waitUntil:'domcontentloaded'});
 await page.getByRole('heading',{name:'La portata non si divide a metà',exact:true}).waitFor();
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

 // One transfer case: the same unit-conversion oracle as the recovered browser check.
 const prompt=await page.locator('#problem').textContent();
 const [q,U,a,V]=prompt.match(/Entrano (\d+) mL\/(s|min);.* (\d+) mL\/(s|min)\./).slice(1);
 const answer=Number(q)/(U==='s'?1:60)-Number(a)/(V==='s'?1:60);
 await page.locator('#retry').fill(String(answer));
 await page.locator('#method').selectOption('sum');
 await page.getByRole('button',{name:'Controlla la riprova'}).press('Enter');
 const feedback=await page.locator('#try-result').textContent();
 assert.match(feedback,/^Valore corretto\. Controllo coerente/);
 assert.ok(feedback.includes('= '+answer+' mL/s.'));
 await page.setViewportSize({width:390,height:844});
 await capture('dots-c2-feedback-390');
 await page.reload();assert.equal(await page.locator('#transfer').isVisible(),false);
 await page.setViewportSize({width:1440,height:1000});
 return {initialFeedbackCases:6,transferCases:1,prompt,answer,feedback,mobileWidth:390,persistence:'Prototype deliberately resets after reload; no native Core persistence claimed'};
}
