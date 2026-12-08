import {escapeHTML as e, object, text, cleanURL, download, questionsFor, coverage, LEGACY_KEY, validateItems, uid} from './quaderno.js';

const dateLabel=value=>{try{return new Date(value).toLocaleString('it-IT');}catch{return value||'';}};
const block=value=>`<div class="answer">${e(Array.isArray(value)?value.join('\n'):value || 'Non risposto')}</div>`;

function safeLegacy(source) {
  if(!object(source))return null;
  const normalize=note=>{
    if(!object(note))return null;
    const out={};
    for(const key of ['id','kind','text','course','category','action','expected','observed','createdAt','updatedAt'])out[key]=text(note[key]);
    const resource=text(note.resource);out.resource=/^https?:/i.test(resource)?cleanURL(resource):resource;
    out.candidate=object(note.candidate)?{version:text(note.candidate.version),codeCommit:/^[a-f0-9]{40}$/i.test(note.candidate.codeCommit||'')?note.candidate.codeCommit:null,deploymentUrl:cleanURL(note.candidate.deploymentUrl||'')}:null;
    out.attachments=Array.isArray(note.attachments)?note.attachments.slice(0,100).map(f=>({name:text(f.name,500),type:text(f.type,100),size:Number.isFinite(f.size)?f.size:0,contentIncluded:false})):[];
    return out;
  };
  return {schemaVersion:1,notes:(Array.isArray(source.notes)?source.notes:[]).slice(0,3000).map(normalize).filter(Boolean),unsavedDraft:normalize(source.unsavedDraft||source.draft),unsavedFirstImpression:text(source.unsavedFirstImpression||source.firstImpression,12000)};
}

export function legacyData() {
  if(globalThis.CRICLegacyReview?.exportData)return safeLegacy(globalThis.CRICLegacyReview.exportData());
  try{return safeLegacy(JSON.parse(localStorage.getItem(LEGACY_KEY)||'null'));}catch{return {unreadable:true,notes:[]};}
}

export async function collectDossier(protocol,store) {
  globalThis.dispatchEvent(new CustomEvent('cric-review-before-export'));
  const annotations=await import('./annotazioni.js');
  const [annotationArchive,candidate]=await Promise.all([annotations.exportArchive(),fetch('/daiana/manifest.json',{cache:'no-store'}).then(r=>r.ok?r.json():null).catch(()=>null)]);
  return {schema:'cric-review-dossier/2',exportedAt:new Date().toISOString(),purpose:'Revisione qualitativa personale della candidata CRIC. Non è un voto allo studente né una validazione scientifica.',protocolVersion:protocol.version,candidateAtExport:candidate?{version:candidate.version,codeCommit:candidate.codeCommit,contentVersion:candidate.contentVersion}:null,origin:location.origin,answersArchive:store.exportData(),annotationsArchive:annotationArchive,legacyFeedback:legacyData(),coverage:coverage(protocol,store),scope:'Risposte, annotazioni e immagini sono locali. Nessun invio automatico. I vecchi allegati e i video sono riferimenti, da inviare separatamente.'};
}

function pretty(value,question,protocol) {
  if(value===undefined||value===null||value==='')return 'Non risposto';
  const options=question.options||protocol.scales?.[question.scale]?.options||[];
  const label=v=>{const found=options.find(o=>(object(o)?o.value:o)===v);return found?(object(found)?found.label:found):v==='na'?'Non osservabile':v;};
  return Array.isArray(value)?value.map(label):label(value);
}

