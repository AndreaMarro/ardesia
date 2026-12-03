import { caseRoute, decodeCase, encodeCase } from './risorse-stato.js';

// Navigation metadata only: never a grant, a run payload, or learning evidence.
// The server still validates the case, edition and visitor's access on reopening.
// See docs/resource-cases.md and tests/browser-resources.mjs.
const studyPages = /^(?:materiale|corso|allenamento|prova|banco|lab|laboratori)(?:\/|$)/;
const collectionRoute = /^(?:raccolta\/rcol-[a-f0-9]{32}|condivisione\/[A-Za-z0-9_-]{20,100})$/;
const historyKey = 'cricResourceStudy';
let current = null;
let observer;

export function studyPath(route) {
  return String(route).replace(/^#/, '').split('?', 1)[0];
}

const assignedCase = /^assegnazione\/rdel-[a-f0-9]{32}\/(?:0|[1-9]\d*)$/;

function normalized(context) {
  if (assignedCase.test(context?.deliveryRoute)) return {deliveryRoute: context.deliveryRoute};
  if (!context || typeof context.caseToken !== 'string') return null;
  try {
    const value = decodeCase(context.caseToken);
    if (!/^[A-Za-z0-9_-]{1,120}$/.test(value.resource.id)) return null;
    if (context.collection && !collectionRoute.test(context.collection)) return null;
    // Re-encode the public fields, so notes/identity cannot hitchhike in a link.
    return { caseToken: encodeCase(value), collection: context.collection || '' };
  } catch { return null; }
}

export function studyContext(value, collection = '') {
  return normalized({ caseToken: encodeCase(value), collection });
}

function contextIn(route) {
  const query = new URLSearchParams(String(route).split('?').slice(1).join('?'));
  if (query.has('consegna')) {
    const valid = query.getAll('consegna').length === 1 && !query.has('caso') && !query.has('raccolta');
    return {explicit: true, context: valid ? normalized({deliveryRoute: query.get('consegna')}) : null};
  }
  const explicit = query.has('caso') || query.has('raccolta');
  const context = query.getAll('caso').length === 1 && query.getAll('raccolta').length <= 1
    ? normalized({ caseToken: query.get('caso'), collection: query.get('raccolta') || '' }) : null;
  return { explicit, context };
}

export function withStudyContext(route, context) {
  const path = studyPath(route);
  if (!studyPages.test(path)) return route;
  const clean = normalized(context);
  if (!clean) return path;
  if (clean.deliveryRoute) return path + '?' + new URLSearchParams({consegna: clean.deliveryRoute});
  const query = new URLSearchParams({ caso: clean.caseToken });
  if (clean.collection) query.set('raccolta', clean.collection);
  return path + '?' + query;
}

export function resolveStudyNavigation(route, previous = null, remembered = null) {
  const path = studyPath(route) || 'home';
  const explicit = contextIn(route);
  // A visited history entry with context:null is an intentional boundary.
  // A new native startRun/go route may inherit the current study reference.
  const context = !studyPages.test(path) ? null : explicit.explicit ? explicit.context :
    remembered?.path === path && Object.hasOwn(remembered, 'context')
      ? normalized(remembered.context) : normalized(previous);
  return { path, context, route: studyPages.test(path) ? withStudyContext(path, context) : path };
}

function remember(path, context, route) {
  history.replaceState({ ...history.state, [historyKey]: { path, context } }, '', '#' + route);
}

function decorate(root) {
  if (!current || !root?.querySelectorAll) return;
  const links = [...(root.matches?.('a[href^="#"]') ? [root] : []), ...root.querySelectorAll('a[href^="#"]')];
  for (const link of links) {
    const route = link.getAttribute('href').slice(1);
    // An explicit different case is never replaced by ambient context.
    if (studyPages.test(studyPath(route)) && !contextIn(route).explicit)
      link.setAttribute('href', '#' + withStudyContext(route, current));
  }
}

export function decorateStudyLinks() {
  decorate(document.querySelector('main'));
}

function renderReference() {
  document.querySelector('[data-resource-study]')?.remove();
  if (!current) return;
  const nav = document.createElement('nav');
  nav.className = 'resource-study-context';
  nav.dataset.resourceStudy = '';
  nav.setAttribute('aria-label', 'Riferimento dello studio');
  const add = (label, route) => {
    const link = document.createElement('a');
    link.className = 'button';
    link.textContent = label;
    link.setAttribute('href', '#' + route);
    nav.append(link);
  };
  if (current.deliveryRoute) {
    add('Torna al caso', current.deliveryRoute);
    add('Torna alla raccolta', current.deliveryRoute.slice(0, current.deliveryRoute.lastIndexOf('/')));
  } else {
    const back = caseRoute(decodeCase(current.caseToken)) +
      (current.collection ? '/' + encodeURIComponent(current.collection) : '');
    add('Torna al caso', back);
    if (current.collection) add('Torna alla raccolta', current.collection);
  }
  // Native practice replaces main on every answer. Keep its reference beside
  // main, without changing the scientific reader or creating another ledger.
  document.querySelector('main').before(nav);
}

export function beginStudyNavigation() {
  const next = resolveStudyNavigation(location.hash, current, history.state?.[historyKey]);
  current = next.context;
  remember(next.path, current, next.route);
  renderReference();
  if (!observer) {
    // Only added subtrees are examined. Attribute changes/animated SVG updates
    // do not cause repeated full-page scans; late pathway links also travel.
    observer = new MutationObserver(records => {
      for (const record of records) for (const node of record.addedNodes) decorate(node);
    });
    observer.observe(document.querySelector('main'), { childList: true, subtree: true });
  }
  return next.path;
}

export function replaceStudyRoute(route) {
  const path = studyPath(route);
  remember(path, current, withStudyContext(path, current));
}

function withoutNestedContext(route) {
  const parts = studyPath(route).split('/');
  if (parts[0] === 'banco' && parts[2]) {
    try { parts[2] = encodeURIComponent(studyPath(decodeURIComponent(parts[2]))); }
    catch { parts[2] = ''; }
  }
  return parts.join('/');
}

export function clearStudyContext() {
  current = null;
  const path = withoutNestedContext(location.hash);
  remember(path, null, path);
  document.querySelector('[data-resource-study]')?.remove();
  for (const link of document.querySelectorAll('main a[href^="#"]')) {
    const route = link.getAttribute('href').slice(1);
    if (contextIn(route).explicit || studyPath(route).startsWith('banco/'))
      link.setAttribute('href', '#' + withoutNestedContext(route));
  }
}
