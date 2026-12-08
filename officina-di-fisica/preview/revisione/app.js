import {connectCore, openDemoNotebook, originalMaterial, measureBuoyancy, saveNotebook,
  listNotebook, openCase, originalUrl, nativeCaseUrl} from './core-adapter.js';
import {ascoltaCambioAccesso, segnalaCambioAccesso} from '/js/recupero/bozza.js';

const $ = selector => document.querySelector(selector);
const escape = text => String(text ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt = value => new Intl.NumberFormat('it-IT',{maximumFractionDigits:2}).format(value);
const ids = ['problema','densita','equilibrio','calcolo','variazione','errori','prova','quaderno'];
const labels = ['La domanda','La densità','Le due forze','Il calcolo','Cambia la densità','Gli errori','Prova tu','Il tuo appunto'];
let lesson, session, loadedSession, observer, statusTimer, saving = false, changeRevision = 0, scrollScheduled = false;
const state = {variant: new URLSearchParams(location.search).get('vista') === 'affiancata' ? 'affiancata' : 'racconto',
  current:'problema', density:800, volume:450, prediction:'', densityPrediction:'', answer:'',
  attempts:[], hintsOpened:0, solutionOpened:false, note:'', dirty:false, forceFraction:.8, volumeAnswer:'', lastCase:null};

function notify(message) { clearTimeout(statusTimer); $('#status').textContent=message; statusTimer=setTimeout(()=>$('#status').textContent='',6000); }
function markDirty(){state.dirty=true;changeRevision++; $('#save-state') && ($('#save-state').textContent='Modifiche da conservare.');}
function handleError(error, element) {
  const message=error.message || 'Non riesco a completare questa operazione. Riprova.';
  if(element) {element.textContent=message; element.classList.add('error');} else notify(message);
  if(/account è cambiato/i.test(message)) clearPrivateView();
}
function clearPrivateView(){
  state.prediction='';state.densityPrediction='';state.answer='';state.attempts=[];state.hintsOpened=0;state.solutionOpened=false;state.note='';state.lastCase=null;state.dirty=false;state.volumeAnswer='';state.density=800;state.volume=450;state.current='problema';state.forceFraction=.8;
  changeRevision++;observer?.disconnect();$('#sections').replaceChildren();$('#companion-values').replaceChildren();$('.resume-latest').hidden=true;
  $('#reading-layout').hidden=true;$('#notebook-dialog').open && $('#notebook-dialog').close();$('#notebook-list').replaceChildren();
  $('#access-panel').hidden=false;$('#access-message').textContent='La sessione è cambiata. Riapri la pagina per usare il quaderno dell’account attuale.';
}
async function checkSession(){
  if(!loadedSession) return true;
  try{
    const response=await fetch('/api/state',{credentials:'same-origin',cache:'no-store'});
    if(!response.ok)return false;
    const now=await response.json();
    if(!now || !Object.hasOwn(now,'user') || !(typeof now.draftSession==='string'||now.draftSession===null))return false;
    if(now.draftSession!==loadedSession){clearPrivateView();return false;}
    return true;
  }catch {return false; /* Do not expose a previously hidden private view until the session can be checked. */}
}

function predictionMarkup(data, key){return `<fieldset class="prediction"><legend>${escape(data.prompt)}</legend><div class="choice-row">${data.options.map(o=>`<button type="button" data-prediction="${key}" data-value="${escape(o.value)}" aria-pressed="false">${escape(o.label)}</button>`).join('')}</div><p class="small">Una previsione per orientare il ragionamento. Non è un voto.</p><p class="feedback" id="${key}-feedback" role="status"></p></fieldset>`;}
function figureMarkup(kind, caption){return `<figure class="lesson-figure reading-illustration"><canvas data-diagram="${kind}" role="img"></canvas><figcaption>${caption}</figcaption></figure>`;}
function forceMarkup(){return `<div class="inline-experiment"><h3>Che cosa succede alle due forze?</h3><p>Confronta tre posizioni dello stesso blocco. Il suo peso resta identico; cambia l’acqua esclusa.</p><div class="choice-row" role="group" aria-label="Posizioni da confrontare"><button data-force="0.5" aria-pressed="false">Metà immerso</button><button data-force="0.8" aria-pressed="true">Quattro quinti</button><button data-force="1" aria-pressed="false">Tutto immerso</button></div><figure><canvas data-diagram="forces" role="img"></canvas><figcaption id="force-caption"></figcaption></figure><p class="small">Confronto statico delle forze in posizioni imposte. Non simula il movimento del blocco.</p></div>`;}
function experimentMarkup(){return `<div class="inline-experiment" id="density-experiment"><h3>Stesso volume. Un materiale più denso.</h3><p>Il blocco resta da 450 cm³. L’acqua resta a 1000 kg/m³.</p><figure><canvas data-diagram="experiment" role="img"></canvas><figcaption id="experiment-caption"></figcaption></figure><label class="control-label" for="density">Densità del blocco <output for="density" id="density-output">800 kg/m³</output></label><input id="density" type="range" min="600" max="950" step="50" value="800" aria-describedby="density-context"><div class="range-ends"><span>600 kg/m³</span><span>950 kg/m³</span></div><div class="short-actions"><button data-density="800">Ritorna a 800</button><button data-density="900">Confronta con 900</button></div><div class="measure-pair" id="experiment-values"></div><p id="density-context" class="observe-message"></p></div>`;}
function exerciseMarkup(){return `<form class="exercise" id="answer-form"><label for="answer">Volume emerso</label><div class="answer-row"><input id="answer" type="text" inputmode="decimal" maxlength="64" autocomplete="off" aria-describedby="answer-unit answer-feedback"><span id="answer-unit" class="unit">cm³</span><button class="primary" type="submit">Controlla il risultato</button></div><p class="feedback" id="answer-feedback" role="status"></p><p class="small">Il controllo confronta il numero. Per motivare i passaggi, <a href="#quaderno">scrivi il perché nel tuo appunto</a>.</p><div class="help-actions"><button type="button" class="plain" id="hint-button">Mi serve un indizio</button><button type="button" class="plain" id="solution-button">Leggi la soluzione</button></div><div id="hints"></div><div id="solution" class="solution" hidden></div></form><section id="volume-transfer" class="transfer-variant" hidden><h3>Un ultimo confronto</h3><p>${escape(lesson.volumeTransfer.prompt)}</p><div class="choice-row">${lesson.volumeTransfer.options.map(o=>`<button data-volume-answer="${o.value}" aria-pressed="false">${escape(o.label)}</button>`).join('')}</div><p id="volume-feedback" class="feedback" role="status"></p></section>`;}
function notebookMarkup(){return `<ul class="summary-list" id="trace-summary"></ul><form id="notebook-form" class="notebook-form"><label for="personal-note">La frase che vuoi ritrovare</label><textarea id="personal-note" maxlength="600" placeholder="Un passaggio che hai capito, un errore da riconoscere o un dubbio che rimane."></textarea><p class="small">Puoi scrivere fino a 600 caratteri. Si conserva anche la traccia dei tuoi tentativi e degli aiuti aperti.</p><div class="save-row"><button type="submit" class="primary" id="save-note">Conserva nel quaderno</button><span id="save-state" class="small">Il salvataggio avviene quando premi questo pulsante.</span></div><p id="save-feedback" class="saved-receipt" role="status"></p></form>`;}

function renderSections(){
  $('#section-links').innerHTML=ids.map((id,i)=>`<a href="#${id}">${labels[i]}</a>`).join('');
  $('#sections').innerHTML=lesson.sections.map((s,i)=>{
    let html=s.html;
    if(s.id==='problema') html=`<div class="prose">${html}</div>${predictionMarkup(lesson.prediction,'initial')}`;
    else if(s.id==='densita') html=`<div class="prose">${html}</div>${figureMarkup('density','A parità di volume, il blocco contiene otto decimi della massa dell’acqua. Il rapporto 800/1000 non è la massa del piccolo blocco.')}`;
    else if(s.id==='equilibrio') {
      html=`<div class="prose">${s.introHtml}</div><span data-companion-ready aria-hidden="true"></span>${forceMarkup()}<div class="prose">${s.bodyHtml}</div>`;
    }
    else if(s.id==='calcolo') html=`<div class="prose">${s.introHtml}</div><span data-companion-ready aria-hidden="true"></span>${figureMarkup('result','Dieci fasce uguali: otto sotto l’acqua e due sopra. Per il prisma a sezione costante, le proporzioni delle altezze coincidono con quelle dei volumi.')}<p class="prediction-recall" id="prediction-recall"></p><div class="prose">${s.bodyHtml}</div>`;
    else if(s.id==='variazione') html=`<div class="prose">${s.introHtml || ''}</div>${predictionMarkup(lesson.comparisonPrediction,'comparison')}${experimentMarkup()}<span data-companion-calculation aria-hidden="true"></span><div class="prose">${s.bodyHtml || html}</div>`;
    else if(s.id==='prova') html=`<div class="prose">${html}</div>${exerciseMarkup()}`;
    else if(s.id==='quaderno') html=`<div class="prose">${html}</div>${notebookMarkup()}`;
    else html=`<div class="prose">${html}</div>`;
    const title=s.title.replace(/^\d+\.\s*/,'');
    return `<section id="${s.id}" class="lesson-section" aria-labelledby="heading-${s.id}"><div class="section-heading"><h2 id="heading-${s.id}" tabindex="-1">${escape(title)}</h2></div>${html}</section>`;
  }).join('');
  for(const node of document.querySelectorAll('[data-math]')) {
    if(window.katex) window.katex.render(node.dataset.math,node,{displayMode:true,throwOnError:false,output:'htmlAndMathml',trust:false});
    else node.textContent=node.dataset.math;
  }
  bindInteractions();
  observer?.disconnect();
  paintAll();updateTrace();updateReadingPosition();
}

function updateReadingPosition(){
  if($('#reading-layout').hidden || state.variant==='attuale' || $('#notebook-dialog').open)return;
  const sections=[...document.querySelectorAll('.lesson-section')];
  const readingLine=Math.min(innerHeight*.28,220);
  const current=sections.filter(section=>section.getBoundingClientRect().top<=readingLine).at(-1)||sections[0];
  if(current) state.current=current.id;
  updateCompanion();
}

// Quantitative diagrams: rendered from the native equilibrium reading. These
// canvases express the teaching model; they are not decorative illustration.
function draw(canvas, {kind='result', density=800, volume=450, forcedFraction=null}={}){
  if(!canvas || !canvas.isConnected || canvas.clientWidth<10) return;
  const w=canvas.clientWidth,h=canvas.clientHeight||260,dpr=Math.min(devicePixelRatio||1,2);
  canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);
  const ctx=canvas.getContext('2d');ctx.scale(dpr,dpr);ctx.clearRect(0,0,w,h);
  const values=measureBuoyancy(density,volume),unknown=kind==='question';
  const waterY=h*.40,x=w*.39,bw=Math.min(90,w*.26),bh=Math.min(145,h-waterY-36);
  const f=unknown?.5:(forcedFraction??values.immersedPercent/100),top=waterY-bh*(1-f),bottom=top+bh;
  const colors={ink:'#221c30',water:'#d5e9ed',line:'#1b6267',block:'#d7c7f1',wet:'#a3c6d1',purple:'#5936ae',red:'#933448'};
  function line(x1,y1,x2,y2,color=colors.ink,width=1){ctx.strokeStyle=color;ctx.lineWidth=width;ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.stroke();}
  function text(value,tx,ty,{color=colors.ink,size=14,align='left',weight=500}={}){ctx.fillStyle=color;ctx.font=`${weight} ${size}px "Work Sans",Arial`;ctx.textAlign=align;ctx.fillText(value,tx,ty);}
  function arrow(ax,from,to,color){line(ax,from,ax,to,color,3);const direction=Math.sign(to-from);line(ax-5,to-direction*8,ax,to,color,3);line(ax+5,to-direction*8,ax,to,color,3);}
  if(kind==='density'){
    const barW=Math.min(80,w*.21),barH=150,left=w*.23,right=w*.65,base=h-50;
    ctx.fillStyle=colors.block;ctx.fillRect(left,base-barH*.8,barW,barH*.8);
    ctx.fillStyle=colors.water;ctx.fillRect(right,base-barH,barW,barH);
    line(left,base,left+barW,base);line(right,base,right+barW,base);
    text('800 kg',left+barW/2,base-barH*.8-12,{align:'center',weight:650});text('1000 kg',right+barW/2,base-barH-12,{align:'center',weight:650});
    text('Materiale',left+barW/2,base+25,{align:'center',size:13});text('Acqua',right+barW/2,base+25,{align:'center',size:13});
    text('Massa in 1 m³ di ciascun materiale',w/2,25,{align:'center',size:w<320?12:14});
    canvas.setAttribute('aria-label','A parità di volume, un metro cubo del materiale ha massa 800 kg e un metro cubo d’acqua ha massa 1000 kg. Barre in proporzione 8 a 10.');return;
  }
  ctx.fillStyle=colors.water;ctx.fillRect(w*.08,waterY,w*.84,h-waterY-24);
  line(w*.08,waterY,w*.92,waterY,colors.line,1.7);
  ctx.fillStyle=colors.block;ctx.fillRect(x,top,bw,bh);
  ctx.fillStyle=colors.wet;ctx.fillRect(x,waterY,bw,bh*f);
  ctx.strokeStyle=colors.ink;ctx.lineWidth=1.5;ctx.strokeRect(x,top,bw,bh);
  if(!unknown && kind!=='forces') for(let i=1;i<10;i++)line(x,top+bh*i/10,x+bw,top+bh*i/10,'#4e54756b',1);
  text('acqua',w*.08,waterY-11,{color:colors.line,size:13});
  if(kind==='forces'){
    const base=top+bh*.5,pLength=50,sLength=pLength*f/(values.immersedPercent/100);
    arrow(x+bw*.5,base,base-sLength,colors.line);arrow(x+bw*.5,base,base+pLength,colors.red);
    text('S',x+bw*.5-17,base-sLength-8,{color:colors.line,weight:700,size:17});
    text('P',x+bw*.5+9,base+pLength+12,{color:colors.red,weight:700,size:17});
    const comparison=f<.8?'Spinta minore del peso':f>.8?'Spinta maggiore del peso':'Spinta uguale al peso';
    text(comparison,w/2,h-4,{align:'center',size:w<320?12:14,weight:600});
    canvas.setAttribute('aria-label',`Blocco con ${fmt(f*100)}% del volume immerso. ${comparison}. Il peso resta invariato; la lunghezza della freccia della spinta segue il volume immerso.`);return;
  }
  const lx=x+bw+12, labelX=Math.min(lx,w-70),aboveY=Math.max(22,top+bh*(1-f)/2),underY=waterY+bh*f*.55;
  line(x+bw+4,aboveY,labelX,aboveY,colors.purple,1);
  text(unknown?'emerso?':`${fmt(values.emergedPercent)}%`,labelX+3,aboveY+4,{color:colors.purple,size:w<330?13:15,weight:650});
  text(unknown?'immerso?':`${fmt(values.immersedPercent)}%`,labelX+3,underY,{color:colors.line,size:w<330?13:15,weight:650});
  if(!unknown) text(`${fmt(volume)} cm³ in tutto`,w/2,h-3,{align:'center',size:13});
  canvas.setAttribute('aria-label',unknown?'Schema qualitativo: parte emersa sopra la superficie, parte immersa sotto. La frazione resta da determinare.':`Prisma in equilibrio: ${fmt(values.immersedPercent)} per cento immerso e ${fmt(values.emergedPercent)} per cento emerso. Su ${fmt(volume)} centimetri cubi totali: ${fmt(values.immersed)} immersi e ${fmt(values.emerged)} emersi.`);
}
function measureMarkup(v){return `<p>Parte immersa<strong>${fmt(v.immersed)} <small>cm³</small></strong><span>${fmt(v.immersedPercent)}% del blocco</span></p><p>Parte emersa<strong>${fmt(v.emerged)} <small>cm³</small></strong><span>${fmt(v.emergedPercent)}% del blocco</span></p>`;}
function paintAll(){
  draw($('#hero-canvas'),{kind:'question'});
  document.querySelectorAll('[data-diagram]').forEach(canvas=>{
    const kind=canvas.dataset.diagram;
    draw(canvas,{kind, density:kind==='experiment'?state.density:800,volume:450,forcedFraction:kind==='forces'?state.forceFraction:null});
  });
  updateExperiment();updateForces();updateCompanion();
}
function updateForces(){
  const f=state.forceFraction;
  if(!$('#force-caption'))return;
  $('#force-caption').textContent=f<.8?'La metà del blocco esclude troppo poca acqua. Senza altri sostegni, il peso prevale e l’accelerazione è verso il basso.':f>.8?'Tutto il blocco esclude più acqua del necessario. Senza altre forze, la spinta prevale e l’accelerazione è verso l’alto.':'A quattro quinti la spinta sostiene esattamente il peso. Questa è la posizione di equilibrio del nostro blocco.';
  document.querySelectorAll('[data-force]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.force)===f)));
  draw($('[data-diagram=forces]'),{kind:'forces',forcedFraction:f});
}
function updateExperiment(){
  if(!$('#density'))return;
  const v=measureBuoyancy(state.density,state.volume);
  $('#density').value=state.density;$('#density-output').textContent=`${fmt(state.density)} kg/m³`;
  $('#experiment-values').innerHTML=measureMarkup(v);
  $('#experiment-caption').textContent=`Geometria in scala: ${fmt(v.immersedPercent)}% sotto l’acqua, ${fmt(v.emergedPercent)}% sopra. Il volume totale rimane ${fmt(v.volume)} cm³.`;
  $('#density-context').textContent=state.density===800?'Il caso iniziale: otto decimi sotto l’acqua, due decimi sopra.':state.density>800?`Più densità, più peso da sostenere: emerge meno del caso iniziale. A ${fmt(state.density)} kg/m³ restano fuori ${fmt(v.emerged)} cm³.`:`Meno densità, meno peso da sostenere: serve spostare meno acqua. Restano fuori ${fmt(v.emerged)} cm³.`;
  draw($('[data-diagram=experiment]'),{kind:'experiment',density:state.density,volume:state.volume});
}
function updateCompanion(){
  const current=state.current;
  document.querySelectorAll('#section-links a').forEach(a=>a.setAttribute('aria-current',String(a.hash===`#${current}`)));
  if(!$('#companion-canvas'))return;
  const i=ids.indexOf(current);$('#companion-label').textContent=labels[i]||labels[0];
  const section=document.getElementById(current), readingLine=Math.min(innerHeight*.28,220);
  const marker=section?.querySelector('[data-companion-ready]');
  const activeDetail=[...(section?.querySelectorAll('details[open]')||[])].find(detail=>{
    const box=detail.getBoundingClientRect();return box.top<innerHeight*.8 && box.bottom>readingLine;
  });
  const beforeModel=marker && marker.getBoundingClientRect().top>readingLine;
  const figure=$('#companion-canvas').closest('figure');
  // Keep the side figure on the same case and after its derivation. Optional
  // examples have their own data; never accompany them with the main result.
  figure.hidden=!!activeDetail||!!beforeModel;
  if(activeDetail||beforeModel){
    $('#companion-values').replaceChildren();$('#companion-values').hidden=true;
    $('#companion-thought').textContent=activeDetail
      ? 'Questo approfondimento usa ipotesi e dati propri. Segui i valori riportati nel testo.'
      : current==='calcolo'?'Ricava prima il volume immerso. Il risultato e il disegno si incontrano alla fine del calcolo.'
      :'Il peso riguarda tutto il blocco; la spinta dipende dal liquido spostato. Individua prima le due forze.';
    $('#companion-label').textContent=activeDetail?activeDetail.querySelector('summary').textContent:labels[i];
    return;
  }
  const calculationMarker=section?.querySelector('[data-companion-calculation]');
  const fixedVariationCase=current==='variazione'&&calculationMarker&&calculationMarker.getBoundingClientRect().top<=readingLine;
  let kind=current==='problema'||current==='prova'?'question':current==='densita'?'density':current==='equilibrio'?'forces':'result';
  let density=fixedVariationCase?900:current==='variazione'||current==='quaderno'?state.density:800;
  const volume=current==='quaderno'?state.volume:450;
  draw($('#companion-canvas'),{kind,density,volume,forcedFraction:kind==='forces'?state.forceFraction:null});
  const thoughts={problema:'Cerchiamo ciò che resta fuori: la parte emersa. Il volume totale è già noto.',densita:'Stesso volume, massa diversa. Il rapporto tra le densità confronta i materiali.',equilibrio:'Il peso riguarda tutto il blocco. La spinta dipende solo dall’acqua spostata.',calcolo:'Prima troviamo la parte immersa. Poi la sottraiamo dal volume totale.',variazione:'Una sola variabile cambia: la densità. Il blocco mantiene le stesse dimensioni.',errori:'Accanto a ogni simbolo chiediti: volume di che cosa? Densità di chi?',prova:'Qui il blocco è da 500 cm³. Prova a scegliere da solo i passaggi: la soluzione si apre su richiesta.',quaderno:'Conserva il passaggio utile e il tuo tentativo. Li ritroverai insieme al caso.'};
  $('#companion-thought').textContent=fixedVariationCase?'Qui il calcolo usa il blocco da 900 kg/m³ in acqua: il disegno accompagna questi dati. Il cursore resta disponibile più sopra.':thoughts[current];
  if(fixedVariationCase)$('#companion-label').textContent='Il calcolo a 900 kg/m³';
  $('#companion-caption').textContent=kind==='question'?'Schema qualitativo: la quota è da trovare.':kind==='density'?'Il confronto si riferisce a volumi uguali.':kind==='forces'?$('#force-caption').textContent:fixedVariationCase?'Caso del calcolo: 450 cm³ totali, 405 cm³ immersi e 45 cm³ emersi.':current==='variazione'?$('#experiment-caption').textContent:'Prisma di sezione costante. Le fasce hanno volume uguale.';
  $('#companion-values').innerHTML=['calcolo','variazione','quaderno'].includes(current)?measureMarkup(measureBuoyancy(density,volume)):'';
  $('#companion-values').hidden=!['calcolo','variazione','quaderno'].includes(current);
}

function updateTrace(){
  if(!$('#trace-summary'))return;
  const recall=$('#prediction-recall');
  if(recall) recall.textContent=state.prediction
    ? `Avevi previsto: «${state.prediction}». Ora il disegno mostra otto decimi immersi. Quale passaggio conferma la tua idea o ti fa cambiarla?`
    : 'Ora confronta il risultato con la tua prima idea: otto decimi del blocco sono immersi.';
  const last=state.attempts.at(-1),v=measureBuoyancy(state.density,state.volume);
  $('#trace-summary').innerHTML=`<li><span>Previsione iniziale.</span> ${escape(state.prediction||'Non ancora formulata.')}</li><li><span>Il caso esplorato.</span> Densità ${fmt(state.density)} kg/m³, volume ${fmt(state.volume)} cm³; ${fmt(v.emerged)} cm³ emersi.</li><li><span>Il problema da 500 cm³.</span> ${last?`${escape(last.value)} cm³ · ${last.correct===true?'risposta corretta':last.correct===false?'tentativo da rivedere':'tentativo non verificato'} · ${last.assisted?'dopo feedback o aiuto':'prima del feedback o di un aiuto'}.`:'Nessun tentativo ancora.'}</li><li><span>Aiuti consultati.</span> ${state.hintsOpened} ${state.hintsOpened===1?'indizio':'indizi'}${state.solutionOpened?' e soluzione aperta':''}.</li>`;
}
function choosePrediction(key, value, button){
  const data=key==='initial'?lesson.prediction:lesson.comparisonPrediction;
  const label=data.options.find(o=>o.value===value)?.label||value;
  if(key==='initial')state.prediction=label;else state.densityPrediction=label;
  document.querySelectorAll(`[data-prediction="${key}"]`).forEach(b=>b.setAttribute('aria-pressed',String(b===button)));
  $(`#${key}-feedback`).textContent=key==='initial'?'Tieni a mente questa idea. Ora vediamo che cosa sostiene il blocco.':'Ora sposta la densità da 800 a 900 e confronta ciò che osservi con la previsione.';
  markDirty();updateTrace();
}
function answerFeedback(value,assisted){
  const f=lesson.transfer.feedback;
  if(Math.abs(value-lesson.transfer.expected)<=lesson.transfer.tolerance)return assisted?f.correctAssisted:f.correctAutonomous;
  for(const key of ['immersedInstead','fractionInstead','percentageInstead','previousCase'])if(Math.abs(value-f[key].value)<=.01)return f[key].message;
  return f.generic;
}
function submitAnswer(event){
  event.preventDefault();state.answer=$('#answer').value.trim();
  const text=state.answer.replace(',','.');
  if(!text){$('#answer-feedback').textContent=lesson.transfer.feedback.empty;return;}
  if(!/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(text)||!Number.isFinite(Number(text))){$('#answer-feedback').textContent=lesson.transfer.feedback.invalid;return;}
  if(state.attempts.length>=12){$('#answer-feedback').textContent='Hai già conservato dodici tentativi in questa traccia. Rileggi il ragionamento e annota che cosa è cambiato.';return;}
  const value=Number(text),correct=Math.abs(value-lesson.transfer.expected)<=lesson.transfer.tolerance,assisted=state.hintsOpened>0||state.solutionOpened||state.attempts.length>0;
  state.attempts.push({value:state.answer,assisted,correct});
  $('#answer-feedback').textContent=answerFeedback(value,assisted);$('#answer-feedback').classList.toggle('error',!correct);
  $('#volume-transfer').hidden=!correct&&!state.solutionOpened;markDirty();updateTrace();
}
function showHints(){
  state.hintsOpened=Math.min(2,state.hintsOpened+1);renderHints();markDirty();updateTrace();
}
function renderHints(){
  $('#hints').innerHTML=lesson.transfer.hints.slice(0,state.hintsOpened).map((text,i)=>`<p class="hint"><strong>Indizio ${i+1}.</strong> ${escape(text)}</p>`).join('');
  $('#hint-button').textContent=state.hintsOpened===0?'Mi serve un indizio':state.hintsOpened===1?'Un altro indizio':'Hai aperto entrambi gli indizi';
  $('#hint-button').disabled=state.hintsOpened>=2;
}
function showSolution(){
  state.solutionOpened=true;renderSolution();markDirty();updateTrace();
}
function renderSolution(){
  $('#solution').hidden=!state.solutionOpened;$('#solution-button').textContent=state.solutionOpened?'Soluzione aperta':'Leggi la soluzione';if(!state.solutionOpened)return;
  const s=lesson.transfer.solution;
  $('#solution').innerHTML=`<p><strong>La parte immersa:</strong> ${escape(s.immersed)}.</p><p><strong>La parte emersa:</strong> ${escape(s.emerged)}.</p><p>${escape(s.meaning)}</p><p class="small">Soluzione consultata. Un tentativo successivo in questa traccia sarà indicato come aiutato.</p>`;
  $('#solution-button').textContent='Soluzione aperta';$('#volume-transfer').hidden=false;
}
function renderVolumeFeedback(){
  const value=state.volumeAnswer;
  document.querySelectorAll('[data-volume-answer]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.volumeAnswer===value)));
  if(!value){$('#volume-feedback').textContent='';return;}
  const correct=value===lesson.volumeTransfer.expected;
  $('#volume-feedback').textContent=lesson.volumeTransfer.feedbackByChoice?.[value] || lesson.volumeTransfer.feedback;
  $('#volume-feedback').classList.toggle('error',!correct);
}
function confirmReplace(){
  return new Promise(resolve=>{
    const dialog=document.createElement('dialog');
    dialog.setAttribute('aria-labelledby','replace-title');
    dialog.innerHTML='<h2 id="replace-title">Hai un appunto da conservare</h2><p>Riaprendo un’altra traccia, le modifiche ancora da salvare saranno sostituite. Puoi tornare alla pagina e conservarle prima.</p><div class="choice-row"><button data-keep class="primary">Torna al mio lavoro</button><button data-replace>Riapri la traccia salvata</button></div>';
    const finish=value=>{dialog.close();dialog.remove();if(!value){$('#notebook-dialog').close();$('#personal-note')?.focus();}resolve(value);};
    dialog.querySelector('[data-keep]').addEventListener('click',()=>finish(false));
    dialog.querySelector('[data-replace]').addEventListener('click',()=>finish(true));
    dialog.addEventListener('cancel',e=>{e.preventDefault();finish(false);});
    document.body.append(dialog);dialog.showModal();
  });
}

async function save(event){
  event.preventDefault();if(saving)return;
  state.note=$('#personal-note').value;const button=$('#save-note');saving=true;button.disabled=true;button.textContent='Conservo il tuo lavoro…';
  const errorNode=$('#save-feedback');errorNode.textContent='';
  const revisionAtSave=changeRevision;
  const payload={density:state.density,volume:state.volume,step:state.current,stepTitle:labels[ids.indexOf(state.current)]||'Il tuo appunto',prediction:state.prediction,personalNote:state.note,trace:{answer:state.answer,attempts:state.attempts.map(a=>({...a})),hintsOpened:state.hintsOpened,solutionOpened:state.solutionOpened,densityPrediction:state.densityPrediction,variant:state.variant,volumeAnswer:state.volumeAnswer,forceFraction:state.forceFraction}};
  try{
    const saved=await saveNotebook(payload);
    state.lastCase=saved.id;state.dirty=changeRevision!==revisionAtSave;$('#save-state').textContent=state.dirty?'La copia è conservata. Le modifiche successive sono ancora da salvare.':'Conservato nel quaderno di questa copia di CRIC.';
    errorNode.classList.remove('error');errorNode.innerHTML=`Il tuo appunto, i parametri e i tentativi sono conservati. <button class="plain" type="button" id="reopen-saved">Riapri dal quaderno</button> <a href="${nativeCaseUrl(saved.id)}" target="_blank" rel="noopener">Vedi il caso in CRIC</a>`;
    $('#reopen-saved').addEventListener('click',()=>resume(saved.id));notify(state.dirty?'Copia conservata; restano nuove modifiche da salvare.':'Il tuo lavoro è nel quaderno.');$('.resume-latest').hidden=false;
  }catch(error){handleError(error,errorNode);const status=$('#save-state');if(status)status.textContent='Salvataggio non confermato. Il tuo testo è ancora qui.';}
  finally{saving=false;button.disabled=false;button.textContent='Conserva nel quaderno';}
}
async function showNotebook(){
  const dialog=$('#notebook-dialog');dialog.showModal();const list=$('#notebook-list');list.textContent='Apro le tue tracce…';
  try{
    const data=await listNotebook();list.replaceChildren();
    if(!data.cases.length){list.innerHTML='<p class="small">Non hai ancora conservato una traccia. Al termine della spiegazione trovi lo spazio per il tuo appunto.</p>';return;}
    for(const entry of data.cases){
      const card=document.createElement('article');card.className=`notebook-entry${entry.available?'':' unavailable'}`;
      card.innerHTML=`<h3>${escape(entry.resume.stepTitle||'Il tuo ragionamento')}</h3><p>${escape(entry.resume.density??'—')} kg/m³ · ${escape(entry.resume.volume??'—')} cm³</p><p class="notebook-note">${escape(entry.resume.personalNote||entry.resume.reflection||'Traccia dei tentativi e dei parametri.')}</p>`;
      if(entry.available){const button=document.createElement('button');button.textContent='Riprendi da qui';button.addEventListener('click',()=>resume(entry.id));card.append(button);}else{const p=document.createElement('p');p.textContent=entry.reason||'Questa traccia non è disponibile con gli accessi attuali.';card.append(p);}
      list.append(card);
    }
  }catch(error){handleError(error,list);}
}
async function resume(id){
  try{
    if(state.dirty && !(await confirmReplace()))return;
    const saved=await openCase(id),r=saved.resume,trace=r.trace||{};
    state.density=r.density;state.volume=r.volume;state.prediction=r.prediction||'';state.note=r.personalNote||r.reflection||'';state.current=r.stepId||ids[(r.step||1)-1]||'problema';state.densityPrediction=trace.densityPrediction||'';
    state.answer=trace.answer||'';state.attempts=trace.attempts||[];state.hintsOpened=trace.hintsOpened||0;state.solutionOpened=!!trace.solutionOpened;state.volumeAnswer=trace.volumeAnswer||'';state.lastCase=saved.id;state.dirty=false;changeRevision++;
    state.forceFraction=trace.forceFraction??.8;
    $('#answer').value=state.answer;$('#personal-note').value=state.note;
    for(const key of ['initial','comparison']){
      const selected=key==='initial'?state.prediction:state.densityPrediction;
      document.querySelectorAll(`[data-prediction="${key}"]`).forEach(b=>b.setAttribute('aria-pressed',String(b.textContent===selected)));
      $(`#${key}-feedback`).textContent=selected?`La tua previsione conservata: ${selected}.`:'';
    }
    const last=state.attempts.at(-1);$('#answer-feedback').textContent=last?`Ultimo tentativo conservato: ${last.value} cm³, ${last.correct===true?'corretto':last.correct===false?'da rivedere':'non verificato'}, ${last.assisted?'dopo feedback o aiuto':'prima del feedback o di un aiuto'}.`:'';
    $('#answer-feedback').classList.toggle('error',last?.correct===false);
    $('#volume-transfer').hidden=!state.attempts.some(a=>a.correct)&&!state.solutionOpened;renderHints();renderSolution();renderVolumeFeedback();updateTrace();paintAll();
    $('#save-state').textContent=trace.forceFraction==null?'Traccia storica riaperta. La posizione del confronto delle forze non era salvata: riparte da quattro quinti.':'Traccia riaperta dal quaderno, compresa la posizione nel confronto delle forze.';$('#notebook-dialog').open && $('#notebook-dialog').close();
    await setVariant(trace.variant==='affiancata'?'affiancata':'racconto');
    document.getElementById(state.current)?.scrollIntoView();notify('Hai ritrovato il tuo lavoro, con gli stessi parametri.');
  }catch(error){handleError(error);}
}
async function resumeLatest(){try{const data=await listNotebook();const entry=data.cases.find(x=>x.available);if(entry)await resume(entry.id);else await showNotebook();}catch(error){handleError(error);}}

async function setVariant(variant){
  const focusSection=state.current;
  if(loadedSession && !(await checkSession())){variant='racconto';}
  const old=state.variant;state.variant=variant;document.body.dataset.variant=variant;$('#design-choice').value=variant;
  $('#current-view').hidden=variant!=='attuale';$('#lesson-view').hidden=variant==='attuale';
  if(variant==='attuale'){$('#original-link').href=originalUrl();$('#current-view').scrollIntoView();}
  else{requestAnimationFrame(()=>{if(old!==variant)document.getElementById(focusSection)?.scrollIntoView();paintAll();updateReadingPosition();});}
  const url=new URL(location.href);if(variant==='affiancata')url.searchParams.set('vista',variant);else url.searchParams.delete('vista');history.replaceState(null,'',url);
}
function bindInteractions(){
  document.querySelectorAll('[data-prediction]').forEach(button=>button.addEventListener('click',()=>choosePrediction(button.dataset.prediction,button.dataset.value,button)));
  document.querySelectorAll('[data-force]').forEach(button=>button.addEventListener('click',()=>{state.forceFraction=Number(button.dataset.force);markDirty();updateForces();updateCompanion();}));
  document.querySelectorAll('.lesson-section details').forEach(detail=>detail.addEventListener('toggle',updateCompanion));
  $('#density').addEventListener('input',event=>{state.density=Number(event.target.value);markDirty();updateExperiment();updateCompanion();updateTrace();});
  document.querySelectorAll('[data-density]').forEach(button=>button.addEventListener('click',()=>{state.density=Number(button.dataset.density);markDirty();updateExperiment();updateCompanion();updateTrace();}));
  $('#answer').addEventListener('input',event=>{state.answer=event.target.value;markDirty();});
  $('#answer-form').addEventListener('submit',submitAnswer);$('#hint-button').addEventListener('click',showHints);$('#solution-button').addEventListener('click',showSolution);
  document.querySelectorAll('[data-volume-answer]').forEach(button=>button.addEventListener('click',()=>{state.volumeAnswer=button.dataset.volumeAnswer;renderVolumeFeedback();markDirty();updateTrace();}));
  $('#personal-note').addEventListener('input',event=>{state.note=event.target.value;markDirty();});$('#notebook-form').addEventListener('submit',save);
}
async function unlock(){
  try{
    await originalMaterial('C2-E007');$('#access-panel').hidden=true;$('#reading-layout').hidden=false;
    if(!$('#sections').children.length)renderSections();paintAll();
    const data=await listNotebook();$('.resume-latest').hidden=!data.cases.some(x=>x.available);
  }catch(error){$('#reading-layout').hidden=true;$('#access-panel').hidden=false;$('#access-message').textContent=error.status===403?'Questo account non ha accesso al percorso Fluidi nella preview. L’accesso è gestito dal quaderno CRIC.':error.message;}
}
async function init(){
  try{
    lesson=await fetch('./lesson.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('La spiegazione non è disponibile.');return r.json();});
    session=await connectCore();loadedSession=session.draftSession;$('#loading').hidden=true;$('#lesson-view').hidden=false;setVariant(state.variant);draw($('#hero-canvas'),{kind:'question'});
    if(session.user)await unlock();else $('#access-panel').hidden=false;
  }catch(error){$('#loading').textContent=error.message;}
}
$('#design-choice').addEventListener('change',event=>setVariant(event.target.value));
document.querySelectorAll('a[href="#problema"], #try-link').forEach(link=>link.addEventListener('click',event=>{
  if($('#reading-layout').hidden){event.preventDefault();$('#access-panel').scrollIntoView();$('#start-demo').focus();}
}));
$('#open-notebook').addEventListener('click',showNotebook);$('.resume-latest').addEventListener('click',resumeLatest);
$('#preview-info').addEventListener('click',()=>$('#info-dialog').showModal());
document.querySelectorAll('[data-close]').forEach(b=>b.addEventListener('click',()=>b.closest('dialog').close()));
$('#start-demo').addEventListener('click',async()=>{const b=$('#start-demo');b.disabled=true;try{session=await openDemoNotebook();loadedSession=session.draftSession;segnalaCambioAccesso();await unlock();$('#problema')?.scrollIntoView();}catch(error){handleError(error,$('#access-message'));}finally{b.disabled=false;}});
window.addEventListener('resize',()=>requestAnimationFrame(paintAll));
window.addEventListener('scroll',()=>{if(scrollScheduled)return;scrollScheduled=true;requestAnimationFrame(()=>{scrollScheduled=false;updateReadingPosition();});},{passive:true});
window.addEventListener('focus',checkSession);document.addEventListener('visibilitychange',()=>{if(!document.hidden)checkSession();});
ascoltaCambioAccesso(clearPrivateView);
window.addEventListener('beforeunload',event=>{if(state.dirty){event.preventDefault();event.returnValue='';}});
document.fonts.ready.then(paintAll);init();
