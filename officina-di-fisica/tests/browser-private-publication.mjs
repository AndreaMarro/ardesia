// Preserve the original published curriculum checks on explicitly authorized,
// synthetic local accounts. No hosted account is provisioned or granted access.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {spawn,execFileSync} from 'node:child_process';
import {mkdtemp,mkdir,writeFile,rm,readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {once} from 'node:events';
import net from 'node:net';
import {grantTestAccess} from './grant-test-access.mjs';
import {publishedPrivateJourney} from './published-private-journey.mjs';
import {publicAccessJourney,publicBoundaryPolicy} from './public-access-journey.mjs';

const require=createRequire(import.meta.url);
const modulePath=process.env.CRIC_PLAYWRIGHT_MODULE || (process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES && path.join(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES,'playwright'));
const dependency=name=>{try{return require(name);}catch(error){if(!modulePath)throw error;return require(path.join(path.dirname(modulePath),name));}};
const playwright=dependency('playwright'),{PNG}=dependency('pngjs');
const name=process.argv[2]||'chromium',requireGL=process.argv.includes('--webgl'),flat=process.argv.includes('--senza-webgl');
assert.ok(['chromium','webkit'].includes(name));
assert.ok(!requireGL||name==='chromium');
const appRoot=fileURLToPath(new URL('../',import.meta.url));
const scratch=await mkdtemp(path.join(tmpdir(),'cric-authorized-publication-')),data=path.join(scratch,'data');
const output=process.env.ASTRA_EVIDENCE||path.join(scratch,'evidence');await mkdir(output,{recursive:true});
const commit=execFileSync('git',['rev-parse','HEAD'],{cwd:appRoot,encoding:'utf8'}).trim();
const sources={};
for(const file of ['browser-private-publication.mjs','published-private-journey.mjs','public-access-journey.mjs','grant-test-access.mjs'])
  sources[file]=createHash('sha256').update(await readFile(new URL(file,import.meta.url))).digest('hex');
const socket=net.createServer();socket.listen(0,'127.0.0.1');await once(socket,'listening');
const port=socket.address().port;socket.close();await once(socket,'close');
const base='http://127.0.0.1:'+port;
const app=spawn(process.env.PYTHON||'python3',['app.py','serve','--port',String(port)],{
  cwd:appRoot,env:{...process.env,ASTRA_DATA:data,ASTRA_HOSTED:'0',PYTHONDONTWRITEBYTECODE:'1'},stdio:['ignore','pipe','pipe']});
const stderr=[],errors=[];app.stderr.on('data',chunk=>stderr.push(chunk.toString()));
const evidence={recordedAt:new Date().toISOString(),commit,testSourcesSHA256:sources,engine:name,synthetic:true,
  hostedRequests:0,providerRequests:0,scope:'STRICT_PUBLIC_BOUNDARY_THEN_AUTHORIZED_LOCAL_CURRICULUM',status:'FAIL'};
let browser,page,context;
try{
  await Promise.race([once(app.stdout,'data'),new Promise((_,reject)=>setTimeout(()=>reject(Error('Local startup failed: '+stderr.join(''))),15000))]);
  const options={};
  if(name==='chromium')Object.assign(options,process.env.ASTRA_CHROME?{executablePath:process.env.ASTRA_CHROME}:{channel:'chrome'});
  if(requireGL)options.args=['--enable-unsafe-swiftshader'];
  browser=await playwright[name].launch(options);
  context=await browser.newContext({viewport:{width:1440,height:960},locale:'it-IT',reducedMotion:'reduce'});
  if(flat)await context.addInitScript(()=>{const original=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(type,...args){return type.includes('webgl')?null:original.call(this,type,...args);};});
  page=await context.newPage();page.setDefaultTimeout(25000);page.on('pageerror',error=>errors.push(error.message));
  const capture=async state=>{
    await page.screenshot({path:path.join(output,name+'-'+state+'.png'),animations:'disabled'});
    const excess=await page.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);
    assert.ok(excess<=1,'Scorrimento laterale di '+excess+' px');
  };
  evidence.publicContract=await publicAccessJourney({context,page,base,capture,
    ...publicBoundaryPolicy({mode:'local_candidate',release:commit})});
  await grantTestAccess(context.request,base,data,['C6']);
  evidence.authorizedCurriculum=await publishedPrivateJourney({context,page,base,capture,PNG,requireGL,flat,errors});
  assert.deepEqual(errors,[]);
  Object.assign(evidence,{status:'PASS',browser:browser.version(),pageErrors:errors});
  console.log(JSON.stringify(evidence));
}catch(error){
  evidence.error=String(error);evidence.pageErrors=errors;
  await page?.screenshot({path:path.join(output,name+'-failure.png'),fullPage:true}).catch(()=>{});
  throw error;
}finally{
  evidence.recordedAt=new Date().toISOString();await writeFile(path.join(output,name+'-receipt.json'),JSON.stringify(evidence,null,2)+'\n');
  await context?.request.post(base+'/api/logout',{headers:{'X-Astra-Request':'1'},data:{}}).catch(()=>{});
  await browser?.close();app.kill('SIGTERM');await rm(data,{recursive:true,force:true});
  console.log('Evidence directory:',output);
}
