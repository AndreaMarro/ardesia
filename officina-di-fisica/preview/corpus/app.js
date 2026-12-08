'use strict';
const $ = id => document.getElementById(id);
const state = {manifest:null, cache:new Map(), filtered:[], page:0, selected:null, request:0};
const PAGE_SIZE = 12;
const labels = {BASE:'Già nel registro di base', RECOVERED:'Recuperato dal ramo avanzato', SUPPLEMENTAL:'Supplemento di pratica C6'};
const kinds = {question:'Quesito', lesson:'Lezione', example:'Esempio', experiment:'Scheda di esperimento', lab:'Laboratorio', course:'Corso', method:'Scheda di metodo', bench:'Banco'};
const el = (tag, text, cls) => {const node=document.createElement(tag);if(text!==undefined)node.textContent=String(text);if(cls)node.className=cls;return node;};
const number = n => new Intl.NumberFormat('it-IT').format(n);
const showError = error => {$('error').hidden=false;$('error').textContent='Il materiale non è disponibile: '+error.message+'. Ricarica la pagina per riprovare.';};

async function getJSON(path){const response=await fetch(path,{credentials:'same-origin'});if(!response.ok)throw Error('HTTP '+response.status);return response.json();}

function renderBlock(block, parent){
  if(block.type==='formula'){
    const node=el('div',undefined,'formula');
    if(window.katex){try{window.katex.render(block.text,node,{displayMode:true,throwOnError:true,trust:false,strict:'warn'});}catch{node.textContent=block.text;node.classList.add('formula-error');}}
    else {node.textContent=block.text;node.classList.add('fallback');}
    parent.append(node);
  }else if(block.type==='figure'){
    const spec=state.manifest.images[block.src];
    if(!spec){parent.append(el('p','Figura non disponibile: '+block.src,'notice'));return;}
    const figure=el('figure',undefined,'figure'),image=el('img');image.src=spec.url;image.alt=block.text||'Figura del materiale';image.loading='lazy';figure.append(image);
    if(block.text)figure.append(el('figcaption',block.text));parent.append(figure);
  }else if(block.type==='text'){parent.append(el('p',block.text,'body-block'));}
  else{parent.append(el('p',block.text||JSON.stringify(block),'fallback'));}
}

function blocks(rows,parent){for(const block of rows||[])renderBlock(block,parent);}

function renderDetail(entry){
  const row=entry.record,detail=$('detail');detail.replaceChildren();
  const meta=el('p',undefined,'metadata');meta.append(el('span','DRAFT','tag'),document.createTextNode(' · '+entry.course+' · '+row.id));detail.append(meta);
  detail.append(el('h2',row.title||row.id),el('p',(kinds[entry.kind]||'Attività')+' · '+labels[entry.origin],'metadata'));
  if(row.exam)detail.append(el('p','Quesito d’esame: questa revisione mostra anche la soluzione. Dopo averlo letto, non è più una prova a prima esposizione.','notice'));
  if(entry.acceptanceWithdrawal)detail.append(el('p','Questo materiale conserva una revoca o una correzione di accettazione nella sua storia. La bozza resta da riesaminare; il recupero non chiude il controllo.','notice'));
  if(row.summary)detail.append(el('p',row.summary,'prompt'));
  if(row.prompt)detail.append(el('p',row.prompt,'prompt'));
  blocks(row.promptBlocks,detail);
  if(row.answer){
    const solution=el('details');solution.append(el('summary','Apri svolgimento e risposta'));
    blocks(row.blocks,solution);
    solution.append(el('p','Risposta prevista nella bozza: '+row.answer.value+(row.answer.unit&&row.answer.unit!=='1'?' '+row.answer.unit:''),'answer'));
    if(row.answer.options){const options=el('ul',undefined,'references');for(const text of row.answer.options)options.append(el('li',text));solution.append(el('h3','Opzioni della domanda'),options);}
    detail.append(solution);
  }else{
    if(row.formula)detail.append(el('p',row.formula,'formula fallback'));
    if(row.interpretation)detail.append(el('p',row.interpretation));
    blocks(row.blocks,detail);
    if(row.control){detail.append(el('h3','Parametro della scheda'),el('p',row.control.label+': da '+row.control.min+' a '+row.control.max+' '+(row.control.unit||'')+'. Passo '+row.control.step+'.'));
      detail.append(el('p','Qui leggi la scheda editoriale. La simulazione non viene eseguita in questo catalogo.','metadata'));}
    if(row.measure)detail.append(el('p','Grandezza osservata: '+row.measure.label+' ('+row.measure.unit+').'));
  }
  if(row.hints?.length){const hints=el('details');hints.append(el('summary','Indizi della bozza'));const list=el('ol',undefined,'references');for(const hint of row.hints)list.append(el('li',hint));hints.append(list);detail.append(hints);}
  const trace=el('details',undefined,'provenance');trace.append(el('summary','Provenienza e limiti della revisione'));
  trace.append(el('p','I contenuti e le figure conservano i byte della fonte. Le ricevute pregresse appartengono alla revisione che le ha prodotte: non sono un’approvazione scientifica della candidata attuale. Approvazione umana: non eseguita.'));
  const dl=el('dl');for(const [term,value] of [['Lotto',entry.source.batch],['Fonte Git',entry.source.commit],['File',entry.source.path],['SHA-256 del record',entry.source.recordSha256]]){dl.append(el('dt',term),el('dd',value));}trace.append(dl);
  const source=el('a','Apri la fonte esatta su GitHub');source.href=entry.source.url;source.target='_blank';source.rel='noopener noreferrer';trace.append(source);detail.append(trace);
}

