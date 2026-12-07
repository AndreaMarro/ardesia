const assert = require('node:assert/strict');
const {spawn,spawnSync} = require('node:child_process');
const {once} = require('node:events');
const fs = require('node:fs');
const {tmpdir} = require('node:os');
const {join} = require('node:path');
const {chromium} = require('playwright');
const pass='clone-c5-do-not-use-outside-this-fixture';
const target=[['materiale/C5-L10/C5','Costruire l’immagine di una lente sottile'],['lab/LAB-C5/C5','Il banco ottico']];
(async()=>{
 const temp=fs.mkdtempSync(join(tmpdir(),'cold-c5-'));
 const env={...process.env,ASTRA_DATA:temp,ASTRA_HOSTED:'0',PYTHONDONTWRITEBYTECODE:'1'};
 const server=spawn('python3',['-uc','from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()'],{env,stdio:['ignore','pipe','inherit']});
 let browser;
 try {
  const [port]=await Promise.race([once(server.stdout,'data'),once(server,'exit').then(c=>{throw Error('server exit: '+c)})]);
  const base='http://127.0.0.1:'+String(port).trim();
  browser=await chromium.launch({executablePath:process.env.ASTRA_CHROME,args:['--disable-dev-shm-usage']});
  const email=role=>role.toLowerCase()+'@example.test';
  for(const role of ['C5','C6','C4']){
   const prep=await browser.newContext();
   const a=await prep.request.post(base+'/api/register',{headers:{'X-Astra-Request':'1'},data:{email:email(role),password:pass}});
   assert.equal(a.status(),200);
   const v=await prep.request.get(base+'/api/state');
   const add=spawnSync('python3',['-c','import sys; from server.store import connect; db=connect(); db.execute("INSERT INTO access VALUES(?, ?, ?)",(sys.argv[1],sys.argv[2],"verifica")); db.commit()',(await v.json()).user.id,role],{env,encoding:'utf8'});
   assert.equal(add.status,0,add.stderr);
   await prep.close();
  }
  const done=[];
  for(const [[path,label],role,width,patched] of [ [target[0],'C5',390,false],...target.flatMap(t=>[['C5',320],['C6',390],['C4',390]].map(([r,w])=>[t,r,w,true])) ]){
   const ctx=await browser.newContext({viewport:{width,height:820},locale:'it-IT'});
   if(patched)await ctx.route('**/multidiscipline/js/app.js*', async route=>{
    const response=await route.fetch();
    const served=await response.text();
    const revised=fs.readFileSync(join(__dirname,'cold-entry-block.txt'),'utf8');
    const original=fs.readFileSync(join(process.cwd(),'static/js/app.js'),'utf8');
    const block=source=>source.slice(source.indexOf('  } catch (e) {\n',source.indexOf("else if (page === 'edizioni')")),source.indexOf("    on('#retry'"));
    assert.equal(served.split(block(original)).length,2,'patch matches exactly one composed access block');
    await route.fulfill({response,body:served.replace(block(original),revised),contentType:'text/javascript'});
   });
   const page=await ctx.newPage();page.setDefaultTimeout(7500);
   page.on('request',req=>{if(req.url().includes('app.js')) console.error('app',req.url());}); console.error('trial',path,role,patched);
   await page.goto(base+'/#'+path);
   const login=page.locator('main').getByRole('link',{name:patched?'Accedi e torna al materiale':'Il mio studio',exact:true});
   const expected=patched?'#accedi/entra/'+path:'#studio';
   await login.waitFor().catch(async e=>{console.error('UI',await page.locator('main').innerText());throw e;});assert.equal(await login.getAttribute('href'),expected);
   await login.click();
   await page.locator('#auth input[name=email]').fill(email(role));
   await page.locator('#auth input[name=password]').fill(pass);
   await page.locator('#auth').getByRole('button',{name:'Accedi',exact:true}).click();
   function heading(name){return page.locator('main').getByRole('heading',{name,exact:true}).first();}
   if(!patched){ await page.waitForURL('**/#studio');await heading('Il mio studio').waitFor();}
   else {
    await page.waitForURL('**/#'+path);
    if(role==='C4'){
     await heading('Accesso al materiale').waitFor();
     assert.equal(await heading(label).count(),0);
     assert.equal(await page.locator('main').getByRole('link',{name:'Accedi e torna al materiale',exact:true}).count(),0);
    }else{
     await heading(label).waitFor();
     await page.reload();await heading(label).waitFor();
     await page.goBack();
     await page.waitForURL('**/'+expected);
     await page.goForward();
     await page.waitForURL('**/#'+path);await heading(label).waitFor();
    }
   }
   done.push({path,role,width,patched,final:new URL(page.url()).hash});await ctx.close();
  }
  console.log(JSON.stringify({version:browser.version(),done}));
 }finally{if(browser)await browser.close();server.kill();await once(server,'exit');fs.rmSync(temp,{recursive:true,force:true});}
})().catch(e=>{console.error(e);process.exitCode=1;});
