const assert = require('node:assert/strict');
const {spawn, spawnSync} = require('node:child_process');
const {once} = require('node:events');
const {mkdtempSync, rmSync} = require('node:fs');
const {tmpdir} = require('node:os');
const {join} = require('node:path');
const {chromium} = require('playwright');

(async () => {
  const temp=mkdtempSync(join(tmpdir(),'cric-c5-loopback-'));
  const env={...process.env,ASTRA_DATA:temp,ASTRA_HOSTED:'0',PYTHONDONTWRITEBYTECODE:'1'};
  const server=spawn('python3',['-uc','from server.store import initialize; from multidiscipline.web import Handler; from http.server import ThreadingHTTPServer; initialize(); s=ThreadingHTTPServer(("127.0.0.1",0),Handler); print(s.server_port,flush=True); s.serve_forever()'],{env,stdio:['ignore','pipe','inherit']});
  let browser;
  try {
    const [port]=await Promise.race([once(server.stdout,'data'),once(server,'exit').then(c=>{throw Error('server exit: '+c)})]);
    const base='http://127.0.0.1:'+String(port).trim();
    browser=await chromium.launch({executablePath:process.env.ASTRA_CHROME,args:['--disable-dev-shm-usage']});
    const rows=[];
    for (const width of [320,390]) {
      const c=await browser.newContext({viewport:{width,height:820},locale:'it-IT'});
      const reg=await c.request.post(base+'/api/register',{headers:{'X-Astra-Request':'1'},data:{email:'c5-'+width+'@example.test',password:'synthetic-local-test-20261206'}});
      assert.equal(reg.status(),200);
      const state=await c.request.get(base+'/api/state');
      const uid=(await state.json()).user.id;
      const grant=spawnSync('python3',['-c','import sys; from server.store import connect; db=connect(); db.execute("INSERT INTO access VALUES(?, ?, ?)",(sys.argv[1],"C5","verifica")); db.commit()',uid],{env,encoding:'utf8'});
      assert.equal(grant.status,0,grant.stderr);
      const p=await c.newPage(); p.setDefaultTimeout(7500);
      for (const [hash,h] of [['#materiale/C5-L10/C5','Costruire l’immagine di una lente sottile'],['#lab/LAB-C5/C5','Il banco ottico']]) {
        await p.goto(base+'/'+hash);
        await p.getByRole('heading',{name:h,exact:true}).first().waitFor();
        assert.equal(new URL(p.url()).hash,hash);
        const sizes=await p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth]);
        rows.push({width,hash,rendered:h,horizontalOverflow:sizes[1]>sizes[0]});
      }
      await c.close();
    }
    console.log(JSON.stringify({chromium:browser.version(),destinations:rows}));
  } finally {if(browser)await browser.close();server.kill();await once(server,'exit');rmSync(temp,{recursive:true,force:true});}
})().catch(e=>{console.error(e);process.exitCode=1;});
