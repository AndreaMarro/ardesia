/* Review evidence is separate from study commands. Opening a route is never a reading or a successful attempt. */
import {createReviewClient} from './review-client.js';
import {progressIndex} from './review-model.js';

const now = () => new Date().toISOString();
const uid = () => globalThis.crypto?.randomUUID?.() || Date.now().toString(36) + '-' + Math.random().toString(36).slice(2);
const categories = [['problem', 'Problema'], ['unclear', 'Poco chiaro'], ['idea', 'Idea'], ['keep', 'Da conservare']];
const fields = ['text', 'expected', 'impact', 'proposal'];
const validId = value => typeof value === 'string' && /^[a-zA-Z0-9][a-zA-Z0-9_.:/-]{0,179}$/.test(value);
function safeRoute(value) {
  const url = new URL(value, location.origin);
  const query = new URLSearchParams();
  for (const [key, val] of url.searchParams) if (['course', 'corso', 'id', 'vista', 'view', 'resource', 'risorsa'].includes(key) && /^[a-zA-Z0-9._/-]{1,160}$/.test(val)) query.set(key, val);
  let fragment = '';
  try { const decoded = decodeURIComponent(url.hash.slice(1)); if (/^[a-zA-Z0-9_./:-]{0,300}$/.test(decoded) && !/(token|secret|password|vercel|access[_-]?key|cric_review)/i.test(decoded)) fragment = decoded; } catch { /* Keep the safe pathname. */ }
  return url.pathname + (query.size ? '?' + query.toString() : '') + (fragment ? '#' + fragment : '');
}
function normalizedRoute(value) {
  let route = safeRoute(value);
  if (route === '/' || route === '/#') route = '/#home';
  return route.replace(/(#corso\/[a-zA-Z0-9_-]+)\/parti$/, '$1');
}
function flatten(catalog) {
  const items = [];
  const visit = list => { for (const item of list || []) { items.push(item); visit(item.children?.items); } };
  for (const section of catalog?.sections || []) visit(section.items);
  return items;
}
function deviceId() {
  try { let value = localStorage.getItem('cric:review:device:v3'); if (!value) { value = uid(); localStorage.setItem('cric:review:device:v3', value); } return value; } catch { return uid(); }
}

export async function startReviewPage({initialResourceId, storedContext = null, sessionKey = 'cric:review:active:v3'} = {}) {
  if (!validId(initialResourceId) || document.getElementById('cric-review-dock')) return;
  const thisDevice = deviceId();
  const client = createReviewClient();
  let profile = null, resource = null, candidate = null, catalog = null, controller = null, bridge = null;
  let stopped = false, frozen = false, transitioning = false, progressBusy = false, routeGeneration = 0, lastRoute = '';
  let annotationTimer, routeTimer, unsubscribe = () => {}, visualLoading = null, errorDraft = null;
  let pinnedRecords = [];
  const writes = new Set();
  const allItems = new Map(), routeItems = new Map();
  function node(tag, className = '', text) { const result = document.createElement(tag); if (className) result.className = className; if (text !== undefined) result.textContent = text; return result; }
  function button(label, action, className = 'cric-review-small-button') { const result = node('button', className, label); result.type = 'button'; result.addEventListener('click', action); return result; }
  function stylesheet(href) { if (document.querySelector('link[href="' + href + '"]')) return; const link = node('link'); link.rel = 'stylesheet'; link.href = href; document.head.append(link); }
  stylesheet('/daiana/pagina.css');
  const dock = node('aside'); dock.id = 'cric-review-dock'; dock.dataset.reviewVersion = '3'; dock.setAttribute('aria-label', 'Revisione della pagina');
  const trigger = button('✎ Segnala un dettaglio', togglePanel, ''); trigger.id = 'cric-review-toggle'; trigger.setAttribute('aria-expanded', 'false'); trigger.setAttribute('aria-controls', 'cric-review-panel');
  const panel = node('section'); panel.id = 'cric-review-panel'; panel.hidden = true;
  const heading = node('div', 'cric-review-heading');
  const close = button('Chiudi pannello', () => hide());
  heading.append(node('h2', '', 'Che cosa miglioreresti qui?'), close);
  const identity = node('p', 'cric-review-task', 'Verifica del profilo…'); identity.dataset.reviewIdentity = 'true';
  const place = node('p', 'cric-review-place'); place.dataset.reviewResource = 'true';
  const storage = node('p', 'cric-review-storage', 'Caricamento del quaderno…'); storage.setAttribute('role', 'status');
  const controls = node('fieldset', 'cric-review-controls'); controls.disabled = true;
  const legend = node('legend', 'cric-review-sr-only', 'Osservazione e avanzamento'); controls.append(legend);
  const form = node('div', 'cric-review-quick');
  const categoryLabel = node('label', 'cric-review-field');
  const category = node('select'); category.name = 'review-category'; category.dataset.reviewField = 'category';
  for (const [value, label] of categories) { const option = node('option', '', label); option.value = value; category.append(option); }
  categoryLabel.append(node('span', '', 'Che cosa vuoi segnalare?'), category);
  const inputs = {};
  function field(key, label, rows = 2) { const group = node('label', 'cric-review-field'); const input = node('textarea'); input.name = 'review-' + key; input.rows = rows; input.maxLength = 12000; input.dataset.reviewField = key; group.append(node('span', '', label), input); inputs[key] = input; input.addEventListener('input', saveDraft); return group; }
  const observation = field('text', 'Descrivi il punto preciso e quello che è successo', 3);
  inputs.text.placeholder = 'Per esempio: nel secondo passaggio non capisco perché cambia il segno; ho dovuto tornare all’inizio.';
  const detail = node('details', 'cric-review-details');
  detail.append(node('summary', '', 'Aggiungi dettagli o una proposta'), field('expected', 'Che cosa ti aspettavi?'), field('impact', 'Che effetto ha avuto su di te?'), field('proposal', 'Che idea proponi e perché aiuterebbe? (facoltativo)'));
  const save = button('Conserva osservazione', saveFeedback, 'cric-review-primary'); save.dataset.reviewAction = 'save';
  form.append(categoryLabel, observation, node('p', 'cric-review-help', 'Le critiche precise ci aiutano. Scrivi anche ciò che manca, confonde o ti fa perdere tempo. Non devi risolvere tu il problema; se hai un’idea, spiegala.'), detail, save);
  category.addEventListener('change', saveDraft);
  const progress = node('details', 'cric-review-details');
  progress.append(node('summary', '', 'Che cosa hai effettivamente fatto?'));
  const progressHelp = node('p', 'cric-review-help', 'La pagina è aperta. Solo tu puoi confermare di averla guardata o provata. Una critica non completa automaticamente il passaggio.');
  const progressButtons = node('div', 'cric-review-actions');
  const seen = button('Ho guardato', () => setProgress('seen')); seen.dataset.reviewAction = 'seen'; seen.setAttribute('aria-pressed', 'false');
  const tried = button('Ho provato', () => setProgress('tried')); tried.dataset.reviewAction = 'tried'; tried.setAttribute('aria-pressed', 'false');
  progressButtons.append(seen, tried);
  const deferLabel = node('label', 'cric-review-field');
  const defer = node('select'); defer.dataset.reviewField = 'deferred-kind';
  for (const [value, label] of [['later', 'Continuo più tardi'], ['blocked', 'Non riesco ad accedere o a procedere'], ['not-applicable', 'Non posso provarlo in questo contesto']]) { const option = node('option', '', label); option.value = value; defer.append(option); }
  deferLabel.append(node('span', '', 'Se qualcosa resta da fare'), defer);
  const deferNoteLabel = node('label', 'cric-review-field');
  const deferNote = node('textarea'); deferNote.rows = 2; deferNote.maxLength = 4000; deferNote.dataset.reviewField = 'deferred-note';
  deferNoteLabel.append(node('span', '', 'Che cosa ti ha fermato? (facoltativo)'), deferNote);
  const deferActions = node('div', 'cric-review-actions');
  const deferSave = button('Conserva ciò che manca', () => setProgress('deferred'));
  const deferClear = button('Rimuovi rinvio', () => setProgress('deferred', true)); deferClear.hidden = true;
  deferActions.append(deferSave, deferClear); progress.append(progressHelp, progressButtons, deferLabel, deferNoteLabel, deferActions);
  const visual = node('details', 'cric-review-details'); visual.dataset.reviewVisual = 'true';
  visual.append(node('summary', '', 'Segna un punto, disegna o allega uno screenshot'));
  const uncover = button('Libera la pagina per disegnare', () => hide(false));
  const annotationPanel = node('div'); annotationPanel.id = 'annotation-panel';
  visual.append(node('p', 'cric-review-help', 'Scegli Area, Pennarello o Punto. Poi libera la pagina per raggiungere anche le zone coperte dal pannello. Esc riattiva la navigazione.'), uncover, annotationPanel);
  visual.addEventListener('toggle', () => { if (visual.open && !frozen) loadVisual().catch(error => message(error.message, true)); });
  controls.append(form, progress, visual);
  const notice = node('p', 'cric-review-notice'); notice.setAttribute('role', 'status'); notice.dataset.reviewNotice = 'true';
  const footer = node('div', 'cric-review-footer');
  const back = node('a', '', 'Torna alla mappa e al quaderno'); back.href = '/daiana/revisione.html#' + encodeURIComponent(initialResourceId);
  const backup = button('Esporta copia di sicurezza', exportBackup); backup.dataset.reviewAction = 'backup';
  const stop = button('Termina revisione in questa scheda', stopReview);
  footer.append(back, backup, stop); panel.append(heading, identity, place, storage, controls, notice, footer); dock.append(trigger, panel); document.body.append(dock);

  function message(value, error = false) { notice.textContent = value; notice.dataset.error = String(error); }
  function show() { panel.hidden = false; trigger.setAttribute('aria-expanded', 'true'); close.focus({preventScroll: true}); }
  function hide(navigate = true) { if (navigate) controller?.setMode('navigate'); panel.hidden = true; trigger.setAttribute('aria-expanded', 'false'); trigger.focus({preventScroll: true}); }
  function togglePanel() { if (panel.hidden) show(); else hide(); }
  const escape = event => { if (event.key === 'Escape' && !panel.hidden) { event.preventDefault(); hide(); } };
  document.addEventListener('keydown', escape);
  function guard() {
    if (stopped || frozen || !profile || client.status().identityChanged || client.profile?.id !== profile.id) throw new Error('Il profilo è cambiato. Gli appunti restano alla persona che li ha scritti. Esporta la copia o riapri la revisione.');
  }
  function context() { return {sourceCommit: candidate?.codeCommit || candidate?.version || 'unknown', sourceFingerprint: catalog?.sourceFingerprint || null, deviceId: thisDevice, device: {width: innerWidth, height: innerHeight, pointer: matchMedia('(pointer: coarse)').matches ? 'touch' : 'mouse-or-keyboard'}, route: resource?.route || safeRoute(location.href), title: resource?.title || document.title}; }
  function draftValue() { return {type: 'feedback-draft', resourceId: resource?.id, category: category.value, ...Object.fromEntries(fields.map(key => [key, inputs[key].value])), ...context(), updatedAt: now()}; }
  function tracked(promise) { writes.add(promise); promise.finally(() => writes.delete(promise)).catch(() => {}); return promise; }
  function saveDraft() {
    if (transitioning || !resource) return;
    const value = draftValue();
    try { guard(); } catch (error) { errorDraft = value; message(error.message, true); return; }
    tracked(client.put('draft:' + resource.id, value)).then(() => { if (errorDraft?.resourceId === value.resourceId && errorDraft.updatedAt === value.updatedAt) errorDraft = null; }).catch(error => { errorDraft = value; message('Salvataggio della bozza non confermato. Esporta la copia di sicurezza prima di chiudere. ' + (error.message || ''), true); });
  }
  function restoreDraft() {
    const draft = client.get('draft:' + resource.id)?.value;
    category.value = categories.some(([key]) => key === draft?.category) ? draft.category : 'problem';
    for (const key of fields) inputs[key].value = typeof draft?.[key] === 'string' ? draft[key] : '';
    if (fields.some(key => inputs[key].value.trim())) message(draft?.sourceCommit && draft.sourceCommit !== context().sourceCommit ? 'Bozza di una versione precedente. Rileggi il punto nella versione aperta e verifica il testo prima di conservarlo come nuova osservazione.' : 'Bozza ritrovata per questa pagina. Puoi completarla o conservarla così.');
    else message('Puoi scrivere una critica, una domanda, un’idea oppure indicare un elemento da conservare.');
  }
  function currentProgress() {
    const version = context().sourceCommit;
    const aggregate = client.get('progress:' + resource.id)?.value;
    const value = aggregate?.sourceCommit === version ? aggregate : {};
    const records = client.list().filter(record => record.value?.resourceId === resource.id);
    const projected = progressIndex(records, version).get(resource.id);
    if (!projected) return value;
    const events = records.filter(record => record.value?.type === 'review-event' && record.value.sourceCommit === version).sort((a, b) => String(a.value.at).localeCompare(String(b.value.at)) || a.key.localeCompare(b.key));
    const timestamps = {};
    for (const event of events) if (['opened', 'seen', 'tried'].includes(event.value.action)) timestamps[event.value.action] = event.value.confirmed !== false ? event.value.at : null;
    return {...value, openedAt: projected.opened ? timestamps.opened || value.openedAt || null : null, seenAt: projected.seen ? timestamps.seen || value.seenAt || null : null, triedAt: projected.tried ? timestamps.tried || value.triedAt || null : null, deferred: projected.deferred};
  }
  function renderProgress() {
    if (!resource) return;
    const value = currentProgress();
    seen.setAttribute('aria-pressed', String(!!value.seenAt)); tried.setAttribute('aria-pressed', String(!!value.triedAt));
    seen.textContent = value.seenAt ? 'Guardata · annulla' : 'Ho guardato'; tried.textContent = value.triedAt ? 'Provata · annulla' : 'Ho provato';
    deferClear.hidden = !value.deferred;
  }
  async function recordProgress(action, extra = {}) {
    guard();
    const at = now(), item = resource, previous = currentProgress(), details = context();
    const next = {type: 'progress', resourceId: item.id, openedAt: previous.openedAt || null, seenAt: previous.seenAt || null, triedAt: previous.triedAt || null, deferred: previous.deferred || null, ...previous, ...details};
    if (action === 'opened') { next.openedAt ||= at; next.lastOpenedAt = at; }
    if (action === 'seen') next.seenAt = extra.confirmed ? at : null;
    if (action === 'tried') next.triedAt = extra.confirmed ? at : null;
    if (action === 'deferred') next.deferred = extra.deferred;
    await tracked(client.put('event:' + uid(), {type: 'review-event', resourceId: item.id, action, at, ...details, ...extra}));
    guard();
    await tracked(client.put('progress:' + item.id, next));
    if (resource?.id === item.id) renderProgress();
  }
  async function setProgress(action, clear = false) {
    if (transitioning || progressBusy || !resource) return;
    progressBusy = true;
    for (const control of [seen, tried, deferSave, deferClear]) control.disabled = true;
    try {
      const current = currentProgress();
      const extra = action === 'deferred' ? {deferred: clear ? null : {kind: defer.value, note: deferNote.value.trim(), at: now()}} : {confirmed: !current[action + 'At']};
      await recordProgress(action, extra);
      message(action === 'deferred' ? (clear ? 'Rinvio rimosso; le conferme precedenti restano.' : 'Conservato ciò che resta da fare. Puoi riprendere dalla mappa.') : 'Conferma conservata. Guardare, provare e commentare restano passaggi distinti.');
    } catch (error) { message('Conferma non completata. ' + error.message, true); }
    finally { progressBusy = false; for (const control of [seen, tried, deferSave, deferClear]) control.disabled = frozen; }
  }
  async function saveFeedback() {
    if (transitioning || !resource || save.disabled) return;
    if (!inputs.text.value.trim()) { message('Scrivi il punto che hai notato: bastano poche frasi concrete. I dettagli aggiuntivi sono facoltativi.', true); inputs.text.focus(); return; }
    save.disabled = true;
    const value = {...draftValue(), type: 'feedback', createdAt: now()}; delete value.updatedAt;
    try {
      guard();
      await tracked(client.put('feedback:' + uid(), value));
      guard();
      const currentDraft = client.get('draft:' + value.resourceId)?.value;
      if (!currentDraft || (currentDraft.category === value.category && fields.every(key => currentDraft[key] === value[key]))) {
        const cleared = {...value, type: 'feedback-draft', ...Object.fromEntries(fields.map(key => [key, ''])), updatedAt: now(), clearedAt: now()}; delete cleared.createdAt;
        await tracked(client.put('draft:' + value.resourceId, cleared));
        if (resource.id === value.resourceId && category.value === value.category && fields.every(key => inputs[key].value === value[key])) for (const key of fields) inputs[key].value = '';
      }
      errorDraft = null;
      message('Osservazione conservata. Aggiungi un altro dettaglio oppure torna alla mappa. Il salvataggio non conferma che hai provato la pagina.');
    } catch (error) { errorDraft = value; message('Non ho potuto confermare tutti i salvataggi. La tua osservazione resta nella copia di sicurezza. ' + error.message, true); }
    finally { save.disabled = frozen || transitioning; }
  }
  function renderStatus(status) {
    if (profile && (status.identityChanged || status.profile?.id !== profile.id)) {
      if (!frozen) { errorDraft ||= resource ? draftValue() : null; frozen = true; controls.disabled = true; controller?.setMode('navigate'); bridge?.stop(); message('La persona collegata è cambiata in un’altra scheda. Questi appunti restano di ' + profile.name + '. Esporta la copia di sicurezza e riapri la revisione per continuare.', true); }
      storage.textContent = 'Profilo cambiato · scrittura sospesa'; return;
    }
    if (profile) pinnedRecords = client.list();
    const labels = {loading: 'Caricamento del quaderno…', syncing: 'Sincronizzazione in corso…', synced: 'Sincronizzato con il tuo profilo.', offline: 'Connessione non disponibile. Gli invii pendenti restano su questo dispositivo.', conflict: 'Versioni diverse conservate: confrontale nel quaderno.', error: 'Salvataggio non confermato. Esporta una copia prima di chiudere.', guest: 'Identificati dalla mappa della revisione per conservare gli appunti.'};
    storage.textContent = (labels[status.state] || 'Verifica del salvataggio…') + (status.pending ? ' ' + status.pending + ' invii in attesa.' : '');
    if (status.error) storage.textContent += ' ' + status.error;
    storage.dataset.error = String(['error', 'conflict'].includes(status.state));
    renderProgress();
  }
  async function resolveResource(route) {
    const found = routeItems.get(normalizedRoute(route));
    if (found) return {...found, route};
    const currentURL = new URL(route, location.origin);
    // A native leaf may be reused by C6 while retaining its original product ID.
    // Its parent-course route must not create another resource or cover siblings.
    const parts = currentURL.hash.slice(1).split('/').filter(Boolean);
    const nativeId = ['materiale', 'lab', 'banco'].includes(parts[0]) ? parts[1] : parts[0] === 'corso' && parts[2] === 'metodo' ? parts[3] : null;
    const native = nativeId ? allItems.get('native:' + nativeId) : parts[0] === 'strumento' ? allItems.get('free:' + parts[1]) : null;
    const nativePath = value => ['/', '/index.html', '/multidiscipline/index.html'].includes(value) ? '/' : value;
    if (native?.url && nativePath(new URL(native.url, location.origin).pathname) === nativePath(currentURL.pathname)) return {...native, route};
    const corpusId = currentURL.pathname.startsWith('/corpus-revisione/') ? currentURL.searchParams.get('id') : null;
    if (corpusId && validId('corpus:' + corpusId)) return {id: 'corpus:' + corpusId, title: 'Voce editoriale ' + corpusId, route};
    const digest = globalThis.crypto?.subtle ? [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(route)))].map(value => value.toString(16).padStart(2, '0')).join('') : uid();
    return {id: 'uncatalogued:' + digest, title: document.title + ' · pagina fuori catalogo', route};
  }
  async function routeChanged(force = false) {
    if (stopped || frozen || !profile) return;
    const route = safeRoute(location.href);
    if (!force && route === lastRoute) return;
    lastRoute = route;
    const generation = ++routeGeneration; transitioning = true; controls.disabled = true;
    try {
      const next = await resolveResource(route);
      await Promise.allSettled([...writes]);
      if (generation !== routeGeneration || stopped || frozen) return;
      if (controller) await controller.setTask({id: next.id, title: next.title});
      if (generation !== routeGeneration || stopped || frozen) return;
      resource = next; place.textContent = next.title; back.href = '/daiana/revisione.html#' + encodeURIComponent(next.id);
      try { sessionStorage.setItem(sessionKey, JSON.stringify({resourceId: next.id, profileId: profile.id, profileName: profile.name})); } catch { /* Every field still uses the durable review client. */ }
      restoreDraft(); renderProgress();
      const current = currentProgress(); defer.value = current.deferred?.kind || 'later'; deferNote.value = current.deferred?.note || '';
      await recordProgress('opened', {confirmed: true});
    } catch (error) { message('L’apertura o il cambio pagina non sono stati conservati. ' + error.message, true); }
    finally { if (generation === routeGeneration) { transitioning = false; controls.disabled = frozen || !profile; } }
  }
  function scheduleAnnotationSync() {
    clearTimeout(annotationTimer);
    annotationTimer = setTimeout(() => { if (!frozen && controller && bridge) bridge.sync(controller).catch(error => message('Appunti visivi conservati localmente; sincronizzazione da completare. ' + error.message, true)); }, 600);
  }
  async function loadVisual() {
    guard();
    if (controller) return controller;
    if (visualLoading) return visualLoading;
    visualLoading = (async () => {
      stylesheet('/daiana/annotazioni.css');
      const [annotations, synchronization] = await Promise.all([import('./annotazioni.js'), import('./review-annotations.js')]);
      guard();
      bridge = synchronization.createReviewAnnotations({client, storageScope: profile.id, deviceId: thisDevice, onStatus: event => { if (event.error) message(event.error, true); }});
      await bridge.ready;
      guard();
      controller = annotations.createAnnotator({container: annotationPanel, targetWindow: window, storageScope: profile.id, candidate, task: {id: resource.id, title: resource.title}, onSave: scheduleAnnotationSync, onChange: scheduleAnnotationSync});
      await controller.ready;
      return controller;
    })();
    try { return await visualLoading; } catch (error) { visualLoading = null; throw error; }
  }
  async function exportBackup() {
    try {
      const owner = profile || (storedContext?.profileId ? {id: storedContext.profileId, name: storedContext.profileName} : null);
      const annotations = owner ? await import('./annotazioni.js').then(module => controller ? controller.exportData() : module.exportArchive({storageScope: owner.id})) : null;
      // The client may have switched account. Do not mix its new cache with this tab's pinned identity.
      const records = client.profile?.id === owner?.id ? client.list() : pinnedRecords;
      const value = {schema: 'cric-review/3', profile: owner, records, annotations, exportedAt: now(), sourceCommit: candidate?.codeCommit || candidate?.version || 'unknown', ...(errorDraft ? {unsavedDraft: errorDraft} : {})};
      const url = URL.createObjectURL(new Blob([JSON.stringify(value, null, 2)], {type: 'application/json'}));
      const link = node('a'); link.href = url; link.download = 'cric-revisione-backup.json'; link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
      message('Copia preparata. Comprende gli appunti disponibili in questa scheda e le annotazioni della persona indicata.');
    } catch (error) { message('Non è stato possibile preparare la copia: ' + error.message, true); }
  }
  async function stopReview() {
    await Promise.allSettled([...writes]);
    try {
      if (controller) { const archive = await controller.exportData(); if (archive.storage?.persisted === false) throw new Error('Le annotazioni non sono tutte salvate sul dispositivo.'); }
      if (!frozen && bridge) await bridge.sync(controller);
      if (errorDraft || client.status().state === 'error') throw new Error('Alcuni appunti non hanno un salvataggio confermato.');
    } catch (error) { show(); message(error.message + ' Esporta la copia di sicurezza prima di chiudere la scheda.', true); return; }
    stopped = true; clearInterval(routeTimer); clearTimeout(annotationTimer); unsubscribe(); bridge?.stop(); controller?.destroy();
    document.removeEventListener('keydown', escape); window.removeEventListener('hashchange', routeListener); window.removeEventListener('popstate', routeListener); document.removeEventListener('visibilitychange', visibility);
    try { sessionStorage.removeItem(sessionKey); } catch { /* Nothing else is deleted. */ }
    const clean = new URL(location.href); clean.searchParams.delete('cric_review_item'); history.replaceState(history.state, '', clean); dock.remove();
  }
  const routeListener = () => { routeChanged().catch(error => message(error.message, true)); };
  const visibility = () => { if (document.visibilityState === 'hidden' && !frozen && controller && bridge) bridge.sync(controller).catch(() => {}); };
  try {
    const [person, manifest, inventory] = await Promise.all([client.ready(), fetch('/daiana/manifest.json', {cache: 'no-store'}).then(response => response.ok ? response.json() : null).catch(() => null), fetch('/daiana/catalogo.json', {cache: 'no-store'}).then(response => response.ok ? response.json() : null).catch(() => null)]);
    profile = person || client.profile; candidate = manifest; catalog = inventory;
    for (const item of flatten(catalog)) { allItems.set(item.id, item); if (item.url && new URL(item.url, location.origin).origin === location.origin && !['contained', 'workflow', 'reference'].includes(item.navigation) && item.countsAsResource !== false) routeItems.set(normalizedRoute(item.url), item); }
    if (!profile) { identity.textContent = 'Nessuna persona identificata'; storage.textContent = 'Apri la mappa della revisione e accedi con il tuo profilo. Nessun passaggio è stato attribuito a qualcuno.'; show(); return; }
    if (storedContext?.profileId && storedContext.profileId !== profile.id) {
      profile = {id: storedContext.profileId, name: storedContext.profileName || 'profilo precedente'}; identity.textContent = 'Appunti di ' + profile.name; renderStatus(client.status()); show(); return;
    }
    identity.textContent = 'Stai contribuendo come ' + profile.name;
    unsubscribe = client.subscribe(renderStatus);
    await routeChanged(true);
    window.addEventListener('hashchange', routeListener); window.addEventListener('popstate', routeListener); document.addEventListener('visibilitychange', visibility);
    routeTimer = setInterval(routeListener, 800);
  } catch (error) { storage.textContent = 'Il quaderno non è disponibile. Apri la mappa della revisione per riprendere.'; message(error.message, true); show(); }
}
