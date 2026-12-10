import { api, esc, state, link } from './ui.js';

const providers = { notebook:'NotebookLM', alpha_test:'Alpha Test', testbusters:'Testbusters', personal_material:'Materiale personale' };
const outcomes = { incorrect:'Non mi è riuscito', uncertain:'Ho un dubbio', correct:'Mi è riuscito' };
const localMinute = () => new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0,16);
const requestId = () => globalThis.crypto?.randomUUID?.() || 'report-' + Date.now().toString(36) + Math.random().toString(36).slice(2);

function card(report, skills) {
  const skill = skills.find(s => s.id === report.skill);
  const title = skill?.title || report.skill;
  const bookPage = report.provider === 'personal_material' && report.note?.match(/^Manuale CRIC · p\. \d+ \[([a-z0-9]{2,12})\]/)?.[1];
  const assistance = report.aided === null ? 'Non ricordo' : report.aided ? 'Sì' : 'No';
  return `<article class="student-diary-entry" data-external-report="${esc(report.eventId)}">
    <span class="student-kicker">Segnalazione personale · non verificata</span><h3>${esc(title)}</h3>
    <p>${esc(providers[report.provider])} · Esito dichiarato: ${esc(outcomes[report.outcome])}</p>
    <p class="student-note">Aiuti dichiarati: ${assistance} · ${esc(new Date(report.occurredAt).toLocaleString('it-IT'))}</p>
    ${report.originalResponse ? `<p><strong>La tua risposta:</strong></p><pre class="external-report-text">${esc(report.originalResponse)}</pre>` : ''}
    ${report.note ? `<p><strong>La tua annotazione:</strong></p><p class="external-report-text">${esc(report.note)}</p>` : ''}
    <p class="student-note">Questa segnalazione non attesta correttezza, autonomia o padronanza dell’argomento.</p>
    <div class="actions">${bookPage ? `<a class="button" href="/manuale.html#${bookPage}">Riapri la pagina del manuale</a>` : ''}${skill ? link('Riprendi l’argomento', 'materiale/' + report.skill) : ''}
      ${report.sourceUrl?.startsWith('https://') ? `<a class="button" href="${esc(report.sourceUrl)}" target="_blank" rel="noopener noreferrer">Apri la fonte</a>` : ''}
      <button type="button" data-withdraw-report="${esc(report.eventId)}">Ritira la segnalazione</button></div></article>`;
}

