const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path'), http = require('node:http'), crypto = require('node:crypto');
const {chromium} = require('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/deps/node_modules/playwright');
const root='/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211/mobile-journey-current/candidate-site';
const out=__dirname, key='cric-book-preview:v1', malformed='{"opened":true', sentinel='independent-review:unrelated';
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
const result={startedAt:new Date().toISOString(),sourceRuntimeSHA256:digest(fs.readFileSync(path.join(root,'assets/anteprima.js'))),scope:'One independent browser counterexample: malformed saved position and unrelated storage',errors:[],externalRequests:[]};
assert.equal(result.sourceRuntimeSHA256,'d9375b6c1c8a7297b3af3f419cdb4857716cfcf58a637264b5721b0ff28005bc');
const types={'.html':'text/html','.js':'text/javascript','.css':'text/css','.woff2':'font/woff2','.png':'image/png','.webp':'image/webp','.svg':'image/svg+xml'};
const server=http.createServer((req,res)=>{const u=new URL(req.url,'http://127.0.0.1');const pathname=u.pathname.endsWith('/')?u.pathname+'index.html':u.pathname;const p=path.resolve(root,'.'+pathname);if(!p.startsWith(root+'/')||!fs.existsSync(p)||!fs.statSync(p).isFile()){res.writeHead(404);res.end();return;}res.writeHead(200,{'Content-Type':types[path.extname(p)]||'application/octet-stream'});res.end(fs.readFileSync(p));});
(async()=>{let browser;try{
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));const origin='http://127.0.0.1:'+server.address().port;
 browser=await chromium.launch();result.browserVersion=browser.version();
 const context=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true,locale:'it-IT',reducedMotion:'reduce'});
 const page=await context.newPage();page.setDefaultTimeout(10000);page.on('pageerror',e=>result.errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith(origin+'/')&&!r.url().startsWith('data:'))result.externalRequests.push(r.url())});
 // Seed storage from this origin once; do not overwrite the close preference on reload.
 await page.goto(origin+'/prove/c2/');
 await page.evaluate(({key,malformed,sentinel})=>{sessionStorage.setItem(key,malformed);sessionStorage.setItem(sentinel,'keep-session');localStorage.setItem(sentinel,'keep-local');},{key,malformed,sentinel});
 await page.goto(origin+'/#libro');
 await page.waitForFunction(()=>document.querySelector('[data-book-viewer]').classList.contains('is-ready'));
 assert.equal(await page.locator('[data-book-open]').getAttribute('aria-expanded'),'false');
 result.firstLoad=await page.evaluate(({key,sentinel})=>({book:sessionStorage.getItem(key),otherSession:sessionStorage.getItem(sentinel),otherLocal:localStorage.getItem(sentinel)}),{key,sentinel});
 assert.deepEqual(result.firstLoad,{book:malformed,otherSession:'keep-session',otherLocal:'keep-local'});
 await page.getByRole('button',{name:'Apri il libro',exact:true}).click();
 await page.getByRole('button',{name:'Pagina successiva',exact:true}).click();
 assert.equal(await page.locator('[data-book-status]').innerText(),'Pagina 73 · 2 di 3');
 await page.getByRole('button',{name:'Torna alla copertina',exact:true}).click();
 await page.reload();await page.waitForFunction(()=>document.querySelector('[data-book-viewer]').classList.contains('is-ready'));
 assert.equal(await page.locator('[data-book-open]').getAttribute('aria-expanded'),'false');
 result.afterClose=await page.evaluate(({key,sentinel})=>({book:JSON.parse(sessionStorage.getItem(key)),otherSession:sessionStorage.getItem(sentinel),otherLocal:localStorage.getItem(sentinel)}),{key,sentinel});
 assert.deepEqual(result.afterClose,{book:{opened:false,index:1},otherSession:'keep-session',otherLocal:'keep-local'});
 assert.deepEqual(result.errors,[]);assert.deepEqual(result.externalRequests,[]);
 result.status='PASS';await context.close();
}catch(error){result.status='FAIL';result.error=String(error.stack||error);}
finally{result.finishedAt=new Date().toISOString();if(browser)await browser.close();await new Promise(r=>server.close(r));fs.writeFileSync(path.join(out,'counterexample-report.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));process.exitCode=result.status==='PASS'?0:1;}})();
