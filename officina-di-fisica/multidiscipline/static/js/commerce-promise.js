import {esc, link} from '/js/ui.js';

// Presentation only: the existing order snapshot and course catalogue remain
// authoritative. Never infer a historical purchase from today's offer or grant
// access from this copy. See docs/commerce-promise.md and the browser proof.
export function orderSnapshot(snapshot) {
  const field = (label, attribute, value) => typeof value === 'string' && value.trim()
    ? `<p><strong>${esc(label)}</strong><br><span ${attribute}>${esc(value)}</span></p>` : '';
  const details = field('Inclusioni dell’offerta', 'data-order-description', snapshot.description) +
    field('Condizioni dell’ordine', 'data-order-terms', snapshot.terms);
  return details ? `<div class="order-snapshot">${details}</div>` : '';
}

export function reviewedOffer(data, key, verification) {
  const offer = data.offers.find(item => item.key === key);
  return {
    mode: verification ? 'verifica' : 'reale',
    cents: offer.cents,
    title: data.course.title,
    label: offer.label,
    description: offer.description,
    terms: verification ? '' : data.terms,
  };
}

export function digitalOfferContents(course, courses, contents) {
  const included = Array.isArray(course.includes) ? course.includes : [];
  const titles = new Map(courses.map(item => [item.id, item.title]));
  return `<div data-digital-inclusions>${contents ? `<p class="small">${esc(contents)}</p>` : ''}${
    included.length ? '<p>L’accesso digitale comprende anche questi percorsi:</p>' +
      '<ul aria-label="Percorsi compresi nell’accesso digitale">' + included.map(id =>
        '<li>' + link(titles.get(id) || id, 'corso/' + encodeURIComponent(id)) + '</li>').join('') + '</ul>' : ''}</div>`;
}

export function updateOfferPromise(container, offer, verification) {
  const consent = container.querySelector('#order [name=accepted]');
  if (consent) consent.checked = false;
  const digital = offer === 'digitale' || offer === 'combinata';
  container.querySelector('[data-digital-inclusions]').hidden = !digital;
  const after = verification ? 'Dopo la conferma dell’ordine di verifica' : 'Dopo la conferma dell’accredito';
  container.querySelector('[data-order-benefit]').textContent = {
    digitale: `${after}, i materiali digitali del percorso diventano accessibili nel tuo studio.`,
    combinata: `${after}, i materiali digitali diventano accessibili nel tuo studio; gli incontri seguono le inclusioni dell’offerta.`,
    incontri: `${after}, l’ordine per gli incontri descritti nell’offerta risulta confermato. I materiali digitali non sono inclusi.`,
  }[offer] || 'Il riepilogo indica gli incontri e i materiali compresi nell’offerta scelta.';
}
