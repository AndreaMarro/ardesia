import {writeFile} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
let raw=''; for await (const chunk of process.stdin) raw+=chunk;
const config=JSON.parse(raw);
const {chromium}=await import(pathToFileURL(config.playwright));
const browser=await chromium.launch({headless:true});
const observations=[];
try {
  for (const [label,path] of [['reader403','/manuale.html#'+config.c1],['directPDF403','/manuale/fisica-per-medicina.pdf']]) {
    const context=await browser.newContext({viewport:{width:390,height:844},locale:'it-IT'});
    await context.route('**/*',route=>new URL(route.request().url()).origin===config.base?route.continue():route.abort());
    const page=await context.newPage();
    const response=await page.goto(config.base+path);
    const link=page.getByRole('link',{name:'Accedi al tuo account',exact:true});
    await link.waitFor();
    const href=await link.getAttribute('href');
    await link.click();
    let visible=false;
    try {await page.locator('#auth input[name=email]').waitFor({state:'visible',timeout:5000});visible=true;} catch {}
    observations.push({label,sourcePath:path,sourceStatus:response.status(),clickedHref:href,
      finalPath:await page.evaluate(()=>location.pathname+location.hash),
      emailVisible:visible,passwordVisible:await page.locator('#auth input[name=password]').isVisible(),
      heading:await page.locator('h1').first().textContent(),
      copyInBrowser:(await page.locator('body').textContent()).includes('quaderno personale in questo browser')});
    await context.close();
  }
} finally {await browser.close();}
const result={observedAt:new Date().toISOString(),environment:'local composed backend with disposable SQLite; real anonymous browser clicks; no form submission',observations,
  status:observations.length===2&&observations.every(x=>x.emailVisible&&x.passwordVisible&&x.copyInBrowser)?'PASS':'FAIL'};
await writeFile(config.output+'/entrypoints-result.json',JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result));if(result.status!=='PASS')process.exitCode=1;
