import {MathfieldElement} from './mathlive/mathlive.mjs';
import {blocks,typeset} from './cric/static/js/ui.js';
// Public API only. No private Studio code, compute engine, provider, canvas or store.
MathfieldElement.fontsDirectory=new URL('./mathlive/fonts/',import.meta.url).href;
MathfieldElement.soundsDirectory=null;
MathfieldElement.computeEngine=null;
const raw=document.querySelector('#latex'),status=document.querySelector('#status'),preview=document.querySelector('#preview'),deliver=document.querySelector('#deliver');
const field=new MathfieldElement();field.id='formula';field.setAttribute('aria-label','Compositore matematico');field.mathVirtualKeyboardPolicy='manual';document.querySelector('#mathfield-host').append(field);
let revision=0,acceptedRevision=-1,pending=false;
const audit=[],received=[];
const state=(kind,text)=>{status.dataset.kind=kind;status.textContent=text;};
raw.addEventListener('input',()=>{field.setValue(raw.value,{silenceNotifications:true});revision++;audit.push({event:'textarea-input',revision,raw:raw.value,mathfield:field.value});});
field.addEventListener('input',()=>{raw.value=field.value;revision++;audit.push({event:'mathfield-input',revision,latex:field.value});});
let rendererLoad;
async function loadRenderer(){
 if(window.katex)return;
 if(!rendererLoad)rendererLoad=new Promise((resolve,reject)=>{
  const css=document.createElement('link');css.rel='stylesheet';css.href='./cric/static/vendor/katex.min.css';document.head.append(css);
  const script=document.createElement('script');script.src='./cric/static/vendor/katex.min.js';
  script.onload=()=>window.katex?resolve():reject(new Error('KaTeX non esposto'));
  script.onerror=()=>{script.remove();reject(new Error('Renderer locale non caricato'));};document.head.append(script);
 }).catch(e=>{rendererLoad=null;throw e;});
 await rendererLoad;state('ready','Renderer locale disponibile. Il contenuto è conservato.');
}
document.querySelector('#load-renderer').addEventListener('click',()=>loadRenderer().catch(e=>state('error',e.message)));
// This is an explicit test receiver. Failure happens BEFORE acceptance.
async function receive(latex,operation){
 if(document.querySelector('#fail-callback').checked)throw new Error('Callback di prova indisponibile: valore non accettato');
 await new Promise(resolve=>setTimeout(resolve,80));
 received.push({operation,latex});
 const li=document.createElement('li'),pre=document.createElement('pre');pre.textContent=latex;li.append(pre);document.querySelector('#received').append(li);document.querySelector('#count').textContent=received.length+' ricezioni';
}
deliver.addEventListener('click',async()=>{
 if(pending)return;
 const latex=field.value,operation=revision;
 if(acceptedRevision===operation){state('ready','Questa revisione è già stata ricevuta una sola volta.');audit.push({event:'duplicate-prevented',operation});return;}
 pending=true;deliver.disabled=true;audit.push({event:'handoff-attempt',operation,latex});
 try{
  if(!latex.trim())throw new Error('Scrivi una formula');
  if(!window.katex||typeof window.katex.render!=='function')throw new Error('Renderer non disponibile. LaTeX conservato: carica il renderer locale e riprova.');
  preview.innerHTML=blocks([{type:'formula',text:latex}]);
  typeset(preview); // Exact native CRIC function and options, unchanged.
  if(preview.querySelector('.katex-error')||preview.querySelectorAll('.katex').length!==1)throw new Error('Rendering non riuscito. LaTeX conservato.');
  const output=preview.querySelector('annotation[encoding="application/x-tex"]')?.textContent;
  if(output!==latex)throw new Error('Il renderer non ha conservato il LaTeX di ingresso');
  await receive(latex,operation);acceptedRevision=operation;
  audit.push({event:'handoff-accepted',operation,latex});state('ready','LaTeX ricevuto una volta. Compositore ancora disponibile.');
 }catch(e){audit.push({event:'handoff-error',operation,latex,message:e.message});state('error',e.message);}
 finally{pending=false;deliver.disabled=false;}
});
window.spikeSnapshot=()=>({revision,acceptedRevision,pending,raw:raw.value,latex:field.value,received:[...received],audit:[...audit],renderer:window.katex?.version??null,status:status.textContent,statusKind:status.dataset.kind,nativeKatexNodes:preview.querySelectorAll('.katex').length,katexErrors:preview.querySelectorAll('.katex-error').length,online:navigator.onLine});
if(!new URLSearchParams(location.search).has('without-katex'))await loadRenderer();
state('ready',window.katex?'Pronto.':'Fixture pronta senza renderer.');
document.documentElement.dataset.ready='true';
