const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const os = require('node:os');
const {createRequire} = require('node:module');
const {spawn} = require('node:child_process');
const {createInterface} = require('node:readline');
const root = '/workspace/scratch/224aa555e908/ardesia/officina-di-fisica';
const out = '/workspace/scratch/224aa555e908/research/daiana-checks';
const {chromium} = createRequire(path.join(root,'package.json'))('playwright');
(async()=>{
  const data = await fs.mkdtemp(path.join(os.tmpdir(),'cric-r12-fixes-'));
  const server = spawn('python3',['tools/revision_preview.py','--port','0','--data-dir',data],{cwd:root,env:{...process.env,PYTHONDONTWRITEBYTECODE:'1'},stdio:['ignore','pipe','inherit']});
  let browser; const report={date:new Date().toISOString(),scope:'Local isolated R1.2 candidate, synthetic observations only; no human acceptance',checks:[],errors:[]};
  try{
    const reader=createInterface({input:server.stdout});
    const origin=await new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>reject(new Error('Server timeout')),30000);
      reader.on('line',line=>{const match=line.match(/http:\/\/127\.0\.0\.1:\d+/);if(match){clearTimeout(timer);resolve(match[0]);}});
      server.once('error',reject);server.once('exit',code=>reject(new Error(`Server exited ${code}`)));
    });
    report.origin=origin;
    browser=await chromium.launch({executablePath:process.env.ASTRA_CHROME,args:['--no-sandbox']});
    const context=await browser.newContext({viewport:{width:1440,height:1000},reducedMotion:'reduce'});
    const page=await context.newPage();page.setDefaultTimeout(15000);
    page.on('pageerror',error=>report.errors.push(error.message));
    await page.goto(origin+'/revisione/index.html?vista=affiancata');
    await page.locator('#start-demo').click();
    await page.locator('#reading-layout').waitFor({state:'visible'});
    await page.evaluate(()=>document.fonts.ready);
    // At the hands-on control, the companion must use the live slider value.
    await page.locator('[data-density="800"]').click();
    await page.locator('#density').evaluate(el=>scrollTo(0,scrollY+el.getBoundingClientRect().top-190));
    await page.waitForFunction(()=>document.querySelector('#companion-label').textContent==='Cambia la densità');
    assert.match(await page.locator('#companion-values').innerText(),/360/);
    assert.match(await page.locator('#companion-values').innerText(),/90/);
    // The following fixed numerical argument uses 900 kg/m³, independently of the slider.
    await page.locator('[data-companion-calculation]').evaluate(el=>scrollTo(0,scrollY+el.getBoundingClientRect().top-190));
    await page.waitForFunction(()=>document.querySelector('#companion-label').textContent==='Il calcolo a 900 kg/m³');
    assert.match(await page.locator('#companion-values').innerText(),/405/);
    assert.match(await page.locator('#companion-values').innerText(),/45/);
    assert.equal(await page.locator('#density').inputValue(),'800');
    await page.screenshot({path:out+'/r12-fixed-calculation.png'});
    await page.locator('#density').evaluate(el=>scrollTo(0,scrollY+el.getBoundingClientRect().top-190));
    await page.waitForFunction(()=>document.querySelector('#companion-label').textContent==='Cambia la densità');
    assert.match(await page.locator('#companion-values').innerText(),/360/);
    report.checks.push('B: companion follows the fixed 900 kg/m³ calculation (405/45 cm³), then returns to the unchanged live 800 slider (360/90 cm³)');
    // An optional branch has separate assumptions and must not show the main figure.
    const summary=page.locator('summary').filter({hasText:'Stesso blocco, liquido meno denso'});
    await summary.click();
    await summary.evaluate(el=>scrollTo(0,scrollY+el.getBoundingClientRect().top-150));
    await page.waitForFunction(()=>document.querySelector('#companion-canvas').closest('figure').hidden);
    assert.equal(await page.locator('#companion-values').isVisible(),false);
    report.checks.push('B: opening the different-liquid optional branch hides unrelated main-case figure and values');
    await page.locator('#personal-note').fill('Prima traccia sintetica: soluzione non aperta.');
    await page.locator('#save-note').click();
    await page.locator('#reopen-saved').waitFor({state:'visible'});
    await page.locator('#solution-button').click();
    assert.equal(await page.locator('#solution').isVisible(),true);
    assert.equal(await page.locator('#solution-button').innerText(),'Soluzione aperta');
    await page.locator('#personal-note').fill('Seconda traccia sintetica: soluzione aperta.');
    await page.locator('#save-note').click();
    await page.waitForFunction(()=>document.querySelector('#save-state').textContent==='Conservato nel quaderno di questa copia di CRIC.');
    await page.locator('#open-notebook').click();
    const first=page.locator('.notebook-entry').filter({hasText:'Prima traccia sintetica: soluzione non aperta.'});
    await first.getByRole('button',{name:'Riprendi da qui'}).click();
    await page.waitForFunction(()=>document.querySelector('#personal-note').value==='Prima traccia sintetica: soluzione non aperta.');
    assert.equal(await page.locator('#solution').isVisible(),false);
    assert.equal(await page.locator('#solution-button').innerText(),'Leggi la soluzione');
    report.checks.push('Core reopen restores a trace without solution after another trace with solution: hidden solution and button label agree');
    assert.deepEqual(report.errors,[]);
    report.result='PASS';
  }catch(error){report.result='FAIL';report.failure=error.stack;throw error;}
  finally{await fs.writeFile(out+'/r12-fixes-report.json',JSON.stringify(report,null,2));if(browser)await browser.close();server.kill('SIGTERM');await fs.rm(data,{recursive:true,force:true});console.log(JSON.stringify(report,null,2));}
})();
