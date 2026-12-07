import {createReviewStore,element as el,questionsFor,coverage,object,text} from './quaderno.js';
import {exportDossier,importDossier,legacyData} from './dossier.js';

const $=s=>document.querySelector(s);
const pending=new Map();
let protocol=null,index=0;
const store=createReviewStore((message,error)=>{$('#save-status').textContent=message;$('#save-status').dataset.error=String(error);});
window.name='cric-daiana-questionario';
function flush(){for(const save of pending.values()){clearTimeout(save.timer);save.run();}pending.clear();}
function persistAnswer(step,question,value){
  const key=`${step.id}:${question.id}`;
  clearTimeout(pending.get(key)?.timer);
  const run=()=>{store.set(key,value);if(!store.get(`${step.id}:status`))store.set(`${step.id}:status`,'in_progress');updateProgress();};
  pending.set(key,{run,timer:setTimeout(()=>{run();pending.delete(key);},350)});
}
function statusMark(step){const status=store.get(`${step.id}:status`);return status==='done'?'✓':status==='skipped'?'—':status==='in_progress'?'◐':'○';}
function updateProgress(){
  if(!protocol)return;
  const data=coverage(protocol,store);
  const core=protocol.steps.filter(s=>s.core!==false),coreDone=core.filter(s=>data.completed.includes(s.id)).length,extras=data.completed.length-coreDone;
  $('#progress-label').textContent=`${coreDone} di ${core.length} passaggi essenziali${extras?` · ${extras} approfondimenti`:''}${data.skipped.length?` · ${data.skipped.length} non provati`:''}`;
  $('#review-progress').max=core.length;$('#review-progress').value=coreDone;
  document.querySelectorAll('[data-step]').forEach(a=>{const s=protocol.steps.find(s=>s.id===a.dataset.step);a.querySelector('.step-mark').textContent=statusMark(s);a.setAttribute('aria-current',s.id===protocol.steps[index].id?'step':'false');});
}
function renderNavigation(){
  const target=$('#step-list');target.replaceChildren();let phase='';
  protocol.steps.forEach((step,i)=>{
    if(step.phase&&step.phase!==phase){phase=step.phase;target.append(el('p','step-phase',phase));}
    const a=el('a');a.href='#'+encodeURIComponent(step.id);a.dataset.step=step.id;a.append(el('span','step-mark',statusMark(step)),el('span','',step.title));a.addEventListener('click',event=>{event.preventDefault();go(i);});target.append(a);
  });
  if(matchMedia('(max-width:850px)').matches)$('.step-navigation').open=false;
}
function optionsOf(question){return (question.options||[]).map(o=>object(o)?o:{value:String(o),label:String(o)});}

