/* Progressive scroll reveal only. The book reader has its own unchanged controller. */
(() => {
  'use strict';
  const targets = [...document.querySelectorAll('[data-reveal]')];
  if (!targets.length || !('IntersectionObserver' in window)) return;
  const preference = window.matchMedia('(prefers-reduced-motion: reduce)');
  if (preference.matches) return;
  let observer;
  const show = (element) => {
    element.classList.add('is-revealed');
    observer?.unobserve(element);
  };
  const showAll = () => {
    targets.forEach((element) => {
      element.classList.remove('reveal-pending');
      element.classList.add('is-revealed');
    });
    observer?.disconnect();
  };
  try {
    observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) show(entry.target);
      });
    }, { threshold: 0.06 });
    targets.forEach((element) => {
      if (element.getBoundingClientRect().top < window.innerHeight) return;
      element.classList.add('reveal-pending');
      observer.observe(element);
    });
    document.addEventListener('focusin', (event) => {
      let target = event.target.closest?.('[data-reveal]');
      while (target) {
        show(target);
        target = target.parentElement?.closest('[data-reveal]');
      }
    });
    preference.addEventListener('change', (event) => {
      if (event.matches) showAll();
    });
  } catch {
    showAll();
  }
})();
