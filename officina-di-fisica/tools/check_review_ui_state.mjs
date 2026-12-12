// Focused state/data tests. This is not a browser or a visual-usability test.
import {readFile, writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
import {fileURLToPath} from 'node:url';
import {dirname,resolve} from 'node:path';
import assert from 'node:assert/strict';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'..');
const source=await readFile(root+'/preview/revisione/app.js','utf8');
function fn(name){
  const start=source.search(new RegExp('^(?:async )?function '+name+'\\b','m'));
  if(start<0)throw Error('Missing function '+name);
  const rest=source.slice(start);
  const next=rest.slice(1).search(/^(?:async )?function \w+\b/m);
  return next<0?rest:rest.slice(0,next+1);
}
function harness(names){
  const nodes=new Map(),deleted=new Set(),privateNodes=['#personal-note','#answer','#save-state','#save-feedback','#save-note','#reopen-saved'];
  let disconnected=false;
  function node(selector){
    if(deleted.has(selector))return null;
    if(!nodes.has(selector)){
      const n={hidden:false,open:false,children:[],textContent:'',value:'',classList:{add(){},remove(){},toggle(){}},
        addEventListener(){},setAttribute(){},removeAttribute(name){delete this[name];},close(){this.open=false;},
        replaceChildren(){this.children=[];if(selector==='#sections')for(const s of privateNodes){nodes.delete(s);deleted.add(s);}}};
      Object.defineProperty(n,'innerHTML',{set(value){this.html=value;if(value.includes('id="reopen-saved"')){deleted.delete('#reopen-saved');node('#reopen-saved');}},get(){return this.html||'';}});
      nodes.set(selector,n);
    }
    return nodes.get(selector);
  }
  const state={variant:'racconto',current:'quaderno',density:900,volume:450,prediction:'A private prediction',densityPrediction:'Di meno',answer:'50',attempts:[{value:'50',assisted:false,correct:true}],hintsOpened:0,solutionOpened:false,note:'Old note',dirty:true,forceFraction:.8,volumeAnswer:'volume-doubles',lastCase:'previous'};
  const ctx=vm.createContext({state,$:node,document:{querySelectorAll(){return[];}},observer:{disconnect(){disconnected=true;}},changeRevision:1,saving:false,
    ids:['problema','densita','equilibrio','calcolo','variazione','errori','prova','quaderno'],labels:['La domanda','La densità','Le due forze','Il calcolo','Cambia la densità','Gli errori','Prova tu','Il tuo appunto'],
    notify(){},nativeCaseUrl:id=>'#'+id,resume(){},handleError(error){throw error;}});
  vm.runInContext(names.map(fn).join('\n'),ctx);
  return{ctx,state,node,nodes,deleted,disconnected:()=>disconnected};
}
const proofs=[];
{
  const h=harness(['clearPrivateView']);
  h.node('#sections').children=[{value:'PRIVATE'}];h.node('#personal-note').value='PRIVATE';h.node('#notebook-dialog').open=true;h.node('#notebook-list').children=['PRIVATE'];
  h.ctx.clearPrivateView();
  assert.equal(h.node('#personal-note'),null);assert.equal(h.node('#answer'),null);assert.equal(h.node('#sections').children.length,0);assert.equal(h.state.note,'');assert.equal(h.state.prediction,'');assert.equal(h.state.volumeAnswer,'');assert.equal(h.node('#notebook-dialog').open,false);assert.equal(h.node('#notebook-list').children.length,0);assert.equal(h.disconnected(),true);
  proofs.push('account change removes private DOM, notes and state before any reopen');
}
{
  const h=harness(['resumeLatest']);let chosen;
  h.ctx.listNotebook=async()=>({cases:[{id:'newest',available:true},{id:'oldest',available:true}]});h.ctx.resume=async id=>{chosen=id;};
  await h.ctx.resumeLatest();assert.equal(chosen,'newest');proofs.push('resumeLatest selects the newest Core document');
}
{
  const h=harness(['markDirty','save']);let resolve,payload;
  h.node('#personal-note').value='Saved snapshot';
  h.ctx.saveNotebook=p=>{payload=p;return new Promise(r=>{resolve=r;});};
  const pending=h.ctx.save({preventDefault(){}});
  h.state.attempts.push({value:'450',assisted:true,correct:false});h.state.note='A later edit';h.node('#personal-note').value='A later edit';h.ctx.markDirty();
  resolve({id:'new-case'});await pending;
  assert.equal(payload.personalNote,'Saved snapshot');assert.equal(payload.trace.attempts.length,1);assert.equal(h.state.dirty,true);assert.match(h.node('#save-state').textContent,/modifiche/i);assert.equal(h.node('#personal-note').value,'A later edit');
  proofs.push('pending save snapshots data; later edits remain dirty and intact after receipt');
}
{
  const h=harness(['clearPrivateView','handleError','save']);let reject;
  h.node('#personal-note').value='Private draft';
  h.ctx.saveNotebook=()=>new Promise((resolve,r)=>{reject=r;});
  const pending=h.ctx.save({preventDefault(){}});
  reject(new Error('L’account è cambiato in un’altra pagina. Riapri il percorso prima di salvare.'));
  await pending;
  assert.equal(h.node('#personal-note'),null);assert.equal(h.state.note,'');assert.equal(h.ctx.saving,false);
  proofs.push('account change during save clears private fields without a secondary null-node exception');
}
{
  const h=harness(['markDirty','answerFeedback','submitAnswer']);
  h.ctx.lesson=JSON.parse(await readFile(root+'/preview/revisione/lesson.json','utf8'));
  h.ctx.updateTrace=()=>{};h.state.attempts=[];h.state.hintsOpened=0;h.state.solutionOpened=false;
  h.node('#answer').value='450';h.ctx.submitAnswer({preventDefault(){}});
  h.node('#answer').value='50';h.ctx.submitAnswer({preventDefault(){}});
  assert.equal(h.state.attempts[0].assisted,false);assert.equal(h.state.attempts[0].correct,false);
  assert.equal(h.state.attempts[1].assisted,true);assert.equal(h.state.attempts[1].correct,true);
  proofs.push('a retry after explanatory feedback is recorded as assisted even without opening a hint');
}
{
  const h=harness(['clearPrivateView','checkSession']);h.ctx.loadedSession='original-scope';
  h.node('#personal-note').value='Keep this draft during a server error';
  h.ctx.fetch=async()=>({ok:false,status:500,json:async()=>({error:'Temporary database failure'})});
  assert.equal(await h.ctx.checkSession(),false);
  assert.equal(h.node('#personal-note')?.value,'Keep this draft during a server error');
  assert.equal(h.state.prediction,'A private prediction');
  h.ctx.fetch=async()=>({ok:true,status:200,json:async()=>({error:'Malformed success body'})});
  assert.equal(await h.ctx.checkSession(),false);
  assert.equal(h.node('#personal-note')?.value,'Keep this draft during a server error');
  h.ctx.fetch=async()=>({ok:true,status:200,json:async()=>({user:null,draftSession:null})});
  assert.equal(await h.ctx.checkSession(),false);assert.equal(h.node('#personal-note'),null);
  proofs.push('failed state request preserves the unsaved draft; a successful signed-out state clears it');
}

