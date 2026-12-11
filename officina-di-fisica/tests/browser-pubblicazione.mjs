// Public HTTPS boundary only; authorized curriculum assertions run on local fixtures.
import assert from 'node:assert/strict';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import os from 'node:os';
import path from 'node:path';
import { releaseContract, readRelease, awaitRelease, assertStableRelease } from './https-release-contract.mjs';
import {publicAccessJourney,publicBoundaryPolicy} from './public-access-journey.mjs';

const base = process.env.OFFICINA_BASE_URL;
const name = process.argv[2] || 'chromium';
const mobile = process.argv.includes('--telefono'), tablet = process.argv.includes('--tablet');
const viewport = mobile ? {width: 320, height: 780} : tablet ? {width: 820, height: 1180} : {width: 1440, height: 960};
const output = process.env.ASTRA_EVIDENCE || 'prove-https';
const profile = [os.platform(), name, viewport.width, 'public-access'].join('-');
await mkdir(output, {recursive:true});
const testSourcesSha256 = Object.fromEntries(await Promise.all(
  ['browser-pubblicazione.mjs', 'https-release-contract.mjs', 'public-access-journey.mjs'].map(async file =>
    [file, createHash('sha256').update(await readFile(new URL(file, import.meta.url))).digest('hex')])));
const evidence = {profile, url:base, status:'FAIL', stage:'configuration', startedAt:new Date().toISOString(),
  trigger:process.env.GITHUB_EVENT_NAME || 'local',
  mode:process.env.OFFICINA_HTTPS_MODE || 'release',
  expectedCommit:process.env.OFFICINA_COMMIT_ATTESO || null,
  testCommit:process.env.OFFICINA_TEST_COMMIT || null, testSourcesSha256,
  observedCommits:{first:null, beforePath:null, afterPath:null}};
let browser, context, page, demoAttempted = false;
const errors = [], requests = [];
const saveEvidence = () => {
  evidence.recordedAt = new Date().toISOString();
  return writeFile(path.join(output, profile+'.json'), JSON.stringify(evidence,null,2)+'\n');
};
async function capture(state) {
  await page.screenshot({path:path.join(output, profile+'-'+state+'.png'), animations:'disabled'});
  const excess = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  assert.ok(excess <= 1, 'Scorrimento laterale di '+excess+' px');
}
try {
  Object.assign(evidence, releaseContract(process.env));
  assert.equal(new URL(base).protocol, 'https:');
  assert.ok(['chromium', 'firefox', 'webkit', 'edge'].includes(name), 'Browser non supportato.');
  evidence.stage = 'browser';
  // Invalid release configuration cannot import browser drivers or open a demo.
  const {chromium, firefox, webkit} = await import('playwright');
  const engine = {chromium, firefox, webkit, edge:chromium}[name];
  const options = name === 'edge' ? {channel:'msedge'} : {};
  browser = await engine.launch(options);
  context = await browser.newContext({viewport,
    hasTouch:mobile || tablet, isMobile:(mobile || tablet) && name !== 'firefox',
    reducedMotion:'reduce', locale:'it-IT'});
  page = await context.newPage();
  page.setDefaultTimeout(25000);
  page.on('response', response => {
    if (response.status() >= 400 && response.url().startsWith(base+'/api/')) {
      const family = new URL(response.url()).pathname.split('/').slice(0,3).join('/');
      requests.push([family,response.status()]);
    }
  });
  page.on('pageerror', error => errors.push(error.message));
  evidence.stage = 'release';
  const release = await awaitRelease(evidence, () => readRelease(context.request, base), {observed:commit => {
    evidence.observedCommits.first ??= commit;
    evidence.observedCommits.beforePath = commit;
  }});
  evidence.stage = 'path';
  const boundaryPolicy=publicBoundaryPolicy({mode:evidence.mode,release});
  demoAttempted = true;
  const publicContract=await publicAccessJourney({context,page,base,capture,...boundaryPolicy});
  assert.deepEqual(errors,[]);
  evidence.stage = 'release-after-path';
  evidence.observedCommits.afterPath = await readRelease(context.request, base);
  assertStableRelease(release, evidence.observedCommits.afterPath);
  Object.assign(evidence, {status:boundaryPolicy.observationOnly?'OBSERVED_LEGACY_RELEASE_SMOKE':'PASS', stage:'complete', release,
    os:os.type()+' '+os.release(),engine:name,version:browser.version(),viewport,
    emulatedTouch:mobile||tablet,reducedMotion:true,publicContract,boundaryPolicy,
    candidateBoundaryVerified:evidence.mode==='release' && publicContract.enforced,pageErrors:errors});
  await saveEvidence();
  console.log(JSON.stringify(evidence));
} catch (failure) {
  const state = page ? await page.evaluate(() => ({heading:document.querySelector('main h1')?.textContent,
    focus:document.activeElement?.id, response:document.querySelector('#campo-riscontro')?.textContent,
    alert:document.querySelector('[role=alert]')?.textContent, excerpt:document.querySelector('main')?.innerText?.slice(-290)})).catch(() => null) : null;
  Object.assign(evidence, {status:'FAIL', failure:failure.message, state, errors, requests});
  await saveEvidence();
  console.error(JSON.stringify(evidence));
  throw failure;
} finally {
  if (demoAttempted) await context.request.post(base+'/api/logout',{headers:{'X-Astra-Request':'1'},data:{}}).catch(()=>{});
  await browser?.close();
}
