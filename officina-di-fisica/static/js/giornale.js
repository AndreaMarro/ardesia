// A view of existing V2 evidence. No browser storage and no second attempt log.
const fmt = opts => new Intl.DateTimeFormat('it-IT',{timeZone:'Europe/Rome',...opts});
const stamp = fmt({day:'numeric',month:'long',year:'numeric'});
const clock = fmt({hour:'2-digit',minute:'2-digit'});
const short = fmt({day:'numeric',month:'short'});
const weekday = fmt({weekday:'long'});
const iso = new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Rome',year:'numeric',month:'2-digit',day:'2-digit'});
export const dayId = t => iso.format(t*1000);
const e = x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const words={activity:'Attività',attempt:'Primo tentativo',assisted:'Con aiuto',independent:'Senza aiuti registrati',delayed:'Riuscito a distanza',review:'Ripasso registrato',due:'Richiamo previsto'};
const copy={activity:'Puoi tornare al punto in cui hai lasciato l’esercizio.',attempt:'C’è un passaggio da chiarire.',assisted:'Hai trovato il risultato dopo un aiuto. Prova un caso diverso senza suggerimenti.',independent:'Risulta una risposta corretta su un esercizio di un’altra famiglia, senza aiuti registrati.',delayed:'A distanza di almeno tre giorni risulta una risposta corretta su un’ulteriore famiglia di esercizi, senza aiuti registrati.',review:'Hai ripreso l’argomento. La lettura da sola non dimostra che tu sappia applicarlo in autonomia.',due:'Questa è una data proposta per riprovare. La prova rimane da svolgere.'};
export function story(rows, now) {
  const seen=new Set(), timeline=[];
  for (const row of rows) {
    const a=row.entry, obs=a.observed||{}, id=JSON.stringify([a.run,a.index]);
    if(seen.has(id)||!Number.isFinite(a.at))continue;
    seen.add(id);
    const push=(kind,t)=>{if(Number.isFinite(t))timeline.push({...row,kind,t,day:dayId(t),planned:kind==='due'&&t>now});};
    if(a.activity){push('activity',a.at);continue;}
    push('attempt',a.at);push('assisted',obs.assistedCorrectAt);
    push('independent',obs.transferAt);push('delayed',obs.delayedAt);
    if(![obs.assistedCorrectAt,obs.transferAt,obs.delayedAt].includes(obs.reviewedAt))push('review',obs.reviewedAt);
    if(!Number.isFinite(obs.delayedAt)&&!Number.isFinite(obs.reviewedAt))push('due',obs.due);
  }
  const group=new Map();
  return timeline.sort((a,b)=>a.t-b.t).filter(x=>{
    if (x.kind==='attempt'||x.kind==='activity')return true;
    const k=JSON.stringify([x.entry.skill,x.t,x.kind]);
    if(!group.has(k)){group.set(k,x);return true;}
    const prev=group.get(k);
    (prev.related??=[]).push(x.entry);
    return false;
  });
}
export function sample() {
  const t=(day,hour=16)=>Date.UTC(2026,11,day,hour)/1000;
  const items=[
   ['C2','La portata in un raccordo',2,4,6,9,9,'Ho sottratto due portate espresse in unità diverse.','Prima di sottrarre, esprimi entrambe le portate in millilitri al secondo.','840 mL/min ÷ 60 = 14 mL/s','Se entrano 36 mL/s e ne escono 14 da un ramo, quanto ne esce dall’altro?','22 mL/s. Le due uscite sommate restituiscono i 36 mL/s iniziali.'],
   ['C1','La velocità e il suo segno',3,3,7,10,null,'Ho usato solo la velocità finale.','Disegna l’asse e scrivi entrambe le velocità con il loro segno.','Δv = v finale − v iniziale','Il carrello passa da 9 a 3 m/s in 2 s. Quanto vale l’accelerazione media?', '−3 m/s². La variazione è −6 m/s e va divisa per 2 s.'],
   ['C5','Il periodo di un’onda',5,6,8,11,null,'Ho confuso il tempo di un ciclo con il numero di cicli in un secondo.','Conta le oscillazioni complete, poi dividi il tempo totale per quel numero.','T = tempo totale / cicli','Un’onda compie 4 oscillazioni in 2 s. Qual è il periodo?','Il periodo vale 2 s / 4 = 0,5 s.'],
   ['C3','Il calore scambiato',9,9,null,10,null,'Ho usato la temperatura finale al posto della variazione.','Traccia due tacche sul termometro e trova la distanza fra le due temperature.','ΔT = 35 °C − 20 °C = 15 °C','Una massa di 2 kg con calore specifico 400 J/(kg K) si scalda di 5 K senza cambiare fase. Quanto calore assorbe?','Q = m c ΔT = 2 × 400 × 5 J = 4 000 J.']
  ];
  return {now:t(10,10),rows:items.map(([course,title,start,aid,alone,due,delayed,note,tip,formula,exercise,solution],i)=>({course,page:1,entry:{index:0,run:'esempio-'+i,skill:course,title,at:t(start,12),note,tip,formula,exercise,solution,observed:{assistedCorrectAt:t(aid,14),transferAt:alone?t(alone,15):null,delayedAt:delayed?t(delayed,9):null,due:t(due,15)},next:{reason:tip}}}))};
}
export function latestPosition(list) {
  if (!Array.isArray(list)) return null;
  const valid = list.filter(e => {
    if (!e || typeof e.day !== "string" ||
        !/^\d{4}-\d{2}-\d{2}$/.test(e.day) ||
        !Number.isFinite(e.t) || typeof e.kind !== "string" || !e.kind.trim()) return false;
    const d = new Date(e.day);
    return Number.isFinite(d.getTime()) &&
      d.toISOString().slice(0, 10) === e.day;
  });
  let best = -1;
  for (let i = 0; i < valid.length; i++)
    if (valid[i].kind !== "due" &&
        (best < 0 || valid[i].t > valid[best].t)) best = i;
  if (best < 0) return null;
  const event = valid[best];
  let index = 0;
  for (let i = 0; i < valid.length; i++)
    if (valid[i].day === event.day &&
        (valid[i].t > event.t || (valid[i].t === event.t && i < best))) index++;
  return { day: event.day, index };
}

