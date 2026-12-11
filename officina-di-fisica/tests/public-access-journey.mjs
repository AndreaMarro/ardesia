import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';

// This exact old deployment was independently observed exposing complete files.
// A PR smoke may describe it; it cannot approve the candidate or its access gate.
export const LEGACY_PUBLIC_COMMIT = 'b9e34a00a3c29579478288dffd38ece37608d207';
export function publicBoundaryPolicy({mode,release}) {
  assert.ok(['release','smoke','local_candidate'].includes(mode));
  assert.match(release,/^[a-f0-9]{40}$/);
  const observationOnly = mode === 'smoke' && release === LEGACY_PUBLIC_COMMIT;
  return {enforceBoundary:!observationOnly,observationOnly,
    scope:observationOnly?'OBSERVED_LEGACY_RELEASE_ONLY':'PUBLIC_ACCESS_BOUNDARY'};
}

export async function publicAccessJourney({context,page,base,capture,enforceBoundary=true}) {
  const checks=[], boundaries=[];
  const headers={Origin:base,'X-Astra-Request':'1'};
  const inspectPrivate=async actor=>{
    for (const resource of ['/manuale/fisica-per-medicina.pdf','/manuale/C1.json','/manuale/C6.json']) {
      const response=await context.request.get(base+resource,{headers:{Range:'bytes=0-127',Accept:'text/html'}});
      const bytes=await response.body(), type=response.headers()['content-type']||'';
      const row={actor,path:resource,status:response.status(),contentType:type,
        responseBytes:bytes.length,responseSHA256:createHash('sha256').update(bytes).digest('hex')};
      boundaries.push(row);
      if (enforceBoundary) {
        assert.equal(response.status(),403,actor+' must not read '+resource);
        assert.match(type,/text\/html/,resource+' should offer a usable access page');
        assert.notEqual(bytes.subarray(0,5).toString(),'%PDF-',resource+' must not return PDF bytes');
      } else {
        assert.ok([200,206,403].includes(response.status()),'Unexpected legacy observation status');
      }
    }
  };
  assert.equal((await (await context.request.get(base+'/api/state')).json()).user,null,
    'Public journey must begin with a fresh unauthenticated context');
  await inspectPrivate('guest');
  const index=await context.request.get(base+'/manuale/indice.json');
  assert.equal(index.status(),200);assert.ok(await index.json());
  const cover=await context.request.get(base+'/manuale/copertina.webp');
  assert.equal(cover.status(),200);assert.match(cover.headers()['content-type'],/image\/webp/);
  checks.push('Public cover and index are available; complete-file responses are recorded separately');
  if (enforceBoundary) {
    const denied=await page.goto(base+'/manuale/fisica-per-medicina.pdf');
    assert.equal(denied.status(),403);
    await page.getByRole('link',{name:'Accedi al tuo account',exact:true}).click();
  } else {
    await page.goto(base+'/studente.html#accedi/entra/oggi');
  }
  await page.locator('#auth input[name=email]').waitFor();
  await page.locator('#auth input[name=password]').waitFor();
  await capture('accesso');
  checks.push('Account entry reaches the actual email/password form; no credentials are submitted');
  await page.goto(base+'/studente.html#microcorsi');
  await page.locator('.student-course').first().waitFor();
  assert.equal(await page.locator('.student-course').count(),6);
  assert.equal(await page.locator('[data-notebook-pilot]').count(),6);
  for (const course of ['C1','C2','C3','C4','C5','C6']) {
    await page.locator('a[href="#microcorsi/'+course+'/prova"]').click();
    const sample=page.locator('[data-first-example="'+course+'"]');
    await sample.waitFor();
    assert.equal(await sample.locator('[data-step-choice] input[type=radio]').count(),3);
    await sample.locator('a[href="#microcorsi"]').click();
    await page.locator('.student-course').first().waitFor();
  }
  await capture('anteprime');
  checks.push('All six public sample exercises open without following provider links');
  await page.goto(base+'/studente.html#metodo');
  await page.locator('[data-first-step] [value=units]').check();
  await page.locator('[data-first-step] button').click();
  await page.getByRole('heading',{name:'Sì: prima rendi confrontabili i dati.',exact:true}).waitFor();
  assert.match(await page.locator('[data-method-feedback]').innerText(),/22 mL\/s/);
  assert.equal((await (await context.request.get(base+'/api/state')).json()).user,null);
  checks.push('The public worked sample gives feedback without creating an account');
  const demo=await context.request.post(base+'/api/demo',{headers,data:{}});
  assert.equal(demo.status(),200);
  await inspectPrivate('synthetic_demo');
  if (enforceBoundary) {
    const denied=await context.request.post(base+'/api/runs',{headers,
      data:{course:'C2',mode:'retest',item:'C2-Q049',requestId:'hosted-public-boundary-probe'}});
    assert.equal(denied.status(),403,'A synthetic demo cannot start private curriculum work');
    checks.push('A synthetic demo retains identity but cannot start complete-course practice');
  }
  await page.goto(base+'/studente.html#microcorsi/C2/prova');
  await page.locator('[data-first-example=C2]').waitFor();
  await capture('prova-pubblica');
  const accessBoundary=boundaries.every(row=>row.status===403)?'PASS':'LEGACY_EXPOSURE_OBSERVED';
  if(enforceBoundary)assert.equal(accessBoundary,'PASS');
  return {checks,boundaries,accessBoundary,enforced:enforceBoundary,syntheticDemo:true,
    authorizedCurriculum:'NOT_RUN_ON_HOSTED',credentialsSubmitted:false,providerPagesOpened:false};
}
