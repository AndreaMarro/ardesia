// Keep the native disclosure and its links. This page-local choice is not a
// learning event or a stored preference. Contract: docs/verifica-prodotto/lettura.md.
const choices = new WeakMap();

export function installReaderIndex(root) {
  const details = root.querySelector('.layout > .index > details');
  const summary = details?.querySelector(':scope > summary');
  if (!details?.isConnected || !summary) return () => {};
  const choice = choices.get(details) || {manual:false};
  choices.set(details, choice);
  const wide = matchMedia('(min-width: 641px)');
  let disposed = false, pending = false;

  const arrange = () => {
    if (disposed || !details.isConnected || choice.manual || details.open === wide.matches) {
      pending = false;
      return;
    }
    // Include the summary: closing on its focus arrival would invert the
    // following native click and reopen what the reader meant to close.
    if (!wide.matches && details.contains(document.activeElement)) {
      pending = true;
      return;
    }
    pending = false;
    details.open = wide.matches;
  };
  const choose = event => {
    if (event.defaultPrevented) return;
    choice.manual = true;
    pending = false;
    // Let the browser perform its one native toggle, including Enter/Space.
  };
  const afterFocus = () => { if (pending) queueMicrotask(arrange); };
  summary.addEventListener('click', choose);
  details.addEventListener('focusout', afterFocus);
  wide.addEventListener('change', arrange);
  arrange();

  return () => {
    if (disposed) return;
    disposed = true;
    wide.removeEventListener('change', arrange);
    details.removeEventListener('focusout', afterFocus);
    summary.removeEventListener('click', choose);
    // The router may retain this DOM for a bench detour. Its choice survives
    // in the WeakMap; restoring it installs a fresh, bounded listener.
  };
}
