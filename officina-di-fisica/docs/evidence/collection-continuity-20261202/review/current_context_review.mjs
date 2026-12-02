// Run from ardesia-cric/officina-di-fisica with node --input-type=module < this file.
// Writes only the dedicated reviewer scratch directory; app DB is disposable.
import assert from 'node:assert/strict';
import {spawn, spawnSync} from 'node:child_process';
import {once} from 'node:events';
import {createHash, randomUUID} from 'node:crypto';
import fs from 'node:fs/promises';
import path from 'node:path';
import {chromium} from 'playwright';

const root = process.cwd();
const output = '/workspace/scratch/4b0b9a73354c/review/reviewer';
const sources = [
  'multidiscipline/static/js/risorse-contesto.js', 'multidiscipline/static/js/risorse.js',
  'multidiscipline/static/js/risorse-stato.js', 'multidiscipline/frontend.py',
  'multidiscipline/static/risorse.css', 'static/js/app.js', 'static/js/practice.js', 'static/js/ui.js',
];
async function hashes() {
  return Object.fromEntries(await Promise.all(sources.map(async name =>
    [name, createHash('sha256').update(await fs.readFile(path.join(root,name))).digest('hex')])));
}
const report = {
  startedAt:new Date().toISOString(), scope:'Independent targeted browser review; no full-suite or scientific approval',
  root, baseCommit:spawnSync('git',['rev-parse','HEAD'],{encoding:'utf8'}).stdout.trim(),
  runtimeBefore:await hashes(), checks:[], findings:[], errors:[], status:'RUNNING',
};
const data = await fs.mkdtemp('/tmp/cric-review-current-');
const service = spawn('python3',['-uc','from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()'],{
  env:{...process.env,ASTRA_DATA:data,ASTRA_HOSTED:'0',PYTHONDONTWRITEBYTECODE:'1'},stdio:['ignore','pipe','ignore'],
});
let browser;
try {
  const [port] = await once(service.stdout,'data');
  const url = 'http://127.0.0.1:'+String(port).trim();
  browser = await chromium.launch({executablePath:'/tmp/chromium',args:['--enable-unsafe-swiftshader']});
  report.browser = browser.version();
  const context = await browser.newContext({viewport:{width:1280,height:900},reducedMotion:'reduce'});
  async function api(suffix, body, expected=200) {
    const response = body === undefined ? await context.request.get(url+suffix) :
      await context.request.post(url+suffix,{headers:{'X-Astra-Request':'1'},data:body});
    assert.equal(response.status(),expected,await response.text());
    return response.json();
  }
  const track = async ctx => {
    const page = await ctx.newPage();
    page.setDefaultTimeout(20000);
    page.on('pageerror',error => report.errors.push(String(error)));
    return page;
  };
  const settled = page => page.waitForFunction(() => !document.querySelector('main').hasAttribute('aria-busy'));
  await api('/api/demo',{});
  const spec = await api('/api/v1/resource-cases/spec/LAB3D-04');
  const proposed = structuredClone(spec.initialCase);
  proposed.parameters.r=2.2; proposed.time=.1; proposed.view='diagram';
  const value = (await api('/api/v1/resource-cases/validate',{case:proposed})).case;
  const token = Buffer.from(JSON.stringify(value)).toString('base64url');
  const saved = await api('/api/v1/resource-cases/cases',{
    requestId:randomUUID(), title:'Reviewer fixture',note:'REVIEW-PRIVATE-NOTE',case:value,
  });
  const collection = await api('/api/v1/resource-cases/collections',{
    requestId:randomUUID(),title:'Reviewer private collection',caseIds:[saved.id],
  });
  const collectionRoute='raccolta/'+collection.id;
  const query='?caso='+token+'&raccolta='+encodeURIComponent(collectionRoute);
  const page=await track(context);
  await page.goto(url+'/#materiale/C2-Q071/C2'+query);
  await page.getByRole('button',{name:'Inizia il quesito',exact:true}).click();
  await page.locator('#response').waitFor();
  await settled(page);
  assert.ok(page.url().includes('?caso='));
  assert.equal(await page.getByRole('button',{name:'Chiudi riferimento',exact:true}).count(),0);
  const field=page.locator('#response [name=value]').first();
  if (await field.getAttribute('type')==='radio') await field.check(); else await field.fill('12345');
  const draftBefore=await page.locator('#response').evaluate(form => new FormData(form).get('value'));
  await page.locator('a[href^="#banco/LAB3D-04/"]').first().click();
  await page.locator('[data-bench="LAB3D-04"]').waitFor();
  await settled(page);
  await page.getByRole('link',{name:'Torna all’attività',exact:true}).click();
  await page.locator('#response').waitFor();
  await settled(page);
  const draftAfter=await page.locator('#response').evaluate(form => new FormData(form).get('value'));
  assert.equal(draftAfter,draftBefore);
  assert.equal(await page.getByRole('link',{name:'Torna alla raccolta',exact:true}).getAttribute('href'),'#'+collectionRoute);
  report.checks.push({name:'Native practice draft survives contextual bank detour, with optional close button absent',draftBefore,draftAfter});

  await page.goto(url+'/#materiale/C2-L007/C2'+query);
  await page.locator('.reader').waitFor(); await settled(page);
  const account=await track(context);
  await account.goto(url+'/#studio');
  await account.getByRole('button',{name:'Esci',exact:true}).waitFor();
  await Promise.all([page.waitForEvent('domcontentloaded'),account.getByRole('button',{name:'Esci',exact:true}).click()]);
  await page.getByRole('heading',{name:'Accesso al materiale',exact:true}).waitFor(); await settled(page);
  assert.equal(await page.locator('[data-resource-study]').count(),0);
  assert.equal(await page.locator('.reader').count(),0);
  assert.ok(!page.url().includes('?caso='));
  assert.equal((await page.locator('body').innerText()).includes('REVIEW-PRIVATE-NOTE'),false);
  await api('/api/v1/resource-cases/collections/'+collection.id,undefined,401);
  report.checks.push({name:'Logout in another tab clears current lesson reference and protected content; private collection remains unauthorized',hasReference:false,hasReader:false,hasCaseQuery:false,collectionStatus:401});

  await api('/api/demo',{});
  await page.goto(url+'/#materiale/C2-L007/C2?caso='+token);
  await page.locator('.reader').waitFor(); await settled(page);
  await page.locator('a[href^="#banco/LAB3D-04/"]').first().click();
  await page.locator('[data-bench="LAB3D-04"]').waitFor(); await settled(page);
  const nestedBefore=await page.evaluate(() => ({
    outer:location.hash.includes('?caso='),
    inner:decodeURIComponent(location.hash.split('?')[0].split('/')[2] || '').includes('?caso='),
  }));
  assert.deepEqual(nestedBefore,{outer:true,inner:true});
  await account.goto(url+'/#studio');
  await account.getByRole('button',{name:'Esci',exact:true}).waitFor();
  await Promise.all([page.waitForEvent('domcontentloaded'),account.getByRole('button',{name:'Esci',exact:true}).click()]);
  await page.locator('[data-bench="LAB3D-04"]').waitFor(); await settled(page);
  const nestedAfter=await page.evaluate(() => ({
    outer:location.hash.includes('?caso='),
    inner:decodeURIComponent(location.hash.split('?')[0].split('/')[2] || '').includes('?caso='),
  }));
  assert.deepEqual(nestedAfter,{outer:false,inner:false});
  assert.equal(await page.locator('[data-resource-study]').count(),0);
  await page.getByRole('link',{name:'Torna all’attività',exact:true}).click();
  await page.getByRole('heading',{name:'Accesso al materiale',exact:true}).waitFor(); await settled(page);
  assert.equal(await page.locator('[data-resource-study]').count(),0);
  report.checks.push({name:'Logout clears both outer and encoded native bank origin context, then reauthorizes the lesson',nestedBefore,nestedAfter});

  // Independent check of opening a live, modified tool's lesson in another tab.
  const guest=await browser.newContext({viewport:{width:1280,height:900},reducedMotion:'reduce'});
  const tool=await track(guest);
  await tool.goto(url+'/#strumento/LAB3D-04/'+token);
  const radius=tool.getByRole('slider',{name:/Raggio interno R/});
  await radius.waitFor(); await settled(tool);
  await radius.press('ArrowRight'); await radius.press('ArrowRight');
  assert.equal(Number(await radius.inputValue()),2.4);
  const lesson=tool.getByRole('link',{name:'Lezione associata',exact:true});
  const [popup]=await Promise.all([guest.waitForEvent('page'),lesson.click({button:'middle'})]);
  popup.setDefaultTimeout(20000);
  await popup.getByRole('link',{name:'Torna al caso',exact:true}).waitFor();
  await popup.getByRole('link',{name:'Torna al caso',exact:true}).click();
  await popup.locator('[data-bench="LAB3D-04"] [name="r"]').waitFor(); await settled(popup);
  const reopenedRadius=Number(await popup.locator('[name="r"]').inputValue());
  const middle={name:'Middle-click departure snapshots live parameters',expectedRadius:2.4,reopenedRadius};
  if (reopenedRadius!==2.4) report.findings.push({severity:'P2',...middle,source:'multidiscipline/static/js/risorse.js:110-111',reason:'Only click updates contextual href; auxclick opens the initial snapshot.'});
  else report.checks.push(middle);
  assert.deepEqual(report.errors,[]);
  report.status=report.findings.length?'PASS_TARGETED_CHECKS_WITH_FINDING':'PASS';
} catch (error) {
  report.status='FAIL'; report.failure=String(error.stack || error);
  throw error;
} finally {
  report.runtimeAfter=await hashes();
  report.runtimeStable=JSON.stringify(report.runtimeBefore)===JSON.stringify(report.runtimeAfter);
  report.finishedAt=new Date().toISOString();
  await fs.writeFile(path.join(output,'current_context_review_report.json'),JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({status:report.status,runtimeStable:report.runtimeStable,checks:report.checks,findings:report.findings,failure:report.failure}));
  await browser?.close(); service.kill('SIGTERM'); await once(service,'exit').catch(()=>{});
  await fs.rm(data,{recursive:true,force:true});
}
