import {createReviewStore,coverage} from './quaderno.js';
const target=document.getElementById('review-hub-progress');
const store=createReviewStore((message,error)=>{if(error)target.textContent=message;});
try {
  const response=await fetch('/daiana/percorso.json',{cache:'no-store'});
  if(!response.ok)throw Error();
  const protocol=await response.json();
  function refresh(){store.refresh();const progress=coverage(protocol,store);target.textContent=`${progress.completed.length} di ${progress.total} passaggi conclusi · ${progress.skipped.length} non provati. Gli appunti precedenti restano disponibili qui sotto.`;const last=store.get('meta:last-step');if(last){const a=document.getElementById('resume-review');a.href='/daiana/sessione.html#'+encodeURIComponent(last);a.textContent='Riprendi la revisione';}}
  refresh();window.addEventListener('focus',refresh);window.addEventListener('cric-review-external-change',refresh);
}catch{target.textContent='Il percorso guidato si apre dal pulsante. Se non è disponibile, usa la guida e gli appunti qui sotto.';}