export async function dossierHTML(data,protocol) {
  const {renderAnnotationSVG}=await import('./annotazioni.js');
  const answers=new Map(data.answersArchive.items.map(i=>[i.key,i.value]));
  const priorities=answers.get('reflection:priorities');
  const prioritySection=`<section><h2>Da queste osservazioni alle prossime modifiche</h2><h3>Da conservare</h3>${block(answers.get('reflection:strength'))}<h3>Le priorità indicate</h3>${Array.isArray(priorities)&&priorities.some(Boolean)?`<ol>${priorities.filter(Boolean).map(p=>`<li>${e(p)}</li>`).join('')}</ol>`:'<p>Non sono state indicate priorità.</p>'}<h3>Prima modifica o verifica proposta</h3>${block(answers.get('reflection:improvement_test'))}<h3>Copertura dei sei corsi</h3><table><thead><tr><th>Corso</th><th>Esito dichiarato</th><th>Facilità</th><th>Osservazioni</th></tr></thead><tbody>${protocol.steps.filter(s=>/^C[1-6]$/.test(s.courseId||'')).map(step=>{const outcome=questionsFor(protocol,step).find(q=>q.id==='outcome');const ease=answers.get(`${step.id}:ease`);return `<tr><td>${e(step.courseId)}</td><td>${e(pretty(answers.get(`${step.id}:outcome`),outcome||{},protocol))}</td><td>${e(ease==='na'?'Non osservato':ease?`${ease}/7`:'Non risposto')}</td><td>${(data.annotationsArchive.entries||[]).filter(a=>a.kind==='annotation'&&a.task?.id===step.id).length}</td></tr>`;}).join('')}</tbody></table><p>Le celle non compilate indicano informazioni mancanti. Non vengono calcolati punteggi complessivi né dedotta l’efficacia didattica.</p></section>`;
  const sections=[];
  for(const step of protocol.steps) {
    const status=answers.get(`${step.id}:status`);
    sections.push(`<section><p class="kicker">${e(step.phase||'Revisione')} · ${e(step.id)}</p><h2>${e(step.title)}</h2><p class="status">${status==='done'?'Passaggio concluso':status==='skipped'?'Non provato / saltato':'Da completare'}</p>${step.goal?`<p>${e(step.goal)}</p>`:''}`);
    for(const question of questionsFor(protocol,step))sections.push(`<h3>${e(question.prompt)}</h3>${block(pretty(answers.get(`${step.id}:${question.id}`),question,protocol))}`);
    sections.push('</section>');
  }
  const entries=data.annotationsArchive.entries||[];
  const figures=entries.map((entry,index)=>{
    let visual='';
    try {const svg=renderAnnotationSVG(entry,entry.image?.dataUrl||null);visual=`<figure>${svg}<figcaption>${entry.image?'Schermata caricata dalla revisora, con i segni tracciati su quell’immagine.':'Riferimenti grafici in coordinate della pagina. Questa tavola non è una schermata del sito.'}</figcaption></figure>`;if(entry.image&&entry.shapes?.length)visual+=`<details><summary>Segni tracciati direttamente sulla pagina, separati dall’immagine</summary><figure>${renderAnnotationSVG(entry)}<figcaption>Coordinate originarie senza sfondo: non è una schermata.</figcaption></figure></details>`;}catch{visual='<p>Anteprima non disponibile: i dati originali restano nel backup JSON.</p>';}
    return `<article class="observation"><p class="kicker">${entry.kind==='draft'?'Bozza':'Osservazione'} ${index+1} · ${e(entry.id)}</p><h3>${e(entry.task?.title||'Revisione libera')}</h3><p>${e(cleanURL(entry.page?.uri||''))}</p><p class="meta">${e(entry.page?.title||'')} · ${e(dateLabel(entry.updatedAt))} · vista ${e(entry.page?.viewport?.width)} × ${e(entry.page?.viewport?.height)} · versione osservata ${e(entry.candidate?.version||'non dichiarata')} ${e(entry.candidate?.codeCommit||'')}</p>${entry.page?.selectedText?`<h4>Testo selezionato</h4>${block(entry.page.selectedText)}`:''}<h4>Che cosa ho osservato</h4>${block(entry.observation?.observed)}<h4>Che cosa mi aspettavo</h4>${block(entry.observation?.expected)}<h4>Impatto</h4>${block(entry.observation?.impact)}<h4>Proposta, se presente</h4>${block(entry.observation?.idea)}${visual}</article>`;
  }).join('');
  const legacy=data.legacyFeedback||{};
  const oldNotes=[...(legacy.notes||[]),...(legacy.unsavedDraft?.text?[{...legacy.unsavedDraft,kind:'Bozza'}]:[])];
  const legacySection=oldNotes.map(note=>`<article><h3>${e(note.course||'Generale')} · ${e(note.kind||'Appunto')}</h3>${block(note.text)}${note.resource?`<p>${e(note.resource)}</p>`:''}${note.action?`<h4>Azione</h4>${block(note.action)}`:''}${note.expected?`<h4>Atteso</h4>${block(note.expected)}`:''}${note.observed?`<h4>Osservato</h4>${block(note.observed)}`:''}${note.attachments?.length?`<p>File da allegare separatamente: ${e(note.attachments.map(f=>f.name).join(', '))}</p>`:''}</article>`).join('');
  const conflicts=data.answersArchive.items.filter(i=>i.key.startsWith('conflict:'));
  return `<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CRIC · Dossier di revisione</title><style>body{margin:0;background:#f6f3eb;color:#272c2a;font:16px/1.7 system-ui,sans-serif}main{max-width:950px;margin:auto;padding:3rem 1.4rem}h1{font:3rem/1.1 Georgia,serif}h2{font:2rem/1.25 Georgia,serif}h3{font-size:1.05rem;margin-bottom:.5rem}h4{font-size:.9rem;margin-bottom:.3rem}.kicker,.meta{font-size:.76rem;color:#59655b;overflow-wrap:anywhere}.kicker{text-transform:uppercase;letter-spacing:.07em}section{border-top:1px solid #c9cfc5;padding:2rem 0}article{padding:1.4rem 0;border-bottom:1px solid #d5d8ce}.answer{white-space:pre-wrap;overflow-wrap:anywhere;background:#fffef9;padding:.9rem 1rem;border-left:3px solid #738b75;margin-bottom:1rem}.status{font-size:.8rem;color:#215951}figure{margin:1rem 0;background:white;overflow:hidden}figure svg{width:100%;height:auto;max-height:700px;object-fit:contain;display:block}figcaption{font-size:.77rem;padding:.7rem;color:#626861}p{overflow-wrap:anywhere}.summary{padding:1.4rem;background:#e8eee6}table{width:100%;border-collapse:collapse;font-size:.85rem}td,th{text-align:left;padding:.6rem;border-bottom:1px solid #d5d8ce}details>summary{cursor:pointer;padding:.7rem 0}.warning{color:#8e2d38}@media print{body{background:white;font-size:10pt}main{max-width:none;padding:0}section,article{break-inside:avoid}h1{font-size:26pt}figure svg{max-height:550px}.answer{background:white}}</style></head><body><main><p class="kicker">CRIC · Una revisione per decidere che cosa migliorare</p><h1>Osservazioni di Daiana</h1><p>${e(dateLabel(data.exportedAt))}</p><div class="summary"><p>${e(data.purpose)}</p><p>${data.coverage.completed.length} passaggi conclusi · ${data.coverage.skipped.length} non provati · ${data.coverage.notFinished.length} da completare · ${data.annotationsArchive.counts?.annotations||0} osservazioni visuali.</p><p>${e(data.scope)}</p><p>Versione all’esportazione: ${e(data.candidateAtExport?.version||'non disponibile')} · ${e(data.candidateAtExport?.codeCommit||'commit non dichiarato')}.</p>${!data.answersArchive.storageAvailable||data.annotationsArchive.storage?.persisted===false?'<p class="warning">Una parte del lavoro era conservata solo in memoria: questo dossier ne preserva la copia esportata.</p>':''}</div>${prioritySection}<section><h2>Come trasformare questi dati in modifiche</h2><p>Raggruppa osservazioni che descrivono lo stesso ostacolo. Conserva pagina, compito, risultato atteso e prova. Distingui esperienza personale, ipotesi e possibile errore scientifico. Scegli i primi tre interventi per impatto e chiarezza della prova; per ognuno scrivi il cambiamento, il responsabile e la prova da ripetere. Mantieni anche ciò che ha aiutato la comprensione.</p><p>La revisione di una sola persona non stima la frequenza dei problemi fra gli studenti. I passaggi non provati e le risposte mancanti non sono giudizi positivi.</p></section>${sections.join('')}<section><h2>Annotazioni e prove visive</h2>${figures||'<p>Nessuna annotazione visuale salvata.</p>'}</section><section><h2>Appunti del quaderno precedente</h2>${legacySection||'<p>Nessun appunto precedente.</p>'}${legacy.unsavedFirstImpression?`<h3>Prima impressione in bozza</h3>${block(legacy.unsavedFirstImpression)}`:''}${legacy.unreadable?'<p class="warning">Archivio precedente non leggibile in questa scheda. Non è stato sovrascritto.</p>':''}</section>${conflicts.length?`<section><h2>Versioni alternative da riconciliare</h2>${conflicts.map(c=>block(c.value)).join('')}</section>`:''}<section><h2>Limiti della raccolta</h2><p>Le immagini sono fornite dalla revisora. I segni sulla pagina conservano coordinate e contesto, ma un cambiamento di impaginazione può spostarli. Per documentare l’aspetto, usa una schermata. Questo file è una copia leggibile; conserva anche il JSON per recuperare i dati e tutte le coordinate.</p><p>Protocollo: ${e(data.protocolVersion)}. Le risposte non dimostrano apprendimento, prontezza commerciale o approvazione scientifica.</p></section></main></body></html>`;
}

