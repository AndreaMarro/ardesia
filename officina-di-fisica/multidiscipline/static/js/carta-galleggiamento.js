import { esc } from '/js/ui.js';
import { n } from '/js/banchi/misure.js';

// The printed data come from the same model and live controls as the web bench.
export function installFloatSheet(room, toolbar, spec, handle, instruction = '') {
  const sheet = document.createElement('section');
  sheet.className = 'float-case-print';
  room.append(sheet);
  const button = document.createElement('button');
  button.type = 'button'; button.textContent = 'Stampa il caso in A4';
  toolbar.querySelector('.actions').append(button);
  const views = {orbit:'Obliqua', top:'Alto', side:'Laterale', diagram:'Tavola 2D'};
  function update() {
    const {parameters, view} = handle.getState();
    const rows = handle.getReadings();
    sheet.innerHTML = `<p>CRIC · ${esc(spec.resource.id)} · v${spec.resource.version}</p><h1>${esc(spec.resource.title)}</h1>
      ${instruction ? '<h2>Istruzione del tutor</h2><p>' + esc(instruction) + '</p>' : ''}
      <p>Blocco uniforme libero in acqua, in equilibrio. Volume totale ${esc(n(parameters.volume))} cm³.</p>
      <table><caption>Misure del caso</caption><thead><tr><th>Grandezza</th><th>Valore</th></tr></thead><tbody>${rows.map(([name, value, unit]) =>
        '<tr><th scope="row">' + esc(name) + '</th><td>' + esc(n(value)) + ' ' + esc(unit) + '</td></tr>').join('')}</tbody></table>
      <p>Vista sul banco · ${esc(views[view])}</p><p class="float-model-id">Modello ${esc(spec.model.id)} · ${esc(spec.model.sha256)}</p>
      <section class="float-notes"><h2>Appunti</h2></section>`;
  }
  button.onclick = () => { update(); window.print(); };
  update();
  window.addEventListener('beforeprint', update);
  room.addEventListener('input', update);
  return () => { window.removeEventListener('beforeprint', update); room.removeEventListener('input', update); };
}
