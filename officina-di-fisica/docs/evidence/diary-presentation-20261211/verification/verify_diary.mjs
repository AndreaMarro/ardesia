import assert from 'node:assert/strict';
import {readFile, writeFile} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
import {createRequire} from 'node:module';

let raw=''; for await (const chunk of process.stdin) raw += chunk;
const config = JSON.parse(raw);
const {chromium} = await import(pathToFileURL(config.playwright));
const {verifyDiaryPresentation} = await import(pathToFileURL(path.join(config.app, 'tests/diary-evidence-fixtures.mjs')));
const require = createRequire(path.join(config.deps, 'package.json'));
const Ajv2020 = require('ajv/dist/2020');
const ajv = new Ajv2020({strict:false});
const schemaChecks=[];
for (const version of ['v1','v2']) {
  const validate = ajv.compile(JSON.parse(await readFile(path.join(config.app, 'contracts/error-diary-'+version+'.schema.json'),'utf8')));
  assert.ok(validate(config.payloads[version]), JSON.stringify(validate.errors));
  schemaChecks.push({version, case:'native response', valid:true});
  for (const [label, mutate] of [
    ['assisted omitted', x=>delete x.assisted], ['assisted null', x=>x.assisted=null],
    ['reviewedAt omitted', x=>delete x.observed.reviewedAt], ['reviewedAt string', x=>x.observed.reviewedAt='invalid'],
  ]) {
    const altered=structuredClone(config.payloads[version]); mutate(altered.items[0]);
    assert.equal(validate(altered), false, label);
    schemaChecks.push({version, case:label, valid:false});
  }
}
const browser = await chromium.launch({headless:true});
const observations=[];
try {
  for (const shell of ['', '/studente.html']) {
    const version=shell?'v2':'v1';
    const context=await browser.newContext({viewport:{width:390,height:844}, locale:'it-IT'});
    await context.addCookies(config.cookies);
    await context.route('**/*', route=>new URL(route.request().url()).origin===config.base?route.continue():route.abort());
    const page=await context.newPage();
    observations.push(...await verifyDiaryPresentation(page, {base:config.base, payload:config.payloads[version], originRun:config.originRun, shell}));
    const supported=config.payloads[version].items.find(item=>item.assisted===true && item.hints===0);
    assert.ok(supported, 'native prior exposure without a new hint');
    const card=page.locator('.diary-entry[data-run="'+supported.run+'"]');
    if (await card.getAttribute('open')===null) await card.locator(':scope > summary').click();
    await card.getByText('Tentativi e aiuti', {exact:true}).click();
    assert.match(await card.innerText(), /Risposta iniziale con supporto\./);
    assert.doesNotMatch(await card.innerText(), /Nessun aiuto registrato per la risposta iniziale\./);
    observations.push({case:'native prior exposure with zero new hints', responseAltered:false, shell:shell||'legacy', passed:true});
    await context.close();
  }
} finally { await browser.close(); }
await writeFile(path.join(config.out,'browser-result.json'), JSON.stringify({observedAt:new Date().toISOString(), schemaChecks, observations,
  limitation:'Twenty-two UI cases alter one entry of an actual response; they do not claim those values were produced by the backend. Four UI controls use native responses.'}, null, 2)+'\n');
console.log(JSON.stringify({schemaChecks:schemaChecks.length, browserChecks:observations.length}));
