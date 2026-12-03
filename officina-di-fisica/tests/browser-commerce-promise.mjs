// Real composed checkout/receipt, synthetic accounts and a disposable SQLite server.
// Includes a bank-transfer configuration in an isolated database. All accounts and details are synthetic.
// ASTRA_CHROME=/path/to/chromium ASTRA_RESULTS=/tmp/commerce node tests/browser-commerce-promise.mjs
import assert from 'node:assert/strict';
import {spawn,spawnSync} from 'node:child_process';
import {createHash,randomBytes} from 'node:crypto';
import {once} from 'node:events';
import fs from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {chromium} from 'playwright';

const root=fileURLToPath(new URL('../',import.meta.url));
const storage=await fs.mkdtemp(path.join(tmpdir(),'cric-commerce-promise-'));
const evidence=path.resolve(process.env.ASTRA_RESULTS || path.join(root,'var/arch/browser/commerce-promise'));
await fs.mkdir(evidence,{recursive:true});
const env={...process.env,ASTRA_DATA:storage,ASTRA_HOSTED:'0',PYTHONDONTWRITEBYTECODE:'1'};
const boot='from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()';
const service=spawn('python3',['-uc',boot],{cwd:root,env,stdio:['ignore','pipe','pipe']});
const logs=[];service.stderr.on('data',chunk=>logs.push(String(chunk)));
const report={status:'RUNNING',checks:[],errors:[],startedAt:new Date().toISOString(),modes:['verifica','reale'],storage:'disposable SQLite'};
report.head=spawnSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).stdout.trim();
report.testSourceSha256=createHash('sha256').update(await fs.readFile(fileURLToPath(import.meta.url))).digest('hex');
let browser,url;
const originalDescription='Due incontri di prova e materiali del percorso.\nTesto letterale: <img data-commerce-probe src="/probe" onerror="globalThis.__commerceProbe=1"> & "domande".';
const meetingsDescription='Solo incontri sintetici di collaudo; nessun materiale digitale incluso.';
const updatedDescription='Nuove inclusioni di prova: non sostituiscono quelle dell’ordine precedente.';

async function check(label,run) {
  try {await run();report.checks.push({label,status:'PASS'});}
  catch(error) {report.checks.push({label,status:'FAIL',message:error.message});}
}
async function api(context,route,data,expected=200) {
  const response=data===undefined?await context.request.get(url+route):await context.request.post(url+route,{headers:{'X-Astra-Request':'1'},data});
  assert.equal(response.status(),expected,route+': '+await response.text());
  return response.json();
}
async function go(page,route,selector) {
  await page.goto(url+'/#'+route);
  await page.locator(selector).first().waitFor({state:'visible'});
  await page.waitForFunction(()=>!document.querySelector('main')?.hasAttribute('aria-busy'));
}
async function pageFor(context) {
  const page=await context.newPage();page.setDefaultTimeout(15000);
  page.on('pageerror',error=>report.errors.push(error.message));return page;
}
async function shot(page,name) {
  await page.evaluate(()=>document.fonts.ready);
  await page.screenshot({path:path.join(evidence,name+'.png'),fullPage:true,animations:'disabled'});
}
async function fingerprints() {
  const files=['static/js/account.js','server/application/orders.py','server/adapters/orders.py','server/store.py','content/catalog.json','multidiscipline/frontend.py','multidiscipline/static/discipline.css'];
  const helper='multidiscipline/static/js/commerce-promise.js';
  try {await fs.access(path.join(root,helper));files.push(helper);} catch {}
  return Object.fromEntries(await Promise.all(files.map(async file=>[file,createHash('sha256').update(await fs.readFile(path.join(root,file))).digest('hex')])));
}
async function receipt(page,order) {
  await go(page,'studio','.order');
  const card=page.locator('.order').filter({hasText:order.id});
  await card.waitFor();return card;
}