export function readingTime(now, example, started, current) {
  if (example || ![now, started, current].every(t => Number.isFinite(t) && t >= 0) || current < started) return now;
  const result = now + Math.floor((current - started) / 1000);
  return Number.isFinite(result) ? result : now;
}

export function firstRecall(list) {
  return list.findIndex(x => x?.kind === 'due' && Number.isFinite(x.t) && Number.isInteger(x.t) && typeof x.day === 'string' && x.day.trim().length > 0);
}

export function recallPosition(list,index){
 if(!Array.isArray(list)||!Number.isInteger(index)||index<0||index>=list.length)return null;
 const item=list[index];
 if(!item||item.kind!=='due'||!Number.isInteger(item.t))return null;
 const day=item.day;
 const ix=list.filter(x=>x.day===day).sort((a,b)=>b.t-a.t).indexOf(item);
 return {day,ix};
}

function installRecall(target, list, now, jump, labels, short) {
  const index = firstRecall(list);
  if (index < 0) return;
  const toolbar = target.querySelector('.jb-toolbar');
  if (!toolbar) return;
  const item = list[index];
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'jb-recall';
  button.textContent = (item.t <= now ? labels.past : labels.future) + ' ' + short.format(item.t * 1000);
  button.addEventListener('click', () => {
    const position = recallPosition(list, index);
    if (!position) return;
    jump(position.day, position.ix);
  });
  toolbar.append(button);
}

