/* Osservazioni locali: nessun invio, nessuna modifica allo stato di studio Core.
 * exportSVG/exportPNG restituiscono Blob; il chiamante decide quando scaricarli.
 * I segni sulla pagina e quelli su un'immagine hanno coordinate e prove distinte.
 */
export const ANNOTATION_SCHEMA = 'cric.daiana.annotations';
export const metadata = Object.freeze({schema: ANNOTATION_SCHEMA, schemaVersion: 1, storage: 'cric-daiana-annotations-v1'});
const DB_NAME = metadata.storage;
const MAX_IMAGE_BYTES = 12 * 1024 * 1024;
const MAX_IMAGE_PIXELS = 16000000;
const MAX_ENTRIES = 2000;
const SVG_NS = 'http://www.w3.org/2000/svg';
// Old v1/v2 callers keep their original archive. A new review profile owns a
// separate database, recovery memory and tab channel; a name is never a filter
// pasted over somebody else's saved observations.
const stores = new Map();
function scopeValue(value) {
  if (value === undefined || value === null || value === '') return '';
  if (typeof value !== 'string' || !/^[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,159}$/.test(value)) throw new Error('Profilo delle annotazioni non valido.');
  return value;
}
function storageFor(value) {
  const scope = scopeValue(value);
  if (!stores.has(scope)) stores.set(scope, {scope, name: DB_NAME + (scope ? '--reviewer-' + scope : ''), memory: new Map(), unsaved: new Set(), listeners: new Set(), database: null, storageError: '', channel: null});
  return stores.get(scope);
}
const now = () => new Date().toISOString();
const id = (prefix = 'ann') => prefix + '-' + (globalThis.crypto?.randomUUID?.() || Date.now() + '-' + Math.random().toString(16).slice(2));
const text = (value, limit = 12000) => typeof value === 'string' ? value.slice(0, limit) : '';
const finite = (value, fallback = 0, max = 1000000) => Number.isFinite(value) ? Math.min(max, Math.max(0, value)) : fallback;
const copy = (value) => typeof structuredClone === 'function' ? structuredClone(value) : JSON.parse(JSON.stringify(value));
const object = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);
const escapeXML = (value) => String(value).replace(/[&<>"']/g, (c) => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;'}[c]));
const publicEntry = (entry) => {
  const result = {...entry, image: entry.image ? {...entry.image} : null};
  if (result.image) delete result.image.blob;
  delete result.writer;
  delete result._previousDraft;
  return copy(result);
};
const taskValue = (task) => ({id: text(String(task?.id ?? task?.number ?? 'libera'), 160), number: text(String(task?.number ?? ''), 40), title: text(task?.title, 500)});
const candidateValue = (value) => ({version: text(value?.version, 160) || null, codeCommit: /^[a-f0-9]{7,40}$/i.test(value?.codeCommit || '') ? value.codeCommit : null});

/** Navigation metadata only: credentials and arbitrary query/hash parameters never enter an archive. */
export function sanitizeUri(value, base = 'https://invalid.local/') {
  // The hub has no target page. Keep its missing URI stable on import/sync.
  if (typeof value !== 'string' || !value.trim()) return '';
  try {
    const url = new URL(value, base);
    if (!['http:', 'https:'].includes(url.protocol)) return '';
    url.username = '';
    url.password = '';
    const allowed = new Set(['course', 'corso', 'lesson', 'lezione', 'edition', 'edizione', 'resource', 'risorsa', 'view', 'vista', 'step', 'id']);
    const params = new URLSearchParams();
    for (const [key, val] of url.searchParams) {
      if (allowed.has(key) && /^[a-zA-Z0-9._/-]{1,160}$/.test(val)) params.append(key, val);
    }
    url.search = params.toString();
    // Native CRIC routes are plain fragment paths; query-like fragments may hold credentials.
    const fragment = decodeURIComponent(url.hash.slice(1));
    url.hash = /^[a-zA-Z0-9_./:-]{0,300}$/.test(fragment) && !/(token|secret|password|vercel|access[_-]?key|cric_review)/i.test(fragment) ? fragment : '';
    return url.href;
  } catch { return ''; }
}

function announce(storage, change = {}) {
  for (const listener of storage.listeners) listener({storageError: storage.storageError, ...change});
}
function unavailable(storage, error) {
  storage.storageError = 'Il browser non ha confermato il salvataggio locale. I dati restano in questa scheda: esporta il backup prima di chiuderla.';
  announce(storage, {error: error?.name || 'StorageError'});
}
function broadcast(storage) {
  try {
    if (!storage.channel && typeof window !== 'undefined' && typeof BroadcastChannel === 'function') {
      storage.channel = new BroadcastChannel(storage.name);
      storage.channel.onmessage = () => announce(storage, {external: true});
    }
    storage.channel?.postMessage({changed: true});
  } catch { /* IndexedDB is still authoritative if tab notifications are unavailable. */ }
}
async function openDatabase(storage) {
  if (storage.database) return storage.database;
  storage.database = new Promise((resolve) => {
    if (typeof indexedDB === 'undefined') { unavailable(storage); resolve(null); return; }
    let settled = false;
    const timer = setTimeout(() => { if (!settled) { settled = true; unavailable(storage); resolve(null); } }, 4000);
    try {
      const request = indexedDB.open(storage.name, 1);
      request.onupgradeneeded = () => {
        if (!request.result.objectStoreNames.contains('items')) request.result.createObjectStore('items', {keyPath: 'id'});
      };
      request.onsuccess = () => {
        clearTimeout(timer);
        if (settled) { request.result.close(); return; }
        settled = true;
        const db = request.result;
        db.onversionchange = () => { db.close(); storage.database = null; unavailable(storage); };
        resolve(db);
      };
      request.onerror = () => { clearTimeout(timer); if (!settled) { settled = true; unavailable(storage, request.error); resolve(null); } };
    } catch (error) { clearTimeout(timer); settled = true; unavailable(storage, error); resolve(null); }
  });
  return storage.database;
}
async function readEntries(storage) {
  const db = await openDatabase(storage);
  if (db) {
    try {
      const rows = await new Promise((resolve, reject) => {
        const tx = db.transaction('items', 'readonly');
        const req = tx.objectStore('items').getAll();
        req.onsuccess = () => resolve(req.result);
        req.onerror = () => reject(req.error);
      });
      for (const [key] of storage.memory) if (!storage.unsaved.has(key)) storage.memory.delete(key);
      for (const row of rows) if (!storage.unsaved.has(row.id)) storage.memory.set(row.id, row);
    } catch (error) { unavailable(storage, error); }
  }
  return [...storage.memory.values()].map(copy);
}
function stable(value) {
  if (Array.isArray(value)) return '[' + value.map(stable).join(',') + ']';
  if (object(value)) return '{' + Object.keys(value).sort().map((key) => JSON.stringify(key) + ':' + stable(value[key])).join(',') + '}';
  return JSON.stringify(value);
}
function comparable(entry) {
  const value = publicEntry(entry);
  delete value.id;
  delete value.conflictOf;
  value.shapes = value.shapes.map(shapeValue);
  value.imageShapes = value.imageShapes.map(shapeValue);
  return stable(value);
}
function resolveWrite(entry, previous, options) {
  if (!previous) return {entry, conflict: false, unchanged: false};
  if (options.merge && comparable(previous) === comparable(entry)) return {entry: previous, conflict: false, unchanged: true};
  const conflict = options.merge || (entry.kind === 'annotation' && previous.updatedAt !== options.expectedUpdatedAt);
  if (conflict) return {entry: {...entry, id: id(entry.kind), conflictOf: entry.id}, conflict: true, unchanged: false};
  return {entry, conflict: false, unchanged: false};
}
function resolveImport(entry, entries) {
  const match = entries.find((old) => (old.id === entry.id || old.conflictOf === entry.id) && comparable(old) === comparable(entry));
  if (match) return {entry: match, conflict: false, unchanged: true};
  return resolveWrite(entry, entries.find((old) => old.id === entry.id), {merge: true});
}
async function writeEntry(storage, value, options = {}) {
  if (scopeValue(value.storageScope) !== storage.scope) throw new Error('L’osservazione appartiene a un altro profilo. La copia originale è conservata.');
  const db = await openDatabase(storage);
  let result;
  if (db) {
    try {
      result = await new Promise((resolve, reject) => {
        const tx = db.transaction('items', 'readwrite');
        const store = tx.objectStore('items');
        let next;
        const request = options.merge ? store.getAll() : store.get(value.id);
        request.onsuccess = () => { next = options.merge ? resolveImport(value, request.result) : resolveWrite(value, request.result, options); if (!next.unchanged) store.put(next.entry); };
        tx.oncomplete = () => resolve(next);
        tx.onerror = () => reject(tx.error);
        tx.onabort = () => reject(tx.error || new Error('Transaction aborted'));
      });
      storage.memory.set(result.entry.id, copy(result.entry));
      storage.unsaved.delete(result.entry.id);
      broadcast(storage);
      return {...result, persisted: true};
    } catch (error) { unavailable(storage, error); }
  }
  result = options.merge ? resolveImport(value, [...storage.memory.values()]) : resolveWrite(value, storage.memory.get(value.id), options);
  storage.memory.set(result.entry.id, copy(result.entry));
  storage.unsaved.add(result.entry.id);
  return {...result, persisted: false};
}
async function deleteEntry(storage, key, expectedUpdatedAt) {
  const db = await openDatabase(storage);
  if (db) {
    try {
      const deleted = await new Promise((resolve, reject) => {
        const tx = db.transaction('items', 'readwrite');
        const store = tx.objectStore('items');
        let removed = false;
        const request = store.get(key);
        request.onsuccess = () => {
          if (expectedUpdatedAt === undefined || request.result?.updatedAt === expectedUpdatedAt) { store.delete(key); removed = true; }
        };
        tx.oncomplete = () => resolve(removed);
        tx.onerror = () => reject(tx.error);
        tx.onabort = () => reject(tx.error);
      });
      if (!deleted) return false;
    } catch (error) { unavailable(storage, error); throw new Error('Eliminazione non confermata: la copia locale è conservata.'); }
  }
  if (expectedUpdatedAt !== undefined && storage.memory.has(key) && storage.memory.get(key).updatedAt !== expectedUpdatedAt) return false;
  storage.memory.delete(key);
  storage.unsaved.delete(key);
  broadcast(storage);
  return true;
}
async function dataURL(blob) {
  if (typeof FileReader !== 'undefined') return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = () => reject(new Error('Immagine non leggibile.'));
    reader.readAsDataURL(blob);
  });
  const bytes = new Uint8Array(await blob.arrayBuffer());
  let binary = '';
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return 'data:' + blob.type + ';base64,' + btoa(binary);
}
function shapeValue(shape) {
  if (!object(shape) || !['rectangle', 'pen', 'point'].includes(shape.type)) throw new Error('Segno non valido nel backup.');
  const coordinate = (n) => Number.isFinite(n) && n >= 0 && n <= 1000000;
  if (!Number.isFinite(shape.width) || shape.width < 1 || shape.width > 20) throw new Error('Spessore del segno non valido.');
  const result = {type: shape.type, color: /^#[a-fA-F0-9]{6}$/.test(shape.color) ? shape.color : '#b63724', width: Math.min(20, Math.max(1, finite(shape.width, 3)))};
  if (shape.type === 'pen') {
    if (!Array.isArray(shape.points) || shape.points.length < 1 || shape.points.length > 20000) throw new Error('Tracciato non valido nel backup.');
    result.points = shape.points.map((p) => { if (!Array.isArray(p) || p.length !== 2 || !p.every(coordinate)) throw new Error('Coordinate non valide.'); return [...p]; });
  } else {
    if (![shape.x, shape.y].every(coordinate) || (shape.type === 'rectangle' && ![shape.w, shape.h].every(coordinate))) throw new Error('Coordinate non valide.');
    Object.assign(result, {x: finite(shape.x), y: finite(shape.y)});
    if (shape.type === 'rectangle') Object.assign(result, {w: finite(shape.w), h: finite(shape.h)});
    else result.label = text(shape.label, 80);
  }
  return result;
}
function dimensions(value) {
  return {width: finite(value?.width, 1), height: finite(value?.height, 1)};
}
function importEntry(raw) {
  if (!object(raw) || !text(raw.id, 180) || !['annotation', 'draft'].includes(raw.kind)) throw new Error('Voce del backup non valida.');
  const page = raw.page || {};
  const result = {
    id: text(raw.id, 180), kind: raw.kind, task: taskValue(raw.task), candidate: candidateValue(raw.candidate),
    createdAt: text(raw.createdAt, 80) || now(), updatedAt: text(raw.updatedAt, 80) || now(),
    page: {uri: sanitizeUri(page.uri), title: text(page.title, 800), viewport: dimensions(page.viewport), document: dimensions(page.document), scroll: {x: finite(page.scroll?.x), y: finite(page.scroll?.y)}, selectedText: text(page.selectedText, 8000), capturedAt: text(page.capturedAt, 80), devicePixelRatio: finite(page.devicePixelRatio, 1, 10)},
    observation: Object.fromEntries(['observed', 'expected', 'impact', 'idea'].map((key) => [key, text(raw.observation?.[key])])),
    shapes: [], imageShapes: [], image: null
  };
  const storageScope = scopeValue(raw.storageScope);
  if (storageScope) result.storageScope = storageScope;
  for (const field of ['shapes', 'imageShapes']) {
    if (!Array.isArray(raw[field]) || raw[field].length > 1000) throw new Error('Troppi segni o raccolta non valida.');
    result[field] = raw[field].map(shapeValue);
  }
  if (raw.conflictOf) result.conflictOf = text(raw.conflictOf, 180);
  if (raw.image) {
    const image = raw.image;
    if (!object(image) || !/^data:image\/(?:png|jpeg|webp);base64,[A-Za-z0-9+/]*={0,2}$/.test(image.dataUrl || '')) throw new Error('Il backup contiene un’immagine non valida.');
    if (image.dataUrl.length > MAX_IMAGE_BYTES * 1.4) throw new Error('Immagine troppo grande nel backup.');
    const width = finite(image.width), height = finite(image.height);
    if (!width || !height || width * height > MAX_IMAGE_PIXELS) throw new Error('Dimensioni immagine non valide.');
    const mime = image.dataUrl.slice(5, image.dataUrl.indexOf(';'));
    const binary = atob(image.dataUrl.slice(image.dataUrl.indexOf(',') + 1));
    const bytes = Uint8Array.from(binary, (c) => c.charCodeAt(0));
    if (bytes.length > MAX_IMAGE_BYTES) throw new Error('Immagine troppo grande nel backup.');
    const png = bytes.length > 24 && [137, 80, 78, 71, 13, 10, 26, 10].every((n, i) => bytes[i] === n);
    const jpeg = bytes.length > 4 && bytes[0] === 255 && bytes[1] === 216 && bytes.at(-2) === 255 && bytes.at(-1) === 217;
    const webp = bytes.length > 16 && String.fromCharCode(...bytes.slice(0, 4)) === 'RIFF' && String.fromCharCode(...bytes.slice(8, 12)) === 'WEBP';
    if (!({'image/png': png, 'image/jpeg': jpeg, 'image/webp': webp}[mime])) throw new Error('I byte dell’immagine non corrispondono al formato dichiarato.');
    if (png) {
      const header = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
      if (header.getUint32(16) !== width || header.getUint32(20) !== height) throw new Error('Le dimensioni dichiarate non corrispondono al PNG.');
    }
    result.image = {name: text(image.name, 250), mime, width, height, size: bytes.length, hash: text(image.hash, 128), source: 'user-supplied-image', blob: new Blob([bytes], {type: mime})};
  }
  return result;
}

async function validatedEntries(data, {storageScope} = {}) {
  const scope = scopeValue(storageScope);
  if (!object(data) || data.schema !== ANNOTATION_SCHEMA || data.schemaVersion !== 1 || !Array.isArray(data.entries) || data.entries.length > MAX_ENTRIES) throw new Error('Backup delle annotazioni non riconosciuto.');
  const entries = data.entries.map(importEntry);
  if (scopeValue(data.storageScope) !== scope || entries.some((entry) => scopeValue(entry.storageScope) !== scope)) throw new Error('Questo backup appartiene a un altro profilo o alla revisione precedente. Non è stato attribuito alla persona attuale.');
  const unique = new Set(entries.map((entry) => entry.id));
  if (unique.size !== entries.length) throw new Error('Il backup contiene identificativi duplicati.');
  for (const entry of entries) {
    if (!entry.image) continue;
    if (typeof createImageBitmap === 'function') {
      const bitmap = await createImageBitmap(entry.image.blob).catch(() => { throw new Error('Immagine del backup non decodificabile.'); });
      const matches = bitmap.width === entry.image.width && bitmap.height === entry.image.height;
      bitmap.close();
      if (!matches) throw new Error('Le dimensioni dichiarate non corrispondono all’immagine.');
    }
    if (globalThis.crypto?.subtle) {
      const hash = [...new Uint8Array(await crypto.subtle.digest('SHA-256', await entry.image.blob.arrayBuffer()))].map((n) => n.toString(16).padStart(2, '0')).join('');
      if (entry.image.hash && entry.image.hash !== hash) throw new Error('L’hash dell’immagine non corrisponde al backup.');
      entry.image.hash = hash;
    }
  }
  return entries;
}
/** Full preflight, including decoded image bytes and hashes, without opening or writing a store. */
export async function validateArchive(data, options = {}) {
  const entries = await validatedEntries(data, options);
  return {valid: true, count: entries.length, counts: archiveCounts(entries), storageScope: scopeValue(options.storageScope) || null};
}
/** Validates the whole backup before writing anything; imports merge and never erase other entries. */
export async function importArchive(data, {storageScope} = {}) {
  const entries = await validatedEntries(data, {storageScope});
  const storage = storageFor(storageScope);
  let imported = 0, conflicts = 0, unchanged = 0, persisted = true;
  for (const entry of entries) {
    const result = await writeEntry(storage, entry, {merge: true});
    if (result.unchanged) unchanged++; else imported++;
    if (result.conflict) conflicts++;
    persisted = persisted && result.persisted;
  }
  announce(storage, {imported: true});
  return {imported, conflicts, unchanged, persisted, storageError: storage.storageError};
}
export async function exportArchive({includeImages = true, storageScope} = {}) {
  const storage = storageFor(storageScope);
  const entries = await readEntries(storage);
  const output = [];
  for (const entry of entries) {
    const item = publicEntry(entry);
    if (entry.image?.blob) {
      item.image.contentIncluded = includeImages;
      if (includeImages) item.image.dataUrl = await dataURL(entry.image.blob);
    }
    output.push(item);
  }
  return {...metadata, ...(storage.scope ? {storageScope: storage.scope} : {}), exportedAt: now(), entries: output, counts: archiveCounts(output), storage: {persisted: !storage.storageError && !storage.unsaved.size, warning: storage.storageError || null}, imageEvidence: 'Only voluntarily supplied images are included; page vectors are not screenshots.'};
}
/** A synchronized retirement may remove only the exact, unchanged recovery draft. */
export async function retireDraftEntry(key, {storageScope, expectedUpdatedAt} = {}) {
  if (typeof expectedUpdatedAt !== 'string' || !expectedUpdatedAt) return false;
  const storage = storageFor(storageScope);
  const entry = (await readEntries(storage)).find((value) => value.id === key);
  if (!entry || entry.kind !== 'draft' || entry.updatedAt !== expectedUpdatedAt) return false;
  const removed = await deleteEntry(storage, key, expectedUpdatedAt);
  if (removed) announce(storage, {imported: true});
  return removed;
}
export function archiveCounts(entries) {
  return {annotations: entries.filter((entry) => entry.kind === 'annotation').length, drafts: entries.filter((entry) => entry.kind === 'draft').length, images: entries.filter((entry) => entry.image).length, pageMarks: entries.reduce((sum, entry) => sum + (entry.shapes?.length || 0), 0), imageMarks: entries.reduce((sum, entry) => sum + (entry.imageShapes?.length || 0), 0)};
}
function shapeSVG(shape, number) {
  const common = ' fill="none" stroke="' + escapeXML(shape.color) + '" stroke-width="' + shape.width + '" stroke-linecap="round" stroke-linejoin="round"';
  if (shape.type === 'rectangle') return '<rect x="' + shape.x + '" y="' + shape.y + '" width="' + shape.w + '" height="' + shape.h + '"' + common + '/>';
  if (shape.type === 'pen') return '<polyline points="' + shape.points.map((p) => p.join(',')).join(' ') + '"' + common + '/>';
  return '<g><circle cx="' + shape.x + '" cy="' + shape.y + '" r="12" fill="' + escapeXML(shape.color) + '"/><text x="' + shape.x + '" y="' + (shape.y + 4) + '" text-anchor="middle" fill="#ffffff" font-family="sans-serif" font-size="12">' + escapeXML(shape.label || number + 1) + '</text></g>';
}
/** The image plane contains only the supplied image; page-only SVG explicitly labels its missing background. */
export function renderAnnotationSVG(entry, imageDataUrl = null) {
  if (imageDataUrl && (!/^data:image\/(?:png|jpeg|webp);base64,[A-Za-z0-9+/]*={0,2}$/.test(imageDataUrl) || imageDataUrl.length > MAX_IMAGE_BYTES * 1.4)) throw new Error('Sfondo immagine non valido.');
  const hasImage = !!(entry.image && imageDataUrl);
  const size = hasImage ? entry.image : entry.page.document;
  const width = Math.max(1, finite(size?.width, 1)), height = Math.max(1, finite(size?.height, 1));
  const shapes = (hasImage ? entry.imageShapes : entry.shapes).map(shapeValue);
  const title = hasImage ? 'Immagine fornita dalla persona, con annotazioni' : 'Soli segni sulla pagina — non è uno screenshot';
  const background = hasImage ? '<image width="' + width + '" height="' + height + '" href="' + escapeXML(imageDataUrl) + '"/>' : '<rect width="100%" height="100%" fill="#fffdf8"/><text x="12" y="24" font-family="sans-serif" font-size="14" fill="#333">' + escapeXML(title) + '</text>';
  return '<svg xmlns="' + SVG_NS + '" width="' + width + '" height="' + height + '" viewBox="0 0 ' + width + ' ' + height + '"><title>' + escapeXML(title) + '</title><desc>' + escapeXML(entry.page.uri + ' · ' + entry.page.title) + '</desc>' + background + shapes.map(shapeSVG).join('') + '</svg>';
}

async function imageBlob(file) {
  if (!['image/png', 'image/jpeg', 'image/webp'].includes(file.type) || file.size > MAX_IMAGE_BYTES) throw new Error('Scegli un’immagine PNG, JPEG o WebP fino a 12 MB.');
  const bitmap = await createImageBitmap(file);
  try {
    if (!bitmap.width || !bitmap.height || bitmap.width * bitmap.height > MAX_IMAGE_PIXELS) throw new Error('L’immagine supera 16 milioni di pixel. Ritagliala prima di allegarla.');
    const canvas = document.createElement('canvas');
    canvas.width = bitmap.width; canvas.height = bitmap.height;
    canvas.getContext('2d').drawImage(bitmap, 0, 0);
    const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/png'));
    if (!blob || blob.size > MAX_IMAGE_BYTES) throw new Error('Immagine troppo grande dopo la lettura. Ritagliala prima di allegarla.');
    const digest = globalThis.crypto?.subtle ? [...new Uint8Array(await crypto.subtle.digest('SHA-256', await blob.arrayBuffer()))].map((b) => b.toString(16).padStart(2, '0')).join('') : '';
    return {name: text(file.name || 'immagine-incollata.png', 250), mime: blob.type, width: canvas.width, height: canvas.height, size: blob.size, hash: digest, source: 'user-supplied-image', blob};
  } finally { bitmap.close(); }
}

/**
 * Same-origin iframe (test/integration) OR targetWindow (native review page).
 * No navigation, capture permission, network request or Core write is performed.
 * The host owns the dock; give it a z-index above 2147483000.
 */
export function createAnnotator({container, iframe = null, targetWindow = null, task = null, candidate = null, storageScope, onSave = () => {}, onChange = () => {}} = {}) {
  if (!container?.ownerDocument) throw new Error('Serve un contenitore per le annotazioni.');
  const storage = storageFor(storageScope);
  const doc = container.ownerDocument;
  const hostWindow = doc.defaultView;
  const writer = id('tab');
  let currentTask = taskValue(task);
  let draft, draftClean = false, editingId = null, editingVersion = null, mode = 'navigate', plane = 'page';
  let color = '#b63724', strokeWidth = 3, drawing = null, overlay = null, target = null;
  let draftTimer, routeTimer, frameCleanup = () => {}, destroyed = false, imageGeneration = 0;
  let operation = Promise.resolve(), saveOperation = Promise.resolve(), lastURI = '';
  let suppressInputs = false, deleteArmed = false;
  // Restore the draft before accepting the first keystroke; a fieldset preserves
  // the independent disabled conditions of image and undo controls.
  const root = element('fieldset', 'ann-panel');
  root.disabled = true;
  root.setAttribute('aria-busy', 'true');
  root.dataset.annotationUi = 'true';
  root.setAttribute('aria-label', 'Annotazioni della revisione');
  const storageStatus = element('p', 'ann-storage');
  storageStatus.setAttribute('role', 'alert');
  storageStatus.hidden = true;
  const loadingMessage = 'Recupero degli appunti in corso…';
  const status = element('p', 'ann-status', loadingMessage);
  status.setAttribute('role', 'status');
  const geometryStatus = element('p', 'ann-help');
  geometryStatus.hidden = true;
  const context = element('p', 'ann-context');
  const modeBar = element('div', 'ann-toolbar');
  modeBar.setAttribute('role', 'group');
  modeBar.setAttribute('aria-label', 'Strumenti di annotazione');
  const buttons = new Map();
  for (const [value, label] of [['navigate', 'Naviga'], ['rectangle', 'Area'], ['pen', 'Pennarello'], ['point', 'Punto']]) {
    const control = button(label, () => setMode(value));
    control.dataset.annotationMode = value;
    control.setAttribute('aria-pressed', String(value === mode));
    buttons.set(value, control); modeBar.append(control);
  }
  const planeBar = element('div', 'ann-toolbar');
  planeBar.setAttribute('role', 'group');
  planeBar.setAttribute('aria-label', 'Dove disegnare');
  const pageButton = button('Sulla pagina', () => setPlane('page'));
  const imageButton = button('Sull’immagine allegata', () => setPlane('image'));
  pageButton.dataset.annotationPlane = 'page'; imageButton.dataset.annotationPlane = 'image';
  planeBar.append(pageButton, imageButton);
  const tools = element('div', 'ann-toolbar');
  const colors = element('input');
  colors.type = 'color'; colors.value = color; colors.setAttribute('aria-label', 'Colore dei segni');
  colors.addEventListener('input', () => { color = colors.value; });
  const undoButton = button('Annulla ultimo segno', undo);
  undoButton.dataset.annotationAction = 'undo';
  const selectButton = button('Conserva testo selezionato', captureSelection);
  selectButton.dataset.annotationAction = 'selection';
  selectButton.addEventListener('pointerdown', (event) => { event.preventDefault(); captureSelection(); });
  tools.append(colors, undoButton, selectButton);
  const selection = element('blockquote', 'ann-selection');
  selection.hidden = true;
  const fields = {};
  const observation = element('div', 'ann-observation');
  for (const [name, label, placeholder] of [
    ['observed', 'Che cosa hai visto o che cosa ti ha fermato?', 'Descrivi un fatto concreto, una domanda o un punto riuscito.'],
    ['expected', 'Che cosa ti aspettavi?', 'Quale risultato, spiegazione o passo cercavi?'],
    ['impact', 'Che conseguenza ha avuto?', 'Per esempio: mi sono fermata, ho dovuto rileggere, ho capito meglio.'],
    ['idea', 'Hai un’idea da proporre? (facoltativo)', 'Puoi lasciare vuoto: l’osservazione è già utile.']
  ]) {
    const labelNode = element('label', 'ann-field');
    const input = element('textarea');
    input.rows = name === 'observed' ? 3 : 2;
    input.maxLength = 12000; input.placeholder = placeholder; input.name = 'annotation-' + name;
    input.dataset.annotationField = name;
    labelNode.append(element('span', '', label), input); observation.append(labelNode); fields[name] = input;
    input.addEventListener('input', () => {
      if (!draft || suppressInputs) return;
      draft.observation[name] = input.value; changed();
    });
  }
  const attachment = element('div', 'ann-attachment');
  const uploadLabel = element('label', 'ann-field');
  const upload = element('input');
  upload.type = 'file'; upload.accept = 'image/png,image/jpeg,image/webp'; upload.dataset.annotationAction = 'image-upload';
  uploadLabel.append(element('span', '', 'Allega uno screenshot o un’immagine (facoltativo)'), upload);
  const imageHelp = element('p', 'ann-help', 'Usa uno screenshot che scegli tu, oppure incollalo qui. PNG, JPEG o WebP fino a 12 MB. I segni sull’immagine saranno inclusi nel PNG/SVG; i segni sulla pagina restano separati.');
  attachment.append(uploadLabel, imageHelp);
  const imageStage = element('div', 'ann-image-stage');
  imageStage.hidden = true;
  const preview = element('img', 'ann-image');
  preview.alt = 'Immagine fornita per documentare l’osservazione';
  const imageOverlay = doc.createElementNS(SVG_NS, 'svg');
  imageOverlay.classList.add('ann-image-overlay');
  imageOverlay.setAttribute('aria-label', 'Segni sull’immagine allegata');
  imageStage.append(preview, imageOverlay); attachment.append(imageStage);
  const imageActions = element('div', 'ann-toolbar');
  const pngButton = button('Scarica PNG annotato', () => run(async () => download(await exportPNG(), 'osservazione-annotata.png')));
  const svgButton = button('Scarica SVG', () => run(async () => download(await exportSVG(), 'osservazione.svg')));
  const removeImageButton = button('Rimuovi immagine', () => {
    if (!draft?.image) return;
    draft.image = null; draft.imageShapes = []; plane = 'page'; refreshImage(); changed(); statusText('Immagine rimossa dalla bozza.');
  });
  pngButton.dataset.annotationAction = 'export-png'; svgButton.dataset.annotationAction = 'export-svg';
  imageActions.append(pngButton, svgButton, removeImageButton); attachment.append(imageActions);
  const actions = element('div', 'ann-toolbar');
  const saveButton = button('Conserva l’osservazione', () => run(save));
  saveButton.dataset.annotationAction = 'save';
  const clearButton = button('Elimina bozza', () => run(async () => {
    if (!deleteArmed) { deleteArmed = true; clearButton.textContent = 'Conferma: elimina questa bozza'; statusText('Premi ancora per eliminare solo la bozza aperta. Le osservazioni conservate restano.'); return; }
    await clearDraft();
  }));
  clearButton.dataset.annotationAction = 'clear';
  const backupButton = button('Esporta backup annotazioni', () => run(async () => download(new Blob([JSON.stringify(await exportData(), null, 2)], {type: 'application/json'}), 'cric-annotazioni.json')));
  backupButton.dataset.annotationAction = 'export';
  actions.append(saveButton, clearButton, backupButton);
  const savedDetails = element('details', 'ann-saved');
  const savedSummary = element('summary', '', 'Osservazioni conservate');
  const savedList = element('div', 'ann-saved-list');
  savedDetails.append(savedSummary, savedList);
  root.append(element('h3', 'ann-title', 'Segna il punto, spiega l’esperienza'), context,
    element('p', 'ann-help', 'In «Naviga» la pagina funziona normalmente. Per evidenziare un punto scegli Area, Pennarello o Punto. Seleziona un testo nella pagina e usa «Conserva testo selezionato».'),
    storageStatus, modeBar, planeBar, tools, selection, observation, attachment, actions, status, geometryStatus, savedDetails);
  container.append(root);
  bindDrawing(imageOverlay, 'image');
  upload.addEventListener('change', () => {
    const file = upload.files?.[0];
    upload.value = '';
    if (file) run(() => attachImage(file));
  });
  root.addEventListener('paste', (event) => {
    const file = [...(event.clipboardData?.items || [])].find((item) => item.kind === 'file' && /^image\//.test(item.type))?.getAsFile();
    if (file) { event.preventDefault(); run(() => attachImage(file)); }
  });
  root.addEventListener('keydown', (event) => { if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') { event.preventDefault(); run(save); } });

  function element(tag, className = '', value) {
    const node = doc.createElement(tag); if (className) node.className = className; if (value !== undefined) node.textContent = value; return node;
  }
  function button(label, action) {
    const node = element('button', 'ann-button', label); node.type = 'button'; node.addEventListener('click', action); return node;
  }
  function statusText(message, error = false) { status.textContent = message; status.dataset.error = String(error); }
  function run(action) {
    return Promise.resolve().then(action).catch((error) => { statusText(error.message || 'Operazione non riuscita. Esporta i dati prima di chiudere.', true); return null; });
  }
  function download(blob, name) {
    const url = URL.createObjectURL(blob), anchor = element('a');
    anchor.href = url; anchor.download = name; root.append(anchor); anchor.click(); anchor.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  function targetWindowValue() {
    try { const win = iframe ? iframe.contentWindow : targetWindow; if (win?.document?.documentElement && win.location.origin === hostWindow.location.origin) return win; } catch { /* Cross-origin document remains untouched. */ }
    return null;
  }
  function pageSnapshot() {
    const win = targetWindowValue();
    if (!win) return {uri: '', title: '', viewport: {width: 0, height: 0}, document: {width: 0, height: 0}, scroll: {x: 0, y: 0}, selectedText: '', capturedAt: now(), devicePixelRatio: 1};
    const html = win.document.documentElement, body = win.document.body;
    return {uri: sanitizeUri(win.location.href), title: text(win.document.title, 800), viewport: {width: win.innerWidth, height: win.innerHeight}, document: {width: Math.max(html.scrollWidth, body?.scrollWidth || 0, win.innerWidth), height: Math.max(html.scrollHeight, body?.scrollHeight || 0, win.innerHeight)}, scroll: {x: win.scrollX, y: win.scrollY}, selectedText: '', capturedAt: now(), devicePixelRatio: win.devicePixelRatio || 1};
  }
  function blankDraft() {
    return {id: id('draft'), kind: 'draft', writer, ...(storage.scope ? {storageScope: storage.scope} : {}), task: copy(currentTask), candidate: candidateValue(candidate), createdAt: now(), updatedAt: now(), page: pageSnapshot(), observation: {observed: '', expected: '', impact: '', idea: ''}, shapes: [], imageShapes: [], image: null};
  }
  function meaningful(value = draft) {
    return !!value && (Object.values(value.observation).some((v) => v.trim()) || value.page.selectedText || value.shapes.length || value.imageShapes.length || value.image);
  }
  function updateInputs() {
    suppressInputs = true;
    for (const key of Object.keys(fields)) fields[key].value = draft?.observation[key] || '';
    suppressInputs = false;
    selection.textContent = draft?.page.selectedText || ''; selection.hidden = !selection.textContent;
    context.textContent = (draft?.task.number ? 'Compito ' + draft.task.number + ' · ' : '') + (draft?.task.title || currentTask.title || 'Esplorazione libera');
    saveButton.textContent = editingId ? 'Conserva la modifica' : 'Conserva l’osservazione';
    deleteArmed = false; clearButton.textContent = 'Elimina bozza';
    refreshImage(); render();
  }
  function notifyChange() {
    try { onChange({draft: getDraft(), counts: archiveCounts(draft ? [draft] : []), storageError: storage.storageError}); } catch (error) { console.error('Annotation onChange callback failed', error); }
  }
  function changed() {
    if (!draft) return;
    draftClean = false;
    draft.updatedAt = now(); deleteArmed = false; clearButton.textContent = 'Elimina bozza';
    clearTimeout(draftTimer); draftTimer = setTimeout(() => run(flushDraft), 300);
    render(); notifyChange();
  }
  async function flushDraft() {
    clearTimeout(draftTimer);
    if (!meaningful() || draftClean) return null;
    const value = copy(draft);
    saveOperation = saveOperation.catch(() => {}).then(async () => {
      const result = await writeEntry(storage, value);
      if (!destroyed && draft?.id === value.id) {
        statusText(result.persisted ? 'Bozza conservata in questo browser.' : 'Bozza in memoria: esporta il backup da questa scheda.', !result.persisted);
      }
      return result;
    });
    return saveOperation;
  }
  async function restoreDraft() {
    const snapshot = pageSnapshot();
    const entries = await readEntries(storage);
    const candidates = entries.filter((entry) => entry.kind === 'draft' && entry.task.id === currentTask.id && entry.page.uri === snapshot.uri);
    const latestSaved = entries.filter((entry) => entry.kind === 'annotation' && entry.task.id === currentTask.id && entry.page.uri === snapshot.uri).sort((a, b) => b.updatedAt.localeCompare(a.updatedAt))[0];
    candidates.sort((a, b) => b.updatedAt.localeCompare(a.updatedAt));
    const saved = candidates.find((entry) => !latestSaved || entry.updatedAt > latestSaved.updatedAt);
    draft = saved ? {...copy(saved), id: id('draft'), writer, _previousDraft: {id: saved.id, updatedAt: saved.updatedAt}} : blankDraft();
    draftClean = false;
    editingId = null; editingVersion = null;
    lastURI = snapshot.uri; updateInputs(); await refreshSaved();
    if (saved) statusText('Bozza ritrovata per questo compito e questa pagina. Le altre copie restano conservate.');
    notifyChange();
  }
  function synchronizeRoute() {
    if (destroyed) return;
    const uri = pageSnapshot().uri;
    if (uri !== lastURI) {
      lastURI = uri;
      operation = operation.catch(() => {}).then(async () => { await flushDraft(); await restoreDraft(); });
      operation.catch((error) => statusText(error.message, true));
    }
    render();
  }
  function attachTarget() {
    frameCleanup(); overlay?.remove(); overlay = null;
    target = targetWindowValue();
    if (!target) { statusText('Questa pagina non è annotabile qui. Puoi comunque scrivere un’osservazione e allegare un’immagine.', true); return; }
    const targetDoc = target.document;
    overlay = targetDoc.createElementNS(SVG_NS, 'svg');
    overlay.dataset.cricAnnotationOverlay = 'true';
    overlay.setAttribute('aria-hidden', 'true');
    Object.assign(overlay.style, {position: 'fixed', inset: '0', width: '100%', height: '100%', zIndex: '2147483000', pointerEvents: 'none', touchAction: 'none', overflow: 'hidden'});
    targetDoc.documentElement.append(overlay);
    bindDrawing(overlay, 'page');
    const redraw = () => render();
    const keyboard = (event) => { if (event.key === 'Escape' && mode !== 'navigate') { drawing = null; setMode('navigate'); } };
    target.addEventListener('scroll', redraw, {passive: true});
    target.addEventListener('resize', redraw, {passive: true});
    target.addEventListener('hashchange', synchronizeRoute);
    target.addEventListener('popstate', synchronizeRoute);
    target.addEventListener('keydown', keyboard);
    frameCleanup = () => {
      target?.removeEventListener('scroll', redraw);
      target?.removeEventListener('resize', redraw);
      target?.removeEventListener('hashchange', synchronizeRoute);
      target?.removeEventListener('popstate', synchronizeRoute);
      target?.removeEventListener('keydown', keyboard);
    };
    render();
  }
  function setMode(value) {
    if (!['navigate', 'rectangle', 'pen', 'point'].includes(value)) throw new Error('Strumento non riconosciuto.');
    mode = value; drawing = null;
    for (const [key, control] of buttons) control.setAttribute('aria-pressed', String(key === value));
    render();
    if (value === 'navigate') statusText('Navigazione attiva: puoi usare link, selezioni, slider e finestre della pagina.');
    else statusText('Disegna ' + (plane === 'image' ? 'sull’immagine allegata' : 'sulla pagina') + '. Premi Esc o scegli Naviga per riprendere l’esplorazione.');
  }
  function setPlane(value) {
    if (value === 'image' && !draft?.image) { statusText('Allega prima un’immagine per disegnare su di essa.'); return; }
    plane = value; drawing = null; render();
  }
  function pageMatches() {
    if (!draft || !target) return false;
    const page = pageSnapshot();
    return page.uri === draft.page.uri && (!draft.shapes.length || (Math.abs(page.viewport.width - draft.page.viewport.width) < 2 && Math.abs(page.viewport.height - draft.page.viewport.height) < 2));
  }
  function render() {
    if (destroyed) return;
    pageButton.setAttribute('aria-pressed', String(plane === 'page'));
    imageButton.setAttribute('aria-pressed', String(plane === 'image'));
    imageButton.disabled = !draft?.image; pngButton.disabled = !draft?.image; removeImageButton.disabled = !draft?.image;
    undoButton.disabled = !(draft && (plane === 'page' ? draft.shapes : draft.imageShapes).length);
    selectButton.disabled = !target;
    geometryStatus.hidden = !draft?.shapes.length || pageMatches();
    geometryStatus.textContent = 'Indirizzo o dimensione della finestra diversi dalla cattura: i segni della pagina restano nel backup, ma non vengono sovrapposti a una geometria diversa. L’immagine allegata conserva la propria geometria.';
    if (overlay && target) {
      overlay.setAttribute('viewBox', [target.scrollX, target.scrollY, target.innerWidth, target.innerHeight].join(' '));
      overlay.setAttribute('preserveAspectRatio', 'none');
      const matches = pageMatches();
      overlay.style.pointerEvents = mode !== 'navigate' && plane === 'page' && matches ? 'auto' : 'none';
      overlay.style.cursor = 'crosshair';
      overlay.innerHTML = matches && draft ? [...draft.shapes, ...(drawing?.plane === 'page' ? [drawing.shape] : [])].map(shapeSVG).join('') : '';
      for (const child of overlay.children) child.style.pointerEvents = 'none';
    }
    imageOverlay.style.pointerEvents = mode !== 'navigate' && plane === 'image' ? 'auto' : 'none';
    imageOverlay.innerHTML = draft ? [...draft.imageShapes, ...(drawing?.plane === 'image' ? [drawing.shape] : [])].map(shapeSVG).join('') : '';
    for (const child of imageOverlay.children) child.style.pointerEvents = 'none';
  }
  function pointAt(event, kind, svg) {
    if (kind === 'page') return [finite(event.clientX + target.scrollX), finite(event.clientY + target.scrollY)];
    const rect = svg.getBoundingClientRect();
    return [finite((event.clientX - rect.left) * draft.image.width / rect.width, 0, draft.image.width), finite((event.clientY - rect.top) * draft.image.height / rect.height, 0, draft.image.height)];
  }
  function bindDrawing(svg, kind) {
    svg.addEventListener('pointerdown', (event) => {
      if (!draft || mode === 'navigate' || plane !== kind || event.button !== 0 || (kind === 'page' && !pageMatches())) return;
      if (kind === 'image' && !draft.image) return;
      event.preventDefault();
      const start = pointAt(event, kind, svg);
      if (kind === 'page' && !draft.shapes.length) {
        const selectedText = draft.page.selectedText; draft.page = {...pageSnapshot(), selectedText};
      }
      const shape = {type: mode, color, width: strokeWidth};
      if (mode === 'pen') shape.points = [start];
      else { shape.x = start[0]; shape.y = start[1]; if (mode === 'rectangle') { shape.w = 0; shape.h = 0; } }
      drawing = {shape, start, plane: kind, pointer: event.pointerId};
      svg.setPointerCapture?.(event.pointerId); render();
    });
    svg.addEventListener('pointermove', (event) => {
      if (!drawing || drawing.plane !== kind || drawing.pointer !== event.pointerId) return;
      const p = pointAt(event, kind, svg), shape = drawing.shape;
      if (shape.type === 'pen') {
        const last = shape.points.at(-1);
        if (shape.points.length < 20000 && Math.hypot(p[0] - last[0], p[1] - last[1]) >= 1.5) shape.points.push(p);
      } else if (shape.type === 'rectangle') {
        shape.x = Math.min(drawing.start[0], p[0]); shape.y = Math.min(drawing.start[1], p[1]);
        shape.w = Math.abs(p[0] - drawing.start[0]); shape.h = Math.abs(p[1] - drawing.start[1]);
      }
      render();
    });
    svg.addEventListener('pointerup', (event) => {
      if (!drawing || drawing.plane !== kind || drawing.pointer !== event.pointerId) return;
      const shape = drawing.shape, list = kind === 'page' ? draft.shapes : draft.imageShapes;
      drawing = null;
      if (list.length >= 1000) { statusText('Questa osservazione ha già molti segni. Conserva l’appunto e iniziane un altro.', true); render(); return; }
      if (shape.type !== 'rectangle' || (shape.w >= 2 && shape.h >= 2)) list.push(shape);
      changed();
    });
    svg.addEventListener('pointercancel', () => { drawing = null; render(); });
  }
  function captureSelection() {
    if (!draft || !target) return;
    const selected = target.getSelection();
    if (!selected || root.contains(selected.anchorNode)) return;
    const value = text(selected.toString().trim(), 8000);
    if (!value) { statusText('In Naviga, seleziona prima il testo nella pagina.'); return; }
    draft.page.selectedText = value;
    selection.textContent = value; selection.hidden = false; changed(); statusText('Testo selezionato aggiunto alla bozza.');
  }
  function undo() {
    if (!draft) return;
    (plane === 'page' ? draft.shapes : draft.imageShapes).pop(); changed(); statusText('Ultimo segno annullato.');
  }
  async function attachImage(file) {
    if (!draft) await ready;
    if (draft.image) throw new Error('La bozza ha già un’immagine. Rimuovila esplicitamente oppure conserva l’osservazione prima di allegarne un’altra.');
    const destination = draft.id;
    const image = await imageBlob(file);
    if (destroyed || draft.id !== destination) throw new Error('La pagina o la bozza è cambiata durante la lettura. Allega di nuovo l’immagine al compito desiderato.');
    draft.image = image; draft.imageShapes = []; plane = 'image'; refreshImage(); changed();
    statusText('Immagine allegata. Disegna qui per includere esattamente questi segni nel PNG o SVG.');
  }
  function refreshImage() {
    const generation = ++imageGeneration;
    imageStage.hidden = !draft?.image;
    if (draft?.image) {
      dataURL(draft.image.blob).then((value) => { if (!destroyed && generation === imageGeneration) preview.src = value; }).catch((error) => statusText(error.message, true));
      imageOverlay.setAttribute('viewBox', '0 0 ' + draft.image.width + ' ' + draft.image.height);
    } else preview.removeAttribute('src');
  }
  async function refreshSaved() {
    const entries = (await readEntries(storage)).filter((entry) => entry.kind === 'annotation').sort((a, b) => b.updatedAt.localeCompare(a.updatedAt));
    savedSummary.textContent = 'Osservazioni conservate (' + entries.length + ')';
    savedList.replaceChildren();
    for (const entry of entries) {
      const item = element('div', 'ann-saved-item');
      item.append(element('p', '', (entry.task.number ? 'Compito ' + entry.task.number + ' · ' : '') + (entry.observation.observed.slice(0, 130) || entry.page.title || 'Osservazione')));
      item.append(button('Riapri', () => run(() => load(entry.id))));
      savedList.append(item);
    }
  }
  function getDraft() {
    return draft ? {...publicEntry(draft), counts: archiveCounts([draft]), changedViewport: !!draft.shapes.length && !pageMatches()} : null;
  }
  async function setTask(value) {
    await ready;
    const nextTask = taskValue(value);
    // The page router and the review dock can observe the same hash change.
    // Serialize both transitions so neither restores a draft under the other task.
    operation = operation.catch(() => {}).then(async () => { await flushDraft(); currentTask = nextTask; setMode('navigate'); await restoreDraft(); return getDraft(); });
    return operation;
  }
  async function save() {
    await ready;
    if (!draft.observation.observed.trim()) { fields.observed.focus(); throw new Error('Scrivi che cosa hai osservato: i segni da soli non spiegano l’esperienza.'); }
    await flushDraft();
    const sourceId = draft.id, sourceVersion = draft.updatedAt;
    const value = {...copy(draft), id: editingId || id(), kind: 'annotation', updatedAt: now()};
    const result = await writeEntry(storage, value, {expectedUpdatedAt: editingVersion});
    if (draft.id === sourceId) {
      editingId = result.entry.id; editingVersion = result.entry.updatedAt;
      draftClean = draft.updatedAt === sourceVersion;
      if (draftClean && result.persisted) await retireDraft();
    }
    await refreshSaved();
    statusText(result.conflict ? 'Un’altra scheda aveva modificato l’appunto: entrambe le versioni sono conservate.' : result.persisted ? 'Osservazione conservata in questo browser.' : 'Osservazione conservata solo in questa scheda. Esporta il backup.', !result.persisted);
    saveButton.textContent = 'Conserva la modifica';
    try { onSave({...publicEntry(result.entry), persisted: result.persisted, conflict: result.conflict}); } catch (error) { console.error('Annotation onSave callback failed', error); }
    notifyChange();
    return {...publicEntry(result.entry), persisted: result.persisted, conflict: result.conflict};
  }
  async function retireDraft() {
    const entries = new Map((await readEntries(storage)).map((entry) => [entry.id, entry]));
    let previous = draft._previousDraft;
    await deleteEntry(storage, draft.id);
    // Retire only unchanged recovery copies. A concurrently edited tab keeps its own version.
    const visited = new Set();
    while (previous && !visited.has(previous.id)) {
      visited.add(previous.id);
      const entry = entries.get(previous.id);
      if (!entry || entry.kind !== 'draft' || entry.updatedAt !== previous.updatedAt) break;
      if (!await deleteEntry(storage, entry.id, previous.updatedAt)) break;
      previous = entry._previousDraft;
    }
  }
  async function clearDraft() {
    await ready; clearTimeout(draftTimer); await saveOperation.catch(() => {});
    await retireDraft();
    draft = blankDraft(); draftClean = false; editingId = null; editingVersion = null; plane = 'page'; setMode('navigate'); updateInputs(); notifyChange();
    statusText('Bozza eliminata. Le osservazioni conservate restano disponibili.');
  }
  async function load(key) {
    await ready; await flushDraft();
    const entry = (await readEntries(storage)).find((value) => value.id === key);
    if (!entry) throw new Error('Osservazione non trovata.');
    currentTask = taskValue(entry.task); draft = {...copy(entry), id: id('draft'), kind: 'draft', writer};
    delete draft._previousDraft;
    draftClean = entry.kind === 'annotation';
    editingId = entry.kind === 'annotation' ? entry.id : null; editingVersion = entry.kind === 'annotation' ? entry.updatedAt : null;
    setMode('navigate'); updateInputs(); notifyChange();
    statusText(pageMatches() ? 'Osservazione riaperta. Puoi rivederla e conservarne la modifica.' : 'Appunto riaperto; i segni della pagina richiedono lo stesso indirizzo e la stessa dimensione della finestra. L’immagine allegata resta consultabile.');
    return getDraft();
  }
  async function list() { await ready; return (await readEntries(storage)).filter((entry) => entry.kind === 'annotation').map(publicEntry); }
  async function remove(key) {
    await ready; await deleteEntry(storage, key); if (editingId === key) { editingId = null; editingVersion = null; } await refreshSaved(); notifyChange();
  }
  async function resolveEntry(key) {
    await ready;
    if (!key) return draft;
    const entry = (await readEntries(storage)).find((value) => value.id === key);
    if (!entry) throw new Error('Osservazione non trovata.');
    return entry;
  }
  async function exportSVG(key) {
    const entry = await resolveEntry(key);
    return new Blob([renderAnnotationSVG(entry, entry.image?.blob ? await dataURL(entry.image.blob) : null)], {type: 'image/svg+xml'});
  }
  async function exportPNG(key) {
    const entry = await resolveEntry(key);
    if (!entry.image?.blob) throw new Error('Per esportare un PNG della pagina allega prima uno screenshot. I soli segni sono esportabili in SVG e nel backup.');
    const svg = await exportSVG(key);
      const image = new hostWindow.Image();
      const source = await dataURL(svg);
      await new Promise((resolve, reject) => { image.onload = resolve; image.onerror = () => reject(new Error('Immagine non esportabile. Il backup JSON conserva il file originale.')); image.src = source; });
      const canvas = doc.createElement('canvas');
      canvas.width = entry.image.width; canvas.height = entry.image.height;
      canvas.getContext('2d').drawImage(image, 0, 0);
      const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/png'));
      if (!blob) throw new Error('PNG non disponibile; esporta SVG o backup.');
      return blob;
  }
  async function exportData(options) { await ready; await flushDraft(); return exportArchive({...options, storageScope: storage.scope}); }
  async function importData(value) {
    await ready; await flushDraft(); const result = await importArchive(value, {storageScope: storage.scope}); await refreshSaved();
    statusText('Backup unito: ' + result.imported + ' voci aggiunte, ' + result.conflicts + ' varianti conservate.'); return result;
  }
  const visibility = () => { if (doc.visibilityState === 'hidden') run(flushDraft); };
  const storageListener = (event) => {
    storageStatus.hidden = !event.storageError; storageStatus.textContent = event.storageError;
    if (event.external || event.imported) run(async () => { await refreshSaved(); statusText('Archivio aggiornato da un’altra scheda. La bozza aperta resta conservata separatamente.'); });
  };
  storage.listeners.add(storageListener); broadcast(storage);
  doc.addEventListener('visibilitychange', visibility);
  const frameLoad = () => { attachTarget(); synchronizeRoute(); };
  iframe?.addEventListener('load', frameLoad);
  const ready = (async () => {
    try {
      await openDatabase(storage); storageListener({storageError: storage.storageError}); attachTarget(); await restoreDraft();
      if (destroyed) return;
      if (status.textContent === loadingMessage) statusText('Apri una pagina e scegli che cosa segnalare.');
      root.disabled = false;
      root.setAttribute('aria-busy', 'false');
      routeTimer = setInterval(synchronizeRoute, 800);
    } catch (error) {
      root.setAttribute('aria-busy', 'false');
      statusText(error.message || 'Gli appunti non sono pronti. Riapri la revisione prima di scrivere.', true);
      throw error;
    }
  })();
  function destroy() {
    if (destroyed) return;
    run(flushDraft); destroyed = true; clearTimeout(draftTimer); clearInterval(routeTimer);
    frameCleanup(); overlay?.remove(); iframe?.removeEventListener('load', frameLoad);
    doc.removeEventListener('visibilitychange', visibility); storage.listeners.delete(storageListener);
    imageGeneration++;
    root.remove();
  }
  return {metadata, ready, setTask, setMode, getDraft, save, list, load, remove, undo, clearDraft, exportData, importData, exportSVG, exportPNG, destroy};
}
