// One synthetic self-cancelled order on an explicitly selected protected verification preview.
import assert from 'node:assert/strict';
import {randomBytes} from 'node:crypto';
import {readFile, writeFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import path from 'node:path';

const [root, base, expected, provider, output] = process.argv.slice(2);
const host = new URL(base).hostname;
assert.match(base, /^https:\/\/officina-di-fisica-[a-z0-9]+-andreas-projects-6d4e9791\.vercel\.app$/);
assert.match(expected, /^[a-f0-9]{40}$/);
const state = JSON.parse(await readFile(provider));
assert.deepEqual(state.origins, []);
assert.equal(state.cookies.length, 1);
assert.equal(state.cookies[0].name, '_vercel_jwt');
assert.equal(state.cookies[0].domain.replace(/^\./,''), host);
const {chromium} = createRequire(path.join(path.resolve(root),'package.json'))('playwright');
const browser = await chromium.launch();
const ctx = await browser.newContext({storageState:state, viewport:{width:390,height:844}, locale:'it-IT'});
const get = route => ctx.request.get(base + '/api/' + route, {maxRedirects:0});
const report = {startedUTC:new Date().toISOString(), expected, base, status:'FAIL', checks:[]};
let order;
try {
  const pin = async () => { const r = await get('health'); assert.equal(r.status(),200);
    const data = await r.json(); assert.equal(data.commit,expected); return data.commit; };
  report.first = await pin();
  const guest = await (await get('state')).json(); assert.equal(guest.mode,'verifica'); assert.equal(guest.user,null);
  const course = await (await get('course/C2')).json();
  assert.equal(course.mode,'verifica');
  assert.ok(course.offers.length && course.offers.every(o => o.cents === 100));
  const page = await ctx.newPage(); page.setDefaultTimeout(20000);
  await page.goto(base + '/#accedi/nuovo/acquisto%2FC2');
  await page.getByLabel('Email',{exact:true}).fill('qa-c2-' + randomBytes(9).toString('hex') + '@example.invalid');
  await page.getByLabel('Password',{exact:true}).fill(randomBytes(24).toString('base64url'));
  await page.locator('#auth button.solid').click();
  await page.waitForURL('**/#acquisto/C2');
  await page.goto(base + '/index.html#acquisto/C2');
  await page.waitForURL(base + '/#acquisto/C2');
  const form = page.locator('#order');
  await form.locator('[name=offer]').selectOption('combinata');
  assert.equal(await form.locator('[name=accepted]').isChecked(), false);
  await form.locator('[name=accepted]').check();
  const posted = page.waitForResponse(r => r.url() === base + '/api/orders' && r.request().method() === 'POST');
  await form.getByRole('button',{name:'Crea ordine di verifica'}).click();
  const response = await posted; assert.equal(response.status(),200);
  order = await response.json();
  assert.deepEqual([order.course,order.offer,order.mode,order.cents,order.state,order.snapshot.iban],
    ['C2','combinata','verifica',100,'in attesa','']);
  await page.waitForURL('**/#studio');
  const card = page.locator('.order').filter({hasText:order.id});
  await card.getByText('in attesa',{exact:true}).waitFor();
  assert.equal((await get('item/C2-L008')).status(),403);
  assert.equal((await get('item/C2-E001')).status(),200);
  report.checks.push('Registration, historic bookmark to canonical reviewed checkout, C2 combined test order, 100 cents, matching receipt, private material withheld, free example accessible');
  await page.reload(); await card.getByText('in attesa',{exact:true}).waitFor();
  page.once('dialog', dialog => dialog.accept());
  await card.getByRole('button',{name:'Annulla ordine'}).click();
  await card.getByText('annullato',{exact:true}).waitFor();
  const orders = (await (await get('studio')).json()).orders;
  assert.equal(orders.length,1); assert.equal(orders[0].id,order.id); assert.equal(orders[0].state,'annullato');
  assert.equal((await get('item/C2-L008')).status(),403);
  report.checks.push('Same receipt after reload, explicit cancellation, one cancelled order, no digital grant');
  await page.getByRole('button',{name:'Esci',exact:true}).click();
  await page.waitForURL('**/#home');
  assert.equal((await (await get('state')).json()).user,null);
  report.last = await pin(); report.status='PASS';
} finally {
  if (order && report.status !== 'PASS') await ctx.request.post(base+'/api/order/'+order.id,
    {headers:{'X-Astra-Request':'1'},data:{action:'cancel'}}).catch(()=>{});
  await ctx.request.post(base+'/api/logout',{headers:{'X-Astra-Request':'1'},data:{}}).catch(()=>{});
  await browser.close();
  report.finishedUTC=new Date().toISOString();
  await writeFile(output,JSON.stringify(report,null,2)+'\n');
}
