// node prova-q071.mjs APP_DIR REVIEW_PACKAGE REPORT_JSON [SCREENSHOT_PNG]
// All editorial writes go to a new loopback-only SQLite fixture, removed on exit.
import assert from 'node:assert/strict';
import { createHash, randomBytes } from 'node:crypto';
import { execFileSync, spawn } from 'node:child_process';
import { once } from 'node:events';
import fs from 'node:fs/promises';
import { createRequire } from 'node:module';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const [root, file, output, shot] = process.argv.slice(2).map(x => path.resolve(x));
const { chromium } = createRequire(path.join(root, 'package.json'))('playwright');
const raw = await fs.readFile(file);
const pkg = JSON.parse(raw);
const [sample] = pkg.records;
const tmp = await fs.mkdtemp(path.join(os.tmpdir(), 'fluidi-review-'));
const env = { ...process.env, ASTRA_HOSTED:'0', ASTRA_DATA:tmp, PYTHONDONTWRITEBYTECODE:'1' };
const boot = 'from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
const server = spawn('python3',['-uc',boot],{cwd:root,env,stdio:['ignore','pipe','ignore']});
let browser;
try {
  const [port] = await once(server.stdout, 'data');
  const base = 'http://127.0.0.1:'+Number(String(port));
  const api = async (ctx, suffix, data) => {
    const response = data === undefined ? await ctx.request.get(base+suffix) :
      await ctx.request.post(base+suffix, {data, headers:{'X-Astra-Request':'1'}});
    assert.equal(response.status(),200,suffix); return response.json();
  };
  browser = await chromium.launch(process.env.ASTRA_CHROME ? {executablePath:process.env.ASTRA_CHROME} : {});
  const author = await browser.newContext();
  const ticket = randomBytes(32).toString('base64url');
  execFileSync('python3',['-c',"from server.store import *;import sys\nwith connect() as db: db.execute('INSERT INTO tickets VALUES(?,?)',(sys.argv[1],NOW()+180))",createHash('sha256').update(ticket).digest('hex')],{cwd:root,env});
  await api(author, '/api/owner', {ticket});
  const item = () => api(author, '/api/author/item/C2-Q071');
  const original = await item();
  assert.equal(original.head.live,1); assert.equal(original.head.draft,null);
  assert.equal(original.base,sample.baseVersion); assert.deepEqual(original.record.answer,sample.answer);
  const ingest = commit => api(author,'/api/author/import',{package:pkg,commit});
  assert.deepEqual(await ingest(false),{errors:[],count:1,saved:false});
  assert.deepEqual(await ingest(true),{errors:[],count:1,saved:true});
  const draft = await item(); assert.equal(draft.head.live,1); assert.equal(draft.head.draft,2);
  const stale = await ingest(false); assert.ok(stale.errors.some(x=>x.includes('Versione di partenza errata')));
  await api(author,'/api/author/publish',{targets:{'C2-Q071':draft.head.draft}});
  const {solve} = await import(pathToFileURL(path.join(root, 'static/js/banchi/modelli/tubo.js')));
  const calc = (mode,r) => solve({mode,r,flow:1,dp:80,mu:4,length:20});
  const [flow3,flow2,p3,p2] = [calc('flow',3),calc('flow',2),calc('pressure',3),calc('pressure',2)];
  assert.ok([flow3,flow2,p3,p2].every(v=>v.laminar));
  assert.ok(Math.abs(flow2.dp/flow3.dp - 81/16) < 1e-12);
  assert.ok(Math.abs(p2.Q/p3.Q - 16/81) < 1e-12);
  const results=[];
  for (const width of [320,390]) {
    const student = await browser.newContext({locale:'it-IT',viewport:{width,height:844},reducedMotion:'reduce'});
    await api(student,'/api/demo',{}); assert.equal((await api(student,'/api/state')).user.role,'lettore');
    const page = await student.newPage(), errors=[]; page.on('pageerror',e=>errors.push(e.message));
    await page.goto(base+'/#materiale/C2-Q071/C6');
    await page.getByRole('button',{name:'Inizia il quesito',exact:true}).click();
    await page.locator('#response [name=value]').fill('4,2');
    const run = new URL(page.url()).hash.split('/')[1];
    const getRun = () => api(student,'/api/run/'+run);
    const before = await getRun(); assert.equal(before.course,'C6'); assert.equal(before.items[0].solution,undefined);
    await page.getByRole('button',{name:'Verifica risposta',exact:true}).click();
    const feedback = page.locator('.feedback'); await feedback.locator('.lettura-inizia').waitFor();
    const answered = await getRun(); const q=answered.items[0];
    assert.equal(q.correct,false); assert.equal(q.version,2); assert.deepEqual(q.solution,sample.blocks);
    assert.equal(await feedback.locator('.katex').count(),9); assert.equal(await feedback.locator('.katex-error').count(),0);
    assert.equal(await feedback.locator('.copy figure img').count(),2);
    await feedback.locator('.lettura-inizia').click();
    const steps=feedback.locator('.lettura-stato');
    for (let i=1;i<=9;i++) {await steps.getByText('Passaggio '+i+' di 9',{exact:true}).waitFor(); if(i<9) await feedback.locator('.lettura-avanti').click();}
    for (let i=9;i>2;i--) await feedback.locator('.lettura-indietro').click();
    await page.getByRole('link',{name:'Rileggi la spiegazione'}).click();
    await page.getByRole('link',{name:'Torna al quesito'}).waitFor();assert.equal(new URL(page.url()).hash,'#materiale/C2-L008/C6');
    await page.getByRole('link',{name:'Torna al quesito'}).click();
    await steps.getByText('Passaggio 2 di 9',{exact:true}).waitFor();
    assert.equal(new URL(page.url()).hash,'#prova/'+run+'/0');
    assert.deepEqual((await getRun()).items[0],q); assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
    if(shot && width===390) await feedback.screenshot({path:shot,animations:'disabled'});
    assert.deepEqual(errors,[]); results.push({width,course:'C6',item:q.id,fixtureEdition:q.version,steps:9,formulas:9,figures:2,returnedStep:2});
    await student.close();
  }
  await fs.writeFile(output,JSON.stringify({status:'PASS',utc:new Date().toISOString(),commit:execFileSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).trim(),packageSHA256:createHash('sha256').update(raw).digest('hex'),mode:'disposable SQLite only',validation:'author preflight + draft + stale-base rejection + synthetic publication',model:{fixedFlowRatio:flow2.dp/flow3.dp,fixedPressureRatio:p2.Q/p3.Q,laminar:true},browser:browser.version(),results},null,2)+'\n');
} finally { await browser?.close(); server.kill(); await fs.rm(tmp,{recursive:true,force:true}); }
