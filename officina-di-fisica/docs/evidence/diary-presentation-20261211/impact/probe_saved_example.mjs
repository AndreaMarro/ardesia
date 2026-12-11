// Execute the original native validator on a preserved, authentic observation.
import assert from 'node:assert/strict';
import {readFile, writeFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import path from 'node:path';
const [repository, sourceCommit, evidenceDirectory, outputFile] = process.argv.slice(2);
assert.match(sourceCommit, /^[a-f0-9]{40}$/);
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const git = name => execFileSync('git', ['-c','gc.auto=0','-C',repository,'show',sourceCommit+':officina-di-fisica/'+name]);
const read = name => readFile(path.join(evidenceDirectory,name));
const [baseBytes,candidateBytes,reportBytes,markerBytes,provenanceBytes] = await Promise.all(
  ['base-runtime.json','candidate-runtime.json','saved-example/report.json','saved-example/completion.json','saved-example/provenance.json'].map(read));
const base=JSON.parse(baseBytes), candidate=JSON.parse(candidateBytes), marker=JSON.parse(markerBytes), provenance=JSON.parse(provenanceBytes);
assert.equal(sha(reportBytes),provenance.reportSha256);
assert.equal(sha(markerBytes),provenance.markerSha256);
const batch=provenance.batch, packageBytes=git('editorial/batches/'+batch+'.json'), pkg=JSON.parse(packageBytes);
const helperBytes=git('tests/corpus/browser-batches-resume.mjs');
const inputs={batch,packageFileSha256:sha(packageBytes),helperSha256:sha(helperBytes),
 runnerSha256:sha(git('tests/corpus/browser-batches.mjs')),protocolSha256:sha(git('tests/corpus/browser-drafts.mjs'))};
for(const key of ['packageFileSha256','helperSha256','runnerSha256','protocolSha256']) assert.equal(inputs[key],marker[key]);
const {validateCompletion}=await import('data:text/javascript;base64,'+helperBytes.toString('base64'));
validateCompletion(marker,reportBytes,pkg,{...inputs,runtimeFingerprint:base});
const rejections=[];
for(const [label, supplied] of [['unchanged marker',marker],['marker runtime relabeled alone',{...marker,runtimeSha256:candidate.sha256}]]) {
 let error;
 try {validateCompletion(supplied,reportBytes,pkg,{...inputs,runtimeFingerprint:candidate});} catch(caught) {error=caught;}
 assert.equal(error?.code,'ERR_ASSERTION');
 rejections.push({case:label,rejected:true,code:error.code,operator:error.operator});
}
const currentLedger=git('editorial/acceptance/withdrawals-v1.json');
const generatedLedger=await read('saved-example/generated-closures.json');
const closurePins=(raw,label)=>JSON.parse(raw).withdrawals.filter(row=>row.closure).map(row=>({
 source:label,recordId:row.recordId,batchId:row.batchId,runtimeSha256:row.closure.runtimeSha256,
 candidateRuntimeMatches:row.closure.runtimeSha256===candidate.sha256}));
const publishedPins=closurePins(currentLedger,'Git source '+sourceCommit);
const generatedPins=closurePins(generatedLedger,'Generated H37 candidate artifact '+provenance.generatedClosureArtifactId);
assert.equal(publishedPins.length,6);assert.equal(generatedPins.length,6);
assert.ok(generatedPins.every(row=>row.runtimeSha256===base.sha256&&!row.candidateRuntimeMatches));
assert.ok(publishedPins.every(row=>!row.candidateRuntimeMatches));
const result={observedAt:new Date().toISOString(),sourceCommit,sourceRunId:provenance.sourceRunId,sourceArtifactId:provenance.sourceArtifactId,
 originalHelperSHA256:sha(helperBytes),baseRuntime:base.sha256,candidateRuntime:candidate.sha256,
 testedBatch:batch,reportSHA256:sha(reportBytes),terminalMarkerSHA256:sha(markerBytes),
 baseAccepted:true,candidateRejected:rejections,currentGitClosureLedgerSHA256:sha(currentLedger),currentGitClosurePins:publishedPins,
 generatedClosureLedgerSHA256:sha(generatedLedger),generatedCandidateClosurePins:generatedPins,
 providerRequests:0,browserProcessesStarted:0,savedEvidenceChanged:false,
 limitation:'One authentic observation exercised the unchanged native validator. Generated H37 closure candidates are distinct from the older closures still in Git. No new browser observation or scientific acceptance.'};
await writeFile(outputFile,JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify(result));
