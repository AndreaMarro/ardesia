/* Usage: PLAYWRIGHT_PATH=/path/to/playwright node check_journey.cjs candidate-site new-evidence-dir */
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const crypto = require('node:crypto');
const {chromium, webkit, devices} = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const site = path.resolve(process.argv[2]), out = path.resolve(process.argv[3]);
const target = 'https://quaderni-ardesia-cric.vercel.app/studente.html#quaderno/esempio';
const expected = JSON.parse(fs.readFileSync(path.join(__dirname, 'manifest.json')));
const sha = file => crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
for (const [name, hash] of Object.entries(expected.files))
  if (sha(path.join(site, name)) !== hash) throw new Error('Candidate bytes differ: ' + name);
fs.mkdirSync(out);
const mime = {'.html':'text/html; charset=utf-8', '.css':'text/css', '.js':'text/javascript',
  '.svg':'image/svg+xml', '.png':'image/png', '.webp':'image/webp', '.woff2':'font/woff2',
  '.pdf':'application/pdf', '.txt':'text/plain'};
const server = http.createServer((request, response) => {
  if (!['GET','HEAD'].includes(request.method)) { response.writeHead(405); return response.end(); }
  const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
  let file = path.resolve(site, '.' + pathname);
  if (!file.startsWith(site + path.sep) && file !== site) { response.writeHead(403); return response.end(); }
  if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
  if (!fs.existsSync(file)) { response.writeHead(404); return response.end(); }
  response.writeHead(200, {'content-type':mime[path.extname(file)] || 'application/octet-stream'});
  if (request.method === 'HEAD') return response.end();
  fs.createReadStream(file).pipe(response);
});
const report = {startedAt:new Date().toISOString(), timezone:'Europe/Rome',
  scope:'Local candidate to existing live synthetic diary; isolated anonymous contexts; no credentials or attempts',
  candidateManifestSHA256:sha(path.join(__dirname,'manifest.json')), target,
  isPhysicalDevice:false, results:[]};
(async () => {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const origin = 'http://127.0.0.1:' + server.address().port;
  report.localOrigin = origin;
  for (const profile of [
    {name:'desktop-chromium', engine:chromium, options:{viewport:{width:1280,height:900}}},
    {name:'mobile-webkit', engine:webkit, options:{...devices['iPhone 13'], viewport:{width:390,height:844}}}
  ]) {
    const result = {name:profile.name, steps:[], requests:[], blocked:[], pageErrors:[], consoleErrors:[]};
    report.results.push(result);
    let browser;
    try {
      browser = await profile.engine.launch({headless:true});
      const context = await browser.newContext({...profile.options, locale:'it-IT',
        timezoneId:'Europe/Rome', reducedMotion:'reduce'});
      await context.route('**/*', async route => {
        const request = route.request(), url = new URL(request.url()), method = request.method();
        if (!['GET','HEAD'].includes(method) ||
            ![origin, 'https://quaderni-ardesia-cric.vercel.app'].includes(url.origin)) {
          result.blocked.push({method, url:request.url()});
          return route.abort('blockedbyclient');
        }
        result.requests.push({method, url:request.url()});
        return route.continue();
      });
      const page = await context.newPage();
      page.on('pageerror', error => result.pageErrors.push(error.message));
      page.on('console', message => {if (message.type() === 'error') result.consoleErrors.push(message.text());});
      for (const entry of [
        {name:'home', route:'/#diario', section:'#diario'},
        {name:'diary', route:'/diario/', section:'.diary-hero'}
      ]) {
        const response = await page.goto(origin + entry.route, {waitUntil:'domcontentloaded'});
        if (response.status() !== 200) throw new Error('Local entry HTTP ' + response.status());
        const link = page.locator('a[data-diary-entry]');
        if (await link.count() !== 1 || await link.getAttribute('href') !== target)
          throw new Error('Entry link differs');
        await link.scrollIntoViewIfNeeded();
        await page.evaluate(() => document.fonts.ready);
        await page.locator(entry.section + ' img').evaluateAll(images => Promise.all(
          images.map(image => image.decode().catch(() => undefined))));
        const screenshot = profile.name + '-' + entry.name + '-entry.png';
        await page.locator(entry.section).screenshot({path:path.join(out,screenshot), animations:'disabled'});
        const step = {entry:entry.name, at:new Date().toISOString(), from:page.url(),
          linkLabel:await link.innerText(), description:await page.locator('#diary-interactive-note').innerText(),
          screenshot, localOverflow:await page.evaluate(() => document.documentElement.scrollWidth > innerWidth)};
        result.steps.push(step);
        await link.click();
        await page.waitForURL(target);
        await page.getByRole('heading',{name:'Diario di studio',exact:true}).waitFor();
        await page.getByRole('navigation',{name:'Freccia del tempo'}).waitFor();
        step.destination = page.url();
        step.publicSyntheticLabel = await page.locator('.student-kicker').first().innerText();
        step.dateBefore = await page.locator('.jb select').nth(1).inputValue();
        step.bookOverflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth);
        if (entry.name === 'home') {
          await page.getByRole('button',{name:'Giorno successivo',exact:true}).click();
          step.dateAfter = await page.locator('.jb select').nth(1).inputValue();
          if (step.dateAfter === step.dateBefore) throw new Error('The time arrow did not change the date');
        }
        await page.goBack({waitUntil:'domcontentloaded'});
        await page.locator('a[data-diary-entry]').waitFor();
        step.backTo = page.url();
        if (step.backTo !== step.from) throw new Error('Back did not return to the entry');
        if (step.localOverflow || step.bookOverflow) throw new Error('Document overflow');
      }
      if (result.blocked.length || result.pageErrors.length || result.consoleErrors.length)
        throw new Error('Unexpected request or browser error');
      result.cookiesCount = (await context.cookies()).length;
      result.status = 'PASS';
      await context.close();
    } catch (error) {
      result.status = 'FAIL';
      result.error = String(error.stack || error);
    } finally {
      if (browser) await browser.close();
      result.finishedAt = new Date().toISOString();
      fs.writeFileSync(path.join(out,'report.json'), JSON.stringify(report,null,2)+'\n');
    }
  }
  report.finishedAt = new Date().toISOString();
  report.status = report.results.every(result => result.status === 'PASS') ? 'PASS' : 'FAIL';
  fs.writeFileSync(path.join(out,'report.json'), JSON.stringify(report,null,2)+'\n');
  const files = fs.readdirSync(out).map(name => ({name, bytes:fs.statSync(path.join(out,name)).size,
    sha256:sha(path.join(out,name))}));
  fs.writeFileSync(path.join(out,'manifest.json'),JSON.stringify({createdAt:report.finishedAt,files},null,2)+'\n');
  console.log(JSON.stringify({status:report.status,out,results:report.results.map(result => ({
    name:result.name,status:result.status,error:result.error,blocked:result.blocked,
    pageErrors:result.pageErrors,consoleErrors:result.consoleErrors,steps:result.steps
  }))},null,2));
  await new Promise(resolve => server.close(resolve));
  if (report.status !== 'PASS') process.exitCode = 1;
})().catch(error => {console.error(error); server.close(); process.exitCode = 1;});
