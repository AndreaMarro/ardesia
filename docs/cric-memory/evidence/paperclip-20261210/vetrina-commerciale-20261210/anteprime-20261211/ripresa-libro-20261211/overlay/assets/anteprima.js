/* Ardesia–CRIC preview interactions. No analytics, accounts or remote requests. */
(() => {
  'use strict';
  const viewer = document.querySelector('[data-book-viewer]');
  if (viewer) {
    const pages = Array.from(viewer.querySelectorAll('[data-book-page]'));
    const open = viewer.querySelector('[data-book-open]');
    const previous = viewer.querySelector('[data-book-prev]');
    const next = viewer.querySelector('[data-book-next]');
    const close = viewer.querySelector('[data-book-close]');
    const status = viewer.querySelector('[data-book-status]');
    const controls = viewer.querySelector('[data-book-controls]');
    let index = 0;
    let opened = false;
    // Only the book position in this tab; no answers or learner history.
    const positionKey = 'cric-book-preview:v1';
    try {
      const saved = JSON.parse(sessionStorage.getItem(positionKey));
      if (saved && typeof saved.opened === 'boolean' &&
          Number.isInteger(saved.index) && saved.index >= 0 && saved.index < pages.length) {
        index = saved.index;
        opened = saved.opened;
      }
    } catch { /* The preview remains usable if storage is unavailable. */ }
    function rememberPosition() {
      try { sessionStorage.setItem(positionKey, JSON.stringify({opened, index})); }
      catch { /* The current page still works without remembering its position. */ }
    }
    function render() {
      pages.forEach((page, n) => { page.hidden = !opened || n !== index; });
      previous.disabled = !opened || index === 0;
      next.disabled = !opened || index === pages.length - 1;
      status.textContent = opened ? `Pagina ${72 + index} · ${index + 1} di ${pages.length}` : 'Tre pagine da esplorare';
      close.hidden = !opened;
      open.setAttribute('aria-expanded', String(opened));
    }
    function move(step) {
      const target = Math.max(0, Math.min(pages.length - 1, index + step));
      if (!opened || target === index) return;
      // Disabling a focused button may move browser focus to the document.
      const focusedControl = document.activeElement;
      const focusedPage = pages[index].contains(focusedControl);
      index = target;
      render();
      rememberPosition();
      // The old page is now hidden; keep its enlargement link reachable by keyboard.
      if (focusedPage) pages[index].querySelector('[data-book-enlarge]')?.focus({preventScroll: true});
      if (focusedControl === next && next.disabled) previous.focus({preventScroll: true});
      if (focusedControl === previous && previous.disabled) next.focus({preventScroll: true});
      pages[index].classList.remove('page-enter');
      // Start a short page transition; reduced-motion users get a static change.
      requestAnimationFrame(() => { pages[index].classList.add('page-enter'); });
    }
    open.addEventListener('click', () => {
      opened = true;
      index = 0;
      viewer.classList.add('is-open');
      render();
      rememberPosition();
      open.tabIndex = -1;
      next.focus({preventScroll: true});
      open.setAttribute('aria-hidden', 'true');
    });
    close.addEventListener('click', () => {
      opened = false;
      open.removeAttribute('aria-hidden');
      open.tabIndex = 0;
      viewer.classList.remove('is-open');
      render();
      rememberPosition();
      open.focus({preventScroll: true});
    });
    previous.addEventListener('click', () => move(-1));
    next.addEventListener('click', () => move(1));
    viewer.addEventListener('keydown', event => {
      if (!opened || !['ArrowLeft', 'ArrowRight'].includes(event.key)) return;
      event.preventDefault();
      move(event.key === 'ArrowRight' ? 1 : -1);
    });
    viewer.classList.add('is-ready');
    open.hidden = false;
    controls.hidden = false;
    if (opened) {
      viewer.classList.add('is-open');
      open.tabIndex = -1;
      open.setAttribute('aria-hidden', 'true');
    }
    render();
  }
  // Anchors that identify a course also open its native disclosure.
  function showCourse(hash) {
    if (!/^#c[1-6]$/.test(hash)) return;
    const course = document.getElementById(hash.slice(1));
    if (course instanceof HTMLDetailsElement) course.open = true;
  }
  showCourse(location.hash);
  window.addEventListener('hashchange', () => showCourse(location.hash));
  document.querySelectorAll('a[href^="#c"]').forEach(link => {
    link.addEventListener('click', () => showCourse(link.getAttribute('href')));
  });
})();
