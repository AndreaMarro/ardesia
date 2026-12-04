// Banco, raccolta e consegna dall'interfaccia autentica; nessuna iniezione di stato dell'applicazione.
import assert from 'node:assert/strict';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import { banco, lab, prefix, read, route, settled, sha256, timed } from './comune.mjs';
import {
  findReading,
  newCollection,
  nomeRiservato,
  notaRiservata,
  pubblico,
  readingElement,
  representation,
  setDensity,
  values,
} from './banco.mjs';
const [pkg, out, stage = 'head'] = process.argv.slice(2);
const l = await lab(pkg, out);
l.report.fase = stage;
async function waitBank(p) {
  await p.locator('.resource-toolbar').waitFor();
  await p.locator('[data-readings]').waitFor();
  await settled(p);
}
async function physical(p, x) {
  await waitBank(p);
  const v = await values(p);
  const volume = p.locator('[data-controls] input[name=volume]');
  v.volumeCm3 = Number(await volume.inputValue());
  assert.equal(v.volumeCm3, 450);
  assert.equal(v.densitaKgM3, x);
  const obs = v.lettureDelBanco;
  const rows = [['Volume immerso', v.calcolatiDa450.immersoCm3], [
    'Volume emerso',
    v.calcolatiDa450.emersoCm3,
  ], ['Densità dell’acqua', 1000]];
  for (const [label, n] of rows) {
    const re = new RegExp(
      label + '\\s*' + (n === 1000 ? '1[. .  ]?000' : n) + '(?:[.,]0+)?\\s*(?:cm³|kg/m³)',
      'i',
    );
    assert.ok(re.test(obs), label + ' ' + obs);
  }
  v.volumiNellaUIDelBanco = true;
  return v;
}
async function sheet(p, role) {
  const file = path.join(l.out, 'A4-' + role + '.pdf');
  await p.getByRole('button', { name: 'Stampa il caso in A4' }).waitFor();
  await p.pdf({ path: file, format: 'A4', printBackground: true, preferCSSPageSize: true });
  const text = execFileSync('pdftotext', ['-layout', file, '-'], { encoding: 'utf8' });
  const normalized = text.replace(/\s+/g, ' ');
  const info = execFileSync('pdfinfo', [file], { encoding: 'utf8' });
  const dims = info.match(/Page size:\s+([0-9.]+) x ([0-9.]+) pts/);
  assert.ok(dims);
  const size = dims.slice(1).map(Number);
  assert.ok(Math.abs(size[0] - 595) < 2 && Math.abs(size[1] - 842) < 2);
  const passages = ['SIM-C2-L004-03', '450 cm³', '405 cm³', '45 cm³', 'Tavola 2D', 'Appunti'];
  for (const token of passages) assert.ok(normalized.includes(token), token + ' nel PDF ' + file);
  assert.ok(!normalized.includes(nomeRiservato) && !normalized.includes(notaRiservata));
  assert.equal(normalized.includes(pubblico), role === 'destinatario');
  return {
    file: path.basename(file),
    sha256: sha256(await readFile(file)),
    dimensioniPt: size,
    pagine: Number(info.match(/^Pages:\s*(\d+)/m)[1]),
    quantita: passages,
    istruzione: normalized.includes(pubblico),
    promemoriaPrivatoPresente: normalized.includes(notaRiservata),
    testoSelezionabile: true,
  };
}
async function save(p, x, act) {
  const form = p.locator('form[data-save-case]');
  await form.waitFor({ state: 'attached' });
  if (!await form.isVisible()) {
    await act(
      'Apri Salva nel quaderno',
      () => p.locator('details:has(form[data-save-case]) > summary').press('Enter'),
    );
  }
  await act('Nome personale del caso', () => form.locator('[name=title]').fill(nomeRiservato + ' ' + x));
  await act('Nota privata del tutor', () => form.locator('[name=note]').fill(notaRiservata));
  const posted = p.waitForResponse((resp) =>
    new URL(resp.url()).pathname === prefix + '/cases' && resp.request().method() === 'POST'
  );
  await act('Salva le condizioni dalla scena', () => form.locator('button').press('Enter'));
  const response = await posted;
  assert.equal(response.status(), 200);
  const receipt = await response.json();
  assert.equal(receipt.case.parameters.x, x);
  assert.equal(receipt.case.parameters.volume, 450);
  await form.locator('a[href^="#caso/"]').waitFor();
  return receipt;
}
async function probe(engine, browser) {
  const r = { motore: engine, versione: browser.version(), azioni: [] };
  l.report.profili.push(r);
  const act = timed(r.azioni);
  const tutor = await l.actor(browser, 'tutor-ui'),
    receiver = await l.actor(browser, 'allievo-ui'),
    foreign = await l.actor(browser, 'altro-ui');
  const t = tutor.p, s = receiver.p;
  r.creditiPrima = { tutor: await l.ledger(tutor), allievo: await l.ledger(receiver) };
  await act('Apri la lettura E007 assegnata', () => route(t, l.base, 'materiale/C2-E007/C2'));
  await readingElement(t, 'C2-E007').waitFor();
  const explicit = t.getByRole('link', { name: 'Apri il banco di galleggiamento', exact: true });
  await explicit.waitFor();
  await act('Passa dalla spiegazione al banco', () => explicit.press('Enter'));
  await waitBank(t);
  await setDensity(t, 800, act);
  r.primo = await physical(t, 800);
  const first = await save(t, 800, act);
  await setDensity(t, 900, act);
  r.cambioRappresentazione = await representation(t, 'diagram', act);
  r.variato = await physical(t, 900);
  const changed = await save(t, 900, act);
  assert.notEqual(first.id, changed.id);
  await t.screenshot({ path: path.join(l.out, engine + '-tutor-900.png'), animations: 'disabled' });
  await findReading(t, l.base, 'C2-E008', act);
  r.imprevisto = { id: 'C2-E008', titolo: await t.locator('.reader h1').innerText() };
  await act('Apri le raccolte del tutor', () => route(t, l.base, 'raccolte'));
  const search = t.locator('[data-saved-search]');
  await search.waitFor();
  await act(
    'Cerca il nome del caso senza trascrivere parametri',
    () => search.fill(nomeRiservato + ' 900'),
  );
  const index = r.azioni.length;
  const found = t.locator('[data-saved-results]').getByRole('link', {
    name: nomeRiservato + ' 900',
    exact: true,
  });
  await act('Richiama il caso trovato', () => found.press('Enter'));
  r.tastiDopoRicerca = r.azioni.length - index;
  assert.ok(r.tastiDopoRicerca <= 2);
  r.rientroTutor = await physical(t, 900);
  assert.equal(r.rientroTutor.vista, r.variato.vista);
  assert.ok((await t.locator('.resource-saved-title').innerText()).includes(notaRiservata));
  if (engine === 'chromium') r.cartaTutor = await sheet(t, 'tutor');
  const volumeControl = t.locator('[data-controls] input[name=volume]');
  if (!await volumeControl.isVisible()) await t.locator('[data-controls] summary').press('Enter');
  await volumeControl.press('ArrowRight');
  assert.equal(Number(await volumeControl.inputValue()), 500);
  const extra = await t.locator('[data-readings]').innerText();
  assert.match(extra, /Volume immerso\s*450\s*cm³/i);
  assert.match(extra, /Volume emerso\s*50\s*cm³/i);
  r.volumeDiControllo = { volumeCm3: 500, densitaKgM3: 900, letture: extra };
  await volumeControl.press('ArrowLeft');
  await physical(t, 900);
  await act(
    'Apri Le mie raccolte dal banco',
    () => t.getByRole('link', { name: 'Le mie raccolte', exact: true }).press('Enter'),
  );
  const coll = await newCollection(t, nomeRiservato + ' del gruppo', notaRiservata, act);
  for (const c of [changed, first]) {
    await act('Scegli un caso già nel quaderno', () => t.locator('[data-add-case]').selectOption(c.id));
    await act('Aggiungi alla raccolta', () => t.locator('[data-add-button]').press('Enter'));
  }
  await act(
    'Salva la raccolta',
    () => t.getByRole('button', { name: 'Salva raccolta', exact: true }).press('Enter'),
  );
  await t.getByText('Raccolta salvata.', { exact: true }).waitFor();
  const form = t.locator('[data-deliver]'), submit = form.locator('button');
  await form.waitFor();
  await act('Indica il destinatario', () => form.locator('[name=recipient]').fill(receiver.email));
  await act(
    'Scrivi la sola istruzione condivisa',
    () => form.locator('[name=instruction]').fill(pubblico),
  );
  const url = prefix + '/collections/' + coll + '/deliver';
  const commit = Promise.withResolvers(), release = Promise.withResolvers();
  const commands = [];
  t.on('request', (req) => {
    if (new URL(req.url()).pathname === url && req.method() === 'POST') {
      commands.push(req.postDataJSON());
    }
  });
  await t.route('**' + url, async (intercepted) => {
    try {
      const real = await intercepted.fetch();
      const bytes = await real.body();
      commit.resolve({
        http: real.status(),
        hash: sha256(bytes),
        length: bytes.length,
        data: await real.json(),
      });
      await release.promise;
      await intercepted.abort('failed');
    } catch (e) {
      commit.reject(e);
    }
  }, { times: 1 });
  await act('Assegna raccolta dalla UI', () => submit.press('Enter'));
  let original;
  try {
    original = await commit.promise;
    assert.equal(original.http, 200);
    assert.ok(await submit.isDisabled());
    const present = await read(receiver.context, l.base, prefix + '/deliveries');
    assert.equal(present.http, 200);
    assert.deepEqual(present.body.received.map((x) => x.id), [original.data.id]);
  } finally {
    release.resolve();
  }
  const retry = t.getByRole('button', { name: 'Riprova consegna', exact: true });
  await retry.waitFor();
  const again = t.waitForResponse((resp) =>
    new URL(resp.url()).pathname === url && resp.request().method() === 'POST'
  );
  await act('Riprova la stessa consegna dalla UI', () => retry.press('Enter'));
  const ack = await again;
  assert.equal(ack.status(), 200);
  assert.deepEqual(await ack.json(), original.data);
  const status = t.locator('[data-delivery-status]');
  await status.getByText(/registrata|consegnata/i).waitFor();
  assert.equal(commands.length, 2);
  assert.deepEqual(commands[0], commands[1]);
  const list = t.locator('[data-sent-deliveries] > li');
  assert.equal(await list.count(), 1);
  r.ricevuta = {
    dueAttivazioni: commands.length,
    chiaveInvariata: true,
    primaDellaPerdita: original.http,
    primoCorpoSHA256: original.hash,
    byte: original.length,
    secondaRispostaHTTP: ack.status(),
    secondoCorpoSHA256: sha256(await ack.body()),
    istruzione: commands[0].instruction,
    requestHash: sha256(commands[0].requestId),
    ricevutaHash: sha256(original.data.id),
    annuncio: await status.innerText(),
  };
  assert.equal(r.ricevuta.primoCorpoSHA256, r.ricevuta.secondoCorpoSHA256);
  await act('Ricarica la raccolta del tutor', () => t.reload());
  await t.locator('[data-revoke]').waitFor();
  assert.equal(await list.count(), 1);
  const newTutor = await l.relog(browser, tutor);
  await newTutor.p.goto(l.base + '/#raccolta/' + coll);
  await newTutor.p.locator('[data-revoke]').waitFor();
  r.ricevuta.secondaSessioneTutor = {
    numero: await newTutor.p.locator('[data-sent-deliveries] > li').count(),
    istruzione: (await newTutor.p.locator('[data-sent-deliveries]').innerText()).includes(pubblico),
  };
  const receive = async (p) => {
    await route(p, l.base, 'raccolte');
    const item = p.getByRole('link', { name: pubblico, exact: true });
    await item.waitFor();
    await act('Apri l’istruzione ricevuta', () => item.press('Enter'));
    await p.getByRole('heading', { name: 'Raccolta assegnata', exact: true }).waitFor();
  };
  await receive(s);
  r.datiVisibili = {
    numeroCasi: await s.locator('.resource-collection-cases li').count(),
    istruzione: (await s.locator('main').innerText()).includes(pubblico),
    privati: false,
  };
  for (const marker of [nomeRiservato, notaRiservata, tutor.email]) {
    assert.ok(!(await s.locator('main').innerText()).includes(marker));
  }
  await act(
    'Apri il caso 1 nel banco ricevente',
    () => s.getByRole('link', { name: 'Apri il caso 1', exact: true }).press('Enter'),
  );
  r.rientroDestinatario = await physical(s, 900);
  assert.equal(r.rientroDestinatario.vista, r.variato.vista);
  if (engine === 'chromium') r.cartaCondivisa = await sheet(s, 'destinatario');
  const assigned = s.url();
  await s.screenshot({
    path: path.join(l.out, engine + '-destinatario-900.png'),
    animations: 'disabled',
  });
  await act('Ricarica il riferimento nel banco', () => s.reload());
  r.dopoReload = await physical(s, 900);
  const back = s.getByRole('link', { name: 'Torna alla raccolta', exact: true });
  await act('Torna alla raccolta assegnata', () => back.press('Enter'));
  await act(
    'Recupera il caso precedente',
    () => s.getByRole('link', { name: 'Apri il caso 2', exact: true }).press('Enter'),
  );
  r.precedente = await physical(s, 800);
  assert.equal(r.precedente.vista, r.primo.vista);
  const fresh = await l.relog(browser, receiver);
  await receive(fresh.p);
  await act(
    'Nuova login, caso 1',
    () => fresh.p.getByRole('link', { name: 'Apri il caso 1', exact: true }).press('Enter'),
  );
  r.nuovaLogin = await physical(fresh.p, 900);
  await foreign.p.goto(assigned);
  await foreign.p.waitForFunction(() =>
    !document.querySelector('main')?.hasAttribute('aria-busy') && document.querySelector('main h1') &&
    !document.querySelector('main .resource-toolbar')
  );
  const foreignText = await foreign.p.locator('main').innerText();
  assert.ok(![nomeRiservato, notaRiservata, pubblico].some((str) => foreignText.includes(str)));
  r.altroConC2 = {
    bancoMontato: await foreign.p.locator('.resource-toolbar').count(),
    titolo: await foreign.p.locator('main h1').innerText(),
  };
  const revoked = t.waitForResponse((resp) =>
    new URL(resp.url()).pathname.endsWith('/revoke') && resp.request().method() === 'POST'
  );
  await act('Il tutor revoca dalla UI', () => t.locator('[data-revoke]').press('Enter'));
  assert.equal((await revoked).status(), 200);
  const denied = fresh.p.waitForResponse((resp) =>
    new URL(resp.url()).pathname === prefix + '/deliveries/' + original.data.id &&
    resp.request().method() === 'GET'
  );
  await act('Riapertura dopo la revoca', () => fresh.p.reload());
  assert.equal((await denied).status(), 404);
  await settled(fresh.p);
  assert.equal(await fresh.p.locator('.resource-toolbar').count(), 0);
  assert.ok(!(await fresh.p.locator('main').innerText()).includes(pubblico));
  r.ritiro = { http: 404, quesitoMontato: false, titolo: await fresh.p.locator('main h1').innerText() };
  r.ricopiatureParametriDestinatario = 0;
  r.creditiDopo = { tutor: await l.ledger(tutor), allievo: await l.ledger(receiver) };
  assert.deepEqual(r.creditiPrima, r.creditiDopo);
  r.esito = 'PASS';
  console.log(engine, r.esito);
}
try {
  for (const engine of (process.env.F5_MOTORI?.split(',') || ['chromium', 'webkit'])) {
    const browser = await l.pw[engine].launch(
      engine === 'chromium' ? { args: ['--enable-unsafe-swiftshader'] } : {},
    );
    try {
      await probe(engine, browser);
    } catch (e) {
      l.report.profili.at(-1).errore = e.message;
      throw e;
    } finally {
      await browser.close();
    }
  }
} finally {
  await l.close('lezione-e-ricevuta.json');
}
