/* At the platform's /scopri entry point open its native lessons. The same
   files opened from disk or under a different route use local press assets. */
const inPlatform = ['https:', 'http:'].includes(location.protocol)
  && ['/scopri/index.html', '/scopri/'].includes(location.pathname);
if (inPlatform) {
  for (const anchor of document.querySelectorAll('a[data-route]')) {
    anchor.href = anchor.dataset.route;
    if (anchor.dataset.label) anchor.firstChild.textContent = anchor.dataset.label + ' ';
  }
}
