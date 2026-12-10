import { esc } from './ui.js';
import { c2Help } from './studente-model.js';

/** Recovered from Dot's C2 pilot; native attempts remain untouched. */
export function mountC2Help(node, { native = false } = {}) {
  node.innerHTML = `<h3>Quale passaggio vuoi controllare?</h3>
    <p>Il numero da solo non rivela il procedimento. Scegli ciò che riconosci nel tuo tentativo.</p>
    <div class="c2-help-choices"><button type="button" data-c2-help="units">Le unità di misura</button>
    <button type="button" data-c2-help="split">La ripartizione fra i rami</button>
    <button type="button" data-c2-help="unknown">Non so ancora</button></div>
    <div class="c2-help-result" role="status" aria-live="polite"></div>`;
  for (const button of node.querySelectorAll('[data-c2-help]')) {
    button.addEventListener('click', () => {
      const help = c2Help[button.dataset.c2Help];
      for (const other of node.querySelectorAll('[data-c2-help]')) other.setAttribute('aria-pressed', String(other === button));
      node.querySelector('.c2-help-result').innerHTML = `<h4>${esc(help.title)}</h4><p>${esc(help.text)}</p><p class="small">È un aiuto scelto da te, non una diagnosi. ${native ? 'La risposta originale nel quaderno resta invariata. ' : ''}Questa scelta di aiuto non viene salvata.</p>`;
    });
  }
}