function questionField(step,question){
  const key=`${step.id}:${question.id}`,saved=store.get(key),field=el('fieldset','question-field');
  store.adopt(key,saved);
  const legend=el('legend','',question.prompt);field.append(legend);
  if(question.detail)legend.append(el('span','question-optional','Approfondimento'));
  if(question.help){const help=el('p','question-help',question.help);help.id=`help-${step.id}-${question.id}`;field.append(help);field.setAttribute('aria-describedby',help.id);}
  const set=value=>persistAnswer(step,question,value);
  if(['single','multi','scale'].includes(question.type)){
    const scale=typeof question.scale==='string'?protocol.scales?.[question.scale]:question.scale;
    let options=optionsOf(question);
    if(question.type==='scale'){
      const min=scale?.min??1,max=scale?.max??7;
      options=options.length?options:Array.from({length:Math.min(10,max-min+1)},(_,i)=>({value:String(min+i),label:String(min+i)}));
      if(!options.some(o=>o.value==='na'))options.push({value:'na',label:scale?.naLabel||'Non osservabile / non provato'});
      const endpoints=el('div','scale-endpoints');endpoints.append(el('span','',scale?.minLabel||scale?.anchors?.[String(min)]||`${min} · Molto difficile`),el('span','',scale?.maxLabel||scale?.anchors?.[String(max)]||`${max} · Molto facile`));field.append(endpoints);
    }
    const group=el('div',question.type==='scale'?'answer-options scale-options':'answer-options');
    options.forEach(option=>{
      const label=el('label','answer-option'),input=el('input');input.type=question.type==='multi'?'checkbox':'radio';input.name=key;input.value=String(option.value);input.checked=question.type==='multi'?Array.isArray(saved)&&saved.includes(input.value):String(saved)===input.value;
      input.addEventListener('change',()=>set(question.type==='multi'?[...group.querySelectorAll('input:checked')].map(i=>i.value):input.value));label.append(input,el('span','',option.label));group.append(label);
    });field.append(group);
  }else if(question.type==='ranking'){
    const values=Array.isArray(saved)?saved:[];const options=optionsOf(question);const controls=[];
    for(let n=0;n<3;n++){
      const row=el('div','ranking-row');row.append(el('span','',String(n+1)));
      const input=el(options.length?'select':'input');if(!options.length){input.type='text';input.maxLength=4000;input.placeholder=n===0?'Il cambiamento più importante…':'Un altro intervento, se serve…';}else{const empty=el('option','','Non scelto');empty.value='';input.append(empty);options.forEach(o=>{const op=el('option','',o.label);op.value=o.value;input.append(op);});}
      input.setAttribute('aria-label',`${question.prompt} — priorità ${n+1}`);input.value=values[n]||'';controls.push(input);input.addEventListener('input',()=>{const v=controls.map(c=>c.value);const nonempty=v.filter(Boolean);input.setCustomValidity(new Set(nonempty).size<nonempty.length?'Scegli priorità differenti.':'');set(v);});row.append(input);field.append(row);
    }
  }else{
    const input=el(question.type==='text'?'input':'textarea');if(question.type==='text')input.type='text';else input.rows=question.rows||3;
    input.id=`answer-${step.id}-${question.id}`;input.setAttribute('aria-label',question.prompt);input.maxLength=20000;input.value=typeof saved==='string'?saved:'';if(question.placeholder)input.placeholder=question.placeholder;input.addEventListener('input',()=>set(input.value));field.append(input);
  }
  const clear=el('button','clear-answer','Lascia senza risposta');clear.type='button';clear.addEventListener('click',()=>{flush();store.set(key,question.type==='multi'||question.type==='ranking'?[]:'');for(const input of field.querySelectorAll('input,textarea,select')){if(['radio','checkbox'].includes(input.type))input.checked=false;else input.value='';}updateProgress();});field.append(clear);
  return field;
}

function makeTaskLink(link,step,extraLabel=''){
  const address=typeof link==='string'?link:link.url||link.href;
  let url;try{url=new URL(address,location.origin);}catch{return null;}
  if(!['http:','https:'].includes(url.protocol))return null;
  const a=el('a','button',extraLabel || (typeof link==='string'?'Apri la pagina da provare':link.label||'Apri la pagina da provare'));
  const isDocument=/\.pdf$/i.test(url.pathname)||url.pathname.startsWith('/download/');
  if(url.origin===location.origin&&!isDocument&&!url.pathname.startsWith('/daiana/'))url.searchParams.set('cric_review',step.id);
  a.href=url.href;a.target='_blank';a.rel='noopener';return a;
}

function appendProse(target,value,className='task-intro'){
  if(typeof value==='string')target.append(el('p',className,value));
  else if(Array.isArray(value))value.forEach(item=>{if(typeof item==='string')target.append(el('p',className,item));});
}

