import { api, main, state } from '/js/ui.js';

// Only unacknowledged gestures live here. The account profile comes from the Core.
let account;
const saving = 'Salvataggio in corso…';

function profile(session) {
  const result = {...state.readingPreferences};
  for (const change of session.pending) {
    // A reset obtains its defaults from the Core when acknowledged.
    if (!change.reset) Object.assign(result, change);
  }
  return result;
}

function announce(note) {
  for (const reader of document.querySelectorAll('[data-ritmo-account]')) {
    reader.dispatchEvent(new CustomEvent('lettura:preferenze', {detail:note}));
  }
}

// Only reauthorize the current task. A change to a different course must not
// tear down an authorized question with an unsubmitted answer.
async function needsNewPage(fresh) {
  const lost = state.courses.filter(course => course.owned &&
    !fresh.courses.some(current => current.id === course.id && current.owned));
  if (!lost.length) return false;
  const route = location.hash;
  const [page, id, context] = route.slice(1).split('/');
  if (page === 'prova' && id) {
    try { await api('/run/' + encodeURIComponent(decodeURIComponent(id))); }
    catch { return route === location.hash; }
    return false;
  }
  if (['materiale', 'lab', 'banco'].includes(page) && id) {
    if (lost.some(course => course.id === context)) return true;
    try { await api('/item/' + encodeURIComponent(decodeURIComponent(id))); }
    catch { return route === location.hash; }
    return false;
  }
  // The notebook and catalog can combine several courses in the same view.
  return true;
}

function enqueue(session, change) {
  session.pending.push(change);
  announce(saving);
  session.tail = session.tail.then(async () => {
    if (session !== account || session.scope !== state.draftSession) return;
    let receipt, failure;
    try {
      receipt = await api('/v1/me/reading-preferences', change, {'X-Officina-Session':session.scope});
    } catch (error) {
      failure = error;
    }
    // A response can arrive after another tab has changed identity or course rights.
    // Reconcile before painting it and use the fresh Core profile even after a lost response.
    let fresh;
    try { fresh = await api('/state'); } catch { /* The POST receipt still identifies the accepted update. */ }
    if (account !== session || state.draftSession !== session.scope) return;
    const reauthenticate = failure?.status === 401 || fresh && fresh.draftSession !== session.scope;
    const reopen = reauthenticate || (fresh && await needsNewPage(fresh));
    if (account !== session || state.draftSession !== session.scope) return;
    if (reopen) {
      account = undefined;
      main.replaceChildren();
      location.reload();
      return;
    }
    if (fresh) state.courses = fresh.courses;
    const confirmed = fresh?.readingPreferences || receipt;
    if (confirmed) state.readingPreferences = confirmed;
    session.pending.shift();
    let note = change.reset ? 'Preferenze ripristinate.' : 'Preferenza salvata nel quaderno.';
    if (failure) note = (failure.status ? 'Preferenza non salvata. ' : 'Conferma non ricevuta. ') + failure.message;
    announce(session.pending.length ? saving : note);
  });
}

// The cursor belongs to this tab, authorized resource and edition. Only its index
// enters browser history. The cursor never grants access or records progress.
export function prepareReading(container, record, installSteps) {
  const scope = state.draftSession;
  if (!scope) return;
  if (account?.scope !== scope) account = {scope, pending:[], tail:Promise.resolve()};
  const session = account;
  const path = location.hash.split('?')[0];
  const material = record.id && Number.isInteger(record.version) && path.split('/')[0] === '#materiale';
  const matches = cursor => material && cursor?.scope === scope &&
    cursor?.id === record.id && cursor?.version === record.version;
  function lastStep() {
    const entry = history.state?.cricReadingStep;
    return matches(entry) && entry.path === path ? entry : session.cursor;
  }
  let suspended = false, restored = false, listener;
  let note = session.pending.length ? saving : undefined;

  function remember(index) {
    if (!material || path !== location.hash.split('?')[0] || state.draftSession !== scope) return;
    session.cursor = {scope, id:record.id, version:record.version, path, index};
    history.replaceState({...history.state, cricReadingStep:session.cursor}, '');
  }
  function save(changes) {
    if (suspended || !container.isConnected || state.draftSession !== scope || account !== session) return;
    if (changes.pace || changes.reset) {
      restored = false;
      if (changes.pace === 'steps') remember(0);
    }
    enqueue(session, changes);
  }
  const controls = installSteps(container, record, pace => save({pace}), index => {
    restored = false;
    if (profile(session).pace !== 'steps') save({pace:'steps'});
    remember(index);
  });
  function sync() {
    if (!container.isConnected || suspended || state.draftSession !== scope || account !== session) return;
    const value = profile(session);
    if (controls && !restored && controls.readingPosition().mode !== value.pace) {
      controls.setMode(value.pace);
      const cursor = lastStep();
      if (value.pace === 'steps' && matches(cursor)) {
        controls.restoreReadingPosition({mode:'steps', index:cursor.index});
        remember(controls.readingPosition().index);
      }
    }
    listener?.(value, note);
  }
  container.dataset.ritmoAccount = '';
  container.dataset.lettore = '';
  container.addEventListener('lettura:preferenze', event => { note = event.detail; sync(); });
  container.addEventListener('lettura:sospendi', () => { suspended = true; });
  container.addEventListener('lettura:riprendi', () => {
    suspended = false;
    note = session.pending.length ? saving : undefined;
    sync();
  });
  sync();
  return {
    controls, save,
    bind(update) { listener = update; sync(); },
    readingPosition: controls?.readingPosition,
    restoreReadingPosition(position) { restored = true; controls?.restoreReadingPosition(position); },
  };
}
