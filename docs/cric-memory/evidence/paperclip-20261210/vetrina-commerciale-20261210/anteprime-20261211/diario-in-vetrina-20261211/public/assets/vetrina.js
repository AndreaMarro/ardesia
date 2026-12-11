// The same read-only renderer used by the public journal. No student session.
import {mountBook, sample} from './quaderno-esempio.js';

const host = document.querySelector('[data-quaderno]');
if (host) {
  const {rows, now} = sample();
  const fluidi = rows.find(row => row.course === 'C2');
  if (fluidi) {
    // Show precisely the initial attempt and the documented assisted follow-up.
    // Later sample events concern other claims and are outside this excerpt.
    const entry = {...fluidi.entry, observed: {assistedCorrectAt: fluidi.entry.observed.assistedCorrectAt}};
    const notebook = document.createElement('div');
    notebook.className = 'jb';
    mountBook(notebook, {rows: [{...fluidi, entry}], now, example: true});
    host.replaceChildren(notebook);
  }
}

function openExample() {
  const id = location.hash.slice(1);
  if (!/^prova-c[1-6]$/.test(id)) return;
  const disclosure = document.getElementById(id);
  if (disclosure instanceof HTMLDetailsElement) disclosure.open = true;
}
openExample();
window.addEventListener('hashchange', openExample);

const filters = document.querySelector('.cerca-corso');
if (filters) {
  const box = filters.querySelector('input');
  const status = filters.querySelector('output');
  const cards = [...document.querySelectorAll('.course-card')];
  const clean = text => text.toLocaleLowerCase('it').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  const index = cards.map(card => clean([card.id, ...[...card.querySelectorAll('h3,.course-purpose,.course-topics,.question')].map(el => el.textContent)].join(' ')));
  const apply = () => {
    const words = clean(box.value.trim()).split(/\s+/);
    cards.forEach((card, i) => {card.hidden = !words.every(word => index[i].includes(word));});
    const total = cards.filter(card => !card.hidden).length;
    status.textContent = total === 0 ? 'Nessun corso trovato. Prova «fluidi» o cancella la ricerca.' : total === 1 ? '1 corso visibile' : total + ' corsi visibili';
  };
  filters.hidden = false;
  box.addEventListener('input', apply);
  // A direct course or exercise link must still work after an earlier search.
  function showLinkedCourse() {
    const match = location.hash.match(/^#(?:prova-)?(c[1-6])$/);
    if (match && document.getElementById(match[1])?.hidden) {box.value = ''; apply();}
  }
  window.addEventListener('hashchange', showLinkedCourse);
  apply();
}
