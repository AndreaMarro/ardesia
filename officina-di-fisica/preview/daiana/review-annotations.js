/* Optional reviewer sync. The annotator itself remains usable locally and by v1/v2. */
import {metadata, exportArchive, importArchive, retireDraftEntry} from './annotazioni.js';

const copy = value => JSON.parse(JSON.stringify(value));
const stable = value => Array.isArray(value) ? '[' + value.map(stable).join(',') + ']' : value && typeof value === 'object' ? '{' + Object.keys(value).sort().map(key => JSON.stringify(key) + ':' + stable(value[key])).join(',') + '}' : JSON.stringify(value);

export function createReviewAnnotations({client, storageScope, deviceId = null, onStatus = () => {}} = {}) {
  if (!client || !storageScope) throw new Error('Serve il profilo della revisione per sincronizzare le annotazioni.');
  const scope = String(storageScope);
  const known = new Map(), imported = new Map();
  let stopped = false, operation = Promise.resolve(), unsubscribe = () => {};
  function guard() {
    if (stopped || client.status().identityChanged || client.profile?.id !== scope) throw new Error('Il profilo è cambiato: gli appunti restano alla persona che li ha scritti. Riapri la revisione per continuare.');
  }
  function report(error = null) {
    try { onStatus({error: error?.message || null, status: client.status()}); } catch { /* A status view cannot invalidate saved evidence. */ }
  }
  async function hydrate() {
    guard();
    const records = client.list().filter(record => record.value?.storageScope === scope && ['annotation', 'annotation-draft', 'annotation-retired'].includes(record.value?.type));
    for (const record of records) {
      guard();
      const signature = stable(record.value);
      if (imported.get(record.key) === signature) continue;
      const value = record.value;
      if (value.type === 'annotation-retired') {
        await retireDraftEntry(value.entryId, {storageScope: scope, expectedUpdatedAt: value.previousUpdatedAt});
        known.delete(value.entryId);
      } else {
        if (!value.entry || value.entry.storageScope !== scope || value.entry.id !== record.key.slice('annotation:'.length)) continue;
        const entry = copy(value.entry);
        if (entry.image) {
          if (!value.imageRef) throw new Error('Immagine ancora da sincronizzare. La copia locale originale resta disponibile.');
          entry.image.dataUrl = await client.readImage(value.imageRef);
        }
        guard();
        await importArchive({...metadata, storageScope: scope, entries: [entry]}, {storageScope: scope});
        known.set(entry.id, {kind: entry.kind, updatedAt: entry.updatedAt, resourceId: entry.task?.id || ''});
      }
      imported.set(record.key, signature);
    }
  }
  async function synchronize(controller) {
    guard();
    const archive = controller ? await controller.exportData() : await exportArchive({storageScope: scope});
    guard();
    if (archive.storageScope !== scope) throw new Error('Archivio di un altro profilo: sincronizzazione interrotta.');
    const ids = new Set(archive.entries.map(entry => entry.id));
    for (const [entryId, previous] of known) {
      if (ids.has(entryId) || previous.kind !== 'draft') continue;
      guard();
      const value = {type: 'annotation-retired', resourceId: previous.resourceId, storageScope: scope, entryId, previousUpdatedAt: previous.updatedAt, retiredAt: new Date().toISOString()};
      const key = 'annotation:' + entryId;
      await client.put(key, value);
      imported.set(key, stable(value));
      known.delete(entryId);
    }
    for (const source of archive.entries) {
      guard();
      const entry = copy(source), key = 'annotation:' + entry.id;
      const previous = client.get(key)?.value;
      const imageData = entry.image?.dataUrl;
      if (entry.image) { delete entry.image.dataUrl; delete entry.image.contentIncluded; }
      // Reusing the content-addressed image reference avoids uploading it for each text edit.
      let imageRef = previous?.imageRef || null;
      if (!entry.image) imageRef = null;
      else if (!imageRef || imageRef.sha256 !== entry.image.hash) {
        if (!imageData) throw new Error('I byte dell’immagine non sono disponibili: esporta il backup da questa scheda.');
        imageRef = await client.uploadImage(imageData);
      }
      guard();
      const value = {type: entry.kind === 'annotation' ? 'annotation' : 'annotation-draft', resourceId: entry.task.id, storageScope: scope, sourceCommit: entry.candidate?.codeCommit || entry.candidate?.version || 'unknown', deviceId: previous?.entry?.updatedAt === entry.updatedAt ? previous.deviceId || deviceId : deviceId, route: entry.page?.uri || '', title: entry.page?.title || entry.task.title, entry, imageRef};
      const signature = stable(value);
      if (stable(previous) !== signature) await client.put(key, value);
      imported.set(key, signature);
      known.set(entry.id, {kind: entry.kind, updatedAt: entry.updatedAt, resourceId: entry.task.id});
    }
    report();
    return archive;
  }
  function queue(action) {
    const next = operation.catch(() => {}).then(action);
    operation = next;
    next.catch(report);
    return next;
  }
  const ready = (async () => {
    await client.ready(); guard();
    // Offline images must not block a new local drawing or its durable upload queue.
    await queue(hydrate).catch(report);
    unsubscribe = client.subscribe(status => {
      if (stopped) return;
      if (status.identityChanged || status.profile?.id !== scope) { report(new Error('Il profilo è cambiato. Le annotazioni originali restano separate.')); return; }
      if (status.state === 'synced') queue(hydrate).catch(() => {});
    });
  })();
  ready.catch(report);
  return {
    ready,
    async sync(controller) { await ready; return queue(() => synchronize(controller)); },
    async refresh() { await ready; return queue(hydrate); },
    stop() { stopped = true; unsubscribe(); }
  };
}
