import assert from 'node:assert/strict';
import { spawn, execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { once } from 'node:events';
import fs from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const workspace = path.resolve(process.env.CRIC_STUDIO_CHECKOUT || fileURLToPath(new URL('../integration.nosync/',import.meta.url)));
const evidence = path.resolve(process.argv[2] || fileURLToPath(new URL('./studio-cric-case-results/',import.meta.url)));
const expectedSha = process.argv[3] || null;
const studioDir = path.join(workspace,'apps/studio');
const cricDir = path.join(workspace,'officina-di-fisica');
const scratch = await fs.mkdtemp(path.join(tmpdir(),'studio-cric-case-'));
const sha256 = value => createHash('sha256').update(value).digest('hex');
const report = {status:'FAIL',startedAt:new Date().toISOString(),stage:'preflight',checks:[],scope:'Local native Studio board and public CRIC LAB3D-04 case'};
const services = [];
let browser, scene;
const browserErrors = [];
const nonLoopbackRequests = [];
const privateNote = 'RISERVATO-FIXTURE-CRIC-NON-PROPAGARE';
const room = 'cric-case-reuse-local';

function server(cmd, params, cwd, env, portPattern) {
  const child = spawn(cmd,params,{cwd,env,stdio:['ignore','pipe','pipe']});
  services.push(child);
  child.stderr.resume(); // Diagnostics can include local fixture data; keep them out of receipts.
  return new Promise((resolve,reject) => {
    const timeout = setTimeout(() => reject(new Error('Local server startup deadline')),60000);
    child.once('error', () => reject(new Error('Local server could not start')));
    // Keep consuming stdout after resolving because dev-server output remains live.
    let output = '';
    const consume = chunk => {
      output = (output + String(chunk)).slice(-6000);
      const match = output.match(portPattern);
      if (match) {
        clearTimeout(timeout);
        child.stdout.removeListener('data',consume);
        child.stdout.resume();
        resolve('http://127.0.0.1:' + Number(match[1]));
      }
    };
    child.stdout.on('data',consume);
    child.once('exit', () => {
      clearTimeout(timeout);
      reject(new Error('Local server exited before announcing an address'));
    });
  });
}

function track(context) {
  context.on('page',page => {
    page.setDefaultTimeout(20000);
    page.on('pageerror',error => browserErrors.push(error.name || 'PageError'));
  });
}

async function restrict(context, origins) {
  await context.route('**/*',route => {
    const url = new URL(route.request().url());
    if (origins.includes(url.origin) || ['data:','blob:','about:'].includes(url.protocol)) return route.continue();
    nonLoopbackRequests.push(url.protocol + '//' + url.hostname);
    return route.abort('blockedbyclient');
  });
}

async function api(context, origin, suffix, data, status=200) {
  const response = data === undefined ? await context.request.get(origin + suffix) :
    await context.request.post(origin + suffix,{data,headers:{'X-Astra-Request':'1'}});
  assert.equal(response.status(),status,'Unexpected local API status');
  return response.json();
}

async function assertCase(page) {
  const range = page.getByRole('slider',{name:/Raggio interno R/});
  await range.waitFor();
  assert.equal(Number(await range.inputValue()),2.2);
  assert.equal(await page.locator('[data-view=diagram]').getAttribute('aria-pressed'),'true');
  await page.locator('.time-options summary').click();
  assert.equal(Number(await page.locator('[data-instant]').inputValue()),0.1);
}

const canvas = page => page.locator('.excalidraw canvas.interactive');
const linkedElement = page => page.locator('.excalidraw-hyperlinkContainer a');
async function locateShape(page) {
  const board = canvas(page);
  await board.waitFor();
  const box = await board.boundingBox();
  assert.ok(box);
  return {x:Math.round(box.x + box.width * 0.27),y:Math.round(box.y + box.height * 0.33)};
}
async function selectAndFind(page,url) {
  await canvas(page).waitFor();
  // The saved object can reopen outside the visible viewport. Fit through
  // Studio's normal control before using the live camera to aim the pointer.
  await page.waitForFunction(() => {
    const harness = window.__MAESTRO_TEST__;
    return harness?.ready && harness.apiRef.current?.getSceneElements().length === 1;
  });
  const offscreen = await page.getByRole('button',{name:'Scorri indietro fino al contenuto',exact:true}).isVisible();
  await page.getByRole('button',{name:'Inquadra lavagna',exact:true}).click();
  const position = await page.waitForFunction(() => {
      const api = window.__MAESTRO_TEST__.apiRef.current;
      const [element] = api.getSceneElements();
      const {zoom,offsetLeft,offsetTop,scrollX,scrollY} = api.getAppState();
      const box = document.querySelector('.excalidraw canvas.interactive').getBoundingClientRect();
      const x = (element.x+element.width+scrollX)*zoom.value+offsetLeft;
      const y = (element.y+element.height/2+scrollY)*zoom.value+offsetTop;
      return x > box.left+12 && x < box.right-12 && y > box.top+80 && y < box.bottom-24
        && document.elementFromPoint(x-1,y)?.matches('canvas.interactive') && {x,y};
  });
  const point = await position.jsonValue();
  await position.dispose();
  await page.mouse.click(point.x-1,point.y);
  await page.mouse.move(point.x-2,point.y+2);
  await linkedElement(page).waitFor();
  assert.equal(await linkedElement(page).getAttribute('href'),url);
  return offscreen;
}

try {
  await fs.mkdir(evidence,{recursive:true});
  report.head = execFileSync('git',['rev-parse','HEAD'],{ cwd:workspace,encoding:'utf8' }).trim();
  assert.ok(!expectedSha || report.head === expectedSha,'Unexpected checkout SHA');
  await fs.access(path.join(workspace,'apps/web/src/api.ts'));
  report.scriptSha256 = sha256(await fs.readFile(fileURLToPath(import.meta.url)));
  const { chromium } = await import(pathToFileURL(path.join(studioDir,'node_modules/playwright/index.mjs')));
  const JSZip = (await import(pathToFileURL(path.join(studioDir,'node_modules/jszip/lib/index.js')))).default;
  const boot = 'from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
  const viteBoot = 'import {createServer} from "vite"; const server = await createServer({server:{host:"127.0.0.1",port:0,strictPort:true}}); await server.listen(); console.log("STUDIO_PORT " + server.httpServer.address().port)';
  report.stage = 'start isolated loopback services';
  const [cric,studio] = await Promise.all([
    server('python3',['-uc',boot],cricDir,{...process.env,ASTRA_DATA:scratch,ASTRA_HOSTED:'0',PYTHONDONTWRITEBYTECODE:'1'},/(?:^|\n)(\d+)\r?\n/),
    server(process.execPath,['--input-type=module','-e',viteBoot],studioDir,
      {...process.env,ARDESIA_STUDIO_BASE:'/'},/STUDIO_PORT (\d+)/),
  ]);
  browser = await chromium.launch({args:['--enable-unsafe-swiftshader']});
  report.browser = browser.version();
  const tutor = await browser.newContext({viewport:{width:1280,height:850},locale:'it-IT',reducedMotion:'reduce'});
  const boardUser = await browser.newContext({viewport:{width:1280,height:850},locale:'it-IT',reducedMotion:'reduce',acceptDownloads:true});
  for (const context of [tutor,boardUser]) {
    track(context);
    await restrict(context,[cric,studio]);
  }
  const cricPage = await tutor.newPage();
  report.stage = 'create public case with independent private fixtures';
  await api(tutor,cric,'/api/demo',{});
  const student = await api(tutor,cric,'/api/state');
  assert.equal(student.mode,'verifica');
  assert.equal(student.user.role,'lettore');
  const run = await api(tutor,cric,'/api/runs',{course:'C6',mode:'practice',item:'C2-Q056',requestId:'studio-private-run-fixture'});
  await cricPage.goto(cric+'/#strumento/LAB3D-04');
  const radius = cricPage.getByRole('slider',{name:/Raggio interno R/});
  await radius.waitFor();
  await radius.press('Home');
  for (let i=0;i<17;i++) await radius.press('ArrowRight');
  await cricPage.locator('.time-options summary').click();
  await cricPage.locator('[data-instant]').fill('0.1');
  await cricPage.locator('[data-instant]').press('Tab');
  await cricPage.getByRole('button',{name:'Tavola 2D',exact:true}).click();
  await cricPage.getByText('Salva nel quaderno e riusa in una raccolta',{exact:true}).click();
  await cricPage.getByLabel('Nome del caso',{exact:true}).fill('Caso privato della fixture');
  await cricPage.getByLabel('Nota per ritrovarlo (facoltativa)',{exact:true}).fill(privateNote);
  await cricPage.getByRole('button',{name:'Salva questo caso',exact:true}).click();
  const openPrivate = cricPage.getByRole('link',{name:'Riapri il caso',exact:true});
  await openPrivate.waitFor();
  const privateCaseId = (await openPrivate.getAttribute('href')).split('/').at(-1);
  const privateCase = await api(tutor,cric,'/api/v1/resource-cases/cases/' + privateCaseId);
  assert.ok(JSON.stringify(privateCase).includes(privateNote));
  await cricPage.getByRole('button',{name:'Collegamento a questo caso',exact:true}).click();
  const publicLink = await cricPage.getByLabel('Collegamento al caso',{exact:true}).inputValue();
  const parsed = new URL(publicLink);
  assert.equal(parsed.origin,cric);
  assert.equal(parsed.search,'');
  const parts = parsed.hash.split('/');
  assert.equal(parts[0],'#strumento');
  assert.equal(parts[1],'LAB3D-04');
  assert.equal(parts.length,3);
  const tokenText = Buffer.from(parts[2],'base64url').toString();
  const token = JSON.parse(tokenText);
  assert.deepEqual(Object.keys(token).sort(),['model','parameters','resource','schema','time','view']);
  assert.equal(token.parameters.r,2.2);
  assert.equal(token.time,0.1);
  assert.equal(token.view,'diagram');
  const privateMarkers = [privateNote,privateCaseId,run.id,student.user.id,student.draftSession];
  assert.ok(privateMarkers.every(marker => typeof marker === 'string' && marker.length > 4));
  for (const marker of privateMarkers) {
    assert.ok(!publicLink.includes(marker));
    assert.ok(!tokenText.includes(marker));
  }
  report.publicCase = {id:token.resource.id,version:token.resource.version,radius:token.parameters.r,time:token.time,view:token.view};
  report.checks.push('CRIC shares only the public model snapshot, with a private saved case and a run in the same synthetic demo as negative controls.');

  report.stage = 'author element and native hyperlink in Studio';
  scene = await boardUser.newPage();
  await scene.goto(studio+'/#'+room);
  const {x,y} = await locateShape(scene);
  report.studioBuild = await scene.evaluate(() => window.__ARDESIA_BUILD__?.commitSha);
  assert.equal(report.studioBuild,report.head);
  await scene.locator('label.ToolIcon:has(input[data-testid=toolbar-rectangle])').click();
  assert.ok(await scene.getByTestId('toolbar-rectangle').isChecked());
  await scene.mouse.move(x-60,y-38);
  await scene.mouse.down();
  await scene.mouse.move(x+60,y+38,{steps:10});
  await scene.mouse.up();
  await scene.getByText('salvato',{exact:true}).waitFor();
  await scene.getByText('salvato',{exact:true}).waitFor({state:'hidden'});
  await scene.mouse.click(x-59,y,{button:'right'});
  await scene.getByText('Crea link',{exact:true}).click();
  const linkField = scene.locator('input.excalidraw-hyperlinkContainer-input');
  await linkField.waitFor();
  await linkField.fill(publicLink);
  await linkField.press('Enter');
  await linkedElement(scene).waitFor();
  assert.equal(await linkedElement(scene).getAttribute('href'),publicLink);
  await scene.getByText('salvato',{exact:true}).waitFor();
  report.checks.push('A rectangle created in the live Studio board is linked using Excalidraw’s native link editor and saved by Studio.');

  report.stage = 'native material export';
  await scene.locator('[data-view-nav-item=materiali]').click();
  await scene.getByRole('button',{name:'Esporta .lesson',exact:true}).waitFor();
  const downloadPromise = scene.waitForEvent('download');
  await scene.getByRole('button',{name:'Esporta .lesson',exact:true}).click();
  const download = await downloadPromise;
  const lessonFile = path.join(evidence,'cric-case-reuse-local.lesson');
  await download.saveAs(lessonFile);
  const bundleBytes = await fs.readFile(lessonFile);
  const zip = await JSZip.loadAsync(bundleBytes);
  const manifest = JSON.parse(await zip.file('manifest.json').async('string'));
  const files = Object.values(zip.files).filter(entry => !entry.dir);
  const boardEntry = files.find(entry => /(?:^|\/)board\.excalidraw$/.test(entry.name));
  assert.ok(boardEntry);
  const boardText = await boardEntry.async('string');
  const board = JSON.parse(boardText);
  const matches = board.elements.filter(element => !element.isDeleted && element.link === publicLink);
  assert.equal(matches.length,1);
  assert.equal(matches[0].type,'rectangle');
  let scanned = 0;
  for (const file of files) {
    const bytes = await file.async('nodebuffer');
    for (const marker of privateMarkers) assert.ok(!bytes.includes(Buffer.from(marker)),'A CRIC-private marker reached the fixture export');
    scanned++;
  }
  const boardMetadata = manifest.files.find(file => file.path === boardEntry.name);
  assert.equal(boardMetadata.sha256,sha256(boardText));
  report.export = {filename:path.basename(lessonFile),sha256:sha256(bundleBytes),filesScanned:scanned,
    linkedElements:matches.length,artifact:boardEntry.name,privateMarkersAbsent:true};
  report.checks.push('Native .lesson contains the saved object and exactly one public link. Every ZIP entry is scanned for the private case/note, run, demo identity and session markers.');

  report.stage = 'cold reopen and launch linked public case';
  await scene.locator('[data-view-nav-item=lezione]').click();
  await canvas(scene).waitFor();
  assert.equal(new URL(scene.url()).hash,'#'+room);
  await scene.close();
  scene = await boardUser.newPage();
  await scene.goto(studio+'/#'+room);
  report.coldReopen = {offscreenBeforeNativeFit:await selectAndFind(scene,publicLink),nativeFitUsed:true};
  const popupPromise = scene.waitForEvent('popup');
  await linkedElement(scene).click();
  const popup = await popupPromise;
  await popup.waitForURL(publicLink);
  await assertCase(popup);
  const guest = await api(boardUser,cric,'/api/state');
  assert.equal(guest.user,null);
  assert.equal(await popup.getByRole('button',{name:'Salva questo caso',exact:true}).count(),0);
  await api(boardUser,cric,'/api/run/' + run.id,undefined,401);
  await api(boardUser,cric,'/api/v1/resource-cases/cases/' + privateCaseId,undefined,401);
  await popup.close();
  assert.equal(new URL(scene.url()).hash,'#'+room);
  await linkedElement(scene).waitFor();
  assert.equal(await linkedElement(scene).getAttribute('href'),publicLink);
  report.checks.push('Cold reopen loads the saved Studio scene. Its link opens the parameterized CRIC case as a guest. Closing that view returns to the same scene and link.');
  await scene.screenshot({path:path.join(evidence,'studio-saved-link.png'),animations:'disabled'});
  assert.deepEqual(browserErrors,[]);
  assert.deepEqual(nonLoopbackRequests,[]);
  await api(tutor,cric,'/api/logout',{});
  assert.equal((await api(tutor,cric,'/api/state')).user,null);
  report.status = 'PASS';
  report.stage = 'complete';
} catch (error) {
  report.failure = String(error.stack||error).replace(/\nCall log:[\s\S]*?(?=\n\s+at |$)/u,'\n');
  if (scene && !scene.isClosed()) await scene.screenshot({path:path.join(evidence,'fixture-failure.png')}).catch(()=>{});
} finally {
  report.browserErrors = browserErrors;
  report.nonLoopbackRequests = nonLoopbackRequests;
  await browser?.close();
  await Promise.all(services.map(async service => {
    if (service.exitCode === null && service.signalCode === null) {
      const closed = once(service,'exit');
      service.kill();
      await closed;
    }
  }));
  await fs.rm(scratch,{recursive:true,force:true});
  report.finishedAt = new Date().toISOString();
  await fs.writeFile(path.join(evidence,'report.json'),JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({status:report.status,stage:report.stage}));
  if (report.status !== 'PASS') process.exitCode = 1;
}
