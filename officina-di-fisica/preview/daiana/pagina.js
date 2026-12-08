/* Inert outside an explicitly selected review tab. The previous v2 flow stays local. */
const ACTIVE_KEY='cric:daiana:active-task:v2';
const REVIEW_KEY='cric:review:active:v3';
const url=new URL(location.href);
const requested=url.searchParams.get('cric_review');
const requestedItem=url.searchParams.get('cric_review_item');
let reviewContext=null;
try { reviewContext=JSON.parse(sessionStorage.getItem(REVIEW_KEY)||'null'); } catch { /* The URL still activates this tab. */ }
let active=null;
try { active=requested || sessionStorage.getItem(ACTIVE_KEY); } catch { active=requested; }
if ((requestedItem || reviewContext?.resourceId) && !document.getElementById('cric-review-dock')) {
  import('/daiana/review-page.js').then(module=>module.startReviewPage({initialResourceId:requestedItem||reviewContext.resourceId,storedContext:reviewContext,sessionKey:REVIEW_KEY})).catch(()=>{
    const link=document.createElement('a');link.href='/daiana/revisione.html';link.textContent='Il pannello di revisione non è disponibile. Apri il quaderno per conservare i tuoi appunti.';link.id='cric-review-dock';document.body.append(link);
  });
} else if (active && /^[a-zA-Z0-9_-]{1,100}$/.test(active) && !document.getElementById('cric-review-dock')) start(active);

async function start(taskId) {
  try {sessionStorage.setItem(ACTIVE_KEY,taskId);} catch { /* Il pulsante rimane usabile in questa pagina. */ }
  const css=document.createElement('link');css.rel='stylesheet';css.href='/daiana/pagina.css';document.head.append(css);
  const annotationCSS=document.createElement('link');annotationCSS.rel='stylesheet';annotationCSS.href='/daiana/annotazioni.css';document.head.append(annotationCSS);
  const dock=document.createElement('aside');dock.id='cric-review-dock';dock.setAttribute('aria-label','Annotazioni della revisione');
  const trigger=document.createElement('button');trigger.type='button';trigger.id='cric-review-toggle';trigger.textContent='✎ Annota questa pagina';trigger.setAttribute('aria-expanded','false');trigger.setAttribute('aria-controls','cric-review-panel');
  const panel=document.createElement('section');panel.id='cric-review-panel';panel.hidden=true;
  const heading=document.createElement('div');heading.className='cric-review-heading';
  const title=document.createElement('h2');title.textContent='Un’osservazione, un punto preciso.';
  const close=document.createElement('button');close.type='button';close.textContent='Chiudi pannello';close.className='cric-review-small-button';
  heading.append(title,close);
  const taskLabel=document.createElement('p');taskLabel.className='cric-review-task';taskLabel.textContent='Revisione libera';
  const guidance=document.createElement('p');guidance.className='cric-review-help';guidance.textContent='Segna il punto, descrivi che cosa ti aspettavi e che cosa è successo. Puoi anche segnalare qualcosa da conservare.';
  const uncover=document.createElement('button');uncover.type='button';uncover.className='cric-review-small-button';uncover.textContent='Libera la pagina per disegnare';
  const uncoverHelp=document.createElement('p');uncoverHelp.className='cric-review-help';uncoverHelp.textContent='Scegli Area, Pennarello o Punto, poi libera la pagina per raggiungere anche i punti coperti dal pannello. Esc riattiva la navigazione.';
  const container=document.createElement('div');container.id='annotation-panel';
  const footer=document.createElement('div');footer.className='cric-review-footer';
  const back=document.createElement('a');back.href='/daiana/sessione.html#'+encodeURIComponent(taskId);back.textContent='Torna al questionario';
  const stop=document.createElement('button');stop.type='button';stop.className='cric-review-small-button';stop.textContent='Termina annotazioni in questa scheda';
  footer.append(back,stop);panel.append(heading,taskLabel,guidance,uncover,uncoverHelp,container,footer);dock.append(trigger,panel);document.body.append(dock);
  let controller=null,loading=null;
  async function load() {
    if(controller)return controller;
    if(loading)return loading;
    loading=(async()=>{
      try {
        const [module,protocol,candidate]=await Promise.all([import('/daiana/annotazioni.js'),fetch('/daiana/percorso.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('Percorso non disponibile.');return r.json();}),fetch('/daiana/manifest.json',{cache:'no-store'}).then(r=>r.ok?r.json():null).catch(()=>null)]);
        const task=protocol.steps.find(s=>s.id===taskId);
        if(task)taskLabel.textContent=task.title;
        controller=module.createAnnotator({container,targetWindow:window,candidate,task:{id:taskId,number:task?protocol.steps.indexOf(task)+1:null,title:task?.title||'Revisione libera'}});
        await controller.ready;
        return controller;
      } catch(error) {
        container.textContent='Il pannello non si è aperto. Torna al questionario per conservare la tua osservazione; puoi riprovare ricaricando questa pagina.';
        throw error;
      }
    })();
    return loading;
  }
  function hide(navigate=true){if(navigate)controller?.setMode('navigate');panel.hidden=true;trigger.setAttribute('aria-expanded','false');trigger.textContent='✎ Riapri gli appunti';trigger.focus({preventScroll:true});}
  trigger.addEventListener('click',()=>{if(!panel.hidden){hide();return;}panel.hidden=false;trigger.setAttribute('aria-expanded','true');load().catch(()=>{});close.focus({preventScroll:true});});
  close.addEventListener('click',()=>hide());
  uncover.addEventListener('click',()=>hide(false));
  document.addEventListener('keydown',event=>{if(event.key==='Escape'&&!panel.hidden){event.preventDefault();hide();}});
  stop.addEventListener('click',async()=>{
    controller?.setMode('navigate');
    if(controller){
      try{
        const archive=await controller.exportData();
        if(archive.storage?.persisted===false){guidance.textContent='Ci sono dati conservati soltanto in questa scheda. Usa «Esporta backup annotazioni» qui sotto prima di chiuderla. Il pannello resta aperto per proteggere il lavoro.';panel.hidden=false;trigger.setAttribute('aria-expanded','true');return;}
      }catch{guidance.textContent='Non ho potuto confermare il salvataggio. Esporta il backup da questo pannello prima di chiudere la scheda.';return;}
    }
    if(controller?.getDraft){const draft=controller.getDraft();if(draft?.observation?.observed || draft?.shapes?.length || draft?.image){if(!confirm('Chiudere le annotazioni in questa scheda? Gli appunti già salvati restano nel quaderno. Verifica di aver conservato la bozza.'))return;}}
    controller?.destroy();try{sessionStorage.removeItem(ACTIVE_KEY);}catch{}
    const clean=new URL(location.href);clean.searchParams.delete('cric_review');history.replaceState(history.state,'',clean);dock.remove();
  });
}
