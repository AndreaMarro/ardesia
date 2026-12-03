import { api, main, refresh, state, toast } from '/js/ui.js';
import { replaceStudyRoute, studyPath } from './risorse-contesto.js';

const key = 'cricRecoveryReturn';
let previous, memoryMarker;

function returnMarker() {
  try { return sessionStorage.getItem(key); }
  catch { return memoryMarker; }
}

function setReturnMarker(value) {
  memoryMarker = value;
  try {
    if (value) sessionStorage.setItem(key, value);
    else sessionStorage.removeItem(key);
  } catch { /* Without storage, recovery still works until the page reloads. */ }
}

// The history entry carries only navigation metadata. The per-tab marker lets a
// deliberate exit invalidate every history entry belonging to that recovery.
function activeReturn() {
  const entry = history.state?.[key];
  if (entry?.session === state.draftSession && entry?.path === studyPath(location.hash) &&
      entry?.marker === returnMarker()) return entry;
}

export function clearRecoveryReturn() {
  setReturnMarker(null);
  previous = undefined;
  main.querySelector('[data-recovery-return]')?.remove();
  if (history.state?.[key]) {
    const { [key]: discarded, ...rest } = history.state;
    history.replaceState(rest, '');
  }
}

export function isRecoveryBench() {
  return location.hash.startsWith('#banco/') && Boolean(activeReturn());
}

export async function beginRecoveryNavigation() {
  const hash = location.hash;
  const remembered = activeReturn();
  if (remembered) {
    try { await refresh(); }
    catch {
      if (location.hash === hash) clearRecoveryReturn();
      return false;
    }
    if (location.hash !== hash) return false;
  }
  const entry = activeReturn();
  if (!entry && (remembered || previous)) clearRecoveryReturn();
  previous = entry;
  return entry && entry.path === entry.runRoute;
}

function navigate(hash, entry) {
  history.pushState({ [key]: { ...entry, path:studyPath(hash) } }, '', hash);
  window.dispatchEvent(new Event('hashchange'));
}

function localLink(event) {
  if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey ||
      event.shiftKey || event.altKey) return;
  const link = event.target.closest('a[href^="#"]');
  if (link && !link.target && !link.hasAttribute('download')) return link;
}

const questionRoute = (id, index) => 'prova/' + encodeURIComponent(id) + '/' + index;

export function bindRecoveryLinks(id, index, item, reader) {
  const session = state.draftSession;
  if (!session) return;
  for (const link of main.querySelectorAll('[data-recovery-diagnosis] a')) {
    link.addEventListener('click', event => {
      if (!localLink(event) || session !== state.draftSession) return;
      event.preventDefault();
      const runRoute = questionRoute(id, index);
      // The unindexed run was valid while on screen, but Back must reopen the
      // question just left, even when it now has an answer.
      replaceStudyRoute(runRoute);
      const marker = globalThis.crypto?.randomUUID?.() || Date.now() + '/' + Math.random();
      setReturnMarker(marker);
      const position = reader()?.readingPosition?.();
      const entry = { runRoute, marker, session };
      if (position) entry.solution = { item: item.id, edition: item.version, position };
      history.replaceState({ ...history.state, [key]: { ...entry, path:runRoute } }, '');
      navigate(link.hash, entry);
    });
  }
}

export function restoreRecoverySolution(id, index, item, reader) {
  const entry = activeReturn();
  const checkpoint = entry?.solution;
  if (!reader?.restoreReadingPosition || !checkpoint || entry.path !== questionRoute(id, index) ||
      checkpoint.item !== item.id || checkpoint.edition !== item.version) return;
  reader.restoreReadingPosition(checkpoint.position);
}

export function renderRecoveryReturn() {
  main.querySelector('[data-recovery-return]')?.remove();
  const entry = activeReturn();
  const crumb = main.querySelector('.crumb');
  if (!entry || !crumb || entry.path.startsWith('banco/')) return;
  const link = document.createElement('a');
  link.href = '#' + entry.runRoute;
  link.className = 'button';
  link.textContent = 'Torna al quesito';
  const actions = document.createElement('div');
  actions.className = 'actions';
  actions.dataset.recoveryReturn = '';
  actions.append(link);
  crumb.after(actions);
}

function benchOrigin(hash) {
  const [page, , origin] = studyPath(hash).split('/');
  if (page !== 'banco' || !origin) return '';
  try { return decodeURIComponent(origin); }
  catch { return ''; }
}

main.addEventListener('click', async event => {
  const link = localLink(event);
  const entry = link && activeReturn();
  if (!entry || entry.path === entry.runRoute) return;
  if (link.closest('[data-recovery-return]')) {
    event.preventDefault();
    try {
      // Also detect a newer session if a background tab missed the access signal.
      const fresh = await api('/state');
      if (activeReturn()?.marker !== entry.marker) return;
      if (fresh.draftSession !== entry.session) {
        clearRecoveryReturn();
        location.reload();
        return;
      }
      navigate(link.hash, entry);
    } catch (error) {
      toast(error.message);
    }
    return;
  }
  if (benchOrigin(link.hash) === location.hash.slice(1) ||
      (link.matches('.bench-room footer a:first-child') && link.hash.slice(1) === benchOrigin(location.hash))) {
    event.preventDefault();
    navigate(link.hash, entry);
  }
});