/** A voluntary declaration is displayed separately from the native error diary. */
export async function mountExternalReports(node, pageId = '') {
  if (!state.user || !node) return;
  const session = state.draftSession;
  const courses = state.courses.filter(c => c.owned);
  node.innerHTML = `<h2>Studio anche con altri strumenti</h2>
    <p>Puoi annotare un dubbio o un’attività svolta altrove. È una tua dichiarazione: non diventa una risposta verificata o una prova di preparazione nel quaderno.</p>
    ${courses.length ? `<label class="field">Percorso<select data-external-course>${courses.map(c => `<option value="${esc(c.id)}">${esc(c.id)} · ${esc(c.title)}</option>`).join('')}</select></label>
    <div data-external-content></div>` : '<p>Apri un percorso per collegare una segnalazione a un argomento.</p>'}`;
  if (!courses.length) return;
  const select = node.querySelector('[data-external-course]');
  const content = node.querySelector('[data-external-content]');
  let generation = 0;
  let bookPage;
  if (pageId) {
    try {
      const response = await fetch('/manuale/indice.json');
      if (response.ok) bookPage = (await response.json()).find(p => p.id === pageId);
    } catch { /* The ordinary form remains available when the index cannot load. */ }
    if (!node.isConnected || state.draftSession !== session) return;
    if (bookPage) {
      const target = bookPage.chapter === 'base' ? 'C1' : bookPage.chapter;
      if (courses.some(course => course.id === target)) select.value = target;
      else {
        node.insertAdjacentHTML('afterbegin','<p role="status">Il tuo accesso non comprende il microcorso di questa pagina.</p>');
        bookPage = null;
      }
    }
  }

  async function load(pageNumber = 1, message = '') {
    const mine = ++generation;
    const course = select.value;
    const path = '/v1/courses/' + encodeURIComponent(course) + '/external-reports';
    content.innerHTML = '<p role="status">Apro le tue segnalazioni…</p>';
    let data;
    try { data = await api(path + '?page=' + pageNumber); }
    catch (error) {
      if (mine === generation && node.isConnected) content.innerHTML = `<p role="alert">${esc(error.message)}</p>`;
      return;
    }
    if (mine !== generation || !node.isConnected) return;
    content.innerHTML = `<p role="status" data-report-status>${esc(message)}</p>
      <details class="external-report-form"><summary>Aggiungi una segnalazione volontaria</summary>
      <form data-external-form data-request-id="${esc(requestId())}">
        <p>Scrivi soltanto la tua risposta e una tua annotazione. Non incollare domande, immagini o soluzioni delle banche del fornitore.</p>
        <label class="field">Strumento<select name="provider">${Object.entries(providers).map(([id,title]) => `<option value="${id}">${title}</option>`).join('')}</select></label>
        <label class="field">Argomento<select name="skill" required>${data.skills.map(s => `<option value="${esc(s.id)}">${esc(s.title)}</option>`).join('')}</select></label>
        <label class="field">Quando hai svolto l’attività<input type="datetime-local" name="occurredAt" required value="${localMinute()}" max="${localMinute()}"></label>
        <label class="field">Come è andata, secondo te<select name="outcome"><option value="uncertain">Ho un dubbio</option><option value="incorrect">Non mi è riuscito</option><option value="correct">Mi è riuscito</option></select></label>
        <label class="field">Hai usato aiuti?<select name="aided"><option value="unknown">Non ricordo</option><option value="yes">Sì</option><option value="no">No</option></select></label>
        <label class="field">Collegamento alla fonte, facoltativo<input type="url" name="sourceUrl" maxlength="2048" placeholder="https://…"></label>
        <p class="student-note">Il collegamento deve appartenere allo strumento scelto. Eventuali parametri e frammenti vengono rimossi. Non leggiamo automaticamente la fonte.</p>
        <label class="field">La tua risposta, facoltativa<textarea name="originalResponse" rows="2" maxlength="600"></textarea></label>
        <label class="field">Annotazione personale, facoltativa<textarea name="note" rows="3" maxlength="600"></textarea></label>
        <label class="choice"><input type="checkbox" name="confirmed" required><span>Scelgo di conservare questa segnalazione personale nel mio quaderno.</span></label>
        <div class="actions"><button class="solid" type="submit"${data.skills.length ? '' : ' disabled'}>Salva la segnalazione</button></div>
      </form></details>
      <div class="external-report-list">${data.items.map(r => card(r, data.skills)).join('') || '<p>Non ci sono segnalazioni attive per questo percorso.</p>'}</div>
      <p class="student-note">${data.total} segnalazioni attive · pagina ${data.page}</p>
      <div class="actions">${pageNumber > 1 ? '<button type="button" data-reports-page="' + (pageNumber - 1) + '">Precedenti</button>' : ''}
      ${pageNumber * data.pageSize < data.total ? '<button type="button" data-reports-page="' + (pageNumber + 1) + '">Successive</button>' : ''}
      <button type="button" data-refresh-reports>Rileggi le segnalazioni</button></div>`;
    const form = content.querySelector('[data-external-form]');
    const status = content.querySelector('[data-report-status]');
    form.elements.provider.onchange = () => {
      const personal = form.elements.provider.value === 'personal_material';
      form.elements.sourceUrl.disabled = personal;
      if (personal) form.elements.sourceUrl.value = '';
    };
    if (bookPage) {
      content.querySelector('details').open = true;
      form.elements.provider.value = 'personal_material';
      form.elements.provider.onchange();
      form.elements.note.value = `Manuale CRIC · p. ${bookPage.page} [${bookPage.id}] · ${bookPage.title}
`;
      form.elements.skill.insertBefore(new Option('Scegli l’argomento', '', true, true), form.elements.skill.firstChild);
      form.elements.skill.value = '';
      form.elements.skill.focus();
      bookPage = null;
    }
    form.onsubmit = async event => {
      event.preventDefault();
      const submit = event.submitter;
      if (submit.disabled) return;
      submit.disabled = true;
      status.textContent = 'Salvo la tua segnalazione…';
      const values = new FormData(form);
      const payload = { schemaVersion:1, reportId:form.dataset.requestId, provider:values.get('provider'),
        course, skill:values.get('skill'), occurredAt:new Date(values.get('occurredAt')).toISOString(),
        outcome:values.get('outcome'), aided:values.get('aided') === 'unknown' ? null : values.get('aided') === 'yes',
        sourceUrl:values.get('sourceUrl') || null, originalResponse:values.get('originalResponse'),
        note:values.get('note'), confirmed:values.get('confirmed') === 'on' };
      try {
        const saved = await api(path, payload, { 'X-Officina-Session': session });
        if (mine === generation && node.isConnected)
          await load(1, saved.report.status === 'withdrawn' ? 'Questa segnalazione era già stata ritirata e non è stata riattivata.' : 'Segnalazione salvata come tua dichiarazione, senza attribuire esiti di apprendimento.');
      } catch (error) { if (mine === generation && node.isConnected) status.textContent = error.message; }
      finally { if (submit.isConnected) submit.disabled = false; }
    };
    for (const button of content.querySelectorAll('[data-withdraw-report]')) button.onclick = async () => {
      if (button.disabled) return;
      button.disabled = true;
      try {
        await api(path + '/' + button.dataset.withdrawReport.slice('external:'.length) + '/withdraw', {}, { 'X-Officina-Session':session });
        if (mine === generation && node.isConnected) await load(1, 'Segnalazione ritirata. La risposta e l’annotazione sono state rimosse da questo registro.');
      } catch (error) { if (mine === generation && node.isConnected) status.textContent = error.message; }
      finally { if (button.isConnected) button.disabled = false; }
    };
    for (const button of content.querySelectorAll('[data-reports-page]')) button.onclick = () => load(Number(button.dataset.reportsPage));
    content.querySelector('[data-refresh-reports]').onclick = () => load(pageNumber);
  }
  select.onchange = () => load();
  await load();
}