try {
  report.fingerprintsBefore=await fingerprints();
  const [port]=await once(service.stdout,'data');url='http://127.0.0.1:'+Number(String(port).trim());
  browser=await chromium.launch({...(process.env.ASTRA_CHROME?{executablePath:process.env.ASTRA_CHROME}:{}),args:['--enable-unsafe-swiftshader']});
  report.browser=browser.version();
  const buyer=await browser.newContext({viewport:{width:1280,height:900},reducedMotion:'reduce'});
  const meetings=await browser.newContext({viewport:{width:390,height:844},reducedMotion:'reduce'});
  const owner=await browser.newContext({viewport:{width:1280,height:900},reducedMotion:'reduce'});
  await api(buyer,'/api/register',{email:'materiali@example.invalid',password:'Collaudo-cric-2026!'});
  await api(meetings,'/api/register',{email:'incontri@example.invalid',password:'Collaudo-cric-2026!'});
  const ticket=randomBytes(32).toString('base64url');
  const prepared=spawnSync('python3',['-c',"from server.store import *;import sys\nwith connect() as db:db.execute('INSERT INTO tickets VALUES(?,?)',(sys.argv[1],NOW()+180))",createHash('sha256').update(ticket).digest('hex')],{cwd:root,env,encoding:'utf8'});
  assert.equal(prepared.status,0,prepared.stderr);
  const admin=await pageFor(owner),page=await pageFor(buyer),live=await pageFor(meetings);
  await go(admin,'autore-accesso/'+ticket,'main h1');
  await admin.waitForURL('**/#autore');
  const config={mode:'verifica',prices:{'C2|combinata':'39.00','C2|incontri':'39.00'},descriptions:{'C2|combinata':originalDescription,'C2|incontri':meetingsDescription},terms:'Configurazione fittizia: nessun pagamento reale.'};
  await api(owner,'/api/author/commerce',config);
  assert.equal((await api(buyer,'/api/state')).mode,'verifica');
  await api(buyer,'/api/item/C2-L002',undefined,403);
  await api(meetings,'/api/item/C2-L002',undefined,403);

  await go(page,'acquisto/C6','#order');
  const c6=(await api(buyer,'/api/course/C6')).course;
  const catalog=(await api(buyer,'/api/state')).courses;
  report.includedCourseIds=c6.includes;
  await check('C6 digital inclusions come from the course authority and disappear for meetings',async()=>{
    const included=page.locator('[data-digital-inclusions]');
    assert.equal(await included.count(),1);
    for(const id of c6.includes) {
      const title=catalog.find(c=>c.id===id).title;
      assert.equal(await included.getByRole('link',{name:title,exact:true}).getAttribute('href'),'#corso/'+id);
    }
    await page.locator('[name=offer]').selectOption('incontri');
    assert.equal(await included.isVisible(),false);
    await page.locator('[name=offer]').selectOption('combinata');
    assert.ok(await included.isVisible());
  });
  await go(live,'acquisto/C2','#order');
  await live.locator('[name=offer]').selectOption('incontri');
  await check('meetings checkout promises the purchased meetings without digital access',async()=>{
    assert.match(await live.locator('aside').textContent(),/materiali digitali non sono inclusi/i);
    assert.equal(await live.locator('[data-digital-inclusions]').isVisible(),false);
    assert.equal(await live.locator('#off-desc').textContent(),meetingsDescription);
  });
  await shot(live,'meetings-checkout-390');
  await live.locator('#order input[type=checkbox]').check();
  await live.locator('#order button.solid').click();
  await live.waitForURL('**/#studio');
  const liveOrder=(await api(meetings,'/api/studio')).orders[0];

  await go(page,'acquisto/C2','#order');
  await page.locator('[name=offer]').selectOption('combinata');
  await check('combined checkout promises digital materials and the described meetings',async()=>{
    assert.match(await page.locator('aside').textContent(),/materiali digitali/i);
    assert.match(await page.locator('aside').textContent(),/incontri/i);
    assert.ok(await page.locator('[data-digital-inclusions]').isVisible());
    assert.equal(await page.locator('#off-desc').textContent(),originalDescription);
  });
  await page.locator('#order input[type=checkbox]').check();
  await page.locator('#order button.solid').click();
  await page.waitForURL('**/#studio');
  const digitalOrder=(await api(buyer,'/api/studio')).orders[0];
  for(const order of [liveOrder,digitalOrder]) {
    assert.equal(order.mode,'verifica');assert.equal(order.cents,100);assert.equal(order.state,'in attesa');
    assert.equal(order.snapshot.iban,'');
  }
  await check('pending receipt exposes its recorded inclusions and terms as literal text',async()=>{
    const card=await receipt(page,digitalOrder);
    assert.equal(await card.locator('[data-order-description]').count(),1);
    assert.equal(await card.locator('[data-order-description]').textContent(),digitalOrder.snapshot.description);
    assert.equal(await card.locator('[data-order-terms]').textContent(),digitalOrder.snapshot.terms);
    assert.equal(await card.locator('img[data-commerce-probe],script').count(),0);
    assert.equal(await page.evaluate(()=>globalThis.__commerceProbe),undefined);
    assert.match(await card.textContent(),/1,00\s*€/);
  });
  const oldSnapshot=JSON.stringify(digitalOrder.snapshot);
  await api(owner,'/api/author/commerce',{...config,prices:{'C2|combinata':'99.00','C2|incontri':'55.00'},descriptions:{'C2|combinata':updatedDescription,'C2|incontri':'Altri incontri fittizi.'},terms:'Condizioni correnti cambiate dopo l’ordine.'});
  assert.equal((await api(buyer,'/api/course/C2')).offers.find(o=>o.key==='combinata').description,updatedDescription);
  await check('offer changes preserve the original receipt instead of replacing its contract',async()=>{
    const stored=(await api(buyer,'/api/studio')).orders.find(o=>o.id===digitalOrder.id);
    assert.equal(JSON.stringify(stored.snapshot),oldSnapshot);assert.equal(stored.cents,100);
    const card=await receipt(page,stored);
    assert.equal(await card.locator('[data-order-description]').count(),1);
    assert.equal(await card.locator('[data-order-description]').textContent(),digitalOrder.snapshot.description);
    assert.equal(await card.locator('[data-order-terms]').textContent(),digitalOrder.snapshot.terms);
    assert.equal((await card.textContent()).includes(updatedDescription),false);
  });
  await check('each account sees only its own order',async()=>{
    assert.deepEqual((await api(buyer,'/api/studio')).orders.map(o=>o.id),[digitalOrder.id]);
    assert.deepEqual((await api(meetings,'/api/studio')).orders.map(o=>o.id),[liveOrder.id]);
  });
  await check('manual confirmation grants only the combined digital access',async()=>{
    for(const order of [liveOrder,digitalOrder]) {
      await go(admin,'amministrazione','.check-order');
      const form=admin.locator('.check-order[data-order="'+order.id+'"]');
      await form.locator('[name=amount]').fill('1.00');
      await form.locator('input[type=checkbox]').check();
      await form.locator('button').click();
      await form.waitFor({state:'detached'});
    }
    await api(buyer,'/api/item/C2-L002');
    await api(meetings,'/api/item/C2-L002',undefined,403);
    await go(page,'materiale/C2-L002/C2','.reader');
    await go(live,'materiale/C2-L002/C2','main h1');
    assert.equal(await live.locator('.reader').count(),0);
    assert.match(await live.locator('main h1').textContent(),/Accesso al materiale/);
  });
  await check('confirmed receipt remains exact, escaped and usable at 390px',async()=>{
    await page.setViewportSize({width:390,height:844});
    const card=await receipt(page,digitalOrder);
    assert.equal(await card.locator('.stamp').textContent(),'confermato');
    assert.equal(await card.locator('[data-order-description]').count(),1);
    assert.equal(await card.locator('[data-order-description]').textContent(),digitalOrder.snapshot.description);
    assert.equal(await card.locator('[data-order-terms]').textContent(),digitalOrder.snapshot.terms);
    assert.equal(await card.locator('img[data-commerce-probe],script').count(),0);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    await shot(page,'confirmed-receipt-390');
  });
  await check('switching accounts in the same browser removes the previous purchase details',async()=>{
    await page.getByRole('button',{name:'Esci',exact:true}).click();
    await page.waitForURL('**/#home');
    assert.equal((await page.locator('main').textContent()).includes(digitalOrder.id),false);
    await go(page,'accedi/entra/studio','#auth');
    await page.getByLabel('Email',{exact:true}).fill('incontri@example.invalid');
    await page.getByLabel('Password',{exact:true}).fill('Collaudo-cric-2026!');
    await page.locator('#auth button.solid').click();
    await page.waitForURL('**/#studio');
    const own=page.locator('.order').filter({hasText:liveOrder.id});
    await own.waitFor();
    assert.equal(await own.locator('[data-order-description]').textContent(),liveOrder.snapshot.description);
    const content=await page.locator('main').textContent();
    assert.equal(content.includes(digitalOrder.id),false);
    assert.equal(content.includes(originalDescription),false);
  });
  const launch = await browser.newContext({viewport:{width:390,height:844}});
  const student = await pageFor(launch);
  await api(launch, '/api/register', {email:'coorte@example.invalid', password:'Collaudo-cric-2026!'});
  await check('a historical checkout bookmark opens the same reviewed verification form', async () => {
    await student.goto(url + '/index.html#acquisto/C2');
    await student.waitForURL(url + '/#acquisto/C2');
    await student.locator('#order').getByRole('button', {name:'Crea ordine di verifica'}).waitFor();
  });
  await student.locator('[name=offer]').selectOption('combinata');
  await student.locator('[name=accepted]').check();
  const cachedSession = await browser.newContext();
  await api(cachedSession, '/api/register', {email:'storico@example.invalid', password:'Collaudo-cric-2026!'});
  const cachedPage = await pageFor(cachedSession);
  const historicalApp = await fs.readFile(path.join(root, 'static/js/app.js'));
  await cachedPage.route(url + '/js/app.js', route => route.fulfill({body:historicalApp, contentType:'text/javascript'}));
  await cachedPage.goto(url + '/index.html#acquisto/C2');
  await cachedPage.locator('#order [name=offer]').selectOption('combinata');
  await cachedPage.locator('#order [name=accepted]').check();
  const oneCourse = {
    mode:'reale', holder:'Collaudo locale', iban:'IT78X0000000000000000000000',
    terms:'Condizioni della coorte di prova.', reference:'Prova {ordine}',
    prices:{'C2|combinata':'39.00'},
    descriptions:{'C2|combinata':'Fluidi, materiali digitali C2 e quattro incontri di 90 minuti. ' +
      '15, 17 e 22 dicembre 2026 e 5 gennaio 2027, ore 18.00–19.30 (Roma). Massimo 6 persone.'},
  };
  await api(owner, '/api/author/commerce', oneCourse);
  await check('an already-open historical browser cannot turn a verification consent into a real order', async () => {
    const response = cachedPage.waitForResponse(r => r.url() === url + '/api/orders' && r.request().method() === 'POST');
    await cachedPage.getByRole('button', {name:'Crea ordine di verifica'}).click();
    assert.equal((await response).status(), 409);
    await cachedPage.getByText(/checkout è stato aggiornato/i).first().waitFor();
    assert.deepEqual((await api(cachedSession, '/api/studio')).orders, []);
    await cachedPage.unroute(url + '/js/app.js');
    await cachedPage.reload();
    await cachedPage.waitForURL(url + '/#acquisto/C2');
    const form = cachedPage.locator('#order');
    await form.getByRole('button', {name:'Crea ordine di bonifico'}).waitFor();
    assert.equal(await form.locator('[name=accepted]').isChecked(), false);
  });
  const submitOrder = async () => {
    const response = student.waitForResponse(r => r.url() === url + '/api/orders' && r.request().method() === 'POST');
    await student.locator('#order button.solid').click();
    return (await response).status();
  };
  await check('switching from verification to bank transfer requires fresh consent', async () => {
    assert.equal(await submitOrder(), 409);
    assert.equal((await api(launch, '/api/studio')).orders.length, 0);
    await student.getByText(/ricarica la pagina/i).first().waitFor();
  });
  await check('closed course keeps its free sample and has no purchase invitation', async () => {
    await go(student, 'corso/C3', '.course-title');
    assert.equal((await api(launch, '/api/course/C3')).offers.length, 0);
    assert.equal(await student.locator('a[href="#acquisto/C3"]').count(), 0);
    await student.getByRole('link', {name:'Leggi un’anteprima'}).click();
    await student.locator('.reader').waitFor();
  });
  await check('historical course links respect closed and open offers on the composed host', async () => {
    await cachedPage.goto(url + '/index.html#corso/C3');
    await cachedPage.getByText('Iscrizioni chiuse',{exact:true}).waitFor();
    assert.equal(await cachedPage.locator('a[href="#acquisto/C3"]').count(), 0);
    await cachedPage.getByRole('link',{name:'Leggi un’anteprima'}).waitFor();
    await cachedPage.goto(url + '/index.html#corso/C2');
    await cachedPage.getByRole('link',{name:'Acquista il percorso'}).click();
    await cachedPage.waitForURL(url + '/#acquisto/C2');
    await cachedPage.locator('#order [name=accepted]').waitFor();
    assert.equal(await cachedPage.locator('#order [name=accepted]').isChecked(), false);
  });
  await check('updated terms require another review even at the same price', async () => {
    await go(student, 'acquisto/C2', '#order');
    await student.locator('[name=accepted]').check();
    oneCourse.terms = 'Condizioni aggiornate della coorte di prova.';
    await api(owner, '/api/author/commerce', oneCourse);
    assert.equal(await submitOrder(), 409);
    assert.equal((await api(launch, '/api/studio')).orders.length, 0);
  });
  await check('one listed course delivers exactly the accepted offer after confirmed credit', async () => {
    await go(student, 'corso/C2', '.course-title');
    await student.getByRole('link', {name:'Acquista il percorso'}).click();
    const form = student.locator('#order');
    await form.waitFor();
    assert.equal(await form.locator('option').count(), 1);
    assert.match(await form.locator('option').textContent(), /39,00/);
    await form.getByText(oneCourse.terms, {exact:true}).waitFor();
    await form.locator('[name=accepted]').check();
    assert.equal(await submitOrder(), 200);
    await student.waitForURL('**/#studio');
    const [order] = (await api(launch, '/api/studio')).orders;
    assert.equal(order.offer, 'combinata');
    assert.equal(order.cents, 3900);
    assert.equal(order.snapshot.description, oneCourse.descriptions['C2|combinata']);
    assert.equal(order.snapshot.terms, oneCourse.terms);
    await api(launch, '/api/item/C2-L008', undefined, 403);
    const confirm = amount => api(owner, '/api/order/'+order.id, {action:'confirm', verified:true, amount});
    assert.equal((await confirm('38')).ok, false);
    await api(launch, '/api/item/C2-L008', undefined, 403);
    assert.equal((await confirm('39')).ok, true);
    assert.equal((await confirm('39')).state, 'confermato');
    await go(student, 'materiale/C2-L008/C2', '.reader');
    await api(launch, '/api/item/C3-L02', undefined, 403);
    const card = await receipt(student, order);
    assert.equal(await card.locator('[data-order-description]').textContent(), order.snapshot.description);
    assert.equal(await card.locator('[data-order-terms]').textContent(), order.snapshot.terms);
    await student.goto(url + '/index.html#studio');
    await student.waitForURL(url + '/#studio');
    assert.equal(await student.locator('.order [data-order-terms]').textContent(), order.snapshot.terms);
  });
  const pending = await browser.newContext();
  const pendingPage = await pageFor(pending);
  const credentials = email => ({email, password:'Collaudo-cric-2026!'});
  await api(pending, '/api/register', credentials('pendente@example.invalid'));
  async function accept(page) {
    const form = page.locator('#order');
    await form.locator('[name=accepted]').check();
    const response = page.waitForResponse(r => r.url() === url + '/api/orders' && r.request().method() === 'POST');
    await form.locator('button.solid').click();
    return response;
  }
  await check('a changed offer opens the pending receipt and requires explicit cancellation before replacement', async () => {
    await go(pendingPage, 'acquisto/C2', '#order');
    const first = await (await accept(pendingPage)).json();
    assert.equal(first.cents, 3900);
    await pendingPage.waitForURL('**/#studio');
    await go(pendingPage, 'acquisto/C2', '#order');
    assert.equal((await (await accept(pendingPage)).json()).id, first.id);
    await pendingPage.waitForURL('**/#studio');
    const changed = {...oneCourse, terms:'Condizioni della seconda edizione di prova.',
      prices:{'C2|incontri':'21.00', 'C2|combinata':'44.00'},
      descriptions:{...oneCourse.descriptions, 'C2|incontri':meetingsDescription}};
    await api(owner, '/api/author/commerce', changed);
    await go(pendingPage, 'acquisto/C2', '#order');
    await pendingPage.locator('[name=offer]').selectOption('combinata');
    assert.equal((await accept(pendingPage)).status(), 409);
    await pendingPage.getByText(/hai già un ordine in attesa/i).first().waitFor();
    await pendingPage.getByRole('link', {name:'Consulta i tuoi ordini'}).click();
    const saved = pendingPage.locator('.order').filter({hasText:first.id});
    assert.equal(await saved.locator('[data-order-terms]').textContent(), first.snapshot.terms);
    pendingPage.once('dialog', dialog => dialog.accept());
    await saved.getByRole('button', {name:'Annulla ordine'}).click();
    await saved.getByText('annullato', {exact:true}).waitFor();
    await go(pendingPage, 'acquisto/C2', '#order');
    await pendingPage.locator('[name=offer]').selectOption('combinata');
    const replacement = await (await accept(pendingPage)).json();
    assert.notEqual(replacement.id, first.id);
    assert.equal(replacement.cents, 4400);
    assert.equal(replacement.snapshot.terms, changed.terms);
    assert.equal((await api(pending, '/api/studio')).orders.length, 2);
  });
  await check('a confirmed prior receipt is reachable without an instruction to cancel', async () => {
    await go(student, 'acquisto/C2', '#order');
    await student.locator('[name=offer]').selectOption('combinata');
    assert.equal((await accept(student)).status(), 409);
    await student.getByText(/hai già un ordine confermato/i).first().waitFor();
    await student.getByRole('link', {name:'Consulta i tuoi ordini'}).click();
    assert.equal(await student.locator('.order .stamp').textContent(), 'confermato');
    assert.equal(await student.locator('.order [data-cancel]').count(), 0);
  });
  const shared = await browser.newContext();
  const secondAccount = await browser.newContext();
  const checkout = await pageFor(shared), switcher = await pageFor(shared);
  const accountA = credentials('scheda-a@example.invalid'), accountB = credentials('scheda-b@example.invalid');
  await api(shared, '/api/register', accountA);
  await api(secondAccount, '/api/register', accountB);
  await check('changing the selected offer clears consent and requires a new review', async () => {
    await go(checkout, 'acquisto/C2', '#order');
    const selector = checkout.locator('[name=offer]'), consent = checkout.locator('[name=accepted]');
    await selector.selectOption('incontri');
    await consent.check();
    await selector.selectOption('combinata');
    assert.equal(await consent.isChecked(), false);
    assert.equal(await consent.evaluate(input => input.validity.valueMissing), true);
    await checkout.locator('#order button.solid').click();
    assert.deepEqual((await api(shared, '/api/studio')).orders, []);
  });
  await check('an ordinary cross-tab login discards the consent shown to the previous account', async () => {
    await checkout.locator('[name=accepted]').check();
    await checkout.evaluate(() => { window.priorCheckout = true; });
    await go(switcher, 'accedi/entra/studio', '#auth');
    await switcher.getByLabel('Email', {exact:true}).fill(accountB.email);
    await switcher.getByLabel('Password', {exact:true}).fill(accountB.password);
    await switcher.locator('#auth button.solid').click();
    await switcher.waitForURL('**/#studio');
    await checkout.waitForFunction(() => !window.priorCheckout && !!document.querySelector('#order [name=accepted]'));
    assert.equal(await checkout.locator('[name=accepted]').isChecked(), false);
    assert.equal((await api(shared, '/api/state')).user.email, accountB.email);
    assert.deepEqual((await api(secondAccount, '/api/studio')).orders, []);
  });
  await check('a missed session signal blocks the mounted form under a different or renewed login', async () => {
    for (const active of [accountA, accountA]) {
      await go(checkout, 'acquisto/C2', '#order');
      await checkout.locator('[name=accepted]').check();
      await api(shared, '/api/login', active);
      assert.equal((await accept(checkout)).status(), 409);
      await checkout.getByText(/l’accesso è cambiato/i).first().waitFor();
      assert.deepEqual((await api(shared, '/api/studio')).orders, []);
    }
    assert.deepEqual((await api(secondAccount, '/api/studio')).orders, []);
  });
  await check('no browser JavaScript errors or injected handler',async()=>{
    assert.deepEqual(report.errors,[]);assert.equal(await page.evaluate(()=>globalThis.__commerceProbe),undefined);
  });
  report.orderEvidence={digital:{offer:digitalOrder.offer,cents:digitalOrder.cents,mode:digitalOrder.mode,snapshot:digitalOrder.snapshot},meetings:{offer:liveOrder.offer,cents:liveOrder.cents,mode:liveOrder.mode,snapshot:liveOrder.snapshot}};
  report.fingerprintsAfter=await fingerprints();
  await check('runtime stays unchanged during the consumer proof',async()=>assert.deepEqual(report.fingerprintsAfter,report.fingerprintsBefore));
  report.status=report.checks.some(c=>c.status==='FAIL')?'FAIL':'PASS';
} catch(error) {report.status='ERROR';report.failure=error.stack;}
finally {
  report.completedAt=new Date().toISOString();
  if(browser) await browser.close();
  if(service.exitCode===null && service.signalCode===null) {const ended=once(service,'exit');service.kill();await ended;}
  await fs.rm(storage,{recursive:true,force:true});
  await fs.writeFile(path.join(evidence,'commerce-promise-report.json'),JSON.stringify(report,null,2)+'\n');
  await fs.writeFile(path.join(evidence,'commerce-promise-server.log'),logs.join(''));
}
console.log(JSON.stringify({status:report.status,browser:report.browser,checks:report.checks,failure:report.failure,report:path.join(evidence,'commerce-promise-report.json')},null,2));
if(report.status!=='PASS') process.exitCode=1;
