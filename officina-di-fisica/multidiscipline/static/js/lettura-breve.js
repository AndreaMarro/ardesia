import { blocks, date, esc, link, listLine } from '/js/ui.js';
import { installFigureReturn } from './figure-lettura.js';

// The chosen excerpts refer to blocks of the published edition already returned
// to the reader by the Core. A later edition needs its own editorial selection.
const selections = new Map([
  ['C2-E007', { version: 1, model: 1, result: 3 }],
  ['C3-E003', { version: 1, model: 1, result: 3 }],
]);

function selection(item) {
  const selected = selections.get(item?.id);
  return item?.kind === 'example' && selected?.version === item.version ? selected : undefined;
}

const shortRoute = (item, course) => '#materiale/' + item.id + '/' + course + '/breve-v' + item.version;

export function savedReading(read, current, completeCourse) {
  const edition = current && read.v !== current.version ? 'v' + read.v + ' letta · ora v' + current.version : 'v' + read.v;
  const entry = listLine(current?.title || read.id, 'materiale/' + read.id,
    read.id + ' · ' + edition + ' · ' + date(read.stamp));
  if (!selection(current) || read.v !== current.version) return entry;
  const label = current.title + ' · v' + read.v;
  const briefLink = (course, text, accessible) => `<a href="${esc(shortRoute(current, course))}" aria-label="${esc(accessible + ' · ' + label)}">${esc(text)}</a>`;
  const links = [briefLink(current.course, 'In breve', 'Leggi in breve')];
  const includedCourses = completeCourse?.includes ?? [];
  if (includedCourses.includes(current.course)) {
    links.push(briefLink(completeCourse.id, 'In breve da C6', 'Leggi in breve da C6'));
  }
  return entry + '<div class="lettura-breve-scelte">' + links.join(' ') + '</div>';
}

export function presentExample(reading, item, catalog, view) {
  if (!['lesson', 'example'].includes(item.kind)) return;
  const article = reading.closest('.reader');
  const meta = article.querySelector('.meta');
  meta.append(' · v' + item.version);
  const selected = selection(item);
  const requested = /^breve-v([1-9]\d*)$/.exec(view || '')?.[1];
  if (!selected && !requested) return;
  const inCourse = catalog.owned && catalog.items.some(entry => entry.id === item.id);
  if (!inCourse) {
    if (requested) throw Object.assign(new Error('Apri il materiale da un percorso accessibile.'), { status: 403 });
    return;
  }
  if (requested && (requested !== String(item.version) || !selected)) {
    const title = article.querySelector('h1');
    const notice = document.createElement('p');
    notice.className = 'notice';
    notice.setAttribute('role', 'status');
    notice.textContent = requested !== String(item.version)
      ? `Il collegamento richiede l’edizione v${requested}. L’edizione disponibile è la v${item.version}.`
      : `Per l’edizione v${item.version} è disponibile la lettura integrale.`;
    article.replaceChildren(meta, title, notice);
    article.insertAdjacentHTML('beforeend', link('Apri il testo integrale v' + item.version,
      'materiale/' + item.id + '/' + catalog.course.id));
    return true;
  }
  if (item.id === 'C2-E007' && item.version === 1) installFigureReturn(reading);
  if (!requested) {
    const header = document.createElement('div');
    header.className = 'lettura-breve-testata';
    meta.before(header);
    header.append(meta);
    header.insertAdjacentHTML('beforeend', `<a class="lettura-breve-invito" href="${esc(shortRoute(item, catalog.course.id))}">Leggi in breve</a>`);
    return;
  }
  const section = document.createElement('section');
  section.className = 'lettura-breve-risposta';
  section.dataset.rispostaBreve = '';
  section.setAttribute('aria-labelledby', 'titolo-risposta-breve');
  section.innerHTML = '<h2 id="titolo-risposta-breve">In breve</h2>' + blocks([item.blocks[selected.model], item.blocks[selected.result]]);
  const details = document.createElement('details');
  details.className = 'lettura-breve-dettaglio';
  details.dataset.modelloPassaggi = '';
  const summary = document.createElement('summary');
  summary.textContent = 'Modello e passaggi';
  reading.before(section, details);
  details.append(summary, reading);
}
