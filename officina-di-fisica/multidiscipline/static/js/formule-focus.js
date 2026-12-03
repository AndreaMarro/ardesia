// A formula that scrolls horizontally needs an explicit keyboard entry point.
export function installFormulaKeyboardFocus(main) {
  const selector = '.math';
  const managed = new WeakMap();
  let current = new Set();

  function update(formula) {
    const overflows = formula.clientWidth > 0 && formula.scrollWidth > formula.clientWidth + 1;
    if (overflows && !formula.hasAttribute('tabindex')) {
      const attributes = {tabindex:'0'};
      if (!formula.hasAttribute('role')) attributes.role = 'group';
      if (!formula.hasAttribute('aria-label') && !formula.hasAttribute('aria-labelledby'))
        attributes['aria-label'] = 'Formula scorrevole';
      for (const [name,value] of Object.entries(attributes)) formula.setAttribute(name,value);
      managed.set(formula,attributes);
    } else if (!overflows && managed.has(formula)) {
      for (const [name,value] of Object.entries(managed.get(formula))) {
        if (formula.getAttribute(name) === value) formula.removeAttribute(name);
      }
      managed.delete(formula);
    }
  }

  const size = new ResizeObserver(entries => {
    for (const {target} of entries) update(target);
  });
  // WebKit can focus the region without scrolling it with arrow keys.
  main.addEventListener('keydown', event => {
    const {target,key} = event;
    if (!managed.has(target) || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey ||
        (key !== 'ArrowLeft' && key !== 'ArrowRight')) return;
    event.preventDefault();
    target.scrollLeft += (key === 'ArrowRight' ? 1 : -1) * target.clientWidth / 4;
  });
  function reconcile() {
    const next = new Set(main.querySelectorAll(selector));
    for (const formula of current) if (!next.has(formula)) size.unobserve(formula);
    for (const formula of next) {
      if (!current.has(formula)) size.observe(formula);
      update(formula);
    }
    current = next;
  }

  // This includes late KaTeX markup and a reader fragment returning from the
  // bench. Ignore unrelated child-list updates such as the running bench clock.
  const hasFormula = node => node.nodeType === 1 && (node.matches(selector) || node.querySelector(selector));
  new MutationObserver(records => {
    if (records.some(({target,addedNodes,removedNodes}) =>
      target.closest?.(selector) || [...addedNodes,...removedNodes].some(hasFormula))) reconcile();
  }).observe(main,{childList:true,subtree:true});
  // The reader dispatches this non-bubbling event after the visible step changes.
  // Refresh within the same interaction, before focus or the next Tab can move.
  main.addEventListener('lettura:passaggio', reconcile, true);
  document.fonts?.addEventListener('loadingdone',reconcile);
  reconcile();
}