function render(){
  const step=protocol.steps[index],target=$('#task-content');target.replaceChildren();
  const kicker=el('div','task-kicker');kicker.append(el('span','',`${index+1} / ${protocol.steps.length} · ${step.phase||'Revisione'}`),el('span','',`${step.minutes||'Pochi'} min indicativi${step.core===false?' · facoltativo':''}`));target.append(kicker,el('h1','',step.title));
  appendProse(target,step.goal,'task-goal');appendProse(target,step.introduction||step.description);appendProse(target,step.instructions);
  if(index===0){const box=el('div','task-callout');box.append(el('p','','Prova con il tuo modo di ragionare. Stiamo valutando CRIC: non ci sono risposte da indovinare. Se qualcosa non riesce, anche fermarsi è un risultato utile.'));target.append(box);}
  if(step.kind==='first_look'){
    const legacy=legacyData();const previous=legacy?.notes?.filter(n=>n.kind==='first-impression').at(-1)?.text||legacy?.unsavedFirstImpression;
    if(previous){const box=el('details','task-context');box.append(el('summary','','Hai già una prima impressione nel quaderno'),el('p','',previous),el('p','','È già inclusa nel dossier. Puoi lasciarla com’è senza ripeterla.'));target.append(box);}
    const blocks=protocol.sessionPlan?.blocks;if(blocks?.length){const box=el('details','task-context');box.append(el('summary','','Come distribuire il tempo'));blocks.forEach((b,i)=>box.append(el('p','',`Blocco ${i+1} · ${b.title} · circa ${b.minutes} minuti`)));box.append(el('p','',protocol.sessionPlan.breakNote));target.append(box);}
  }
  const links=el('div','task-links');
  let stepLinks=[...(step.start?[step.start]:[]),...(step.links||[])];
  if(step.kind==='comparison'){
    let order=store.get('meta:comparison-order');if(!order){order=(crypto.getRandomValues(new Uint8Array(1))[0]%2)?'BA':'AB';store.set('meta:comparison-order',order);}
    const proposed=el('p','task-intro',`Ordine proposto per questa sessione: ${order==='AB'?'prima A, poi B':'prima B, poi A'}. Puoi cambiarlo: annota l’ordine effettivo. Il secondo tentativo beneficia già della lettura precedente.`);target.append(proposed);
    if(order==='BA'&&stepLinks.length>=2){const a=stepLinks.find(l=>(l.url||'').includes('vista=racconto')),b=stepLinks.find(l=>(l.url||'').includes('vista=affiancata'));if(a&&b)stepLinks=[b,a,...stepLinks.filter(l=>l!==a&&l!==b)];}
  }
  stepLinks.forEach(link=>{const a=makeTaskLink(link,step);if(a)links.append(a);});if(links.children.length){target.append(links);target.append(el('p','task-context','La pagina si apre in un’altra scheda. Lì trovi «Annota questa pagina»; poi torna qui per registrare il risultato. Nei PDF usa uno screenshot e caricalo dal pannello di una pagina CRIC.'));}
  if(step.help||step.observations||step.prompts){const details=el('details','task-context');details.append(el('summary','','Se ti serve un orientamento dopo il primo tentativo'));appendProse(details,step.help||step.observations||step.prompts);target.append(details);}
  const questions=questionsFor(protocol,step),extra=el('details','optional-questions');extra.append(el('summary','','Approfondisci, se hai qualcosa da aggiungere'));
  questions.forEach(q=>(q.detail?extra:target).append(questionField(step,q)));if(extra.children.length>1)target.append(extra);
  if(step.kind==='close'){
    const done=coverage(protocol,store),box=el('div','task-callout');box.append(el('p','',`Finora: ${done.completed.length} passaggi conclusi, ${done.skipped.length} segnati non provati. Puoi consegnare anche una revisione parziale.`));const exportButton=el('button','button primary','Prepara il dossier');exportButton.type='button';exportButton.addEventListener('click',showExport);box.append(exportButton);target.append(box);
  }
  $('#previous-step').disabled=index===0;$('#next-step').disabled=false;$('#skip-step').disabled=false;$('#open-export').disabled=false;$('#next-step').textContent=index===protocol.steps.length-1?'Concludi e prepara il dossier':'Concludi e continua';$('#skip-step').textContent=step.kind==='task'?'Segna non provato':'Salta questo passaggio';updateProgress();
}