export async function exportDossier(format,protocol,store) {
  const data=await collectDossier(protocol,store);
  const stamp=new Date().toISOString().slice(0,10);
  if(format==='json')download(JSON.stringify(data,null,2),'application/json;charset=utf-8',`CRIC-revisione-completa-${stamp}.json`);
  else download(await dossierHTML(data,protocol),'text/html;charset=utf-8',`CRIC-dossier-Daiana-${stamp}.html`);
  return data;
}

export async function importDossier(file,store) {
  if(!file || file.size>160*1024*1024)throw Error('Scegli un backup JSON inferiore a 160 MB.');
  let data;try{data=JSON.parse(await file.text());}catch{throw Error('Il file non contiene un JSON leggibile.');}
  if(data.schema!=='cric-review-dossier/2')throw Error('Questo file non è un backup completo della revisione. Conserva gli appunti precedenti separatamente.');
  validateItems(data.answersArchive);
  const {importArchive}=await import('./annotazioni.js');
  // Il modulo valida l'intero archivio visivo prima di scrivere.
  const annotations=await importArchive(data.annotationsArchive);
  const answers=store.importData(data.answersArchive);
  let legacyAdded=0;
  if(data.legacyFeedback) {
    const incoming=safeLegacy(data.legacyFeedback);
    let existing;
    try{existing=JSON.parse(localStorage.getItem(LEGACY_KEY)||'null');}catch{throw Error('Risposte e annotazioni importate; gli appunti precedenti locali non sono leggibili e non sono stati sovrascritti.');}
    if(existing && (existing.schemaVersion!==1 || !Array.isArray(existing.notes)))throw Error('Risposte e annotazioni importate. Gli appunti precedenti hanno un formato diverso e sono conservati.');
    const saved=existing||{schemaVersion:1,notes:[],draft:{},firstImpression:''};
    const same=(left,right)=>JSON.stringify(safeLegacy({notes:[left]}).notes[0])===JSON.stringify(safeLegacy({notes:[right]}).notes[0]);
    const keepVariant=(note,kind)=>{saved.notes.push({...note,id:`import-${uid()}`,kind:kind||note.kind||'imported-variant',text:note.text||'Bozza importata con contesto o riferimenti ai file',createdAt:note.createdAt||new Date().toISOString()});legacyAdded++;};
    for(const note of incoming.notes||[]) {
      const old=saved.notes.find(n=>n.id===note.id);
      if(!old){saved.notes.push(note);legacyAdded++;}
      else if(!same(old,note))keepVariant(note);
    }
    if(incoming.unsavedDraft&&(incoming.unsavedDraft.text||incoming.unsavedDraft.expected||incoming.unsavedDraft.observed||incoming.unsavedDraft.attachments?.length)){
      const hasDraft=saved.draft&&(saved.draft.text||saved.draft.expected||saved.draft.observed||saved.draft.attachments?.length);
      if(!hasDraft)saved.draft=incoming.unsavedDraft;
      else if(!same(saved.draft,incoming.unsavedDraft))keepVariant(incoming.unsavedDraft,'imported-draft');
    }
    if(incoming.unsavedFirstImpression){
      if(!saved.firstImpression)saved.firstImpression=incoming.unsavedFirstImpression;
      else if(saved.firstImpression!==incoming.unsavedFirstImpression)keepVariant({text:incoming.unsavedFirstImpression,course:'Prima impressione',attachments:[]},'first-impression');
    }
    localStorage.setItem(LEGACY_KEY,JSON.stringify(saved));
  }
  return {answers,annotations,legacyAdded};
}
