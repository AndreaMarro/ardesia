// Stage immutable terminal observations; the original runner still owns the gate.
import assert from 'node:assert/strict';
import {readFile,mkdir,writeFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import {sha256,validateBatchSpec,validateCompletion} from '../../tests/corpus/browser-batches-resume.mjs';

const root=fileURLToPath(new URL('../../',import.meta.url)).replace(/\/$/,'');
const destination=path.resolve(root,process.argv[2]||'var/corpus-browser');
assert.ok(destination.startsWith(path.join(root,'var')+path.sep),'Temporary preview output must remain in var');
const runtimeFingerprint=JSON.parse(execFileSync('python3',['-m','tools.corpus_engineering.runtime_fingerprint'],{cwd:root,encoding:'utf8'}));
const archiveRel=`editorial/reviews/runtime${runtimeFingerprint.sha256.slice(0,12)}-terminal-evidence`;
let index;
try{index=JSON.parse(await readFile(path.join(root,archiveRel,'index.json'),'utf8'));}
catch(error){if(error.code==='ENOENT'){console.log(JSON.stringify({staged:0,reason:'No saved terminal observations for this runtime',globalGateStillRequired:true}));process.exit(0);}throw error;}
assert.equal(index.runtimeSha256,runtimeFingerprint.sha256);
assert.equal(index.humanApproval,'NOT_RUN');
assert.equal(index.publicationAction,'NONE');
const common={runtimeFingerprint};
for(const [key,file] of [['protocolSha256','browser-drafts.mjs'],['runnerSha256','browser-batches.mjs'],['helperSha256','browser-batches-resume.mjs']]){
 common[key]=sha256(await readFile(path.join(root,'tests/corpus',file)));
 assert.equal(index[key],common[key],'Saved observer changed');
}
assert.ok(Array.isArray(index.entries));
assert.equal(new Set(index.entries.map(row=>row.batch)).size,index.entries.length);
assert.equal(index.savedBatches,index.entries.length);
const registry=JSON.parse(await readFile(path.join(root,'editorial/batches/registry.json'),'utf8'));
const batches=[...registry.batches.map(row=>({id:row.id,questionIds:row.questionIds})),...(registry.activityBatches||[]).flatMap(row=>row.revisionPackage?[{id:row.revisionPackage,activityIds:row.activityIds}]:[])];
const entries=new Map(index.entries.map(row=>[row.batch,row]));
const writes=[];let staged=0;
for(const batch of batches){
 assert.match(batch.id,/^[a-z][a-z0-9-]{0,63}$/);
 const entry=entries.get(batch.id);
 if(!entry)continue;
 assert.equal(entry.reportPath,`${archiveRel}/${batch.id}-report.json`);
 assert.equal(entry.terminalMarkerPath,`${archiveRel}/${batch.id}-completion.json`);
 const [packageBytes,reportBytes,markerBytes]=await Promise.all([
  readFile(path.join(root,'editorial/batches',batch.id+'.json')),
  readFile(path.join(root,entry.reportPath)),readFile(path.join(root,entry.terminalMarkerPath))]);
 assert.equal(sha256(reportBytes),entry.reportSha256);
 assert.equal(sha256(markerBytes),entry.terminalMarkerSha256);
 const pkg=JSON.parse(packageBytes);
 validateBatchSpec(pkg,batch);
 validateCompletion(JSON.parse(markerBytes),reportBytes,pkg,{batch:batch.id,packageFileSha256:sha256(packageBytes),...common});
 writes.push([path.join(destination,batch.id,'report.json'),reportBytes],[path.join(destination,batch.id,'completion.json'),markerBytes]);
 staged++;
}
for(const [file,bytes] of writes){
 await mkdir(path.dirname(file),{recursive:true});
 try{assert.ok((await readFile(file)).equals(bytes),'Existing temporary observation has other bytes');}
 catch(error){if(error.code!=='ENOENT')throw error;await writeFile(file,bytes,{flag:'wx'});}
}
console.log(JSON.stringify({staged,expected:batches.length,runtimeSha256:runtimeFingerprint.sha256,globalGateStillRequired:true}));
