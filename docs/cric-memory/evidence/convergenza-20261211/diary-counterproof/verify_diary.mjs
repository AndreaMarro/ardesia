import assert from 'node:assert/strict';
import {readFile,writeFile} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
import {createRequire} from 'node:module';
let raw='';for await(const chunk of process.stdin)raw+=chunk;
const config=JSON.parse(raw);
const {chromium}=await import(pathToFileURL(config.playwright));
const require=createRequire(path.join(config.deps,'package.json'));
const Ajv2020=require('ajv/dist/2020');
const ajv=new Ajv2020({strict:false});
const schemaChecks=[];
for(const version of ['v1','v2']) {
  const validate=ajv.compile(JSON.parse(await readFile(path.join(config.app,'contracts/error-diary-'+version+'.schema.json'),'utf8')));
  assert.ok(validate(config.payloads[version]),JSON.stringify(validate.errors));
  schemaChecks.push({version,case:'native response',valid:true});
  for(const [label,mutate] of [
    ['assisted omitted',x=>delete x.assisted],['assisted null',x=>x.assisted=null],
    ['reviewedAt omitted',x=>delete x.observed.reviewedAt],['reviewedAt string',x=>x.observed.reviewedAt='invalid'],
  ]) {
    const altered=structuredClone(config.payloads[version]);mutate(altered.items[0]);
    assert.equal(validate(altered),false,label);
    schemaChecks.push({version,case:label,valid:false});
  }
}
const browser=await chromium.launch({headless:true});const observations=[];
try {
  for(const [shell,label,mutate] of [
    ['','actual false',x=>{}],['/studente.html','actual false',x=>{}],
    ['/studente.html','assisted omitted',x=>delete x.assisted],
    ['/studente.html','assisted null',x=>x.assisted=null],
    ['/studente.html','reviewedAt omitted',x=>delete x.observed.reviewedAt],
    ['/studente.html','reviewedAt string',x=>x.observed.reviewedAt='invalid'],
  ]) {
    const context=await browser.newContext({viewport:{width:390,height:844},locale:'it-IT'});
    await context.addCookies(config.cookies);
    await context.route('**/*',route=>new URL(route.request().url()).origin===config.base?route.continue():route.abort());
    const version=shell?'v2':'v1';
    const payload=structuredClone(config.payloads[version]);
    const target=payload.items.find(x=>x.run===config.originRun);
    assert.ok(target);assert.equal(target.assisted,false);mutate(target);
    await context.route('**/api/'+version+'/courses/C1/error-diary?*',route=>route.fulfill({status:200,json:payload}));
    const page=await context.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
    await page.goto(config.base+(shell||'/')+'#studio/diario/C1/1/5');
    await page.waitForFunction(()=>document.querySelector('main h1')&&!document.querySelector('main')?.hasAttribute('aria-busy'));
    const card=page.locator('.diary-entry[data-run="'+config.originRun+'"]');
    if(await card.count()) {
      if(!(await card.getAttribute('open')!==null))await card.locator(':scope > summary').click();
      await card.getByText('Tentativi e aiuti',{exact:true}).click();
    }
    const observed=await page.locator('main').innerText();
    observations.push({shell:shell||'legacy',case:label,responseAltered:label!=='actual false',
      heading:await page.locator('main h1').first().textContent(),diaryVisible:await page.locator('.diary-page').count()===1,
      autonomousClaim:observed.includes('Risposta iniziale autonoma.'),
      registeredReviewClaim:observed.includes('Ripasso registrato il'),invalidDateText:/Invalid Date|Invalid time value/.test(observed),
      pageErrors:errors,excerpt:label.includes('reviewedAt')?observed.slice(-700):null});
    await context.close();
  }
}finally{await browser.close()}
await writeFile(path.join(config.out,'browser-result.json'),JSON.stringify({observedAt:new Date().toISOString(),schemaChecks,observations,limitation:'Altered responses are fault injections and violate the native schema; they are not observed backend outputs.'},null,2)+'\n');
console.log(JSON.stringify({schemaChecks:schemaChecks.length,observations:observations.length}));