async function select(id,focus=true){
  const index=state.manifest.records.find(r=>r.id===id);if(!index)return;
  const token=++state.request;state.selected=id;renderList();
  $('detail').replaceChildren(el('p','Caricamento del materiale…','metadata'));
  const spec=state.manifest.courses.find(c=>c.id===index.course);
  if(!state.cache.has(index.course))state.cache.set(index.course,getJSON(spec.path));
  const data=await state.cache.get(index.course);if(token!==state.request)return;
  const entry=data.records.find(e=>e.record.id===id);if(!entry)throw Error('codice assente dalla scheda del corso');
  renderDetail(entry);const url=new URL(location.href);url.searchParams.set('id',id);history.replaceState(null,'',url);
  if(focus){$('detail').focus({preventScroll:true});if(innerWidth<651)$('detail').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'});}
}

function renderList(){
  const list=$('list');list.replaceChildren();const start=state.page*PAGE_SIZE;
  for(const item of state.filtered.slice(start,start+PAGE_SIZE)){
    const li=el('li'),button=el('button',undefined,'item');button.type='button';button.dataset.id=item.id;
    button.setAttribute('aria-current',String(state.selected===item.id));button.append(el('small',item.course+' · '+item.id+(item.exam?' · Esame':'')),el('strong',item.title));
    button.addEventListener('click',()=>select(item.id).catch(showError));li.append(button);list.append(li);
  }
  if(!state.filtered.length)list.append(el('li','Nessun materiale corrisponde alla ricerca.'));
  const pages=Math.max(1,Math.ceil(state.filtered.length/PAGE_SIZE));$('page-number').textContent=(state.page+1)+' / '+pages;
  $('previous').disabled=state.page===0;$('next').disabled=state.page+1>=pages;
  $('result-count').textContent=number(state.filtered.length)+' materiali · pagina '+(state.page+1)+' di '+pages;
}

function filter(){
  const query=$('query').value.trim().toLocaleLowerCase('it'),course=$('course').value,kind=$('kind').value,origin=$('origin').value;
  state.filtered=state.manifest.records.filter(row=>(!course||row.course===course)&&(!origin||row.origin===origin)&&(!kind||(kind==='question'?row.kind==='question':row.kind!=='question'))&&(!query||(row.id+' '+row.title+' '+(row.skill||'')).toLocaleLowerCase('it').includes(query)));
  const url=new URL(location.href);
  if(state.selected&&!state.filtered.some(row=>row.id===state.selected)){state.selected=null;state.request++;url.searchParams.delete('id');$('detail').replaceChildren(el('p','Scegli un materiale fra i risultati della ricerca.','empty'));}
  state.page=0;renderList();for(const [key,value] of Object.entries({course,origin})){if(value)url.searchParams.set(key,value);else url.searchParams.delete(key);}history.replaceState(null,'',url);
}

async function start(){
  state.manifest=await getJSON('./catalog.json');const c=state.manifest.counts;
  $('inventory').textContent=number(c.sourceQuestions)+' quesiti di fonte + '+number(c.supplementalQuestions)+' supplementi C6 · '+number(c.activities)+' schede e attività. Recuperati: '+number(c.recoveredQuestions)+' quesiti e '+number(c.recoveredActivities)+' registrazioni di attività.';
  const params=new URLSearchParams(location.search);for(const key of ['course','origin']){const value=params.get(key);if(value&&Array.from($(key).options).some(o=>o.value===value))$(key).value=value;}
  $('filters').addEventListener('submit',event=>event.preventDefault());for(const id of ['query','course','kind','origin'])$(id).addEventListener(id==='query'?'input':'change',filter);
  $('previous').addEventListener('click',()=>{state.page--;renderList();});$('next').addEventListener('click',()=>{state.page++;renderList();});
  filter();const selected=params.get('id');if(selected)await select(selected,false);else if(params.get('origin')==='SUPPLEMENTAL'&&state.filtered.length)await select(state.filtered[0].id,false);
}
start().catch(showError);