export function mountBook(target,{rows,now,example=false,open,more,ink=()=>{}}) {
 let active='', topic='', selected=0;
 const started=performance.now(), initialTime=now;
 let refresh;

 const render=(focus='')=>{
  clearTimeout(refresh);
  now=readingTime(initialTime,example,started,performance.now());
  const all=story(rows,now), topics=new Map(rows.map(({entry:a})=>[a.skill,a.skill+' · '+a.title]));
  const list=all.filter(x=>!topic||topic===x.entry.skill);
  if(!list.length){
    target.innerHTML='<div class="jb-empty"><h2>La prima pagina è ancora bianca</h2><p>Quando ci sarà un passaggio da riprendere lo ritroverai qui, con la data e gli aiuti che hai usato.</p><a class="button" href="#microcorsi">Scegli un esercizio</a></div>';return;
  }
  const days=[...new Set(list.map(x=>x.day))];
  if(example&&!active&&!topic)active=days[0];
  const latest=latestPosition(list);
  if(!days.includes(active)){active=latest?.day||days[0];selected=latest?.index??0;}
  const idx=days.indexOf(active), items=list.filter(x=>x.day===active).sort((a,b)=>b.t-a.t);
  selected=Math.min(selected,items.length-1);
  const chosen=items[selected],a=chosen.entry,o=a.observed||{},key=x=>x.entry.run===a.run&&x.entry.index===a.index;
  const path=list.filter(x=>key(x)||x.related?.some(z=>z.run===a.run&&z.index===a.index)), next=path.find(x=>x.t>chosen.t);
  const byDay=new Map(days.map(d=>[d,[]]));
  for(const item of list)byDay.get(item.day).push(item);
  const dayText=d=>stamp.format(byDay.get(d)[0].t*1000);
  const button=(d,label,disabled,body)=>'<button type="button" data-day="'+d+'" aria-label="'+e(label)+'" '+(disabled?'disabled':'')+'>'+body+'</button>';
  const status=x=>x.kind==='activity'?(x.entry.finished?'Conclusa':'In corso'):x.kind==='due'?(x.planned?'In programma':'Da riprendere'):x.kind==='attempt'?(x.entry.assisted?'Tentativo con aiuto':'Da chiarire'):words[x.kind];
  const clue=chosen.kind==='attempt' ? a.note || a.question?.prompt || 'Per proteggere la prova, il testo originale rimane riservato.' : copy[chosen.kind];
  const todo=({attempt:'Il punto da chiarire',assisted:'Ora prova da solo',independent:'Riprova a distanza',delayed:'Spiegalo a parole',activity:'Continua lo studio',review:'Il prossimo passo',due:chosen.planned?'Il prossimo ripasso':'È il momento del ripasso'})[chosen.kind];
  const lastNote=chosen.planned?'Il richiamo è previsto per le '+clock.format(chosen.t*1000)+'. Puoi tornare qui allora.':chosen.kind==='delayed'?'Ripeti a voce il passaggio decisivo e spiega perché funziona.':chosen.kind==='activity'?(a.finished?'Puoi rivedere il lavoro svolto.':'Riapri l’attività per continuare da dove ti sei fermato.'):chosen.kind==='attempt'?(a.diagnosis||a.next?.reason):chosen.kind==='assisted'?'Riparti dal testo e scrivi il primo passaggio prima di riaprire la spiegazione.':chosen.kind==='independent'?'Per verificare se il metodo ti è rimasto, prova un altro caso dopo almeno tre giorni.':a.next?.reason;
  const seen=new Set();
  const dayEntries=items.map((x,i)=>{
   const id=JSON.stringify([x.entry.run,x.entry.index]),first=!seen.has(id);seen.add(id);
   return `<div class="jb-entry ${selected===i?'is-chosen':''}"><button type="button" data-note="${i}" aria-pressed="${selected===i}"><span class="jb-hour">${x.kind==='due'?'Promemoria':clock.format(1000*x.t)} · ${e(x.course)}</span><strong>${e(x.entry.title)}</strong><span class="jb-status" data-state="${x.kind==='attempt'?'clarify':x.kind}">${e(status(x))}</span></button>${first&&open?open(x):''}</div>`;
  }).join('');
  target.innerHTML=`<div class="jb-toolbar"><label>Argomento<select data-topic><option value="">Tutti gli argomenti</option>${[...topics].map(([id,v])=>'<option value="'+e(id)+'" '+(id===topic?'selected':'')+'>'+e(v)+'</option>').join('')}</select></label>
    <label>Vai al giorno<select data-jump>${days.map(d=>'<option value="'+d+'" '+(active===d?'selected':'')+'>'+dayText(d)+'</option>').join('')}</select></label>
    <button type="button" data-latest>Ultima attività</button></div>
   <nav class="jb-axis" aria-label="Freccia del tempo">${button(days[idx-1]||'','Giorno precedente',idx===0,'←')}<div class="jb-rail"><div class="jb-track">${days.map(d=>{
     const x=byDay.get(d),planned=x.every(y=>y.kind==='due');
     return '<button type="button" data-day="'+d+'" '+(d===active?'aria-current="date"':'')+' aria-label="'+dayText(d)+(planned?', richiamo':'')+'" class="'+(planned?'jb-future':'')+'"><span>'+short.format(1000*x[0].t)+'</span><i></i></button>'
    }).join('')}<span class="jb-tip" aria-hidden="true"></span></div></div>${button(days[idx+1]||'','Giorno successivo',idx===days.length-1,'→')}</nav>
    <div class="jb-book"><div class="jb-leaf jb-left"><div class="jb-overline">${weekday.format(1000*chosen.t)} · Pagina ${idx+1} di ${days.length}</div>
    <h2 class="jb-date" aria-live="polite" aria-atomic="true">${dayText(active)}</h2>
    <div class="jb-list">${dayEntries}</div>
    <div class="jb-writing"><h3>${chosen.kind==='attempt'?(example?'Appunti':'Il tentativo'):e(status(chosen))}</h3><p>${e(clue)}</p>
      ${chosen.kind==='attempt'&&a.question?.response?'<p><b>La tua risposta</b>　'+e(a.question.response)+' '+e(a.question.unit)+'</p>':''}
      ${chosen.kind==='attempt'&&a.assisted?'<p>Hai usato un aiuto durante la prova.</p>':''}
      ${chosen.kind==='attempt'&&a.formula?'<p class="jb-formula">'+e(a.formula)+'</p>':''}</div>
    </div><div class="jb-leaf jb-right"><div class="jb-overline">Percorso · ${e(chosen.course)}</div><h2>${e(a.title)}</h2>
     <ol class="jb-path">${path.map(x=>'<li class="'+(x.kind==='due'?'jb-scheduled':'')+'"><button type="button" data-event="'+list.indexOf(x)+'" '+(x===chosen?'aria-current="step"':'')+'><span>'+short.format(1000*x.t)+'</span>'+e(status(x))+'</button></li>').join('')}</ol>
     <h3>${todo}</h3><p>${e(example&&chosen.kind==='attempt'?a.tip:lastNote||a.tip)}</p>
     ${a.exercise?'<details class="jb-practice"><summary>Prova su un caso diverso</summary><p>'+e(a.exercise)+'</p><details><summary>Controlla il risultato</summary><p>'+e(a.solution)+'</p></details></details>':''}
     ${!example?'<p class="jb-hint">Usa il collegamento nella pagina del giorno per tornare all’attività.</p>':''}
     ${next?'<button type="button" class="jb-follow" data-event="'+list.indexOf(next)+'">'+(next.kind==='due'?'Vai al richiamo':'Segui il percorso')+' · '+short.format(1000*next.t)+' →</button>':''}
    </div></div>
    <div class="jb-caption"><span>● Attività registrata　 ○ Richiamo</span>
    ${more?'<button type="button" data-earlier>Carica i giorni precedenti</button>':''}</div><div role="status" data-message-book></div>`;
  const jump=(day,ix=0)=>{const below=el('.jb-axis').getBoundingClientRect().bottom<0;active=day;selected=ix;render('date');if(below)el('.jb-axis').scrollIntoView({block:'start'})};
  const el=s=>target.querySelector(s);
  el('[data-topic]').onchange=ev=>{topic=ev.target.value;selected=0;render('topic')};
  el('[data-jump]').onchange=ev=>jump(ev.target.value);
  installRecall(target,list,now,jump,{"past": "Vai al richiamo già dovuto", "future": "Vai al prossimo richiamo", "empty": "Non ci sono richiami"},short);
  el('[data-latest]').disabled=!latest;
  el('[data-latest]').onclick=()=>{if(latest)jump(latest.day,latest.index)};
  for(const b of target.querySelectorAll('button[data-day]'))b.onclick=()=>jump(b.dataset.day);
  for(const b of target.querySelectorAll('[data-note]'))b.onclick=()=>{selected=Number(b.dataset.note);render('note')};
  for(const b of target.querySelectorAll('[data-event]'))b.onclick=()=>{
    const x=list[Number(b.dataset.event)],others=list.filter(y=>y.day===x.day).sort((a,b)=>b.t-a.t);
    jump(x.day,others.indexOf(x));
  };
  el('.jb-axis').onkeydown=ev=>{
    const to=({ArrowLeft:idx-1,ArrowRight:idx+1,Home:0,End:days.length-1})[ev.key];
    if(Number.isInteger(to)&&days[to]){ev.preventDefault();jump(days[to])}
  };
  if(more)el('[data-earlier]').onclick=async ev=>{
    const btn=ev.currentTarget;btn.disabled=true;const msg=el('[data-message-book]');
    msg.textContent='Apro le pagine precedenti…';
    try{
      const newPage=await more();if(!target.isConnected)return;
      more=newPage.more;rows.push(...newPage.rows);active='';selected=0;
      const older=story(newPage.rows,now).filter(x=>!topic||x.entry.skill===topic);
      if(older.length)active=older[0].day;
      render('date');
    }catch{msg.textContent='Non ho potuto aprire le pagine precedenti. Riprova.';btn.disabled=false;}
  };
  const rail=el('.jb-rail'),mark=el('[aria-current=date]');
  rail.scrollLeft=mark.getBoundingClientRect().left-rail.getBoundingClientRect().left-(rail.clientWidth-mark.offsetWidth)/2;
  if(focus){(focus==='topic'?el('[data-topic]'):focus==='note'?el('[aria-pressed=true]'):mark).focus({preventScroll:true})}
  ink(target);
  const upcoming=list.find(x=>x.planned);
  if(!example&&upcoming){
   const owner=el('.jb-axis');
   const wait=Math.min(3600000,Math.max(350,(upcoming.t-now)*1000));
   refresh=setTimeout(()=>{
    if(!target.isConnected||el('.jb-axis')!==owner)return;
    const item=document.activeElement;
    const buttons=[...target.querySelectorAll('button,select,summary,a')];
    const pos=buttons.indexOf(item);
    const opened=[...target.querySelectorAll('details')].map(x=>x.open);
    render();
    target.querySelectorAll('details').forEach((x,i)=>{x.open=!!opened[i]});
    if(pos>=0)target.querySelectorAll('button,select,summary,a')[pos]?.focus({preventScroll:true});
   },wait);
   refresh?.unref?.();
  }
 };
 render();
}
