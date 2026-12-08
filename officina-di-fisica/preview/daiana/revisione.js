import {createReviewClient} from './review-client.js';
import {createReviewAnnotations} from './review-annotations.js';
import {createAnnotator,exportArchive as exportAnnotations,importArchive as importAnnotations,validateArchive as validateAnnotations} from './annotazioni.js';
import {DOSSIER_SCHEMA,PAGE_SIZE,KIND_LABELS,CATEGORIES,escapeHTML as h,flattenCatalog,expandCorpus,progressIndex,emptyProgress,filterItems,coverage,reviewURL,validateDossier,htmlDossier} from './review-model.js';

const $=id=>document.getElementById(id), client=createReviewClient();
const uuid=()=>crypto.randomUUID();
let catalog,manifest,version='unknown',items=[],corpus=[],corpusLoaded=false,corpusLoading=null,profile=null,progress=new Map(),mode='quick',page=1,selected=null,filtered=[],personalCode='',preferencesTimer,draftTimer,annotationTimer,annotationController=null,annotationSync=null,unsubscribe=null,identityFrozen=false,unsavedDraft=null,lastResource=null,lastSyncError=null,draftDirty=false;
let deviceId;try{deviceId=localStorage.getItem('cric:review:device:v3')||uuid();localStorage.setItem('cric:review:device:v3',deviceId);}catch{deviceId=uuid();}
const device=()=>({id:deviceId,viewport:{width:innerWidth,height:innerHeight},input:matchMedia('(pointer:coarse)').matches?'touch':'pointer',browser:navigator.userAgent.slice(0,250)});
const summaryItem={id:'review:summary',title:'Le tue priorità e ciò che manterresti',description:'Una sintesi utile anche se hai provato solo una parte.',goal:'Scegli al massimo tre miglioramenti. Per ciascuno racconta il problema, chi ne risente e quale risultato vorresti. Aggiungi una cosa che funziona e va preservata.',availability:'idea',kind:'idea',source:'review',countsAsResource:false};
const notice=(id,message)=>{$(id).textContent=message||'';$(id).hidden=!message;};
const request=async url=>{const r=await fetch(url,{cache:'no-store',credentials:'same-origin'});if(!r.ok)throw Error('Non riesco a caricare '+url+'. Riprova fra poco.');return r.json();};
const now=()=>new Date().toISOString();
const currentContext=item=>({resourceId:item.id,title:item.title,route:item.url||'/daiana/',sourceCommit:version,deviceId,device:device()});
function safeRun(work,target='workspace-error'){return Promise.resolve().then(work).catch(error=>{const message=error?.message||'Operazione non riuscita. Il lavoro già salvato resta disponibile.';notice(target,message);if(target==='workspace-error'&&$('resource-dialog').open)notice('resource-error',message);});}
function canWrite(){if(!profile||identityFrozen)throw Error('La sessione è cambiata. Esporta la bozza da questa scheda prima di riprendere il profilo corretto.');}
function preferenceValue(){return {type:'workspace-preferences',mode,lastResource,query:$('search').value,course:$('course-filter').value,section:$('section-filter').value,state:$('state-filter').value,page,updatedAt:now()};}
function savePreferences(){clearTimeout(preferencesTimer);if(!profile||identityFrozen)return;preferencesTimer=setTimeout(()=>safeRun(()=>client.put('workspace:preferences',preferenceValue())),250);}
function filters(){return {mode:mode==='quick'?'quick':'all',query:$('search').value,course:$('course-filter').value,section:$('section-filter').value,state:mode==='pending'?'deferred':$('state-filter').value};}
function updateSaving(status){
  if(profile && (status.identityChanged || (status.profile && status.profile.id!==profile.id))){identityFrozen=true;const message='Il profilo è cambiato in un’altra scheda. Questa scheda conserva la tua bozza e sospende le modifiche: esportala prima di ricaricare.';notice('workspace-error',message);if($('resource-dialog').open)notice('resource-error',message);}
  const messages={guest:'Profilo non collegato',loading:'Carico il tuo percorso…',syncing:'Salvataggio e sincronizzazione in corso…',synced:'Salvato online',offline:'Salvato su questo dispositivo · in attesa di connessione',conflict:'Versioni concorrenti conservate: controllale nella scheda e nel dossier',error:'Salvataggio da controllare'};
  $('save-state').textContent=(messages[status.state]||status.state)+(status.pending?' · '+status.pending+' elementi da inviare':'');
  $('save-state').dataset.state=status.state;
  $('sync-now').hidden=['synced','loading','guest'].includes(status.state)&&!status.pending;
  if(status.error){lastSyncError=status.error;notice('workspace-error',status.error);if($('resource-dialog').open)notice('resource-error',status.error);}else if(!identityFrozen&&lastSyncError){for(const id of ['workspace-error','resource-error'])if($(id).textContent===lastSyncError)notice(id,'');lastSyncError=null;}
  if(profile){progress=progressIndex(client.list(),version);renderList();if(selected)renderResourceState();}
}
async function loadCorpus(){
  if(corpusLoaded)return;
  if(corpusLoading)return corpusLoading;
  const descriptor=items.find(i=>i.children?.format==='cric-corpus-index-v1');
  if(!descriptor)return;
  notice('catalog-status','Carico anche tutti i materiali della banca editoriale…');
  corpusLoading=(async()=>{
    const data=await request(descriptor.children.sourceUrl),records=descriptor.children.recordsPath.split('.').reduce((value,key)=>value?.[key],data);
    corpus=expandCorpus(records,descriptor);corpusLoaded=true;items=flattenCatalog(catalog,corpus);notice('catalog-status','');
  })().catch(error=>{notice('catalog-status','La banca non è stata caricata: '+error.message+' Le risorse native restano disponibili. Premi di nuovo «Tutto il materiale» per riprovare.');}).finally(()=>{corpusLoading=null;renderList();});
  return corpusLoading;
}
function renderList(){
  if(!catalog||!profile)return;
  const known=new Set(items.map(item=>item.id));
  for(const record of client.list()){
    const value=record.value;
    if(!value?.resourceId?.startsWith('uncatalogued:')||known.has(value.resourceId))continue;
    items.push({id:value.resourceId,title:value.title||'Pagina raggiunta durante la prova',description:'Un passaggio incontrato durante la tua revisione, fuori dalla mappa statica. I suoi riscontri restano accessibili qui.',goal:'Descrivi il passaggio effettivo, che cosa ti aspettavi e che cosa ti ha fermato. Conferma soltanto ciò che hai guardato o provato.',url:value.route,availability:'available',kind:'workflow',sectionId:'observed',sectionTitle:'Durante la tua prova',countsAsResource:false});known.add(value.resourceId);
  }
  if(items.some(item=>item.sectionId==='observed')&&!$('section-filter').querySelector('[value="observed"]')){$('section-filter').add(new Option('Durante la tua prova','observed'));}
  const spec=filters();filtered=filterItems(items,spec,progress);
  const totalPages=Math.max(1,Math.ceil(filtered.length/PAGE_SIZE));page=Math.min(Math.max(1,page),totalPages);
  const stats=coverage(filtered,progress);
  $('coverage').innerHTML=[['Guardate',stats.seen],['Provate',stats.tried],['Da riprendere',stats.deferred],['Con feedback',stats.commented]].map(([label,count])=>`<span><b>${count}</b> ${label}</span>`).join('');
  $('coverage').setAttribute('aria-label','Stati delle schede in questa selezione');
  $('result-count').textContent=`${filtered.length.toLocaleString('it-IT')} schede nella selezione · ${stats.unseen.toLocaleString('it-IT')} non confermate come guardate${!corpusLoaded&&mode!=='quick'?' · banca editoriale non ancora caricata':''}`;
  const list=filtered.slice((page-1)*PAGE_SIZE,page*PAGE_SIZE);
  $('resource-list').innerHTML=list.map(item=>{
    const p=progress.get(item.id)||emptyProgress(),tag=item.availability==='draft'?'Bozza consultabile':item.availability==='idea'?'Idea da discutere':'Nella candidata';
    return `<article class="resource-card" data-resource="${h(item.id)}"><div class="card-tags"><span>${h(item.courseId||item.sectionTitle)}</span><span class="${h(item.availability)}">${h(tag)}</span><span>${h(KIND_LABELS[item.kind]||item.kind)}</span></div><h3>${h(item.title)}</h3><p>${h(item.description||item.goal)}</p><div class="card-progress"><span class="${p.seen?'done':''}">${p.seen?'Guardato':'Da guardare'}</span>${item.availability!=='idea'&&item.access!=='author-only'?`<span class="${p.tried?'done':''}">${p.tried?'Provato':'Da provare'}</span>`:''}${p.deferred?'<span class="deferred">Da riprendere</span>':''}${p.commented?`<span>${p.commented} riscontri</span>`:''}${p.previous?'<span>Versione precedente</span>':''}</div><button type="button" data-resource-open="${h(item.id)}">${p.seen||p.tried||p.deferred?'Riprendi la scheda':'Guarda e lascia un feedback'} →</button></article>`;
  }).join('') || '<p class="empty-results">Nessuna scheda con questi filtri. Prova a cambiare ricerca o usa «Azzera filtri». I dati già salvati restano nel tuo percorso.</p>';
  $('page-number').textContent=`Pagina ${page} di ${totalPages}`;$('previous-page').disabled=page===1;$('next-page').disabled=page===totalPages;
}
async function setMode(next,{persist=true}={}){
  const previousMode=mode;mode=next;page=1;
  $('state-filter').disabled=mode==='pending';if(mode==='pending')$('state-filter').value='deferred';else if(previousMode==='pending')$('state-filter').value='all';
  document.querySelectorAll('[data-mode]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.mode===mode)));
  const counts=catalog.counts;
  $('mode-help').textContent=mode==='quick'?'Una selezione per orientarti e fare prove concrete. Puoi fermarti, saltare e riprendere; il resto rimane in «Tutto il materiale».':mode==='complete'?`Tutte le aree, in più sessioni se serve: ${counts.nativeResourcesUnique} contenuti nativi, ${counts.editorialDraftRecords.toLocaleString('it-IT')} elementi della banca in bozza, pagine e strumenti. Ogni scheda conserva il proprio stato.`:mode==='pending'?'Le parti che hai scelto di riprendere, con il motivo. Per vedere anche quelle mai guardate usa il filtro «Non ancora guardati» in Tutto il materiale.':`Cerca liberamente nell’intera candidata: ${counts.nativeResourcesUnique} contenuti nativi e ${counts.editorialDraftRecords.toLocaleString('it-IT')} elementi editoriali, oltre a pagine, strumenti e idee. I gruppi restano distinti; nessuna percentuale fittizia di completamento.`;
  renderList();if(persist)savePreferences();if(mode!=='quick')await loadCorpus();
}
function fillFeedback(value={}){
  $('feedback-category').value=value.category||'problem';
  for(const field of ['text','expected','impact','proposal'])$('feedback-'+field).value=value[field]||'';
  $('feedback-details').open=!!(value.expected||value.impact||value.proposal);
  $('draft-status').textContent=value.text?(value.sourceCommit&&value.sourceCommit!==version?'Bozza di una versione precedente: rileggi il punto nella versione attuale prima di conservarla come nuova osservazione.':'Bozza ritrovata: puoi completarla e conservarla come feedback.'):'';
  unsavedDraft=null;draftDirty=false;
}
function draftValue(){return {type:'feedback-draft',...currentContext(selected),category:$('feedback-category').value,text:$('feedback-text').value,expected:$('feedback-expected').value,impact:$('feedback-impact').value,proposal:$('feedback-proposal').value,updatedAt:now()};}
async function saveDraft(){
  clearTimeout(draftTimer);if(!selected||!profile||(!draftDirty&&!unsavedDraft))return;
  const value=draftValue();unsavedDraft=value;
  try{canWrite();await client.put('draft:'+value.resourceId,value);if(unsavedDraft===value){unsavedDraft=null;draftDirty=false;if(selected?.id===value.resourceId)$('draft-status').textContent='Bozza salvata su questo dispositivo. «Conserva il feedback» la aggiunge ai riscontri.';}}
  catch(error){$('draft-status').textContent='Bozza ancora in questa scheda: '+error.message+' Usa Esporta prima di chiudere.';throw error;}
}
function renderResourceState(){
  if(!selected)return;
  const p=progress.get(selected.id)||emptyProgress();
  $('seen-button').setAttribute('aria-pressed',String(p.seen));$('tried-button').setAttribute('aria-pressed',String(p.tried));
  $('seen-button').disabled=identityFrozen;$('tried-button').disabled=identityFrozen;
  $('resource-state').textContent=[p.opened?'Apertura registrata dalla pagina':'Apertura non confermata dalla pagina',p.seen?'hai confermato di aver guardato':'non ancora confermato come guardato',p.tried?'hai confermato di aver provato':null,p.deferred?'da riprendere: '+(p.deferred.note||{'later':'più tardi','blocked':'blocco incontrato','not-applicable':'non adatto alla prova'}[p.deferred.kind]):null,p.previous?'ci sono riscontri di una versione precedente':null].filter(Boolean).join(' · ');
  const notes=client.list().filter(r=>r.value?.resourceId===selected.id&&(['feedback','annotation'].includes(r.value?.type)||(r.value?.type==='conflict'&&['feedback','feedback-draft','annotation'].includes(r.value?.originalType)))).map(r=>r.value);
  $('saved-feedback').innerHTML=notes.map(value=>`<article class="saved-note"><small>${value.type==='conflict'?'Versione concorrente conservata · ':''}${h(CATEGORIES[value.category]||'Annotazione visiva')} · ${value.sourceCommit===version?'questa versione':'versione precedente o non identificata'}</small><p>${h(value.text||value.entry?.observation?.observed||'Annotazione con segni o schermata')}</p>${value.expected?`<p><b>Mi aspettavo:</b> ${h(value.expected)}</p>`:''}${value.proposal?`<p><b>Proposta:</b> ${h(value.proposal)}</p>`:''}</article>`).join('')||'<p class="muted">Ancora nessun feedback conservato su questa parte. Una bozza non conta come osservazione consegnata.</p>';
}
async function openResource(id){
  if(selected&&$('resource-dialog').open)await saveDraft();
  let item=id===summaryItem.id?summaryItem:items.find(i=>i.id===id);
  if(!item&&id?.startsWith('corpus:')){await loadCorpus();item=items.find(i=>i.id===id);}
  if(!item)throw Error('Questa scheda non è nell’indice corrente. Cerca il materiale nella mappa; i riscontri precedenti restano nel backup.');
  if(annotationController){annotationController.destroy();annotationController=null;}
  $('hub-annotator').hidden=true;$('hub-annotator').replaceChildren();
  selected=item;lastResource=item.id;notice('resource-error','');
  $('resource-title').textContent=item.title;$('resource-description').textContent=item.description||'';$('resource-goal').textContent=item.goal||'Prova questa parte e racconta il percorso che hai fatto.';
  $('resource-meta').textContent=[item.courseId,KIND_LABELS[item.kind]||item.kind,item.availability==='draft'?'BOZZA CONSULTABILE':item.availability==='idea'?'IDEA DA DISCUTERE':'VERSIONE ATTUALE'].filter(Boolean).join(' · ');
  const url=reviewURL(item,location.origin);$('open-resource').hidden=!url;if(url)$('open-resource').href=url;
  $('tried-button').hidden=item.availability==='idea'||item.access==='author-only';
  notice('resource-warning',item.access==='author-only'?'Quest’area è riservata all’autore. Qui puoi commentarne lo scopo; non viene offerto un accesso amministrativo.':item.navigation==='contained'?`Questo elemento è dentro un fascicolo${item.exam?' · simulazione '+item.exam:''}${item.position?' · posizione '+item.position:''}. Apri il PDF e cerca il titolo o numero. Il download non conferma che tu abbia guardato o provato questo quesito.`:item.navigation==='download'||item.kind==='pdf'?'Il PDF si apre o si scarica in un’altra scheda. Al ritorno conferma ciò che hai guardato; per un riscontro preciso indica numero di pagina e passaggio.':item.availability==='idea'?'Questa è una proposta da discutere. Descrivi il bisogno, per chi sarebbe utile e come riconosceresti un miglioramento; non è una funzione già disponibile.':item.isContainer?`Questa scheda è un ingresso a più materiali. La sua conferma non completa i contenuti interni: li trovi singolarmente in «Tutto il materiale».`:item.availability==='draft'?'È una bozza consultabile. Puoi criticarla, confrontarla e proporre cambiamenti; non è un contenuto già approvato.':'');
  $('defer-form').hidden=true;
  fillFeedback(client.get('draft:'+item.id)?.value);renderResourceState();
  history.replaceState(null,'','#'+encodeURIComponent(item.id));savePreferences();
  if(!$('resource-dialog').open)$('resource-dialog').showModal();
  $('resource-dialog').scrollTop=0;$('resource-title').focus({preventScroll:true});
}
async function recordAction(action,confirmed=true,deferred){
  canWrite();const item=selected,at=now(),context=currentContext(item),event={type:'review-event',...context,action,confirmed,at};
  if(action==='deferred')event.deferred=deferred||null;
  await client.put('event:'+uuid(),event);
  const existing=client.get('progress:'+item.id)?.value,base=existing?.sourceCommit===version?existing:{};
  const value={...base,type:'progress',...context};
  if(['opened','seen','tried'].includes(action))value[action+'At']=confirmed?at:null;
  if(action==='deferred')value.deferred=deferred||null;
  await client.put('progress:'+item.id,value);
  progress=progressIndex(client.list(),version);renderList();renderResourceState();
}
function displayCode(code){personalCode=code||personalCode;$('code-display').hidden=!personalCode;$('personal-code').value=personalCode;$('device-status').textContent=client.status().state==='synced'?'Il percorso è salvato online. Conserva il codice e apri lo stesso collegamento sull’altro dispositivo.':'Controlla lo stato di salvataggio prima di cambiare dispositivo. Se serve, conserva anche il backup JSON.';$('device-dialog').showModal();}
async function activate(nextProfile){
  profile=nextProfile;identityFrozen=false;notice('identity-error','');notice('workspace-error','');
  $('welcome').hidden=!!profile;$('review-workspace').hidden=!profile;document.body.classList.toggle('reviewing',!!profile);
  if(!profile)return;
  $('person-name').textContent=profile.name;$('person-role').textContent=profile.role;
  const preferences=client.get('workspace:preferences')?.value;
  if(preferences){mode=['quick','complete','all','pending'].includes(preferences.mode)?preferences.mode:'quick';lastResource=preferences.lastResource;for(const [id,key] of [['search','query'],['course-filter','course'],['section-filter','section'],['state-filter','state']])$(id).value=preferences[key]||'';if(!$('state-filter').value)$('state-filter').value='all';}
  annotationSync?.stop();annotationSync=createReviewAnnotations({client,storageScope:profile.id,deviceId,onStatus:status=>{if(status?.error){notice('workspace-error',status.error);if($('resource-dialog').open)notice('resource-error',status.error);}}});
  safeRun(()=>annotationSync.ready);
  unsubscribe?.();unsubscribe=client.subscribe(updateSaving);
  progress=progressIndex(client.list(),version);await setMode(mode,{persist:false});
  let hash;try{hash=decodeURIComponent(location.hash.slice(1));}catch{hash='';}
  if(hash&&(hash===summaryItem.id||items.some(item=>item.id===hash)||hash.startsWith('corpus:')))await safeRun(()=>openResource(hash));
}
async function archive(){
  if(selected)await saveDraft();
  canWrite();
  await annotationSync?.sync(annotationController);
  const data=await client.exportArchive();
  return {...data,schema:DOSSIER_SCHEMA,profile:{id:profile.id,name:profile.name,role:profile.role,createdAt:profile.createdAt},sourceCommit:version,exportedAt:now(),inventory:{counts:catalog.counts,loadedCorpus:corpusLoaded},annotations:await exportAnnotations({storageScope:profile.id}),...(unsavedDraft?{unsavedDraft}:{})};
}
function download(content,type,extension){const blob=new Blob([content],{type}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='cric-revisione-'+new Date().toISOString().slice(0,10)+'.'+extension;a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);}
async function exportFile(format){
  $('export-state').textContent='Preparo il dossier con le immagini disponibili…';
  let data;
  try{data=await archive();}
  catch(error){
    data={schema:DOSSIER_SCHEMA,profile:{id:profile?.id,name:profile?.name,role:profile?.role},records:client.list(),annotations:await exportAnnotations({storageScope:profile?.id}),sourceCommit:version,exportedAt:now(),unsavedDraft:unsavedDraft||(selected?draftValue():null),warning:error.message};
    $('export-state').textContent='Copia di sicurezza: '+error.message+' Verifica il backup; alcuni allegati online potrebbero non essere disponibili.';
  }
  if(format==='json')download(JSON.stringify(data,null,2),'application/json','json');
  else{await loadCorpus();download(htmlDossier(data,items),'text/html;charset=utf-8','html');}
  if(!data.warning)$('export-state').textContent='File preparato. Aprilo e verifica il contenuto prima di consegnarlo. Il codice personale non è incluso.';
}

$('join-form').addEventListener('submit',event=>{event.preventDefault();safeRun(async()=>{const button=$('join-form').querySelector('button');button.disabled=true;try{const result=await client.join({name:$('reviewer-name').value.trim(),role:$('reviewer-role').value});await activate(result.profile);displayCode(result.resumeCode);}finally{button.disabled=false;}},'identity-error');});
$('resume-form').addEventListener('submit',event=>{event.preventDefault();safeRun(async()=>{const button=$('resume-form').querySelector('button');button.disabled=true;try{const restored=await client.resume($('resume-code').value.trim());$('resume-code').value='';await activate(restored);}finally{button.disabled=false;}},'identity-error');});
document.querySelectorAll('[data-mode]').forEach(button=>button.addEventListener('click',()=>safeRun(()=>setMode(button.dataset.mode))));
document.querySelectorAll('[data-close]').forEach(button=>button.addEventListener('click',()=>$(button.dataset.close).close()));
for(const id of ['search','course-filter','section-filter','state-filter'])$(id).addEventListener(id==='search'?'input':'change',()=>{page=1;renderList();savePreferences();if(mode!=='quick'||$('search').value)safeRun(loadCorpus);});
$('reset-filters').addEventListener('click',()=>{$('search').value='';$('course-filter').value='';$('section-filter').value='';$('state-filter').value='all';page=1;safeRun(()=>setMode('all'));});
$('resource-list').addEventListener('click',event=>{const button=event.target.closest('[data-resource-open]');if(button)safeRun(()=>openResource(button.dataset.resourceOpen));});
$('previous-page').addEventListener('click',()=>{page--;renderList();savePreferences();$('result-count').scrollIntoView({block:'start'});});
$('next-page').addEventListener('click',()=>{page++;renderList();savePreferences();$('result-count').scrollIntoView({block:'start'});});
$('continue-button').addEventListener('click',()=>safeRun(()=>openResource(lastResource||filtered.find(item=>!(progress.get(item.id)||emptyProgress()).seen)?.id||filtered[0]?.id)));
$('summary-button').addEventListener('click',()=>safeRun(()=>openResource(summaryItem.id)));
$('close-resource').addEventListener('click',()=>safeRun(async()=>{await saveDraft();$('resource-dialog').close();}));
$('resource-dialog').addEventListener('cancel',event=>{event.preventDefault();safeRun(async()=>{await saveDraft();$('resource-dialog').close();});});
$('resource-dialog').addEventListener('close',()=>{annotationController?.setMode('navigate');history.replaceState(null,'',location.pathname+location.search);const opener=selected&&document.querySelector('[data-resource-open="'+CSS.escape(selected.id)+'"]');(opener||$('continue-button')).focus({preventScroll:true});});
$('open-resource').addEventListener('click',()=>{if(selected)safeRun(()=>client.put('event:'+uuid(),{type:'review-event',...currentContext(selected),action:'open-requested',at:now(),confirmed:true}));});
$('seen-button').addEventListener('click',()=>safeRun(()=>recordAction('seen',!(progress.get(selected.id)||emptyProgress()).seen)));
$('tried-button').addEventListener('click',()=>safeRun(()=>recordAction('tried',!(progress.get(selected.id)||emptyProgress()).tried)));
$('defer-button').addEventListener('click',()=>{const value=progress.get(selected.id)?.deferred;$('defer-form').hidden=!$('defer-form').hidden;if(!$('defer-form').hidden){$('defer-kind').value=value?.kind||'later';$('defer-note').value=value?.note||'';$('defer-kind').focus();}});
$('defer-form').addEventListener('submit',event=>{event.preventDefault();safeRun(async()=>{await recordAction('deferred',true,{kind:$('defer-kind').value,note:$('defer-note').value.trim(),at:now()});$('defer-form').hidden=true;});});
$('clear-defer').addEventListener('click',()=>safeRun(async()=>{await recordAction('deferred',true,null);$('defer-form').hidden=true;}));
$('feedback-form').addEventListener('input',()=>{draftDirty=true;unsavedDraft=draftValue();$('draft-status').textContent='Conservo la bozza…';clearTimeout(draftTimer);draftTimer=setTimeout(()=>safeRun(saveDraft),250);});
$('feedback-category').addEventListener('change',()=>{const idea=$('feedback-category').value==='idea';$('feedback-text').placeholder=idea?'Quale bisogno non è soddisfatto? In quale situazione ti sarebbe utile una funzione diversa?':'Es. Nella spiegazione, al secondo passaggio, non capisco perché…';if(idea)$('feedback-details').open=true;});
$('feedback-form').addEventListener('submit',event=>{event.preventDefault();safeRun(async()=>{
  canWrite();const value=draftValue();if(!value.text.trim())throw Error('Descrivi almeno l’episodio o il bisogno che vuoi segnalare.');
  const button=$('save-feedback');button.disabled=true;
  try{
    clearTimeout(draftTimer);
    await client.put('draft:'+value.resourceId,value);
    await client.put('feedback:'+uuid(),{...value,type:'feedback',createdAt:now()});
    const same=(a,b)=>a&&b&&['category','text','expected','impact','proposal'].every(key=>a[key]===b[key]);
    const currentDraft=client.get('draft:'+value.resourceId)?.value;
    if(selected?.id===value.resourceId&&same(draftValue(),value)&&(!currentDraft||same(currentDraft,value))){
      await client.put('draft:'+value.resourceId,{...value,text:'',expected:'',impact:'',proposal:'',type:'feedback-draft'});
      if(selected?.id===value.resourceId&&same(draftValue(),value)){fillFeedback();$('draft-status').textContent='Feedback conservato. Puoi aggiungere un altro episodio o passare alla prossima scheda.';}
    }else if(selected?.id===value.resourceId){$('draft-status').textContent='Feedback conservato. Il nuovo testo che stai scrivendo rimane nella bozza.';}
    renderResourceState();
  }finally{button.disabled=false;}
});});
$('annotate-button').addEventListener('click',()=>safeRun(async()=>{canWrite();$('hub-annotator').hidden=false;if(!annotationController){annotationController=createAnnotator({container:$('hub-annotator'),candidate:manifest,task:{id:selected.id,title:selected.title},storageScope:profile.id,onSave:()=>safeRun(()=>annotationSync.sync(annotationController)),onChange:()=>{clearTimeout(annotationTimer);annotationTimer=setTimeout(()=>safeRun(()=>annotationSync.sync(annotationController)),500);}});await annotationController.ready;}$('hub-annotator').scrollIntoView({block:'start'});}));
$('next-resource').addEventListener('click',()=>safeRun(async()=>{await saveDraft();const i=filtered.findIndex(item=>item.id===selected.id),next=filtered[i+1];if(next)await openResource(next.id);else{$('resource-dialog').close();$('result-count').scrollIntoView({block:'start'});}}));
$('device-button').addEventListener('click',()=>displayCode());
$('rotate-code').addEventListener('click',()=>safeRun(async()=>{canWrite();const result=await client.rotateResumeCode();displayCode(result.resumeCode);$('device-status').textContent='Nuovo codice generato: quello precedente non funziona più. Le sessioni già aperte restano attive.';},'device-status'));
$('copy-code').addEventListener('click',()=>safeRun(async()=>{await navigator.clipboard.writeText(personalCode);$('device-status').textContent='Codice copiato. Conservalo in un posto privato.';},'device-status'));
$('sync-now').addEventListener('click',()=>safeRun(()=>client.sync()));
$('export-button').addEventListener('click',()=>{$('export-state').textContent='';$('export-dialog').showModal();});
$('export-json').addEventListener('click',()=>safeRun(()=>exportFile('json'),'export-state'));
$('export-html').addEventListener('click',()=>safeRun(()=>exportFile('html'),'export-state'));
$('import-backup').addEventListener('change',()=>safeRun(async()=>{
  const file=$('import-backup').files?.[0];if(!file)return;canWrite();
  if(file.size>160*1024*1024)throw Error('Backup troppo grande: usa la sincronizzazione del profilo o un archivio più piccolo.');
  const owner=profile.id,data=validateDossier(JSON.parse(await file.text()),profile);
  await Promise.all([client.validateArchive(data),data.annotations?validateAnnotations(data.annotations,{storageScope:owner}):null]);
  canWrite();if(profile.id!==owner)throw Error('Il profilo è cambiato: importazione interrotta.');
  try{
    await client.importArchive(data);canWrite();if(profile.id!==owner)throw Error('Il profilo è cambiato.');
    if(data.annotations)await importAnnotations(data.annotations,{storageScope:owner});
    await annotationSync.sync(annotationController);
  }catch(error){throw Error('Importazione interrotta: alcune voci potrebbero essere state aggiunte. Nessun dato precedente è stato eliminato. Conserva il file originale. '+error.message);}
  progress=progressIndex(client.list(),version);renderList();if(selected){fillFeedback(client.get('draft:'+selected.id)?.value);renderResourceState();}
  $('export-state').textContent='Backup importato per questo profilo. Le copie concorrenti restano conservate; controlla i tuoi riscontri e lo stato online.';$('import-backup').value='';
},'export-state'));
$('switch-person').addEventListener('click',()=>safeRun(async()=>{if(selected)await saveDraft();await annotationSync?.sync(annotationController);await client.sync();const status=client.status();if(status.pending||!['synced','conflict','guest'].includes(status.state)){notice('workspace-error','Prima di cambiare persona completa il salvataggio online oppure esporta una copia. Puoi riprovare il salvataggio da qui.');return;}await client.logout();annotationSync?.stop();unsubscribe?.();annotationController?.destroy();annotationController=null;selected=null;personalCode='';$('personal-code').value='';$('code-display').hidden=true;items=flattenCatalog(catalog,corpus);progress=new Map();mode='quick';page=1;lastResource=null;for(const id of ['search','course-filter','section-filter'])$(id).value='';$('state-filter').value='all';await activate(null);$('reviewer-name').value='';$('reviewer-role').value='';$('reviewer-name').focus();}));
addEventListener('online',()=>safeRun(()=>client.sync()));
addEventListener('focus',()=>{if(profile)safeRun(()=>client.sync());});
addEventListener('beforeunload',event=>{if(unsavedDraft){event.preventDefault();event.returnValue='';}});

for(const button of document.querySelectorAll('#welcome button'))button.disabled=true;
try{
  [catalog,manifest]=await Promise.all([request('/daiana/catalogo.json'),request('/daiana/manifest.json')]);
  version=manifest.codeCommit||manifest.version||'unknown';items=flattenCatalog(catalog);
  $('current-version').textContent=(manifest.version||'Candidata')+' · '+(manifest.codeCommit?manifest.codeCommit.slice(0,10):'prova locale, codice non fissato');
  $('section-filter').innerHTML='<option value="">Tutte le aree</option>'+catalog.sections.map(section=>`<option value="${h(section.id)}">${h(section.title)}</option>`).join('');
  const restored=await client.ready();await activate(restored);
  for(const button of document.querySelectorAll('#welcome button'))button.disabled=false;
  request('/api/health').then(health=>{if(manifest.codeCommit&&health.commit&&manifest.codeCommit!==health.commit){identityFrozen=true;notice('fatal','La pagina e il servizio indicano versioni diverse. Conserva il backup e ricarica prima di continuare: i nuovi riscontri sono sospesi.');}}).catch(()=>{});
}catch(error){notice('fatal',error.message+' Ricarica la pagina per riprovare. La guida e il questionario precedente rimangono disponibili.');}