function go(next,focus=true){flush();index=Math.max(0,Math.min(protocol.steps.length-1,next));store.set('meta:last-step',protocol.steps[index].id);history.replaceState(null,'','#'+encodeURIComponent(protocol.steps[index].id));render();if(focus){$('#task-main').scrollIntoView({block:'start'});$('#task-main').focus({preventScroll:true});}if(matchMedia('(max-width:850px)').matches)$('.step-navigation').open=false;}
function nextIndex(){if(protocol.steps[index].core===false)return Math.min(index+1,protocol.steps.length-1);const next=protocol.steps.findIndex((s,i)=>i>index&&s.core!==false);return next>=0?next:protocol.steps.length-1;}
function showExport(){flush();$('#export-dialog').showModal();}
$('#open-export').addEventListener('click',showExport);$('#close-export').addEventListener('click',()=>$('#export-dialog').close());
$('#previous-step').addEventListener('click',()=>go(index-1));
$('#skip-step').addEventListener('click',()=>{flush();store.set(`${protocol.steps[index].id}:status`,'skipped');if(index<protocol.steps.length-1)go(nextIndex());else{updateProgress();showExport();}});
$('#next-step').addEventListener('click',()=>{flush();store.set(`${protocol.steps[index].id}:status`,'done');if(index<protocol.steps.length-1)go(nextIndex());else{updateProgress();showExport();}});
for(const format of ['html','json'])$('#dossier-'+format).addEventListener('click',async()=>{
  flush();const button=$('#dossier-'+format),status=$('#export-status');button.disabled=true;status.textContent='Raccolgo risposte, appunti e immagini…';status.dataset.error='false';
  try{const data=await exportDossier(format,protocol,store);status.textContent=`File preparato: ${data.annotationsArchive.counts?.annotations||0} osservazioni visuali e ${data.annotationsArchive.counts?.images||0} immagini. Controlla il download. Per condividerlo, invialo ad Andrea.`;}catch(error){status.textContent=`Esportazione non riuscita: ${error.message}. Mantieni aperta questa scheda.`;status.dataset.error='true';}finally{button.disabled=false;}
});
$('#import-backup').addEventListener('change',async event=>{
  const file=event.target.files?.[0];if(!file)return;flush();const status=$('#export-status');status.textContent='Controllo e ripristino il backup…';status.dataset.error='false';
  try{const result=await importDossier(file,store);const persisted=result.answers.storageAvailable&&result.annotations.persisted;status.textContent=`Backup importato: ${result.answers.added} risposte aggiunte; ${result.answers.conflicts} differenze conservate. ${persisted?'Gli appunti già presenti restano disponibili.':'Una parte è solo in memoria: esporta prima di chiudere questa scheda.'}`;status.dataset.error=String(!persisted);render();}catch(error){status.textContent=error.message;status.dataset.error='true';}finally{event.target.value='';}
});
window.addEventListener('pagehide',flush);document.addEventListener('visibilitychange',()=>{if(document.hidden)flush();else store.refresh();});
window.addEventListener('cric-review-before-export',flush);
window.addEventListener('cric-review-external-change',()=>{updateProgress();$('#save-status').textContent='Il quaderno è cambiato in un’altra scheda. Le risposte qui in modifica sono conservate; tornando a un passaggio leggerai i dati aggiornati.';});
window.addEventListener('hashchange',()=>{if(!protocol)return;const id=decodeURIComponent(location.hash.slice(1));const n=protocol.steps.findIndex(s=>s.id===id);if(n>=0&&n!==index)go(n);});

try{
  const response=await fetch('/daiana/percorso.json',{cache:'no-store'});if(!response.ok)throw Error('Questionario non disponibile.');protocol=await response.json();
  if(!Array.isArray(protocol.steps)||!protocol.steps.length)throw Error('Il percorso non contiene passaggi leggibili.');
  fetch('/daiana/manifest.json',{cache:'no-store'}).then(r=>r.ok?r.json():null).then(m=>store.setCandidate(m)).catch(()=>{});
  const requested=text(decodeURIComponent(location.hash.slice(1)),100)||store.get('meta:last-step');const found=protocol.steps.findIndex(s=>s.id===requested);index=found>=0?found:0;renderNavigation();go(index,false);
}catch(error){$('#task-content').replaceChildren(el('h1','','Il percorso non si è caricato.'),el('p','',error.message));const link=el('a','button','Apri la guida');link.href='/daiana/guida.html';$('#task-content').append(link);$('.step-footer').hidden=true;}
