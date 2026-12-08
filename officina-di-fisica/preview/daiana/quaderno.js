/* Il quaderno di revisione è locale e separato dai risultati di studio. */
export const PREFIX = 'cric:daiana:review:v2:';
export const LEGACY_KEY = 'cric:daiana:feedback:v1';
export const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
export const text = (value, limit = 20000) => typeof value === 'string' ? value.slice(0, limit) : '';
export const uid = () => globalThis.crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(16).slice(2)}`;
export const escapeHTML = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

export function cleanURL(value, origin = globalThis.location?.origin || 'https://cric.invalid') {
  if(typeof value!=='string'||!value.trim())return '';
  try {
    const url = new URL(value, origin);
    if (!['http:', 'https:'].includes(url.protocol)) return '';
    const safe = new URL(url.origin + url.pathname);
    // Solo due parametri pubblici di presentazione: mai credenziali o link privati.
    for (const key of ['vista', 'width']) {
      const v = url.searchParams.get(key);
      if (v && /^[a-z0-9_-]{1,40}$/i.test(v)) safe.searchParams.set(key, v);
    }
    const fragment=decodeURIComponent(url.hash.slice(1));
    if (/^[\w/.,:+~-]{0,2000}$/.test(fragment)&&!/(token|secret|password|vercel|access[_-]?key|cric_review)/i.test(fragment))safe.hash=fragment;
    return safe.href;
  } catch { return ''; }
}

function valueOK(value) {
  return value === null || typeof value === 'boolean' || (typeof value === 'number' && Number.isFinite(value)) ||
    (typeof value === 'string' && value.length <= 24000) ||
    (Array.isArray(value) && value.length <= 100 && value.every(v => typeof v === 'string' && v.length <= 4000));
}

export function validateItems(archive) {
  if (!object(archive) || archive.schema !== 'cric-review-answers/2' || !Array.isArray(archive.items) || archive.items.length > 5000) throw Error('Archivio delle risposte non riconosciuto.');
  return archive.items.map(item => {
    if (!object(item) || !/^[a-zA-Z0-9_.:-]{1,200}$/.test(item.key) || !valueOK(item.value) || !/^\d{4}-\d{2}-\d{2}T/.test(text(item.updatedAt, 100))) throw Error('Una risposta nel backup non è valida. Nessun campo è stato importato.');
    return {key:item.key, value:item.value, updatedAt:item.updatedAt, id:text(item.id,100) || uid(), candidate:object(item.candidate) ? {version:text(item.candidate.version,100),codeCommit:/^[a-f0-9]{40}$/.test(item.candidate.codeCommit || '') ? item.candidate.codeCommit : null} : null};
  });
}

export function createReviewStore(onStatus = () => {}) {
  const items = new Map();
  const originals = new Map();
  const volatile = new Set();
  let candidate = null;
  let available = true;
  let initialized = false;
  const read = () => {
    try {
      for (let i=0;i<localStorage.length;i++) {
        const key = localStorage.key(i);
        if (!key?.startsWith(PREFIX)) continue;
        const raw = localStorage.getItem(key);
        try {
          const item = validateItems({schema:'cric-review-answers/2',items:[JSON.parse(raw)]})[0];
          if (!volatile.has(item.key)) { items.set(item.key,item); if(!initialized)originals.set(item.key,raw); }
        } catch { onStatus('Un dato locale non è leggibile: è stato conservato senza sovrascriverlo.', true); }
      }
    } catch { available=false; onStatus('Salvataggio nel browser non disponibile. Esporta prima di chiudere: le nuove risposte restano in questa scheda.',true); }
    initialized=true;
  };
  read();
  const write = item => {
    items.set(item.key,item);
    try {
      const previous=localStorage.getItem(PREFIX+item.key);
      if(previous){
        try{validateItems({schema:'cric-review-answers/2',items:[JSON.parse(previous)]});}
        catch{volatile.add(item.key);available=false;onStatus('Il dato precedente non è leggibile e non è stato sovrascritto. La nuova risposta è solo in questa scheda: esportala prima di chiudere.',true);return false;}
      }
      const raw = JSON.stringify(item);
      localStorage.setItem(PREFIX+item.key,raw);
      originals.set(item.key,raw); volatile.delete(item.key); available=volatile.size===0;
      onStatus(available?'Salvato in questo browser. Puoi fare una pausa.':'Questa risposta è salvata, ma altre sono ancora solo in memoria: esporta prima di chiudere.',!available);
      return true;
    } catch { volatile.add(item.key); available=false; onStatus('Risposta conservata soltanto in questa scheda: esporta prima di chiuderla.',true); return false; }
  };
  const store = {
    get(key, fallback = '') { return items.has(key) ? items.get(key).value : fallback; },
    adopt(key,displayedValue) {
      try {
        const raw=localStorage.getItem(PREFIX+key);
        if(raw&&JSON.stringify(JSON.parse(raw).value)===JSON.stringify(displayedValue))originals.set(key,raw);
      }catch{ /* Un dato non leggibile non viene adottato né sovrascritto. */ }
    },
    set(key,value) {
      if (!/^[a-zA-Z0-9_.:-]{1,200}$/.test(key) || !valueOK(value)) throw Error('Formato della risposta non valido.');
      let collision=false;
      try {
        const current=localStorage.getItem(PREFIX+key);
        if (current && current!==originals.get(key)) {
          let other;
          try{other=validateItems({schema:'cric-review-answers/2',items:[JSON.parse(current)]})[0];}
          catch{
            items.set(key,{key,value,updatedAt:new Date().toISOString(),id:uid(),candidate});volatile.add(key);available=false;
            onStatus('Il dato precedente non è leggibile e non è stato sovrascritto. La nuova risposta è solo in questa scheda: esportala prima di chiudere.',true);
            return false;
          }
          if (JSON.stringify(other.value)!==JSON.stringify(value)) {
            write({...other,key:`conflict:${uid()}`,value:JSON.stringify({question:key,otherAnswer:other.value,at:other.updatedAt}).slice(0,24000)});
            collision=true;
          }
        }
      } catch { /* Il tentativo di scrittura espone l'errore effettivo. */ }
      const ok=write({key,value,updatedAt:new Date().toISOString(),id:uid(),candidate});
      if(collision) onStatus('Questa risposta era cambiata in un’altra scheda. Entrambe le versioni sono conservate nel backup.',true);
      globalThis.dispatchEvent?.(new CustomEvent('cric-review-change'));
      return ok;
    },
    setCandidate(value) {candidate=object(value)?{version:text(value.version,100),codeCommit:value.codeCommit || null}:null;},
    exportData() {read(); return {schema:'cric-review-answers/2',items:[...items.values()],unsavedKeys:[...volatile],storageAvailable:available&&volatile.size===0};},
    importData(archive) {
      const incoming=validateItems(archive);
      let added=0,conflicts=0;
      read();
      for(const item of incoming) {
        const old=items.get(item.key);
        if(!old) {write(item);added++;}
        else if(JSON.stringify(old.value)!==JSON.stringify(item.value)) {
          write({key:`conflict:${uid()}`,value:JSON.stringify({question:item.key,importedAnswer:item.value,at:item.updatedAt}).slice(0,24000),updatedAt:new Date().toISOString(),id:uid(),candidate:item.candidate});conflicts++;
        }
      }
      return {added,conflicts,storageAvailable:available&&volatile.size===0};
    },
    refresh:read,
    get storageAvailable(){return available&&volatile.size===0;}
  };
  globalThis.addEventListener?.('storage',event=>{if(event.key?.startsWith(PREFIX)){read();globalThis.dispatchEvent(new CustomEvent('cric-review-external-change'));}});
  return store;
}

export function element(tag,className,content) {
  const el=document.createElement(tag);if(className)el.className=className;if(content!==undefined)el.textContent=content;return el;
}

export function download(content,type,filename) {
  const blob=content instanceof Blob?content:new Blob([content],{type});
  const url=URL.createObjectURL(blob), a=element('a');a.href=url;a.download=filename;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
}

export function questionsFor(protocol,step) {
  const common=protocol.responseSets?.[step.responseSet];
  return [...(Array.isArray(common)?common:Array.isArray(common?.questions)?common.questions:[]),...(step.questions||[])];
}

export function coverage(protocol,store) {
  const steps=protocol.steps||[];
  return {total:steps.length,completed:steps.filter(s=>store.get(`${s.id}:status`)==='done').map(s=>s.id),skipped:steps.filter(s=>store.get(`${s.id}:status`)==='skipped').map(s=>s.id),notFinished:steps.filter(s=>!['done','skipped'].includes(store.get(`${s.id}:status`))).map(s=>s.id)};
}
