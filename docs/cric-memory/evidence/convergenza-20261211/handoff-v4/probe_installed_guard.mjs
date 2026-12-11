/* Offline source test only: no API, provider, account, scheduler or DB operation. */
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';

const [serverRoot, sharedRoot, fixtureFile, outputFile] = process.argv.slice(2);
if (!serverRoot || !sharedRoot || !fixtureFile || !outputFile) throw new Error('Provide installed package roots, offline fixture and output path');
const hash = data => crypto.createHash('sha256').update(data).digest('hex');
const routesPath=path.join(serverRoot,'dist/routes/issues.js');
const routes=await fs.readFile(routesPath,'utf8');
const start=routes.indexOf('    async function assertInReviewReviewPath(input) {');
const end=routes.indexOf('    async function logExpiredRequestConfirmations(input)',start);
assert.ok(start>0 && end>start);
const nativeFunction=routes.slice(start,end).trim();
const constantsStart=routes.indexOf('const ACTIVE_REVIEW_APPROVAL_STATUSES');
const constantsEnd=routes.indexOf('function executionPrincipalsEqual',constantsStart);
assert.ok(constantsStart>0 && constantsEnd>constantsStart);
const constants=routes.slice(constantsStart,constantsEnd);
// Store/data dependencies are fixtures. The decision function itself is read
// directly from the installed package, with its source hash in the receipt.
const context={
  db:{}, isConversation:issue=>issue.scope==='conversation',
  issueThreadInteractionService:()=>({listForIssue:async()=>[]}),
  hasQueuedInteractionResponse:async()=>false,
  issueApprovalsSvc:{listApprovalsForIssue:async()=>[]},
  hasExecutionParticipant:()=>false, hasScheduledMonitor:()=>false,
  unprocessable:(message,details)=>Object.assign(new Error(message),{status:422,details}),
};
vm.createContext(context);
vm.runInContext(constants+'\n'+nativeFunction+'\nglobalThis.guard=assertInReviewReviewPath;',context,{timeout:1000});
const fixture=JSON.parse(await fs.readFile(fixtureFile,'utf8'));
const input={existing:fixture.snapshot.reportIssue,actorType:'agent',actorAgentId:fixture.contract.producerAgentId,actorRunId:fixture.snapshot.run.id,actorId:fixture.contract.producerAgentId,updateFields:{status:'in_review',comment:'Il revisore sarà indicato nel testo, dopo il successo del run.'}};
const results=[];
const rejected=async(name,value)=>{let caught;try{await context.guard(value);}catch(error){caught=error;}assert.equal(caught?.status,422);assert.equal(caught?.details?.code,'invalid_issue_disposition');assert.equal(caught?.details?.missing,'review_path');results.push({name,status:'PASS',observedHttpEquivalent:422,code:caught.details.code,missing:caught.details.missing});};
await rejected('v3 status and comment without a real path are rejected',input);
await rejected('A named or self-designated reviewer in prose adds no native path',{...input,updateFields:{...input.updateFields,comment:'Revisore designato '+fixture.contract.producerAgentId}});
await context.guard({...input,updateFields:fixture.deliveryPlan.body});
results.push({name:'Report-only done does not enter the in_review guard',status:'PASS',scope:'This guard only; no full endpoint or native write tested'});
const validators=await import(pathToFileURL(path.join(sharedRoot,'dist/validators/issue.js')).href);
const nativeConstants=await import(pathToFileURL(path.join(sharedRoot,'dist/constants.js')).href);
assert.deepEqual(nativeConstants.ISSUE_SCOPES,['board','channel','agent','chat']);
const createPayload={title:fixture.contract.reportTitle,description:fixture.snapshot.reportIssue.description,
  projectId:fixture.contract.projectId,assigneeAgentId:fixture.contract.producerAgentId,
  status:'todo',scope:fixture.contract.issueScope};
