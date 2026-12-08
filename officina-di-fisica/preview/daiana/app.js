/* Feedback personale di revisione. Nessun invio, nessuna autorità sulle edizioni Core. */
(() => {
  'use strict';

  const STORAGE_KEY = 'cric:daiana:feedback:v1';
  const $ = (selector) => document.querySelector(selector);
  const form = $('#note-form');
  const fields = ['text', 'course', 'category', 'resource', 'action', 'expected', 'observed'];
  const textFields = Object.fromEntries(fields.map((name) => [name, $(`#note-${name}`)]));
  let notes = [];
  let attachments = [];
  let editingId = null;
  let manifest = null;
  let health = null;
  let storageReadable = true;
  let storageConflict = false;
  let saveTimer;
  let firstTimer;
  let notificationTimer;
  let serviceRequest = 0;

  const cleanString = (value, limit = 20000) => typeof value === 'string' ? value.slice(0, limit) : '';
  const isObject = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);
  const newId = () => window.crypto?.randomUUID?.() || `note-${Date.now()}-${Math.random().toString(16).slice(2)}`;

  function node(tag, className, value) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (value !== undefined) element.textContent = value;
    return element;
  }

  function candidateSnapshot() {
    return {
      title: manifest?.title || 'CRIC · Revisione',
      version: manifest?.version || null,
      status: manifest?.status || 'unknown',
      codeCommit: manifest?.codeCommit || null,
      contentVersion: manifest?.contentVersion || null,
      publishedAt: manifest?.publishedAt || null,
      deploymentUrl: manifest?.deploymentUrl || `${location.origin}${location.pathname}`,
      backendReportedCommit: health?.commit || null,
      recordedAt: new Date().toISOString()
    };
  }

  function getDraft() {
    return {
      ...Object.fromEntries(fields.map((name) => [name, textFields[name].value])),
      attachments: attachments.map((file) => ({...file})),
      editingId,
      candidate: candidateSnapshot()
    };
  }

  function sanitizeFile(file) {
    if (!isObject(file) || !cleanString(file.name)) return null;
    return {
      name: cleanString(file.name, 500),
      type: cleanString(file.type, 150),
      size: Number.isFinite(file.size) && file.size >= 0 ? file.size : 0,
      lastModified: Number.isFinite(file.lastModified) ? file.lastModified : null,
      contentIncluded: false
    };
  }

  function normalizeNote(note) {
    if (!isObject(note) || !cleanString(note.text)) return null;
    const result = Object.fromEntries(fields.map((field) => [field, cleanString(note[field])]));
    return {
      ...result,
      id: cleanString(note.id, 100) || newId(),
      kind: cleanString(note.kind, 100) || 'observation',
      createdAt: cleanString(note.createdAt, 100),
      updatedAt: cleanString(note.updatedAt, 100),
      candidate: isObject(note.candidate) ? note.candidate : null,
      attachments: Array.isArray(note.attachments) ? note.attachments.map(sanitizeFile).filter(Boolean) : []
    };
  }

  function restoreDraft(draft) {
    if (!isObject(draft)) return;
    for (const name of fields) {
      const field = textFields[name];
      const value = cleanString(draft[name]);
      if (field.tagName === 'SELECT') {
        if ([...field.options].some((option) => option.value === value)) field.value = value;
      } else field.value = value;
    }
    attachments = Array.isArray(draft.attachments) ? draft.attachments.map(sanitizeFile).filter(Boolean) : [];
    editingId = notes.some((note) => note.id === draft.editingId) ? draft.editingId : null;
    updateEditState();
    renderFileReferences();
  }

  function loadSaved() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return;
      const saved = JSON.parse(raw);
      if (!isObject(saved) || saved.schemaVersion !== 1 || !Array.isArray(saved.notes)) {
        throw new Error('Unsupported or damaged local archive');
      }
      notes = saved.notes.map(normalizeNote).filter(Boolean);
      restoreDraft(saved.draft);
      $('#first-impression').value = cleanString(saved.firstImpression, 12000);
      if (textFields.text.value) setDraftStatus('Bozza ritrovata in questo browser.');
      if ($('#first-impression').value) $('#first-status').textContent = 'Bozza ritrovata';
    } catch (error) {
      storageReadable = false;
      setDraftStatus('Archivio locale non accessibile o non leggibile. I nuovi appunti restano in memoria: esportali prima di chiudere.', true);
      $('#first-status').textContent = 'Salvataggio locale non disponibile';
    }
  }

  function setDraftStatus(message, failed = false) {
    $('#draft-status').textContent = message;
    $('#draft-status').dataset.error = String(failed);
  }

  function persist(message = 'Bozza salvata in questo browser.') {
    if (storageConflict) {
      setDraftStatus('Un’altra scheda ha modificato il quaderno. Questa copia resta in memoria: esportala prima di ricaricare.', true);
      return false;
    }
    if (!storageReadable) {
      setDraftStatus('Appunti conservati in memoria per questa scheda. Esportali: il salvataggio nel browser non è disponibile.', true);
      return false;
    }
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({
        schemaVersion: 1,
        updatedAt: new Date().toISOString(),
        notes,
        draft: getDraft(),
        firstImpression: $('#first-impression').value
      }));
      setDraftStatus(message);
      return true;
    } catch (error) {
      setDraftStatus('Salvataggio locale non riuscito. Gli appunti sono ancora in questa scheda: esportali prima di chiudere.', true);
      return false;
    }
  }

  function notify(message, undo) {
    clearTimeout(notificationTimer);
    const target = $('#notification');
    target.replaceChildren(node('span', '', message));
    if (undo) {
      const button = node('button', '', 'Annulla');
      button.type = 'button';
      button.addEventListener('click', () => { undo(); target.replaceChildren(); }, {once: true});
      target.append(button);
    }
    notificationTimer = setTimeout(() => target.replaceChildren(), undo ? 20000 : 7000);
  }

  function formatDate(value) {
    const date = new Date(value);
    if (!value || Number.isNaN(date.getTime())) return 'Data non disponibile';
    return new Intl.DateTimeFormat('it-IT', {dateStyle: 'medium', timeStyle: 'short'}).format(date);
  }

  function shortCommit(value) {
    return typeof value === 'string' && /^[a-f0-9]{7,40}$/i.test(value) ? value.slice(0, 10) : null;
  }

  function sizeLabel(size) {
    if (size >= 1024 * 1024) return `${(size / (1024 * 1024)).toFixed(1)} MB`;
    if (size >= 1024) return `${Math.round(size / 1024)} KB`;
    return `${size} byte`;
  }

  function renderFileReferences() {
    const list = $('#file-references');
    list.replaceChildren();
    attachments.forEach((file, index) => {
      const item = node('li');
      item.append(node('span', '', `${file.name} · ${sizeLabel(file.size)} · solo riferimento`));
      const remove = node('button', '', 'Rimuovi');
      remove.type = 'button';
      remove.setAttribute('aria-label', `Rimuovi riferimento a ${file.name}`);
      remove.addEventListener('click', () => {
        attachments.splice(index, 1);
        renderFileReferences();
        persist();
      });
      item.append(remove);
      list.append(item);
    });
  }

  function updateEditState() {
    $('#save-note').textContent = editingId ? 'Conserva la modifica' : 'Conserva l’appunto';
    $('#cancel-edit').hidden = !editingId;
  }

  function clearDraft() {
    form.reset();
    editingId = null;
    attachments = [];
    updateEditState();
    renderFileReferences();
  }

  function beginEdit(note) {
    if ((textFields.text.value.trim() || attachments.length) && editingId !== note.id) {
      notify('Conserva prima l’appunto che stai scrivendo, poi apri la modifica.');
      textFields.text.focus();
      return;
    }
    restoreDraft({...note, editingId: note.id});
    persist('Appunto aperto in modifica.');
    $('#appunti').scrollIntoView({block: 'start'});
    textFields.text.focus({preventScroll: true});
  }

  function removeNote(note) {
    const position = notes.findIndex((entry) => entry.id === note.id);
    if (position === -1) return;
    notes.splice(position, 1);
    if (editingId === note.id) clearDraft();
    renderNotes();
    persist('Appunto rimosso dal quaderno locale.');
    notify('Appunto rimosso.', () => {
      notes.splice(Math.min(position, notes.length), 0, note);
      renderNotes();
      persist('Appunto ripristinato.');
    });
  }

  function renderNotes() {
    $('#notes-count').textContent = String(notes.length);
    $('#nav-count').textContent = String(notes.length);
    const target = $('#saved-note-list');
    target.replaceChildren();
    if (!notes.length) {
      target.append(node('p', 'empty-notes', 'Il quaderno è aperto. Il primo appunto può essere una domanda.'));
      return;
    }
    [...notes].reverse().forEach((note) => {
      const article = node('article', 'saved-note');
      const heading = node('div', 'saved-note-header');
      heading.append(node('strong', '', note.course || 'Generale'), node('span', '', formatDate(note.createdAt)));
      article.append(heading, node('p', 'saved-note-text', note.text));
      if (note.category && note.category !== 'Da capire') article.append(node('p', 'saved-note-meta', note.category));
      if (note.resource) article.append(node('p', 'saved-note-meta', `Risorsa: ${note.resource}`));
      if (note.attachments.length) article.append(node('p', 'saved-note-meta', `File da allegare: ${note.attachments.map((file) => file.name).join(', ')}`));
      const version = note.candidate?.version;
      article.append(node('p', 'saved-note-meta', `Versione: ${version || 'non dichiarata al momento dell’appunto'}`));
      const controls = node('div', 'saved-note-controls');
      const edit = node('button', '', 'Modifica');
      edit.type = 'button';
      edit.setAttribute('aria-label', `Modifica l’appunto ${note.course || 'Generale'} del ${formatDate(note.createdAt)}`);
      edit.addEventListener('click', () => beginEdit(note));
      const remove = node('button', '', 'Rimuovi');
      remove.type = 'button';
      remove.addEventListener('click', () => removeNote(note));
      controls.append(edit, remove);
      article.append(controls);
      target.append(article);
    });
  }

  form.addEventListener('input', () => {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => persist(), 450);
  });
  form.addEventListener('change', () => persist());
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    clearTimeout(saveTimer);
    const draft = getDraft();
    if (!draft.text.trim()) {
      textFields.text.setCustomValidity('Scrivi almeno un’osservazione.');
      textFields.text.reportValidity();
      return;
    }
    textFields.text.setCustomValidity('');
    const previous = notes.find((note) => note.id === editingId);
    const now = new Date().toISOString();
    const entry = {
      ...Object.fromEntries(fields.map((name) => [name, draft[name].trim()])),
      id: previous?.id || newId(),
      kind: previous?.kind || 'observation',
      createdAt: previous?.createdAt || now,
      updatedAt: now,
      candidate: previous?.candidate || candidateSnapshot(),
      attachments: [...attachments]
    };
    if (previous) notes[notes.indexOf(previous)] = entry;
    else notes.push(entry);
    clearDraft();
    renderNotes();
    const saved = persist('Appunto conservato in questo browser.');
    notify(saved ? 'Appunto conservato nel quaderno locale.' : 'Appunto in memoria: esportalo prima di chiudere.');
  });
  textFields.text.addEventListener('input', () => textFields.text.setCustomValidity(''));
  $('#cancel-edit').addEventListener('click', () => {
    clearDraft();
    persist('Modifica annullata; l’appunto originale è conservato.');
  });

  $('#note-files').addEventListener('change', (event) => {
    for (const file of event.target.files) {
      const reference = sanitizeFile({name: file.name, size: file.size, type: file.type, lastModified: file.lastModified});
      if (!attachments.some((old) => old.name === reference.name && old.size === reference.size && old.lastModified === reference.lastModified)) attachments.push(reference);
    }
    event.target.value = '';
    renderFileReferences();
    persist('Riferimenti ai file salvati nella bozza. I file non sono caricati.');
  });

  $('#first-impression').addEventListener('input', () => {
    clearTimeout(firstTimer);
    firstTimer = setTimeout(() => {
      const saved = persist();
      $('#first-status').textContent = saved ? 'Bozza locale salvata' : 'Solo in memoria: esporta';
    }, 450);
  });
  $('#save-first').addEventListener('click', () => {
    clearTimeout(firstTimer);
    const text = $('#first-impression').value.trim();
    if (!text) {
      $('#first-status').textContent = 'Scrivi prima la tua impressione.';
      $('#first-impression').focus();
      return;
    }
    const now = new Date().toISOString();
    notes.push({
      id: newId(), kind: 'first-impression', text, course: 'Prima impressione', category: 'Da capire',
      resource: `${location.origin}${location.pathname}`, action: '', expected: '', observed: '',
      createdAt: now, updatedAt: now, candidate: candidateSnapshot(), attachments: []
    });
    $('#first-impression').value = '';
    renderNotes();
    const saved = persist('Prima impressione conservata nel quaderno locale.');
    $('#first-status').textContent = saved ? 'Conservata negli appunti' : 'In memoria: esporta';
    notify(saved ? 'La prima impressione è nel tuo quaderno.' : 'Impressione in memoria: esportala prima di chiudere.');
  });

  document.querySelectorAll('[data-note-course]').forEach((button) => {
    button.addEventListener('click', () => {
      const course = button.dataset.noteCourse;
      if (!textFields.text.value.trim() && !editingId) {
        textFields.course.value = course;
        textFields.resource.value = button.dataset.noteResource ? new URL(button.dataset.noteResource, location.origin).href : /^C[1-6]$/.test(course) ? `${location.origin}/#corso/${course}` : '';
        persist();
      } else notify('La bozza che stai scrivendo è ancora qui. Conservala prima di aprire un nuovo appunto.');
      $('#appunti').scrollIntoView({block: 'start'});
      textFields.text.focus({preventScroll: true});
    });
  });

  function exportData() {
    const draft = getDraft();
    return {
      schemaVersion: 1,
      exportedAt: new Date().toISOString(),
      purpose: 'Osservazioni personali sulla candidata CRIC. Non costituiscono approvazione editoriale.',
      storage: 'Browser locale: nessun invio automatico.',
      attachmentPolicy: 'I file non sono incorporati: sono presenti solo riferimenti. Allegare i file separatamente per condividerli.',
      candidateAtExport: candidateSnapshot(),
      notes,
      unsavedDraft: draft.text.trim() || draft.attachments.length ? draft : null,
      unsavedFirstImpression: $('#first-impression').value.trim() || null
    };
  }

  function markdownText(data) {
    const lines = [
      '# CRIC — Quaderno della revisione', '',
      `Esportato: ${formatDate(data.exportedAt)}`, '',
      `Versione dichiarata all’esportazione: ${data.candidateAtExport.version || 'non disponibile'}`, '',
      `URL della candidata: ${data.candidateAtExport.deploymentUrl}`, '',
      data.purpose, '', data.storage, '', data.attachmentPolicy, ''
    ];
    const appendNote = (note, index, draft = false) => {
      lines.push(`## ${draft ? 'Bozza da conservare' : `Appunto ${index + 1}`} · ${note.course || 'Generale'}`, '');
      if (note.createdAt) lines.push(`Data: ${formatDate(note.createdAt)}`, '');
      lines.push(`Versione osservata: ${note.candidate?.version || 'non dichiarata'}`, '');
      if (note.candidate?.codeCommit) lines.push(`Codice: ${note.candidate.codeCommit}`, '');
      lines.push(note.text || '(Riferimenti ai file, nessun testo)', '');
      const labels = {category: 'Tipo', resource: 'Pagina o risorsa', action: 'Azione tentata', expected: 'Risultato atteso', observed: 'Risultato osservato'};
      for (const [key, label] of Object.entries(labels)) {
        if (note[key]) lines.push(`**${label}:**`, '', note[key], '');
      }
      if (note.attachments?.length) {
        lines.push('**File da allegare separatamente:**', '');
        for (const file of note.attachments) lines.push(`- ${file.name} (${sizeLabel(file.size)}, ${file.type || 'tipo non dichiarato'})`);
        lines.push('');
      }
    };
    data.notes.forEach((note, index) => appendNote(note, index));
    if (data.unsavedFirstImpression) lines.push('## Prima impressione — bozza', '', data.unsavedFirstImpression, '');
    if (data.unsavedDraft) appendNote(data.unsavedDraft, data.notes.length, true);
    if (!data.notes.length && !data.unsavedDraft && !data.unsavedFirstImpression) lines.push('Nessuna osservazione registrata.', '');
    return lines.join('\n');
  }

  function downloadExport(format) {
    const data = exportData();
    const content = format === 'json' ? JSON.stringify(data, null, 2) : markdownText(data);
    const blob = new Blob([content], {type: format === 'json' ? 'application/json;charset=utf-8' : 'text/markdown;charset=utf-8'});
    const url = URL.createObjectURL(blob);
    const anchor = node('a');
    anchor.href = url;
    anchor.download = `CRIC-revisione-Daiana-${new Date().toISOString().slice(0, 10)}.${format}`;
    document.body.append(anchor);
    anchor.click();
    anchor.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
    notify('Esportazione preparata. I file indicati negli appunti vanno allegati separatamente.');
  }
  $('#export-json').addEventListener('click', () => downloadExport('json'));
  $('#export-markdown').addEventListener('click', () => downloadExport('md'));
  // Il nuovo dossier include anche le bozze in memoria del quaderno precedente.
  window.CRICLegacyReview = {exportData};
  window.addEventListener('cric-review-before-export', () => {
    clearTimeout(saveTimer);
    clearTimeout(firstTimer);
    persist();
  });

  function safeLink(url) {
    if (typeof url !== 'string') return null;
    try {
      const parsed = new URL(url, location.href);
      return ['https:', 'http:'].includes(parsed.protocol) ? parsed.href : null;
    } catch (error) { return null; }
  }

  function renderManifestList(targetId, title, values, itemFactory) {
    const target = $(targetId);
    target.replaceChildren();
    if (!Array.isArray(values) || !values.length) return;
    target.append(node('h3', '', title));
    const list = node('ul');
    for (const value of values) {
      const entry = itemFactory(value);
      if (entry) list.append(entry);
    }
    target.append(list);
  }

  function renderManifest() {
    const facts = $('#release-facts');
    facts.replaceChildren();
    if (!manifest) return;
    $('#manifest-status').textContent = manifest.verification?.label || 'Stato delle verifiche non dichiarato nel riepilogo della candidata.';
    const details = [
      ['Candidata', manifest.title || 'CRIC'],
      ['Versione', manifest.version || 'Non dichiarata'],
      ['Codice', manifest.codeCommit || 'Commit non ancora dichiarato'],
      ['Contenuti', manifest.contentVersion || 'Edizione da verificare nei materiali'],
      ['Pubblicazione', manifest.publishedAt ? formatDate(manifest.publishedAt) : 'Data non ancora dichiarata'],
      ['Build della candidata', manifest.builtAt ? formatDate(manifest.builtAt) : 'Non ancora dichiarata'],
      ['Servizio osservato', health ? `${health.product} · edizione ${health.edition || 'non dichiarata'}${health.commit ? ` · ${health.commit}` : ''}` : 'Non verificato']
    ];
    for (const [label, value] of details) facts.append(node('dt', '', label), node('dd', '', String(value)));
    renderManifestList('#release-limitations', 'Limiti dichiarati', manifest.limitations, (value) => typeof value === 'string' ? node('li', '', value) : null);
    const linkedItem = (value) => {
      if (typeof value === 'string') return node('li', '', value);
      if (!isObject(value)) return null;
      const item = node('li');
      const label = cleanString(value.title || value.label || value.name) || 'Riferimento';
      const href = safeLink(value.url || value.href);
      if (href) {
        const anchor = node('a', '', `${label} ↗`);
        anchor.href = href; anchor.target = '_blank'; anchor.rel = 'noopener'; item.append(anchor);
      } else item.append(node('span', '', label));
      const status = cleanString(value.status || value.note);
      if (status) item.append(node('span', '', ` — ${status}`));
      return item;
    };
    renderManifestList('#release-materials', 'Materiali ed edizioni', manifest.materials, linkedItem);
    renderManifestList('#release-sources', 'Fonti e prove della candidata', manifest.sources, linkedItem);
    if (isObject(manifest.courses)) {
      document.querySelectorAll('[data-course-state]').forEach((element) => {
        const value = manifest.courses[element.dataset.courseState];
        const label = typeof value === 'string' ? value : value?.label;
        if (typeof label === 'string') element.textContent = label;
      });
    }
  }

  async function fetchJSON(url, timeout = 7000) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeout);
    try {
      const response = await fetch(url, {method: 'GET', cache: 'no-store', credentials: 'same-origin', signal: controller.signal});
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const value = await response.json();
      if (!isObject(value)) throw new Error('Invalid JSON object');
      return value;
    } finally { clearTimeout(timer); }
  }

  async function loadManifest() {
    try {
      manifest = await fetchJSON('/daiana/manifest.json');
      renderManifest();
    } catch (error) {
      $('#manifest-status').textContent = 'Il riepilogo della versione non è disponibile. Puoi esplorare e annotare; gli appunti conserveranno l’URL, senza attribuire una versione non verificata.';
    }
  }

  async function checkService() {
    const requestId = ++serviceRequest;
    $('#service-status').textContent = 'Verifica del servizio…';
    $('#service-detail').textContent = 'Controllo della connessione a CRIC.';
    $('#service-dot').dataset.status = 'pending';
    $('#refresh-status').disabled = true;
    try {
      const result = await fetchJSON('/api/health');
      if (requestId !== serviceRequest) return;
      if (result.product !== 'officina-di-fisica') throw new Error('Unrecognized service');
      health = result;
      const expected = manifest?.backend?.commit;
      const mismatch = typeof expected === 'string' && expected && result.commit !== expected;
      $('#service-status').textContent = mismatch ? 'Versione del servizio da verificare' : 'Servizio CRIC raggiungibile';
      $('#service-detail').textContent = mismatch ? 'Il commit dichiarato per il servizio non coincide con quello osservato.' : `Edizione ${result.edition || 'non dichiarata'}${shortCommit(result.commit) ? ` · ${shortCommit(result.commit)}` : ''}. Accesso personale da verificare in Studio.`;
      $('#service-dot').dataset.status = mismatch ? 'mismatch' : 'ready';
    } catch (error) {
      if (requestId !== serviceRequest) return;
      health = null;
      $('#service-status').textContent = 'Connessione a CRIC non verificata';
      $('#service-detail').textContent = 'Apri Studio per verificare l’accesso. Questa pagina e gli appunti restano utilizzabili.';
      $('#service-dot').dataset.status = 'unavailable';
    } finally {
      if (requestId === serviceRequest) {
        $('#refresh-status').disabled = false;
        renderManifest();
      }
    }
  }

  $('#refresh-status').addEventListener('click', checkService);
  window.addEventListener('pagehide', () => {
    clearTimeout(saveTimer);
    clearTimeout(firstTimer);
    persist('Bozza salvata in questo browser.');
  });
  window.addEventListener('storage', (event) => {
    if (event.key === STORAGE_KEY || event.key === null) {
      storageConflict = true;
      setDraftStatus('Il quaderno è cambiato in un’altra scheda. Esporta questa copia prima di ricaricare; non verrà sovrascritta automaticamente.', true);
      notify('Il quaderno è stato modificato in un’altra scheda. Esporta questa copia prima di ricaricare per evitare di perdere appunti.');
    }
  });

  loadSaved();
  renderNotes();
  loadManifest().finally(checkService);
})();