{
  const h=harness(['renderSections','renderVolumeFeedback']);
  h.ctx.lesson=JSON.parse(await readFile(root+'/preview/revisione/lesson.json','utf8'));
  h.ctx.escape=s=>s;h.ctx.predictionMarkup=()=>'<prediction/>';h.ctx.forceMarkup=()=>'<forces/>';
  h.ctx.figureMarkup=kind=>'<figure data-kind="'+kind+'"/>';
  h.ctx.experimentMarkup=()=>'<experiment/>';h.ctx.exerciseMarkup=()=>'<exercise/>';h.ctx.notebookMarkup=()=>'<notebook/>';
  h.ctx.bindInteractions=()=>{};h.ctx.paintAll=()=>{};h.ctx.updateTrace=()=>{};h.ctx.updateReadingPosition=()=>{};
  h.ctx.renderSections();
  const html=h.node('#sections').innerHTML;
  const before=(a,b)=>{assert.ok(html.includes(a),a);assert.ok(html.includes(b),b);assert.ok(html.indexOf(a)<html.indexOf(b),a+' precedes '+b);};
  before('liquido spostato','<forces/>');before('l’accelerazione è nulla','<forces/>');before('<forces/>','Ora interpreta i tre disegni');
  before('320 + 40 = 360','<figure data-kind="result"/>');before('<figure data-kind="result"/>','Nel disegno il blocco');
  before('<experiment/>','Stesso blocco, liquido meno denso');
  proofs.push('R1.1: actual renderSections places forces after the concepts, result diagram after the derivation, oil after the main experiment');
  for(const option of h.ctx.lesson.volumeTransfer.options){
    h.state.volumeAnswer=option.value;h.ctx.renderVolumeFeedback();
    assert.equal(h.node('#volume-feedback').textContent,h.ctx.lesson.volumeTransfer.feedbackByChoice[option.value]);
  }
  proofs.push('R1.1: actual renderVolumeFeedback returns a distinct explanation for each of the three choices');
}

const receipt={status:'PASS',app_path:'preview/revisione/app.js',app_sha256:createHash('sha256').update(source).digest('hex'),proofs,limits:['Functions from actual source run in a minimal DOM-state harness','No browser, screenshot or usability claim','No student data or production access']};
await writeFile(root+'/docs/evidence/revisione-didattica-20261204/r1-1/ui-state-receipt.json',JSON.stringify(receipt,null,2)+'\n');
console.log(JSON.stringify(receipt,null,2));
