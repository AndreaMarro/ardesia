import { primiPassi } from './primopasso.js';
import { esc, link } from './ui.js';

export function isFirstExample(parts) {
  return parts.length === 2 && parts[1] === 'prova' && Object.hasOwn(primiPassi, parts[0]);
}

// Everything lives in this view. Leaving it discards both attempts.
export function firstExample(main, id, courseTitle) {
  const activity = primiPassi[id];
  const retry = activity.retry;
  const correct = activity.choices.find(option => option.ok);
  main.innerHTML = `<div class="student-page student-working-page">
    <article class="student-demo first-example" data-first-example="${esc(id)}">
    <p class="student-kicker">${esc(id)} · ${esc(courseTitle)}</p>
    <h1>${esc(activity.title)}</h1>
    <p class="student-note">Esercizio pubblico. Puoi riprovare liberamente. Le risposte non vengono salvate.</p>
    <form data-step-choice autocomplete="off">
      <fieldset aria-describedby="step-question">
        <legend>1 · Scegli una risposta</legend>
        <p class="student-lead" id="step-question">${esc(activity.prompt)}</p>
        <div class="step-choices">${activity.choices.map((option,index) =>
          `<label class="choice"><input type="radio" name="choice" value="${index}" required><span>${esc(option.text)}</span></label>`
        ).join('')}</div>
      </fieldset>
      <div class="actions"><button class="solid" type="submit">Verifica la risposta</button></div>
    </form>
    <div data-step-feedback></div>
    <div class="actions student-divider">
      ${link('Torna a ' + id, 'microcorsi/' + id)}${link('Scegli un altro corso', 'microcorsi')}
    </div>
    </article></div>`;

  const first = main.querySelector('[data-step-choice]');
  const feedback = main.querySelector('[data-step-feedback]');
  first.onchange = () => { feedback.replaceChildren(); feedback.removeAttribute('data-result'); };
  first.onsubmit = event => {
    event.preventDefault();
    const chosen = first.querySelector('input:checked');
    if (!chosen) return;
    const option = activity.choices[chosen.value];
    feedback.dataset.result = option.ok ? 'correct' : 'review';
    feedback.innerHTML = `<section class="student-answer">
      <h2 tabindex="-1" aria-describedby="step-why">${option.ok ? 'Risposta corretta' : 'Rivedi il passaggio'}</h2>
      <p id="step-why">${esc(option.why)}</p>
      <h3>Come si arriva a ${esc(correct.text)}</h3>
      ${activity.explanation.map(text => `<p>${esc(text)}</p>`).join('')}
      <p class="step-check"><strong>Controllo</strong> · ${esc(activity.check)}</p>
    </section>
    <section class="student-divider">
      <h2>2 · Ora cambia i dati</h2>
      <p id="step-next">${esc(retry.prompt)}</p>
      <form data-step-retry autocomplete="off" novalidate>
        <label for="step-number">Risultato in ${esc(retry.unit)}</label>
        <div class="step-input">
          <input id="step-number" type="text" data-step-number inputmode="decimal" autocomplete="off"
            maxlength="20" required aria-describedby="step-next step-format" spellcheck="false">
          <span aria-hidden="true">${esc(retry.unit)}</span>
          <button type="button" data-step-sign aria-label="Cambia il segno del risultato">± Segno</button>
        </div>
        <p class="student-note" id="step-format">Scrivi solo il numero. Puoi cambiare il segno con il pulsante ±.</p>
        <div class="actions"><button type="submit" class="solid">Controlla il risultato</button></div>
        <div role="status" aria-atomic="true" data-step-result></div>
        <div class="actions"><button type="button" data-step-reset>Ricomincia l’esercizio</button></div>
      </form>
    </section>`;
    const form = feedback.querySelector('[data-step-retry]');
    const input = form.querySelector('[data-step-number]');
    const outcome = form.querySelector('[data-step-result]');
    const clear = () => {
      input.removeAttribute('aria-invalid');
      outcome.replaceChildren();
      outcome.removeAttribute('data-result');
    };
    input.oninput = clear;
    form.querySelector('[data-step-sign]').onclick = () => {
      const value = input.value.trim();
      input.value = /^[-−]/.test(value) ? value.slice(1) : '-' + value.replace(/^\+/, '');
      clear();
      input.focus();
      input.setSelectionRange(input.value.length, input.value.length);
    };
    form.onsubmit = submission => {
      submission.preventDefault();
      const raw = input.value.trim().replace(/^−/, '-').replace(',', '.');
      if (!/^[+-]?(?:\d+(?:\.\d+)?|\.\d+)$/.test(raw)) {
        input.setAttribute('aria-invalid', 'true');
        outcome.dataset.result = 'invalid';
        outcome.textContent = 'Inserisci un numero senza unità. Puoi usare la virgola o il punto per i decimali.';
        input.focus();
        return;
      }
      input.removeAttribute('aria-invalid');
      const success = Number(raw) === retry.answer;
      outcome.dataset.result = success ? 'correct' : 'review';
      outcome.innerHTML = `<p><strong>${success ? 'Risultato corretto.' : 'Controlla il calcolo e riprova.'}</strong> ${esc(retry.solution)}</p>`;
    };
    form.querySelector('[data-step-reset]').onclick = () => {
      first.reset();
      first.onchange();
      first.querySelector('input').focus();
    };
    feedback.querySelector('h2').focus();
  };
}
