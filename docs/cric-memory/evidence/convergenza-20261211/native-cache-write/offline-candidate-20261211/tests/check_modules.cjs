/* Real copied modules. Dependency bridges extract exact pure functions only. */
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const assert=require('node:assert/strict');
const {stripTypeScriptTypes}=require('node:module');
const acorn=require('internal/deps/acorn/acorn/dist/acorn');
const ROOT=path.resolve(__dirname,'..');
const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const read=p=>fs.readFileSync(path.join(ROOT,p),'utf8');
const put=(p,s)=>{fs.mkdirSync(path.dirname(path.join(ROOT,p)),{recursive:true});fs.writeFileSync(path.join(ROOT,p),s);};
const parse=s=>acorn.parse(s,{ecmaVersion:'latest',sourceType:'module'});
const norm=s=>JSON.stringify(parse(s),(k,v)=>['start','end','loc','raw'].includes(k)?undefined:v);
const evidence=[];
const test=async(name,fn)=>{await fn();evidence.push({name,passed:true});};

async function main(){
  put('package.json',JSON.stringify({name:'cache-write-offline-candidate',private:true,type:'module'}));
  const helperSource=read('baseline/adapter-utils/dist/server-utils.js');
  const helpers=parse(helperSource).body.filter(n=>n.type==='ExportNamedDeclaration'&&['asString','parseObject','parseJson'].includes(n.declaration?.id?.name)).map(n=>helperSource.slice(n.start,n.end)).join('\n');
  assert.equal(helpers.match(/export function/g).length,3);
  put('node_modules/@paperclipai/adapter-utils/package.json',JSON.stringify({type:'module',exports:{'./server-utils':'./server-utils.js'}}));
  put('node_modules/@paperclipai/adapter-utils/server-utils.js',helpers);
  put('node_modules/@paperclipai/shared/package.json',JSON.stringify({type:'module',exports:'./index.js'}));
  put('node_modules/@paperclipai/shared/index.js','export * from "../../../baseline/shared/dist/money.js";\n');
  const correspondences=[];
  for(const [ts,js] of [
    ['packages/adapters/codex-local/src/server/parse.ts','adapter-codex-local/dist/server/parse.js'],
    ['packages/adapter-utils/src/usage-checkpoint.ts','adapter-utils/dist/usage-checkpoint.js']]){
    const source=read('upstream/'+ts),dist=read('baseline/'+js);
    const compiled=stripTypeScriptTypes(source,{mode:'transform'});
    assert.ok(norm(compiled)===norm(dist),'official/installed AST mismatch '+ts);
    correspondences.push({ts,js,officialSHA256:sha(source),installedSHA256:sha(dist),normalizedAstSHA256:sha(norm(dist)),astEqual:true});
    if(!ts.endsWith('execute.ts')){
      const candidate=stripTypeScriptTypes(read('candidate-upstream/'+ts),{mode:'transform'});
      assert.ok(norm(candidate)===norm(read('candidate/'+js)),'candidate TS/dist AST mismatch');
      put('transformed/'+path.basename(js),candidate);
    }
  }
  put('evidence/source-correspondence.json',JSON.stringify({officialCommit:'89c6e38ad182962d6deb99f58580b822131316f2',officialTag:'v2026.1207.0',installedVersion:'2026.1207.0',method:'Node stripTypeScriptTypes transform + Acorn full-file AST equality, removing only start/end/loc/raw',node:process.version,fullMonorepoBuild:'NOT_RUN',correspondences,helperBridge:{functions:['asString','parseObject','parseJson'],sourceSHA256:sha(helperSource),extractedSHA256:sha(helpers)},pricingModule:'Unmodified installed dist with exact shared/money module'},null,2)+'\n');
  const base=await import(path.join(ROOT,'baseline/adapter-codex-local/dist/server/parse.js'));
  const candidate=await import(path.join(ROOT,'candidate/adapter-codex-local/dist/server/parse.js'));
  const sourceCandidate=await import(path.join(ROOT,'transformed/parse.js'));
  const baseFilter=await import(path.join(ROOT,'baseline/adapter-utils/dist/usage-checkpoint.js'));
  const filter=await import(path.join(ROOT,'candidate/adapter-utils/dist/usage-checkpoint.js'));
  const sourceFilter=await import(path.join(ROOT,'transformed/usage-checkpoint.js'));
  const {priceCodexReceipt}=await import(path.join(ROOT,'baseline/server/dist/services/codex-pricing.js'));
  const fixture=JSON.parse(read('fixtures/provider-usage-redacted.json'));
  const terminal=read('fixtures/replayed-terminal.json');
  const usage={input_tokens:100,cached_input_tokens:10,output_tokens:40,cache_write_tokens:20};
  const line=u=>JSON.stringify({type:'turn.completed',usage:u})+'\n';
  const receipt=p=>({usage:p.usageReported?p.usage:undefined,complete:p.usageComplete,usageBasis:'per_run',provider:'openai',biller:'openai',model:'gpt-6-luna',billingType:'api',costUsd:null,pricingContext:{serviceTier:'default'}});
  const execute=read('baseline/adapter-codex-local/dist/server/execute.js');
  // Extract the exact installed callback expression; do not reimplement it.
  const needle='const accountingLog = createUsageCheckpointLog(onLog, ctx.onUsage, ';
  const start=execute.indexOf(needle)+needle.length;
  const expression=acorn.parseExpressionAt(execute,start,{ecmaVersion:'latest'});
  const callbackBody=execute.slice(expression.start,expression.end);
  const callback=parser=>new Function('consumeAccounting','biller','billingType','model','pricingContext','return ('+callbackBody+');')(
    parser.createCodexJsonlParser(),'openai','api','gpt-6-luna',{serviceTier:'default'});
  const finalProperties=[];
  function walk(n){
    if(!n||typeof n!=='object')return;
    if(n.type==='ObjectExpression'&&n.properties?.some(p=>p.key?.name==='usageComplete')){
      const props=n.properties.filter(p=>['usage','usageComplete','costStatus','usageBasis','provider','biller','billingType','model','costUsd','pricingContext'].includes(p.key?.name));
      if(props.some(p=>execute.slice(p.start,p.end).includes('attempt.parsed.usageComplete')))finalProperties.push(props.map(p=>execute.slice(p.start,p.end)).join(','));
    }
    for(const v of Object.values(n))if(Array.isArray(v))v.forEach(walk);else if(v&&typeof v==='object')walk(v);
  }
  walk(parse(execute));assert.equal(finalProperties.length,3);
  const finals=finalProperties.map(body=>new Function('attempt','biller','billingType','model','return ({'+body+'});'));
  async function streamed(text,{parser=candidate,checkpoint=filter,chunks=[text],stderr=false,flushTwice=false}={}){
    const out=[],projected=[];
    const exact=callback(parser);
    const log=checkpoint.createUsageCheckpointLog(async()=>{},async v=>out.push(v),s=>{projected.push(s);return exact(s);});
    for(const chunk of chunks)await log(stderr?'stderr':'stdout',chunk);
    await log.flush();if(flushTwice)await log.flush();
    return {out,projected};
  }
  await test('Historical counters travel from real Python runner through filter/parser, without input double count',async()=>{
    const p=candidate.parseCodexJsonl(terminal);
    assert.deepEqual(p.usage,{inputTokens:7205,cachedInputTokens:0,outputTokens:2962,cacheWriteTokens:5962});
    assert.equal(p.usage.inputTokens-p.usage.cacheWriteTokens,fixture.expectedOrdinaryInputTokens);
    const {out}=await streamed(terminal);assert.deepEqual(out.at(-1).usage,p.usage);assert.equal(out.at(-1).complete,true);
  });
  await test('Existing installed filter/parser reproduce missing-write failure',async()=>{
    const {out}=await streamed(terminal,{parser:base,checkpoint:baseFilter});
    assert.equal(Object.hasOwn(out.at(-1).usage,'cacheWriteTokens'),false);
    assert.equal(priceCodexReceipt(out.at(-1)).costUsdExact,fixture.legacyRecordedCostUsdExact);
  });
  await test('Explicit zero remains present; omitted field remains absent',async()=>{
    const zero=candidate.parseCodexJsonl(line({...usage,cache_write_tokens:0}));assert.equal(zero.usage.cacheWriteTokens,0);
    const omitted={...usage};delete omitted.cache_write_tokens;
    assert.equal(Object.hasOwn(candidate.parseCodexJsonl(line(omitted)).usage,'cacheWriteTokens'),false);
  });
  await test('Limit is input minus cache reads, inclusive',async()=>{
    assert.equal(candidate.parseCodexJsonl(line({...usage,cache_write_tokens:90})).usageComplete,true);
    assert.equal(candidate.parseCodexJsonl(line({...usage,cache_write_tokens:91})).usageComplete,false);
  });
  await test('Unsafe, negative, fractional, null, boolean and string counters are rejected in final and stream',async()=>{
    for(const v of [-1,0.5,null,false,true,'20',Number.MAX_SAFE_INTEGER+1]){
      const text=line({...usage,cache_write_tokens:v});
      assert.equal(candidate.parseCodexJsonl(text).usageComplete,false,JSON.stringify(v));
      const {out}=await streamed(text);assert.equal(out.at(-1).complete,false);assert.equal(out.at(-1).costStatus,'unpriced');
      assert.equal(priceCodexReceipt(out.at(-1)).costUsdExact,undefined);
    }
  });
  await test('Infinity/NaN cannot become a valid JSON counter',async()=>{
    for(const raw of ['1e309','NaN','Infinity','-Infinity']){
      const text='{"type":"turn.completed","usage":{"input_tokens":100,"cached_input_tokens":10,"output_tokens":40,"cache_write_tokens":'+raw+'}}\n';
      const p=candidate.parseCodexJsonl(text);assert.equal(p.usageComplete,false);
      const {out}=await streamed(text);assert.equal(out.some(r=>r.complete),false);
    }
  });
  await test('Every byte boundary preserves projected accounting',async()=>{
    const expected=candidate.parseCodexJsonl(terminal).usage;
    for(let i=0;i<terminal.length;i++){
      const {out}=await streamed(terminal,{chunks:[terminal.slice(0,i),terminal.slice(i)]});assert.deepEqual(out.at(-1).usage,expected);
    }
  });
  await test('Unteriminated final line and repeated flush never double count',async()=>{
    const {out}=await streamed(terminal.trim(),{flushTwice:true});assert.equal(out.length,1);assert.equal(out[0].usage.cacheWriteTokens,5962);
  });
  await test('Repeated cumulative terminal snapshots are replaced, not summed',async()=>{
    const text=terminal+terminal;
    const {out}=await streamed(text,{chunks:[terminal,terminal],flushTwice:true});assert.equal(out.length,1);assert.equal(out[0].usage.cacheWriteTokens,5962);
  });
  await test('Later final snapshot omitting writes clears stale value',async()=>{
    const missing={...usage};delete missing.cache_write_tokens;
    const text=line(usage)+line(missing);
    const {out}=await streamed(text,{chunks:[line(usage),line(missing)]});
    assert.equal(Object.hasOwn(out.at(-1).usage,'cacheWriteTokens'),false);
    assert.deepEqual(out.at(-1).usage,candidate.parseCodexJsonl(text).usage);
    assert.equal(out.at(-1).complete,true);
  });
  await test('Invalid later snapshot is incomplete and does not inherit stale writes',async()=>{
    const text=line(usage)+line({...usage,cache_write_tokens:91});
    const {out}=await streamed(text,{chunks:[line(usage),line({...usage,cache_write_tokens:91})]});
    assert.equal(out.at(-1).complete,false);assert.equal(out.at(-1).costStatus,'unpriced');
    assert.equal(Object.hasOwn(out.at(-1).usage,'cacheWriteTokens'),false);
    assert.equal(priceCodexReceipt(out.at(-1)).costUsdExact,undefined);
  });
  await test('Stream callback and all three real final adapter accounting projections agree',async()=>{
    for(const text of [terminal,line({...usage,cache_write_tokens:91}),line(usage)+line({...usage,cache_write_tokens:null}),line(usage)+'{"type":"turn.started"}\n']){
      const p=candidate.parseCodexJsonl(text);const {out}=await streamed(text);
      for(const finish of finals){
        const f=finish({parsed:p,pricingContext:{serviceTier:'default'}},'openai','api','gpt-6-luna');
        assert.deepEqual(f.usage,out.at(-1).usage);assert.equal(f.usageComplete,out.at(-1).complete);assert.equal(f.costStatus,out.at(-1).costStatus);
      }
    }
  });
  await test('Legacy no-write totals, parser state and price are bit-identical',async()=>{
    const events=[{input_tokens:100,cached_input_tokens:10,output_tokens:40},{input_tokens:0,output_tokens:0},{input_tokens:100,cached_input_tokens:100,output_tokens:40},{input_tokens:-1,output_tokens:0},{input_tokens:100,cached_input_tokens:101,output_tokens:0}];
    for(const u of events){const text=line(u);const a=base.parseCodexJsonl(text),b=candidate.parseCodexJsonl(text);assert.equal(JSON.stringify(a),JSON.stringify(b));assert.equal(JSON.stringify(priceCodexReceipt(receipt(a))),JSON.stringify(priceCodexReceipt(receipt(b))));}
  });
  await test('Pricing engine/rate card unchanged; historical existing costs never repriced',async()=>{
    const {out}=await streamed(terminal);const r=out.at(-1);
    const priced=priceCodexReceipt(r);assert.equal(priced.costUsdExact,fixture.candidateRateCardEstimateUsdExact);
    assert.equal(priced.costStatus,'estimated');assert.equal(priced.pricingProvenance.version,'openai-standard-2026-09-30');
    for(const cost of [{costUsdExact:fixture.legacyRecordedCostUsdExact},{costUsd:0.0022015},{cacheAdjustedCostUsd:0.0022015}]){const existing={...r,...cost};assert.strictEqual(priceCodexReceipt(existing),existing);}
    put('evidence/pricing-observation.json',JSON.stringify({model:'gpt-6-luna',usage:r.usage,ordinaryInputTokens:1243,estimatedCostUsdExact:priced.costUsdExact,rateCardVersion:priced.pricingProvenance.version,existingCostUsdExact:fixture.legacyRecordedCostUsdExact,existingCostPreserved:true,invoiceObserved:false,ledgerMutation:false},null,2)+'\n');
  });
  await test('Projected accounting buffer excludes content and invalid-string contents',async()=>{
    const secret='SYNTHETIC_CONTENT_DO_NOT_RETAIN_'+ 'x'.repeat(10000);
    const text=JSON.stringify({type:'turn.completed',usage:{...usage,cache_write_tokens:secret},message:secret,output:[{text:secret}],instructions:secret})+'\n';
    const {out,projected}=await streamed(text,{chunks:[text.slice(0,350),text.slice(350)]});
    assert.equal(projected.join('').includes('SYNTHETIC_CONTENT_DO_NOT_RETAIN_'),false);
    assert.equal(out.at(-1).complete,false);assert.equal(JSON.parse(projected[0]).usage.cache_write_tokens,false);
  });
  await test('Stderr cannot introduce usage; preserved validation for safe maximum',async()=>{
    assert.equal((await streamed(terminal,{stderr:true})).out.length,0);
    const p=candidate.parseCodexJsonl(line({input_tokens:Number.MAX_SAFE_INTEGER,cached_input_tokens:0,output_tokens:0,cache_write_tokens:Number.MAX_SAFE_INTEGER}));
    assert.equal(p.usageComplete,true);
    assert.equal(candidate.parseCodexJsonl(line({input_tokens:Number.MAX_SAFE_INTEGER+1,output_tokens:0,cache_write_tokens:0})).usageComplete,false);
  });
  await test('Corresponding candidate TypeScript modules execute same counterproof',async()=>{
    for(const text of [terminal,line({...usage,cache_write_tokens:0}),line({...usage,cache_write_tokens:91})]){
      assert.deepEqual(sourceCandidate.parseCodexJsonl(text),candidate.parseCodexJsonl(text));
      const a=await streamed(text),b=await streamed(text,{parser:sourceCandidate,checkpoint:sourceFilter});
      const clean=r=>r.out.map(({attemptId,...x})=>x);assert.deepEqual(clean(a),clean(b));
    }
  });
  put('evidence/javascript-results.json',JSON.stringify({passed:true,tests:evidence.length,cases:evidence,networkCalls:0,nativeProcessesStarted:0,nativeDatabaseTests:'NOT_RUN',fullMonorepoBuild:'NOT_RUN',realModules:['createUsageCheckpointLog','createCodexJsonlParser','parseCodexJsonl','priceCodexReceipt','shared/money'],executeAccounting:'Exact installed stream callback and three final accounting property projections; full adapter execution NOT_RUN',bridgeSHA256:sha(helpers)},null,2)+'\n');
  console.log(JSON.stringify({passed:true,tests:evidence.length,sourceCorrespondences:correspondences.length,pricingEstimate:fixture.candidateRateCardEstimateUsdExact}));
}
main().catch(e=>{console.error(e.stack);process.exitCode=1;});