const oldCreate=validators.createIssueSchema.safeParse({...createPayload,scope:'task'});
assert.equal(oldCreate.success,false);
assert.ok(oldCreate.error.issues.some(issue=>issue.path.join('.')==='scope'));
results.push({name:'Old task scope is rejected by the installed createIssueSchema',status:'PASS',rejectedField:'scope',nativeIssueScopes:nativeConstants.ISSUE_SCOPES});
const boardCreate=validators.createIssueSchema.safeParse(createPayload);
assert.equal(fixture.contract.issueScope,'board');
assert.equal(fixture.snapshot.reportIssue.scope,'board');
assert.equal(boardCreate.success,true,JSON.stringify(boardCreate.error?.issues));
results.push({name:'Explicit board report payload parses in the installed createIssueSchema',status:'PASS',scope:'Schema only; no issue created'});
assert.equal(validators.updateIssueSchema.safeParse(fixture.deliveryPlan.body).success,true);
results.push({name:'Narrow report PATCH parses in the installed updateIssueSchema',status:'PASS'});
assert.equal(validators.upsertIssueDocumentSchema.safeParse(fixture.registrationPlan.body).success,true);
results.push({name:'Initial report document payload parses in the installed schema',status:'PASS',scope:'Parsing only; not a proof of create-only transaction semantics'});
assert.equal(validators.updateIssueSchema.safeParse({...fixture.deliveryPlan.body,commentClientRequestId:'cric-handoff:not-a-uuid'}).success,false);
results.push({name:'Invalid comment correlation remains rejected',status:'PASS'});
assert.ok(routes.includes('expectedStatusVersion requires a status-only backlog-to-todo promotion'));
assert.ok(!Object.hasOwn(fixture.deliveryPlan.body,'expectedStatusVersion'));
results.push({name:'General completion does not misuse expectedStatusVersion',status:'PASS'});
const policyGuardStart=routes.indexOf('        if (req.body.expectedExecutionPolicy !== undefined &&');
const policyGuardEnd=routes.indexOf('        const id = req.params.id;',policyGuardStart);
assert.ok(policyGuardStart>0 && policyGuardEnd>policyGuardStart && policyGuardEnd-policyGuardStart<2000);
const policyGuard=routes.slice(policyGuardStart,policyGuardEnd);
vm.runInContext('globalThis.policyOnlyGuard = function(req) {\n'+policyGuard+'\n};',context,{timeout:1000});
let policyError;
try {context.policyOnlyGuard({body:{...fixture.deliveryPlan.body,expectedExecutionPolicy:null}});}
catch(error){policyError=error;}
assert.equal(policyError?.status,422);
assert.match(policyError.message,/expectedExecutionPolicy requires a policy-only update/);
results.push({name:'Route rejects status/comment combined with expectedExecutionPolicy despite schema acceptance',status:'PASS',observedHttpEquivalent:422});
assert.ok(!Object.hasOwn(fixture.deliveryPlan.body,'expectedExecutionPolicy'));
context.policyOnlyGuard({body:fixture.deliveryPlan.body});
results.push({name:'Narrow report completion passes the installed policy-only restriction',status:'PASS',scope:'This route precondition only; remaining authorization and execution checks are not mocked as passing'});
const version=JSON.parse(await fs.readFile(path.join(serverRoot,'package.json'),'utf8')).version;
const documentsPath=path.join(serverRoot,'dist/services/documents.js');
const documents=await fs.readFile(documentsPath,'utf8');
const evidenceFragment=needle=>{
  const index=documents.indexOf(needle);assert.ok(index>=0,'Installed document service changed: '+needle);
  return {startLine:documents.slice(0,index).split('\n').length,text:needle};
};
const documentSemantics={method:'SOURCE_READING_ONLY',source:{path:documentsPath,sha256:hash(documents)},
  fragments:[evidenceFragment('if (!input.baseRevisionId) {'),
    evidenceFragment('Document update requires baseRevisionId. GET the current document, read its body and latestRevisionId, then set baseRevisionId to that latestRevisionId when updating.'),
    evidenceFragment('Document does not exist yet'),evidenceFragment('issue_documents_company_issue_key_uq'),
    evidenceFragment('Document key already exists on this issue')],
  finding:'Existing unlocked documents reject null/absent baseRevisionId; absent documents reject a non-empty revision. Creation is inside a transaction, and a duplicate issue/key is converted to conflict. The issue route automatically enables create_new_document for agent writes to locked documents; the limited conflict probe therefore requires the new document to remain unlocked.',
  limitation:'Source inspection only. No database transaction, concurrent create or HTTP authentication was executed.'};
const result={observedAt:new Date().toISOString(),timezone:'Europe/Rome',status:'PASS_OFFLINE_INSTALLED_SOURCE',package:'@paperclipai/server',version,
  source:{path:routesPath,sha256:hash(routes),guardSHA256:hash(nativeFunction),startLine:routes.slice(0,start).split('\n').length,endLine:routes.slice(0,end).split('\n').length-1},
  policyOnlyGuard:{sha256:hash(policyGuard),startLine:routes.slice(0,policyGuardStart).split('\n').length,endLine:routes.slice(0,policyGuardEnd).split('\n').length-1},
  schemaSources:{issueValidatorSHA256:hash(await fs.readFile(path.join(sharedRoot,'dist/validators/issue.js'))),constantsSHA256:hash(await fs.readFile(path.join(sharedRoot,'dist/constants.js')))},
  documentSemantics,
  fixtureSHA256:hash(await fs.readFile(fixtureFile)),checks:results,passed:results.length,failed:0,
  nativeAPIRequests:0,providerRequests:0,dbOperations:0,
  limitations:['Native function with controlled data dependencies; not a full HTTP endpoint test.','No real issue, reviewer, approval or review path created.','Original 422 response body was not retained: the causal diagnosis remains an inference consistent with this source.']};
await fs.writeFile(outputFile,JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify({status:result.status,passed:result.passed,version,output:outputFile}));
