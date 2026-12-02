// Free tutor use keeps the native model, inputs and event handlers. Only their
// placement changes; never snapshot, reset or record learning during a resize.
// Contract: docs/resource-cases.md; proof: tests/browser-resource-usability.mjs.
export function installResourceUsability(room) {
  const get = selector => room.querySelector(selector);
  const stage = get('.bench-stage');
  const drawing = get('[data-drawing]');
  const views = get('.bench-views');
  const projection = get('.flat-projection');
  const time = get('.bench-time');
  const readings = get('[data-readings]');
  const settings = get('[data-controls]');
  const warning = get('.bench-warning');

  // Keep the live unit node and the native input. A single caption also avoids
  // separate anonymous grid items for "Istante (", the unit, and ")".
  const instant = get('[data-instant]');
  const label = instant.labels[0];
  if (instant.parentElement !== label) throw new Error('Resource instant caption needs composition review.');
  const caption = document.createElement('span');
  while (label.firstChild !== instant) caption.append(label.firstChild);
  label.prepend(caption);

  // The drawing is replaced by the native renderer. Its scrolling help must
  // live outside that subtree and never be announced again on each frame.
  const hint = document.createElement('p');
  hint.className = 'resource-diagram-help';
  hint.id = 'resource-diagram-help';
  hint.textContent = 'Scorri la tavola per leggere tutte le etichette. Da tastiera, usa le frecce.';
  hint.hidden = true;
  stage.after(hint);
  drawing.tabIndex = 0;
  drawing.setAttribute('role', 'region');
  drawing.setAttribute('aria-label', 'Tavola del modello');
  const updateHint = () => {
    hint.hidden = drawing.hidden || drawing.clientWidth === 0 || drawing.scrollWidth <= drawing.clientWidth + 1;
    if (hint.hidden) drawing.removeAttribute('aria-describedby');
    else drawing.setAttribute('aria-describedby', hint.id);
  };
  const size = new ResizeObserver(updateHint);
  size.observe(drawing);
  updateHint();

  const positions = [views, projection, time, readings, settings].map(node => {
    const anchor = document.createComment('posizione originale del controllo');
    node.before(anchor);
    return {node, anchor};
  });
  const mobile = matchMedia('(max-width: 650px)');
  let disposed = false, pending = false, arrangedForMobile = null;
  const restore = () => {
    for (const {node, anchor} of positions) anchor.after(node);
  };
  const arrange = () => {
    if (disposed || mobile.matches === arrangedForMobile) { pending = false; return; }
    // Removing a focused input's ancestor can emit change and commit a number
    // that the tutor is still typing. Finish editing naturally before moving
    // that group; never intercept change or synthesize a replacement event.
    if (positions.some(({node}) => node.contains(document.activeElement))) { pending = true; return; }
    pending = false;
    if (mobile.matches) {
      stage.before(views, projection, time);
      warning.after(readings, settings);
    } else restore();
    arrangedForMobile = mobile.matches;
  };
  const afterFocus = () => { if (pending) queueMicrotask(arrange); };
  room.addEventListener('focusout', afterFocus);
  mobile.addEventListener('change', arrange);
  arrange();

  return () => {
    if (disposed) return;
    disposed = true;
    mobile.removeEventListener('change', arrange);
    room.removeEventListener('focusout', afterFocus);
    size.disconnect();
    // The native disposer retires this view. Do not reparent focused controls
    // during destruction either (including its pagehide path).
    for (const {anchor} of positions) anchor.remove();
    hint.remove();
    drawing.removeAttribute('tabindex');
    drawing.removeAttribute('role');
    drawing.removeAttribute('aria-label');
    drawing.removeAttribute('aria-describedby');
    caption.replaceWith(...caption.childNodes);
  };
}
