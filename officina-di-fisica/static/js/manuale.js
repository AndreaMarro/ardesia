import { courseProfiles } from './studente-model.js';
import { lettorePersonale, segnaleLettori } from './lettura.js';
import { refresh } from './ui.js';

const root = document.querySelector('#contenuto');
const intro = root.firstElementChild.cloneNode(true);
const pdf = '/manuale/fisica-per-medicina.pdf';
const chapters = {
  apertura:'Orientarsi nel manuale', base:'Matematica di base',
  ...Object.fromEntries(Object.entries(courseProfiles).map(([id, course]) => [id, course.title])),
  bibliografia:'Bibliografia generale',
};
const groups = new Map();
const filters = new Map();
let pages = [];
let generation = 0;
let readingSession;

const escape = text => String(text).replace(/[&<>"']/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[c]));
const clean = text => text.normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim().toLowerCase();
const isCourse = id => Object.hasOwn(courseProfiles, id);
const pdfLink = p => `<a href="${pdf}#page=${p.page}">Pagina ${p.page} nel PDF</a>`;

async function json(name) {
  const response = await fetch('/manuale/' + name + '.json');
  if (!response.ok) {
    const error = Error('Manuale indisponibile');
    error.status = response.status;
    throw error;
  }
  return response.json();
}

function chapterGrid() {
  const items = Object.entries(courseProfiles).map(([id, course]) => {
    const first = pages.find(p => p.chapter === id);
    return `<a class="book-chapter" href="#${id}"><span>${id}</span><strong>${escape(course.title)}</strong><small>p. ${first.page} →</small></a>`;
  }).join('');
  return `<section class="book-catalog"><h2>I sei microcorsi</h2><div class="book-chapters">${items}</div>
    <div class="book-bridge-links"><a href="#base">Matematica di base</a><a href="#apertura">Guida al manuale</a><a href="#fonti">Fonti</a></div></section>`;
}

function renderIndex(chapter = '') {
  root.replaceChildren();
  if (chapter) {
    root.innerHTML = `<div class="book-crumb"><a href="#indice">← Tutto il manuale</a>${isCourse(chapter) ? `<a href="/studente.html#microcorsi/${chapter}">Vai al microcorso ${chapter}</a>` : ''}</div>
      <p class="student-kicker">${isCourse(chapter) ? 'Manuale · ' + chapter : 'Manuale'}</p><h1>${escape(chapters[chapter])}</h1>`;
  } else {
    root.append(intro.cloneNode(true));
    root.insertAdjacentHTML('beforeend', chapterGrid());
  }
  root.insertAdjacentHTML('beforeend', `<section class="book-find" aria-label="Indice delle pagine">
    ${chapter ? '' : '<h2>Trova una pagina</h2>'}
    <div class="book-filters"><label>Cerca nel${chapter ? ' capitolo' : ' manuale'}<input type="search" placeholder="Titolo o numero di pagina" autocomplete="off"></label>
    <label>Mostra<select><option value="">Tutte le pagine</option><option value="figure">Prove illustrate</option><option value="check">Autoverifiche</option></select></label></div>
    <p class="book-metadata" role="status" data-count></p><div data-results></div></section>`);
  const query = root.querySelector('input');
  const select = root.querySelector('select');
  const stored = filters.get(chapter) || {};
  query.value = stored.query || '';
  select.value = stored.kind || '';
  let expanded = stored.expanded || false;
  function show() {
    const q = clean(query.value);
    const kind = select.value;
    const matches = pages.filter(p => (!chapter || chapter === p.chapter) && (!kind || p[kind])
      && (!q || (/^\d+$/.test(q) ? p.page === Number(q) : clean(p.title + ' ' + p.id + ' ' + p.chapter).includes(q))));
    const shown = !chapter && !expanded && !q && !kind ? matches.slice(0, 6) : matches;
    filters.set(chapter, {query:query.value,kind,expanded});
    root.querySelector('[data-count]').textContent = matches.length
      ? (shown.length < matches.length ? shown.length + ' di ' + matches.length + ' pagine' : matches.length + (matches.length === 1 ? ' pagina' : ' pagine'))
      : 'Nessuna pagina trovata. Cambia il titolo, il numero o il filtro.';
    const results = root.querySelector('[data-results]');
    results.innerHTML = shown.map(p =>
      `<a class="book-row" href="#${p.id}"><small>p. ${p.page}</small><span>${escape(p.title)}</span>${p.figure ? '<small>Figura</small>' : ''}<span aria-hidden="true" class="book-row-arrow">→</span></a>`
    ).join('');
    if (shown.length < matches.length) {
      results.insertAdjacentHTML('beforeend', '<button type="button" class="button" data-more>Mostra tutto l’indice</button>');
      results.querySelector('[data-more]').onclick = () => {
        expanded = true;
        show();
        results.querySelectorAll('a')[shown.length]?.focus();
      };
    }
  }
  query.oninput = select.onchange = show;
  show();
}

function exercise(card) {
  return `<section class="book-practice" aria-labelledby="book-quiz"><h2 id="book-quiz">Leggi la figura</h2>
    <form><fieldset><legend>${escape(card.domanda)}</legend>
    ${(Math.random() < .5 ? [card.giusta, card.altra] : [card.altra, card.giusta]).map(answer =>
      `<label class="book-option"><input type="radio" name="scelta" required value="${escape(answer)}"><span>${escape(answer)}</span></label>`
    ).join('')}</fieldset>
    <details><summary>Chiedi un indizio</summary><p>${escape(Array.isArray(card.aiuto) ? card.aiuto.join(' ') : card.aiuto)}</p></details>
    <button class="solid" type="submit">Verifica la risposta</button></form>
    <div class="book-feedback" tabindex="-1" hidden></div></section>`;
}

function bindExercise(card) {
  const form = root.querySelector('.book-practice form');
  const feedback = root.querySelector('.book-feedback');
  form.onsubmit = event => {
    event.preventDefault();
    const correct = new FormData(form).get('scelta') === card.giusta;
    feedback.innerHTML = `<h3>${correct ? 'Risposta corretta' : 'Rileggi questo passaggio'}</h3>
      <p>${correct ? '' : '<strong>' + escape(card.giusta) + '</strong> '}${escape(card.spiega)}</p>
      <button type="button">Rifai questa domanda</button>`;
    form.hidden = true;
    feedback.hidden = false;
    feedback.focus();
    feedback.querySelector('button').onclick = () => {
      form.reset();
      form.querySelector('details').open = false;
      feedback.hidden = true;
      feedback.replaceChildren();
      form.hidden = false;
      form.querySelector('input').focus();
    };
  };
}

function bridge(p, bench) {
  const course = isCourse(p.chapter) ? p.chapter : p.chapter === 'base' ? 'C1' : null;
  if (!course) return '';
  return `<section class="book-bridge"><h2>Continua nel microcorso</h2>
    <div class="book-bridge-links"><a href="/studente.html#microcorsi/${course}/prova">Prova un esercizio di ${course}</a>
    ${bench ? `<a href="/studente.html#banco/${bench.id}/manuale-${p.id}">Simulazione · ${escape(bench.title)}</a>` : `<a href="/studente.html#laboratori/${course}">Laboratori e simulazioni di ${course}</a>`}
    <a href="/studente.html#quaderno/manuale/${p.id}">Annota un dubbio sulla pagina</a></div></section>`;
}

async function readingTools(container) {
  const copy = container.querySelector('.copy');
  const record = {kind:'lesson', blocks:Array.from(copy.children, () => ({type:'text'}))};
  // Reuse the current account and its preferences. An unavailable service still
  // allows the same reading and accessibility tools without saving to an account.
  readingSession ??= refresh().then(() => true, () => false);
  const online = await readingSession;
  if (!container.isConnected) return;
  container.toggleAttribute('data-lettura-temporanea', !online);
  await lettorePersonale(container, record);
}

function renderPage(p, content) {
  const position = pages.indexOf(p);
  const plate = content.card ? `<figure class="book-plate"><a href="/manuale/tavole/${p.id}.svg" aria-label="Apri la figura a dimensione intera">
    <img src="/manuale/tavole/${p.id}.svg" alt=""></a><figcaption>${escape(content.card.leggi)}</figcaption></figure>` : '';
  const self = content.check ? `<section class="book-check" aria-labelledby="book-check"><h2 id="book-check">Autoverifica</h2><div>${content.check[0]}</div>
    <details><summary>Confronta la tua soluzione</summary><div>${content.check[1]}</div></details></section>` : '';
  root.innerHTML = `<article class="book-leaf">
    <div class="book-crumb"><a href="#${p.chapter}">← ${escape(chapters[p.chapter])}</a>${pdfLink(p)}</div>
    <p class="student-kicker">Fisica per Medicina · p. ${p.page}</p><h1>${escape(p.title)}</h1>
    ${content.text ? '<div class="book-prose"><div class="copy">' + content.text + '</div></div>' : `<p>Consulta questa pagina nell’impaginazione originale del manuale.</p><a class="button solid" href="${pdf}#page=${p.page}">Leggi pagina ${p.page}</a>`}
    ${plate}${self}${content.card ? exercise(content.card) : ''}${bridge(p, content.bench)}
    <nav class="book-page-nav" aria-label="Pagine del manuale">
    ${position > 0 ? `<a href="#${pages[position-1].id}">← Pagina ${p.page-1}</a>` : ''}
    <a href="#indice">Tutto l’indice</a>
    ${position < pages.length-1 ? `<a href="#${pages[position+1].id}">Pagina ${p.page+1} →</a>` : ''}</nav></article>`;
  if (content.text) readingTools(root.querySelector('.book-prose'));
  if (content.card) bindExercise(content.card);
  for (const formula of root.querySelectorAll('math[display="block"]')) {
    if (formula.scrollWidth > formula.clientWidth) formula.tabIndex = 0;
  }
}

async function route() {
  const ticket = ++generation;
  const target = location.hash.slice(1) || 'indice';
  if (target === 'contenuto') { root.focus(); return; }
  segnaleLettori(root, 'lettura:sospendi');
  try {
    if (!pages.length) pages = await json('indice');
    if (ticket !== generation) return;
    if (target === 'indice' || Object.hasOwn(chapters, target)) {
      renderIndex(target === 'indice' ? '' : target);
    } else {
      const p = pages.find(item => item.id === target);
      if (!p) {
        root.innerHTML = '<h1>Pagina non trovata</h1><a href="#indice">Sfoglia l’indice del manuale</a>';
      } else {
        if (!groups.has(p.chapter)) groups.set(p.chapter, await json(p.chapter));
        if (ticket !== generation) return;
        renderPage(p, groups.get(p.chapter)[p.id]);
      }
    }
    document.title = root.querySelector('h1').textContent + ' · Manuale Ardesia–CRIC';
    const title = root.querySelector('h1');
    title.tabIndex = -1;
    if (ticket > 1 || location.hash) title.focus({preventScroll:true});
    window.scrollTo(0,0);
  } catch (error) {
    if (ticket !== generation) return;
    if (error.status === 401 || error.status === 403) {
      root.innerHTML = `<h1>Questo capitolo richiede l’accesso al percorso</h1>
        <p>Accedi con l’account abilitato al corso. Puoi continuare a consultare l’indice e le anteprime pubbliche.</p>
        <a class="button solid" href="/studente.html#accedi/entra/oggi">Accedi al tuo account</a>
        <a class="button" href="https://cric.studio/materiali/">Esplora le anteprime</a>
        <a class="button" href="#indice">Torna all’indice</a>`;
    } else {
      root.innerHTML = `<h1>Il lettore non si è aperto</h1><p>Riprova tra poco oppure torna all’indice per scegliere un’altra pagina.</p>
        <button type="button">Riprova</button> <a class="button" href="#indice">Torna all’indice</a>`;
      root.querySelector('button').onclick = route;
    }
    document.title = root.querySelector('h1').textContent + ' · Manuale Ardesia–CRIC';
    root.querySelector('h1').tabIndex = -1;
    root.querySelector('h1').focus({preventScroll:true});
  }
}
window.addEventListener('pagehide', () => segnaleLettori(root, 'lettura:sospendi'));
window.addEventListener('pageshow', event => { if (event.persisted) segnaleLettori(root, 'lettura:riprendi'); });
window.addEventListener('hashchange', route);
route();
