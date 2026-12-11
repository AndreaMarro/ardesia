import assert from 'node:assert/strict';
import {writeFile} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';

let raw=''; for await (const chunk of process.stdin) raw+=chunk;
const config=JSON.parse(raw);
const {chromium}=await import(pathToFileURL(config.playwright));
const browser=await chromium.launch({headless:true});
const checks=[], errors=[];
const check=(name, value)=>{assert.ok(value,name);checks.push({name,passed:true});};
async function context(cookies=[]) {
  const c=await browser.newContext({viewport:{width:390,height:844},locale:'it-IT'});
  await c.route('**/*',route=>new URL(route.request().url()).origin===config.base?route.continue():route.abort());
  if(cookies.length)await c.addCookies(cookies);
  const page=await c.newPage();page.on('pageerror',e=>errors.push(e.message));
  return page;
}
let failure;
try {
  const guest=await context();
  await guest.goto(config.base+'/manuale.html#'+config.c1);
  await guest.locator('#contenuto h1').filter({hasText:'richiede l’accesso'}).waitFor();
  check('Guest reader shows access explanation and three useful links',await guest.locator('#contenuto a').count()===3);
  check('Guest explanation receives keyboard focus',await guest.locator('#contenuto h1').evaluate(e=>e===document.activeElement));
  check('Guest reader has no full-PDF fallback in its error content',await guest.locator('#contenuto a[href*="fisica-per-medicina.pdf"]').count()===0);
  await guest.screenshot({path:config.output+'/guest-reader.png',fullPage:true});
  await guest.locator('#contenuto a[href="#indice"]').click();
  await guest.locator('.book-row').first().waitFor();
  check('Guest can return to the real public index',await guest.locator('.book-row').count()>0);
  const direct=await guest.goto(config.base+'/manuale/fisica-per-medicina.pdf');
  check('Direct PDF navigation receives useful HTML403',direct.status()===403&&await guest.locator('a[href="/studente.html#entra"]').count()===1);
  const member=await context(config.cookies);
  await member.goto(config.base+'/manuale.html#'+config.c1);
  await member.locator('.book-plate').waitFor();
  check('An explicitly authorized C1 reader opens the real C1 plate',await member.locator('.book-plate img').evaluate(async e=>{await e.decode();return e.complete&&e.naturalWidth>0;}));
  await member.goto(config.base+'/manuale.html#'+config.c2);
  await member.locator('#contenuto h1').filter({hasText:'richiede l’accesso'}).waitFor();
  check('C1 authorization does not open C2',true);
  await guest.goto(config.base+'/studente.html#metodo/continua');
  await guest.locator('#main h1, main h1').first().waitFor();
  await guest.waitForFunction(()=>document.body.textContent.includes('L’esempio guidato resta pubblico.'));
  check('Public continuation explains that new saved practice requires C2',await guest.locator('[data-native-practice]').count()===0);
  check('No uncaught page errors',errors.length===0);
} catch(e) {failure=e.stack||String(e);}
finally {await browser.close();}
const result={observed_at:new Date().toISOString(),environment:'local composed backend with disposable SQLite and synthetic explicit C1 grant',viewport:{width:390,height:844},checks,pageErrors:errors,status:failure?'FAIL':'PASS',failure};
await writeFile(config.output+'/browser-result.json',JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result));if(failure)process.exitCode=1;
