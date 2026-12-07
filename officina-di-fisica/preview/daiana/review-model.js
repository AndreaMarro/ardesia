/* Review projections. Opening a page never implies reading or trying it. */
import {renderAnnotationSVG} from './annotazioni.js';
export const DOSSIER_SCHEMA = 'cric-review/3';
export const PAGE_SIZE = 24;
export const KIND_LABELS = {page:'Pagina',route:'Pagina',course:'Corso',lesson:'Lezione',example:'Esempio',question:'Quesito',experience:'Esperienza',experiment:'Esperienza',lab:'Laboratorio',bench:'Banco',method:'Metodo',pdf:'PDF',collection:'Raccolta',tool:'Strumento',idea:'Idea',prototype:'Prototipo',corpus:'Banca editoriale',activity:'Attività',exam:'Simulazione','free-tool':'Strumento in uso libero',dataset:'Archivio',html_prototype:'Prototipo',html_document:'Spiegazione',workflow:'Percorso d’uso',scope:'Area riservata'};
export const CATEGORIES = {problem:'Un problema',unclear:'Qualcosa di poco chiaro',idea:'Un’idea o una mancanza',keep:'Qualcosa da conservare'};
export function escapeHTML(value) { return String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
export function flattenCatalog(catalog, external = []) {
  const found = new Map();
  function add(item, section, parent) {
    if (!item || typeof item.id !== 'string' || found.has(item.id)) return;
    const row = {...item,sectionId:section.id,sectionTitle:section.title,courseId:item.courseId || parent?.courseId || '',parentId:parent?.id || item.parentId || null,isContainer:!!item.children};
    found.set(row.id, row);
    for (const child of item.children?.items || []) add(child, section, row);
  }
  for (const section of catalog.sections || []) for (const item of section.items || []) add(item, section, null);
  const corpusSection = (catalog.sections || []).find(s => s.items?.some(i => i.children?.format === 'cric-corpus-index-v1')) || {id:'corpus',title:'Banca editoriale'};
  for (const item of external) add(item, corpusSection, null);
  return [...found.values()];
}
export function expandCorpus(records, descriptor) {
  if (!Array.isArray(records)) throw Error('Indice della banca non valido.');
  return records.map(row => ({id:descriptor.children.idPrefix+row.id,title:row.title || row.id,description:[row.skill,row.origin].filter(Boolean).join(' · '),goal:'Prova il ragionamento e controlla spiegazione, soluzione e condizioni. Riporta il punto preciso che cambieresti.',url:descriptor.children.urlTemplate.replace('{course}',encodeURIComponent(row.course || '')).replace('{id}',encodeURIComponent(row.id)),kind:row.kind || 'question',availability:'draft',courseId:row.course || '',source:'corpus-revisione/catalog.json',parentId:descriptor.id,quick:false}));
}
export function recordIndex(records) { return new Map(records.map(record => [record.key,record.value])); }
export function progressIndex(records, version) {
  const result = new Map(), events = [];
  const ensure = id => { if (!result.has(id)) result.set(id,{opened:false,seen:false,tried:false,deferred:null,commented:0,previous:false}); return result.get(id); };
  for (const record of records) {
    const value = record.value || {};
    if (!value.resourceId) continue;
    const p = ensure(value.resourceId), current = value.sourceCommit === version;
    if (value.type === 'progress') {
      if (current) Object.assign(p,{opened:!!value.openedAt,seen:!!value.seenAt,tried:!!value.triedAt,deferred:value.deferred || null});
      else if (value.openedAt || value.seenAt || value.triedAt || value.deferred) p.previous = true;
    }
    if (value.type === 'review-event') { if (current) events.push({...value,key:record.key}); else p.previous = true; }
    if (value.type === 'feedback' || value.type === 'annotation') { if (current) p.commented++; else p.previous = true; }
  }
  events.sort((a,b) => String(a.at).localeCompare(String(b.at)) || a.key.localeCompare(b.key));
  for (const e of events) {
    const p=ensure(e.resourceId);
    if (['opened','seen','tried'].includes(e.action)) p[e.action] = e.confirmed !== false;
    if (e.action === 'deferred') p.deferred = e.deferred || null;
  }
  return result;
}
export function emptyProgress() { return {opened:false,seen:false,tried:false,deferred:null,commented:0,previous:false}; }
export function filterItems(items, {mode='all',query='',course='',kind='',state='all',section=''} = {}, progress = new Map()) {
  const needle = query.trim().toLocaleLowerCase('it-IT');
  return items.filter(item => {
    const p=progress.get(item.id) || emptyProgress();
    return (mode !== 'quick' || item.quick) && (!course || item.courseId === course || item.courseIds?.includes(course)) && (!kind || item.kind === kind) && (!section || item.sectionId === section)
      && (!needle || [item.id,item.title,item.description,item.goal,item.courseId,item.sectionTitle].join(' ').toLocaleLowerCase('it-IT').includes(needle))
      && (state === 'all' || (state === 'unseen' && !p.seen) || (state === 'untried' && !p.tried) || (state === 'deferred' && !!p.deferred) || (state === 'commented' && p.commented>0) || (state === 'previous' && p.previous));
  });
}
export function coverage(items, progress) {
  const total={total:items.length,opened:0,seen:0,tried:0,deferred:0,commented:0,unseen:0,previous:0};
  for (const item of items) { const p=progress.get(item.id)||emptyProgress(); for (const field of ['opened','seen','tried','deferred','commented','previous']) if (p[field]) total[field]++; if (!p.seen) total.unseen++; }
  return total;
}
export function reviewURL(item, base = 'https://review.invalid/') {
  if (!item.url || item.availability === 'idea' || item.access === 'author-only') return null;
  const root=new URL(base), url=new URL(item.url,root);
  if (url.origin !== root.origin || !['http:','https:'].includes(url.protocol)) return null;
  for (const key of [...url.searchParams.keys()]) if (/vercel|token|password|secret|share|cric_review/i.test(key)) url.searchParams.delete(key);
  const instrumented = ['/', '/index.html','/multidiscipline/index.html'].includes(url.pathname) || ['/revisione/','/materiali-revisione/','/corpus-revisione/'].some(prefix=>url.pathname.startsWith(prefix) && (!url.pathname.split('/').pop() || url.pathname.endsWith('.html')));
  if (instrumented) url.searchParams.set('cric_review_item',item.id);
  return url.pathname+url.search+url.hash;
}
export function validateDossier(data, profile) {
  if (!data || data.schema !== DOSSIER_SCHEMA || !Array.isArray(data.records) || !data.profile?.id) throw Error('Questo non è un backup della nuova revisione. Per i backup precedenti usa «Questionario precedente».');
  if (data.profile.id !== profile?.id) throw Error('Il backup appartiene a un altro profilo. Riprendi quel profilo con il suo codice personale prima di importarlo.');
  if (data.records.length > 50000 || new Set(data.records.map(r=>r.key)).size !== data.records.length) throw Error('Backup non valido: troppi dati o identificativi ripetuti.');
  if (data.annotations && data.annotations.storageScope !== profile.id) throw Error('Le annotazioni appartengono a un altro profilo. Nessun dato importato.');
  return data;
}
export function htmlDossier(data, items=[]) {
  const labels=new Map(items.map(item=>[item.id,item.title]));
  const records=data.records || [], p=progressIndex(records,data.sourceCommit), all=coverage(items,p);
  const rows=records.filter(r=>['feedback','legacy-reference','conflict'].includes(r.value?.type)).map(r=>r.value);
  const annotations=data.annotations?.entries || [];
  const visual = entry => {
    try { return (entry.shapes?.length ? renderAnnotationSVG(entry) : '') + (entry.image?.dataUrl ? renderAnnotationSVG(entry,entry.image.dataUrl) : ''); }
    catch { return '<p>La prova visiva completa resta nel backup JSON.</p>'; }
  };
  const h=escapeHTML, para=(label,value)=>value?`<p><b>${h(label)}</b><br>${h(value).replace(/\n/g,'<br>')}</p>`:'';
  return `<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CRIC — dossier della revisione</title><style>body{max-width:980px;margin:40px auto;padding:0 24px;font:16px/1.6 system-ui;color:#172c35}h1,h2{line-height:1.2}article,section{border:1px solid #d5dfe0;padding:20px;margin:20px 0;border-radius:12px}small{color:#4a626c}table{border-collapse:collapse;width:100%}td,th{padding:9px;text-align:left;border-bottom:1px solid #ddd}img,svg{max-width:100%;height:auto}pre{white-space:pre-wrap;overflow-wrap:anywhere}@media print{article{break-inside:avoid}}</style><h1>CRIC · Dossier della revisione</h1><p>${h(data.profile?.name)} · ${h(data.profile?.role)}<br><small>Profilo dichiarato · ${h(data.profile?.id)} · ${h(data.exportedAt)}<br>Versione osservata: ${h(data.sourceCommit || 'non identificata')}</small></p><p>Le aperture non attestano lettura o prova. Le conferme sono dichiarazioni della persona. Le bozze editoriali non diventano approvate con questa revisione. Il dossier non contiene il codice personale.</p><section><h2>Copertura della versione</h2><p>${all.total} schede presenti nell’indice caricato · ${all.seen} guardate · ${all.tried} provate · ${all.deferred} da riprendere · ${all.unseen} non confermate come guardate.</p><table><thead><tr><th>Risorsa</th><th>Aperta</th><th>Guardata</th><th>Provata</th><th>Da riprendere</th></tr></thead><tbody>${items.map(item=>{const s=p.get(item.id)||emptyProgress();return `<tr><td>${h(item.title)}<br><small>${h(item.id)}</small></td><td>${s.opened?'Sì':'—'}</td><td>${s.seen?'Sì':'—'}</td><td>${s.tried?'Sì':'—'}</td><td>${h(s.deferred?.note || (s.deferred?'Sì':''))}</td></tr>`;}).join('')}</tbody></table></section><h2>Osservazioni e idee (${rows.length})</h2>${rows.map(v=>`<article><h3>${h(labels.get(v.resourceId)||v.title||v.resourceId||'Osservazione')}</h3><small>${h(CATEGORIES[v.category]||v.category||'Riferimento precedente')} · ${h(v.createdAt)} · versione ${h(v.sourceCommit||'non identificata')}</small>${para('Che cosa hai osservato',v.text)}${para('Che cosa ti aspettavi',v.expected)}${para('Effetto e gravità',v.impact)}${para('Proposta e perché',v.proposal)}</article>`).join('') || '<p>Nessun feedback confermato. Le eventuali bozze sono conservate nel backup JSON.</p>'}<h2>Annotazioni (${annotations.length})</h2>${annotations.map(a=>`<article><h3>${h(a.task?.title||a.task?.id||a.id)}</h3><small>${h(a.kind)} · ${h(a.updatedAt)}</small>${para('Osservazione',a.observation?.observed)}${para('Attesa',a.observation?.expected)}${para('Impatto',a.observation?.impact)}${visual(a)}<p>Segni sulla pagina: ${a.shapes?.length||0}; segni sull’immagine: ${a.imageShapes?.length||0}. Coordinate complete nel JSON.</p></article>`).join('')}<h2>Dati e limiti</h2><p>Il backup JSON associato conserva i passaggi, gli eventi, le bozze e le versioni. Per riprendere da un altro dispositivo usa il codice personale dopo aver verificato il salvataggio online. I dati non sincronizzati viaggiano solo con il backup.</p>${data.unsavedDraft?`<section><h2>Bozza di sicurezza non confermata</h2><pre>${h(JSON.stringify(data.unsavedDraft,null,2))}</pre></section>`:''}</html>`;
}
