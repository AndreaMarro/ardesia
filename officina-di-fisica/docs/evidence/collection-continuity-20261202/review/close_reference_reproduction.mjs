// Exact program executed from stdin before removal of the optional close button.
// Run from ardesia-cric/officina-di-fisica with:
// node --input-type=module < /workspace/scratch/4b0b9a73354c/review/reviewer/close_reference_reproduction.mjs
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import fs from 'node:fs/promises';
import {chromium} from 'playwright';
const data = await fs.mkdtemp('/tmp/cric-review-context-');
const service = spawn('python3',['-uc','from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()'],{env:{...process.env,ASTRA_DATA:data,ASTRA_HOSTED:'0',PYTHONDONTWRITEBYTECODE:'1'},stdio:['ignore','pipe','ignore']});
let browser;
try {
 const [port] = await once(service.stdout,'data');
 const url = 'http://127.0.0.1:'+String(port).trim();
 browser = await chromium.launch({executablePath:'/tmp/chromium',args:['--enable-unsafe-swiftshader']});
 const context = await browser.newContext({viewport:{width:1280,height:900},reducedMotion:'reduce'});
 await context.request.post(url+'/api/demo',{headers:{'X-Astra-Request':'1'},data:{}});
 const spec = await (await context.request.get(url+'/api/v1/resource-cases/spec/LAB3D-04')).json();
 const token = Buffer.from(JSON.stringify(spec.initialCase)).toString('base64url');
 const page = await context.newPage(); page.setDefaultTimeout(20000);
 await page.goto(url+'/#materiale/C2-Q071/C2?caso='+token);
 await page.getByRole('button',{name:'Inizia il quesito',exact:true}).click();
 await page.locator('#response').waitFor();
 const setDraft = async () => {
   const first = page.locator('#response [name=value]').first();
   if (await first.getAttribute('type') === 'radio') await first.check(); else await first.fill('12345');
   return page.locator('#response').evaluate(form => new FormData(form).get('value'));
 };
 const readDraft = () => page.locator('#response').evaluate(form => new FormData(form).get('value'));
 const visitBench = async () => {
   await page.locator('a[href^="#banco/LAB3D-04/"]').first().click();
   await page.locator('[data-bench="LAB3D-04"]').waitFor();
   await page.getByRole('link',{name:'Torna all’attività',exact:true}).click();
   await page.locator('#response').waitFor();
 };
 const before = await setDraft();
 await visitBench();
 const control = await readDraft();
 await setDraft();
 await page.getByRole('button',{name:'Chiudi riferimento',exact:true}).click();
 const metadata = await page.evaluate(() => ({urlHasContext:location.hash.includes('?caso='),datasetHasContext:document.querySelector('.question-shell').dataset.route.includes('?caso='),bankOriginHasContext:decodeURIComponent(document.querySelector('a[href^="#banco/LAB3D-04/"]').hash).includes('?caso=')}));
 await visitBench();
 const afterClose = await readDraft();
 console.log(JSON.stringify({before,control,metadata,afterClose,controlPreserved:control===before,closePreserved:afterClose===before}));
} finally { await browser?.close(); service.kill('SIGTERM'); await once(service,'exit').catch(()=>{}); await fs.rm(data,{recursive:true,force:true}); }
