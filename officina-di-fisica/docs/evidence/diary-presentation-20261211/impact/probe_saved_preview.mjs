// Reproduce the native reuse decision from exact Git objects, without rendering.
import assert from 'node:assert/strict';
import {readFile,writeFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';

const [repository, sourceCommit, baseFile, candidateFile, outputFile] = process.argv.slice(2);
assert.match(sourceCommit,/^[a-f0-9]{40}$/);
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const git = name => execFileSync('git',['-c','gc.auto=0','-C',repository,'show',sourceCommit+':officina-di-fisica/'+name]);
const base = JSON.parse(await readFile(baseFile)), candidate = JSON.parse(await readFile(candidateFile));
const archive = 'editorial/reviews/runtime'+base.sha256.slice(0,12)+'-terminal-evidence';
const indexBytes = git(archive+'/index.json'), index = JSON.parse(indexBytes);
assert.equal(index.runtimeSha256,base.sha256);
assert.equal(index.savedBatches,219);
const batch = 'accelerated-final-speed-014';
const row = index.entries.find(entry=>entry.batch===batch);
assert.ok(row);
const [reportBytes,markerBytes,packageBytes] = [git(row.reportPath),git(row.terminalMarkerPath),git('editorial/batches/'+batch+'.json')];
assert.equal(sha(reportBytes),row.reportSha256);
assert.equal(sha(markerBytes),row.terminalMarkerSha256);
const marker = JSON.parse(markerBytes), pkg = JSON.parse(packageBytes);
const helperBytes = git('tests/corpus/browser-batches-resume.mjs');
assert.equal(sha(helperBytes),marker.helperSha256);
const inputs = {batch,packageFileSha256:sha(packageBytes),helperSha256:sha(helperBytes),
  runnerSha256:sha(git('tests/corpus/browser-batches.mjs')),
  protocolSha256:sha(git('tests/corpus/browser-drafts.mjs'))};
assert.equal(inputs.packageFileSha256,marker.packageFileSha256);
const {validateCompletion} = await import('data:text/javascript;base64,'+helperBytes.toString('base64'));
validateCompletion(marker,reportBytes,pkg,{...inputs,runtimeFingerprint:base});
const rejections=[];
for(const [label,value] of [['unaltered marker',marker],['marker relabeled alone',{...marker,runtimeSha256:candidate.sha256}]]) {
  let error;
  try {validateCompletion(value,reportBytes,pkg,{...inputs,runtimeFingerprint:candidate});}
  catch(caught) {error=caught;}
  assert.equal(error?.code,'ERR_ASSERTION');
  rejections.push({case:label,rejected:true,code:error.code,operator:error.operator});
}
const ledgerBytes=git('editorial/acceptance/withdrawals-v1.json');
const closures=JSON.parse(ledgerBytes).withdrawals.filter(row=>row.closure).map(row=>({
  recordId:row.recordId,batchId:row.batchId,runtimeSha256:row.closure.runtimeSha256,
  candidateRuntimeMatches:row.closure.runtimeSha256===candidate.sha256}));
assert.equal(closures.length,6);
assert.ok(closures.every(row=>row.runtimeSha256===base.sha256&&!row.candidateRuntimeMatches));
const result={observedAt:new Date().toISOString(),sourceCommit,baseRuntime:base.sha256,candidateRuntime:candidate.sha256,
  originalHelperSHA256:sha(helperBytes),archiveIndexSHA256:sha(indexBytes),savedBatches:index.savedBatches,
  testedBatch:batch,packageSHA256:sha(packageBytes),reportSHA256:sha(reportBytes),terminalMarkerSHA256:sha(markerBytes),
  baseAccepted:true,candidateRejected:rejections,closureLedgerSHA256:sha(ledgerBytes),closures,
  browserProcessesStarted:0,providerRequests:0,savedEvidenceChanged:false,
  limitation:'One authentic terminal observation exercised the unmodified native validator; archive and six closure pins were inventoried. No new scientific approval or browser observation.'};
await writeFile(outputFile,JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result));
