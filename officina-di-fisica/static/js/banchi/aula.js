import { esc, main } from '../ui.js';

export const momenti = ['Prevedi', 'Osserva', 'Esplora', 'Comprendi', 'Verifica'];
let caricamentoStile;
function caricaStile() {
  if (caricamentoStile) return caricamentoStile;
  const style = document.createElement('link');
  style.id = 'bench-styles';
  style.rel = 'stylesheet';
  style.href = '/banchi.css';
  caricamentoStile = new Promise(resolve => {
    style.onload = () => resolve(true);
    style.onerror = () => {
      style.remove();
      caricamentoStile = undefined;
      resolve(false);
    };
  });
  document.head.append(style);
  return caricamentoStile;
}

export async function mostraBanco(markup, route) {
  if (location.hash !== route) return false;
  let notice = '';
  if (!document.querySelector('#bench-styles')?.sheet) {
    main.innerHTML = '<p class="helper" role="status">Apertura del banco…</p>';
    const navigation = new AbortController();
    const left = new Promise(resolve => window.addEventListener('hashchange', () => resolve(null),
      {once:true, signal:navigation.signal}));
    try {
      const styled = await Promise.race([caricaStile(),left]);
      if (styled === null || location.hash !== route) return false;
      if (!styled) notice = '<p class="helper" role="status">Il banco usa la disposizione di base.</p>';
    } finally {
      navigation.abort();
    }
  }
  main.innerHTML = notice + markup;
  return true;
}
export function sequenza() {
  return (
    '<nav class="lab-path" aria-label="Momenti del laboratorio">' +
    momenti
      .map(
        (name, i) =>
          '<button type="button" data-phase="' +
          i +
          '" ' +
          (i ? '' : 'aria-current="step"') +
          '><span aria-hidden="true">' +
          (i + 1) +
          '</span>' +
          name +
          '</button>',
      )
      .join('') +
    '</nav>'
  );
}
export function segnaMomento(root, index, locked = false) {
  for (const button of root.querySelectorAll('[data-phase]')) {
    const i = Number(button.dataset.phase);
    button.disabled = locked && i > 0;
    if (i === index) button.setAttribute('aria-current', 'step');
    else button.removeAttribute('aria-current');
  }
}
export function barraTempo() {
  return (
    '<div class="bench-time" hidden><div class="time-line"><button type="button" data-play>Avvia</button>' +
    '<label class="time-slide">Tempo simulato <output data-time></output><input data-scrub type="range" aria-label="Scorri il tempo simulato" min="0" max="1" step="any" value="0"></label></div>' +
    '<p class="clock-scale" hidden></p><details class="time-options"><summary>Regola il tempo</summary><div><label>Istante (<span data-clock-unit>s</span>)<input data-instant type="number" step="any" min="0" value="0"></label>' +
    '<label>Velocità<select data-rate><option value="0.25">¼×</option><option value="0.5">½×</option><option value="1" selected>1×</option><option value="2">2×</option></select></label>' +
    '<button type="button" data-nudge="-1" aria-label="−1% del ciclo, indietro">−1%</button><button type="button" data-nudge="1" aria-label="+1% del ciclo, avanti">+1%</button><button type="button" data-rewind>Da capo</button><label class="loop"><input type="checkbox" data-loop> Ripeti in ciclo</label></div></details></div>'
  );
}
export function concentrazione(instrument) {
  const opener = instrument.querySelector('[data-focus]');
  const dialog = document.createElement('dialog');
  dialog.className = 'lab-focus-dialog';
  dialog.setAttribute('aria-label', 'Scena in concentrazione');
  const anchor = document.createComment('posizione dello strumento');
  instrument.before(anchor, dialog);
  // Reparenting the instrument resets native scroll offsets.
  function rememberPlate() {
    const plate = instrument.querySelector('[data-enlarged]');
    if (!plate) return;
    const { scrollLeft, scrollTop } = plate;
    return () => plate.scrollTo(scrollLeft, scrollTop);
  }
  let returnToDetail;
  function restore() {
    if (dialog.open || !dialog.contains(instrument)) return;
    anchor.after(instrument);
    returnToDetail?.();
    returnToDetail = undefined;
    opener.textContent = 'Concentrazione';
    opener.setAttribute('aria-pressed', 'false');
    if (opener.isConnected) opener.focus({ preventScroll: true });
  }
  function close() {
    returnToDetail = rememberPlate();
    dialog.close();
    restore();
  }
  dialog.addEventListener('close', restore);
  dialog.addEventListener('cancel', (e) => {
    e.preventDefault();
    close();
  });
  opener.onclick = () => {
    if (dialog.open) {
      close();
      return;
    }
    const showDetail = rememberPlate();
    dialog.append(instrument);
    dialog.showModal();
    showDetail?.();
    opener.textContent = 'Esci dalla concentrazione';
    opener.setAttribute('aria-pressed', 'true');
    opener.focus({ preventScroll: true });
  };
  return () => {
    if (dialog.open) {
      close();
    }
  };
}
export function letture(rows, selected = '') {
  return rows
    .map(
      ([label, value, unit]) =>
        '<div' +
        (label === selected ? ' class="reading-target"' : '') +
        '><span>' +
        esc(label) +
        '</span><strong>' +
        esc(value) +
        ' <small>' +
        esc(unit) +
        '</small></strong></div>',
    )
    .join('');
}
