// Candidate student journey. A fresh local database and synthetic browser context only.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { mkdtemp, mkdir, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { once } from 'node:events';
import net from 'node:net';

const require = createRequire(import.meta.url);
let playwright;
try { playwright = require('playwright'); }
catch {
  const modulePath = process.env.CRIC_PLAYWRIGHT_MODULE || (process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES && path.join(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES, 'playwright'));
  if (!modulePath) throw Error('Install the existing package devDependencies, or set CRIC_PLAYWRIGHT_MODULE to an installed Playwright module.');
  playwright = require(modulePath);
}
const root = fileURLToPath(new URL('../', import.meta.url));
const scratch = await mkdtemp(path.join(tmpdir(), 'cric-student-browser-'));
const output = process.env.ASTRA_SHOTS || path.join(scratch, 'evidence');
await mkdir(output, { recursive:true });
const socket = net.createServer();
socket.listen(0, '127.0.0.1'); await once(socket, 'listening');
const port = socket.address().port;
socket.close(); await once(socket, 'close');
const origin = 'http://127.0.0.1:' + port;
const app = spawn('python3', ['app.py','serve','--port',String(port)], {
  cwd:root, env:{ ...process.env, ASTRA_DATA:path.join(scratch,'data'), ASTRA_HOSTED:'0', PYTHONDONTWRITEBYTECODE:'1' }, stdio:['ignore','pipe','pipe'],
});
let browser, page;
const results = [], errors = [], stderr = [];
app.stderr.on('data', chunk => stderr.push(chunk.toString()));
const record = (name, detail) => { results.push({ name, status:'PASS', detail }); console.log('PASS', name); };
try {
  await Promise.race([once(app.stdout,'data'), new Promise((_,reject) => setTimeout(()=>reject(Error('Local server startup timed out: '+stderr.join(''))),15000))]);
  browser = await playwright.chromium.launch({ headless:true, ...(process.env.ASTRA_CHROME ? { executablePath:process.env.ASTRA_CHROME } : { channel:'chrome' }) });
  const context = await browser.newContext({ viewport:{ width:1280, height:900 } });
  page = await context.newPage();
  page.on('pageerror', e => errors.push(e.message));
  const visit = async route => {
    await page.goto(origin + '/studente.html#' + route);
    await page.waitForFunction(() => document.querySelector('main')?.getAttribute('aria-busy') !== 'true' && document.querySelector('main h1'));
  };
  const api = async (path, data) => {
    const response = await context.request.fetch(origin+'/api'+path, {
      method:data === undefined ? 'GET':'POST', ...(data === undefined ? {}:{ data }), headers:{ Origin:origin, 'X-Astra-Request':'1' },
    });
    assert.ok(response.ok(), (await response.text())+' '+path);
    return response.json();
  };
  const noOverflow = async () => assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth+1), 'horizontal overflow at '+page.url());
  await visit('oggi');
  assert.equal(await page.locator('.student-mast > nav a').count(),3);
  assert.equal((await api('/state')).user, null);
  for (const width of [1280,390,320]) {
    await page.setViewportSize({width,height:900}); await noOverflow();
    await page.screenshot({path:path.join(output,'student-welcome-'+width+'.png'),fullPage:true});
  }
  record('Public entry and three navigation sections at 1280/390/320 px');
  await visit('microcorsi');
  await page.locator('.student-course').first().waitFor();
  assert.equal(await page.locator('.student-course').count(),6); await noOverflow();
  await page.getByText('Obiettivo e prerequisiti',{exact:true}).nth(5).click();
  await page.screenshot({path:path.join(output,'student-courses-320.png'),fullPage:true});
  record('Six comparable courses with explicit proposal status');
  await visit('metodo');
  await page.getByLabel('Divido la portata in ingresso in due parti uguali.').check();
  await page.getByRole('button',{name:'Confronta il primo passo'}).click();
  await page.getByRole('heading',{name:'Due rami non significano due portate uguali.'}).waitFor();
  await page.getByRole('button',{name:'Non so ancora',exact:true}).click();
  await page.getByText('Dal solo numero non si può stabilire',{exact:false}).waitFor();
  assert.equal((await api('/state')).user,null); await noOverflow();
  await page.screenshot({path:path.join(output,'student-method-320.png'),fullPage:true});
  record('Public method and chosen support do not create an account or diagnose a number');
  await page.getByRole('button',{name:'Apri un quaderno di prova e continua'}).click();
  await page.locator('#response').waitFor();
  assert.match(page.url(), /#prova\//);
  await page.getByRole('button',{name:'Leggi un suggerimento'}).click();
  await page.getByText('Calcola il tempo per spostare il volume interno della linea.',{exact:true}).waitFor();
  await page.locator('#response input[name=value]').fill('9');
  await page.getByRole('button',{name:'Verifica risposta',exact:true}).click();
  await page.getByRole('heading',{name:'Risposta corretta',exact:true}).waitFor();
  await page.reload();
  await page.getByText('Questa attività è registrata come assistita.').waitFor();
  record('Public demo enters a real native attempt and assistance survives reload');
  const original = await api('/runs',{course:'C2',mode:'retest',item:'C2-Q044',requestId:'student-browser-origin'});
  await visit('prova/'+original.id);
  await page.locator('#response input[name=value]').fill('-804');
  await page.getByRole('button',{name:'Verifica risposta',exact:true}).click();
  await page.locator('[data-c2-help-panel]').waitFor();
  await page.getByRole('button',{name:'Le unità di misura',exact:true}).click();
  await page.reload();
  await page.locator('[data-c2-help-panel]').waitFor();
  assert.equal((await api('/run/'+original.id)).items[0].answer,'-804');
  const v1=await api('/v1/courses/C2/error-diary?page=1&minutes=5');
  assert.ok(!('assistedCorrectAt' in v1.items.find(e=>e.run===original.id).observed));
  const newer = await api('/runs',{course:'C2',mode:'retest',item:'C2-Q044',requestId:'student-browser-newer-error'});
  await api('/run/'+newer.id,{action:'answer',idx:0,value:'-806'});
  await visit('quaderno');
  await page.locator('[data-state=clarify]').first().waitFor();
  await page.locator('[data-native-diary][data-run="'+original.id+'"]').click();
  await page.locator('.diary-entry[open] [data-c2-diary-help]').waitFor();
  assert.equal(await page.locator('.diary-entry[open]').getAttribute('data-run'),original.id);
  assert.ok(await page.locator('.diary-entry[open]').getByText('C2-Q044',{exact:false}).count());
  record('C2 chosen help is integrated in native feedback and diary; original and V1 contract preserved');
  const helped=await api('/runs',{course:'C2',mode:'retest',item:'C2-Q046',requestId:'student-browser-assisted'});
  await api('/run/'+helped.id,{action:'hint',idx:0});
  await api('/run/'+helped.id,{action:'answer',idx:0,value:'0.17'});
  await visit('quaderno');
  await page.locator('[data-state=assisted]').first().waitFor();
  await noOverflow();
  await page.screenshot({path:path.join(output,'student-notebook-320.png'),fullPage:true});
  const observed=(await api('/v2/courses/C2/error-diary?page=1&minutes=5')).items.find(e=>e.run===original.id).observed;
  assert.ok(Number.isFinite(observed.assistedCorrectAt)); assert.equal(observed.transferAt,null); assert.equal(observed.delayedAt,null);
  record('Assisted correct answer remains distinct from independent and delayed transfer');
  await visit('studio'); await page.getByRole('button',{name:'Esci',exact:true}).click();
  await visit('quaderno');
  await page.locator('#auth').waitFor();
  assert.equal(await page.locator('.student-diary-entry').count(),0);
  await api('/demo',{}); await visit('quaderno');
  assert.equal(await page.locator('.student-diary-entry').count(),0);
  const old=await context.request.get(origin+'/api/run/'+original.id);
  assert.ok([403,404].includes(old.status()));
  record('Logout and a new session cannot read the previous learner’s work');
  assert.deepEqual(errors,[]);
  await writeFile(path.join(output,'student-browser-receipt.json'),JSON.stringify({status:'PASS',results,pageErrors:errors,browser:browser.version(),viewports:[1280,390,320],synthetic:true,limitations:['No human acceptance','No physical device test','No external notebook integration','No full corpus certification']},null,2)+'\n');
} catch (error) {
  if (page) {
    await page.screenshot({path:path.join(output,'student-failure.png'),fullPage:true}).catch(()=>{});
    await writeFile(path.join(output,'student-failure.txt'),page.url()+'\n'+await page.locator('body').innerText()).catch(()=>{});
  }
  await writeFile(path.join(output,'student-browser-receipt.json'),JSON.stringify({status:'FAILED',results,error:String(error),pageErrors:errors},null,2)+'\n');
  throw error;
} finally {
  await browser?.close(); app.kill('SIGTERM');
  await rm(path.join(scratch,'data'),{recursive:true,force:true});
  console.log('Evidence directory:',output);
}
