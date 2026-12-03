import { api, esc, link, date, state } from '/js/ui.js';
import { chiaveBozza } from '/js/recupero/bozza.js';

const deliveries = '/v1/resource-cases/deliveries';

// Keep only command identifiers and scoped digests in this tab's authenticated
// draft namespace. The copy of the instruction that counts lives in the Core.
function deliveryCommands(scope, collectionId, newId) {
  const key = chiaveBozza(scope, collectionId, 'comandi-consegna', 1, 'raccolta');
  let pending = {}, readable = true;
  try { pending = JSON.parse(sessionStorage.getItem(key)) || {}; } catch { readable = false; }
  const persist = () => {
    try {
      if (Object.keys(pending).length) sessionStorage.setItem(key, JSON.stringify(pending));
      else sessionStorage.removeItem(key);
      return readable;
    } catch { return false; }
  };
  const local = new Map();
  return {
    outstanding: Object.keys(pending).length > 0,
    async begin(command) {
      const body = JSON.stringify(command);
      let digest;
      try {
        const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(key + '/' + body));
        digest = Array.from(new Uint8Array(bytes), x => x.toString(16).padStart(2, '0')).join('');
      } catch {
        const prior = local.has(body);
        if (!prior) local.set(body, newId());
        return {id: local.get(body), reconcile: !prior, acknowledge: () => local.delete(body)};
      }
      const prior = Boolean(pending[digest]);
      pending[digest] ??= newId();
      const durable = persist();
      return {id: pending[digest], reconcile: !prior && !durable, acknowledge: () => { delete pending[digest]; persist(); }};
    },
  };
}

export function receivedList(received) {
  const items = received.map(entry => `<li>${link(entry.instruction, 'assegnazione/' + encodeURIComponent(entry.id))}<small>${date(entry.created)}</small></li>`);
  return `<section aria-labelledby="consegne-ricevute"><h2 id="consegne-ricevute">Consegne ricevute</h2>${items.length ? '<ul class="resource-saved-list">' + items.join('') + '</ul>' : '<p>Non hai ancora ricevuto una raccolta.</p>'}</section>`;
}

export function assignmentEditor(container, collection, sent, scope, newId) {
  const section = document.createElement('section');
  section.className = 'resource-collection-editor';
  section.innerHTML = `<h2>Assegna a uno studente</h2><p>Il destinatario con accesso al corso riceve l’istruzione e le condizioni dei casi. I nomi e le note del tuo quaderno restano privati.</p>
    <form class="resource-save" data-deliver><label>Email del destinatario<input type="email" name="recipient" required autocomplete="off"></label>
    <label>Istruzione per lo studente<textarea name="instruction" rows="2" maxlength="2000" required></textarea></label>
    <button class="solid">Assegna raccolta</button><p role="status" data-delivery-status></p></form><ul class="resource-saved-list" data-sent-deliveries></ul>`;
  container.prepend(section);
  const form = section.querySelector('form');
  const status = section.querySelector('[data-delivery-status]');
  const list = section.querySelector('[data-sent-deliveries]');
  const known = sent.filter(entry => entry.collectionId === collection().id);
  const headers = { 'X-Officina-Session': scope };
  function render() {
    list.innerHTML = known.map(entry => `<li><div><strong>${esc(entry.recipient)}</strong><p>${esc(entry.instruction)}</p><small>${date(entry.created)} · ${entry.revoked ? 'Revocata' : 'Consegnata'}</small></div>${entry.revoked ? '' : '<button type="button" data-revoke="' + esc(entry.id) + '">Revoca consegna</button>'}</li>`).join('');
  }
  render();
  list.onclick = async event => {
    const button = event.target.closest('[data-revoke]');
    if (!button) return;
    button.disabled = true;
    try {
      const updated = await api(deliveries + '/' + encodeURIComponent(button.dataset.revoke) + '/revoke', {}, headers);
      if (!section.isConnected) return;
      const index = known.findIndex(entry => entry.id === updated.id);
      if (index >= 0) known[index] = updated;
      render(); status.textContent = 'Consegna revocata.';
    } catch (error) { if (section.isConnected) status.textContent = error.message; }
    finally { button.disabled = false; }
  };
  const commands = deliveryCommands(scope, collection().id, newId);
  let newCopy;
  form.oninput = () => {
    if (newCopy) { newCopy = undefined; form.querySelector('button').textContent = 'Assegna raccolta'; }
  };
  if (commands.outstanding) status.textContent = 'Una conferma è rimasta in sospeso. Reinserisci la stessa consegna per verificarne la ricevuta.';
  form.onsubmit = async event => {
    event.preventDefault();
    const button = form.querySelector('button');
    button.disabled = true;
    const current = collection();
    const command = {revision: current.revision, recipient: form.elements.recipient.value.trim().toLowerCase(), instruction: form.elements.instruction.value.trim()};
    status.textContent = 'Consegna in corso…';
    try {
      const pending = await commands.begin(command);
      const intent = JSON.stringify(command);
      if (pending.reconcile && newCopy !== intent) {
        // The device can't remember this key across reloads. Read this tutor's
        // current receipts before interpreting the identical form as a new send.
        let fresh;
        try { fresh = await api(deliveries); }
        catch (error) { pending.acknowledge(); throw error; }
        if (!section.isConnected || state.draftSession !== scope) return;
        const existing = fresh.sent.find(entry => entry.collectionId === current.id && !entry.revoked &&
          entry.revision === command.revision && entry.recipient === command.recipient && entry.instruction === command.instruction);
        if (existing) {
          pending.acknowledge(); newCopy = intent;
          if (!known.some(entry => entry.id === existing.id)) known.unshift(existing);
          render();
          status.textContent = 'Questa consegna è già registrata nel Core. La ricevuta è in elenco. Per inviare una nuova copia usa il pulsante.';
          button.textContent = 'Assegna una nuova copia';
          return;
        }
      }
      const result = await api('/v1/resource-cases/collections/' + encodeURIComponent(current.id) + '/deliver', {...command, requestId: pending.id}, headers);
      if (!section.isConnected) return;
      if (!known.some(entry => entry.id === result.id)) known.unshift(result);
      render(); form.reset(); pending.acknowledge(); newCopy = undefined;
      status.textContent = 'Consegna registrata nel Core. Il destinatario può aprirla nelle proprie raccolte.';
      button.textContent = 'Assegna raccolta';
    } catch (error) {
      if (section.isConnected) { status.textContent = error.message; button.textContent = 'Riprova consegna'; }
    } finally { button.disabled = false; }
  };
}

export async function assignedPage(id, index, showCase, shell) {
  const route = location.hash;
  const result = await api(deliveries + '/' + encodeURIComponent(id));
  if (location.hash !== route) return;
  const root = document.querySelector('main');
  if (index !== undefined) {
    if (!/^(?:0|[1-9]\d*)$/.test(index) || !result.cases[Number(index)]?.case) throw Error('Caso non disponibile in questa consegna.');
    const item = result.cases[Number(index)];
    return showCase(item.case, {route: 'assegnazione/' + id, position: Number(index), instruction: result.instruction});
  }
  root.innerHTML = shell('Raccolta assegnata', result.instruction) + `<ol class="resource-collection-cases">${result.cases.map((item, i) =>
    `<li><h2>${esc(item.resource.title)} · caso ${i + 1}</h2><p class="meta">${esc(item.resource.id)} · v${esc(item.case.resource.version)}</p>${link('Apri il caso ' + (i + 1), 'assegnazione/' + encodeURIComponent(id) + '/' + i, true)}</li>`).join('')}</ol>${link('Le mie raccolte', 'raccolte')}`;
}
