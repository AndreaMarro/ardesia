// Controprova indipendente del percorso manuale precedente alla consegna parametrica.
import assert from 'node:assert/strict';
import path from 'node:path';
import { banco, lab, prefix, read, route, settled, timed } from './comune.mjs';
import {
  findReading,
  fromReader,
  newCollection,
  notaRiservata,
  prediction,
  pubblico,
  readingElement,
  representation,
  setDensity,
  values,
} from './banco.mjs';
const [pkg, out] = process.argv.slice(2);
const l = await lab(pkg, out);
try {
  for (const engine of (process.env.F5_MOTORI?.split(',') || ['chromium', 'webkit'])) {
    const browser = await l.pw[engine].launch(
      engine === 'chromium' ? { args: ['--enable-unsafe-swiftshader'] } : {},
    );
    const r = { motore: engine, versione: browser.version(), azioni: [], lacune: [] };
    l.report.profili.push(r);
    const act = timed(r.azioni);
    try {
      const tutor = await l.actor(browser, 'tutor'),
        target = await l.actor(browser, 'allievo'),
        noRight = await l.actor(browser, 'senzacorso', false);
      const t = tutor.p, s = target.p;
      r.creditiPrima = { tutor: await l.ledger(tutor), allievo: await l.ledger(target) };
      await act('Apri E007 v1', () => route(t, l.base, 'materiale/C2-E007/C2'));
      await readingElement(t, 'C2-E007').waitFor();
      const article = (await read(tutor.context, l.base, '/api/item/C2-E007')).body;
      assert.equal(article.version, 1);
      const paper = await t.locator('.reader').innerText();
      assert.ok(paper.includes('450 cm³'));
      await fromReader(t, act);
      await prediction(t, act);
      r.iniziale = await values(t);
      await setDensity(t, 800, act);
      r.primo = await values(t);
      await setDensity(t, 900, act);
      r.rappresentazione = await representation(t, 'diagram', act);
      r.variato = await values(t);
      await t.screenshot({ path: path.join(l.out, engine + '-tutor-900.png'), animations: 'disabled' });
      await act(
        'Apri l’osservazione personale del tutor',
        () => t.locator('[data-phase="4"]').press('Enter'),
      );
      const privateNote = t.locator('.bench-note');
      await privateNote.locator('textarea').fill(notaRiservata);
      const savedPrivate = t.waitForResponse((resp) =>
        new URL(resp.url()).pathname === '/api/observation' && resp.request().method() === 'POST'
      );
      await act(
        'Conserva il promemoria privato',
        () => privateNote.getByRole('button', { name: 'Salva nel quaderno' }).press('Enter'),
      );
      assert.equal((await savedPrivate).status(), 200);
      await findReading(t, l.base, 'C2-E008', act);
      r.imprevisto = { id: 'C2-E008', titolo: await t.locator('.reader h1').innerText() };
      await fromReader(t, act);
      await prediction(t, act);
      r.rientroTutor = await values(t);
      const spec = await read(tutor.context, l.base, prefix + '/spec/' + banco);
      r.contratto = { http: spec.http, esito: spec.body };
      await route(t, l.base, 'strumento/' + banco);
      await t.getByRole('heading', { name: 'Apri il tuo quaderno', exact: true }).waitFor();
      r.usoLibero = {
        titolo: await t.locator('main h1').innerText(),
        salvataggi: await t.locator('[data-save-case]').count(),
      };
      await route(t, l.base, 'risorse');
      await t.locator('[data-resource-search]').fill('galleggiamento');
      r.ricercaRisorse = await t.locator('[data-resource-count]').innerText();
      await act(
        'Apri le raccolte',
        () => t.getByRole('link', { name: 'Le mie raccolte', exact: true }).press('Enter'),
      );
      const lesson = 'Volumi e spinta · laboratorio';
      const instruction = pubblico +
        ' Apri C2-E007: 450 cm³, acqua 1000 kg/m³ e densità del blocco 900 kg/m³.';
      const collection = await newCollection(t, lesson, instruction, act);
      const options = await t.locator('[data-add-case] option').count();
      r.casiDisponibili = options - 1;
      const shareResponse = t.waitForResponse((resp) =>
        new URL(resp.url()).pathname.endsWith('/share') && resp.request().method() === 'POST'
      );
      await act(
        'Prova la condivisione della raccolta',
        () => t.locator('[data-share-collection]').press('Enter'),
      );
      const refused = await shareResponse;
      r.condivisione = { http: refused.status(), messaggio: (await refused.json()).error };
      assert.equal(r.condivisione.http, 400);
      await t.reload();
      await t.locator('[data-collection-edit] textarea').waitFor();
      const recalled = await t.locator('[data-collection-edit] textarea').inputValue();
      assert.equal(recalled, instruction);
      const beforeHandOff = await read(target.context, l.base, prefix + '/me');
      r.allievoRiceve = {
        istruzioneDalCore: JSON.stringify(beforeHandOff.body).includes(instruction),
        numeroCasi: beforeHandOff.body.totalCases,
        testoDettatoDalTutor: recalled,
        assegnazioniNative: (await read(target.context, l.base, prefix + '/deliveries')).http,
      };
      await act('Riapri a mano il materiale indicato', () => route(s, l.base, 'materiale/C2-E007/C2'));
      await readingElement(s, 'C2-E007').waitFor();
      await fromReader(s, act);
      await prediction(s, act);
      r.rientroAllievo = await values(s);
      await setDensity(s, 800, act);
      await setDensity(s, 900, act);
      await act('Apri Verifica e osservazione', () => s.locator('[data-phase="4"]').press('Enter'));
      const form = s.locator('.bench-note');
      const receipt = s.waitForResponse((resp) =>
        new URL(resp.url()).pathname === '/api/observation' && resp.request().method() === 'POST'
      );
      await act('Ricopia nel quaderno la consegna', () => form.locator('textarea').fill(instruction), {
        ricopiaturaTesto: 1,
      });
      await act(
        'Salva la nota dello studente',
        () => form.getByRole('button', { name: 'Salva nel quaderno' }).press('Enter'),
      );
      assert.equal((await receipt).status(), 200);
      const other = await l.relog(browser, target);
      const studio = await read(other.context, l.base, '/api/studio');
      r.secondaSessione = {
        stessoAllievo: true,
        chiaveRuotata: other.key !== target.key,
        notaRitrovata: JSON.stringify(studio.body.notes).includes(instruction),
      };
      await other.p.goto(l.base + '/#studio');
      await other.p.getByRole('heading').first().waitFor();
      await route(other.p, l.base, 'banco/' + banco + '/C2');
      await prediction(other.p, act);
      r.secondaSessione.banco = await values(other.p);
      r.confini = {
        letturaProprietaAltrui:
          (await read(target.context, l.base, prefix + '/collections/' + collection)).http,
        risorsaSenzaDiritto: (await read(noRight.context, l.base, '/api/item/' + banco)).http,
        titoliTutorInStudioDelDestinatario: JSON.stringify(studio.body.notes).includes(notaRiservata),
      };
      r.creditiDopo = { tutor: await l.ledger(tutor), allievo: await l.ledger(target) };
      for (const k of ['letture', 'attivita', 'padronanza', 'tentativi', 'diritti']) {
        for (const who of ['tutor', 'allievo']) {
          assert.deepEqual(r.creditiPrima[who][k], r.creditiDopo[who][k]);
        }
      }
      assert.equal(r.creditiDopo.allievo.osservazioni, 1);
      assert.deepEqual(r.primo.calcolatiDa450, { immersoCm3: 360, emersoCm3: 90 });
      assert.deepEqual(r.variato.calcolatiDa450, { immersoCm3: 405, emersoCm3: 45 });
      assert.equal(r.rientroTutor.densitaKgM3, 250);
      assert.equal(r.rientroAllievo.densitaKgM3, 250);
      assert.equal(r.secondaSessione.banco.densitaKgM3, 250);
      assert.equal(r.contratto.http, 404);
      assert.equal(r.casiDisponibili, 0);
      assert.equal(r.allievoRiceve.numeroCasi, 0);
      assert.ok(r.secondaSessione.notaRitrovata);
      assert.equal(r.confini.letturaProprietaAltrui, 404);
      assert.equal(r.confini.risorsaSenzaDiritto, 403);
      r.lacune = [
        'Il cambio di esempio e il secondo quaderno riaprono il banco a 250 kg/m³.',
        'La raccolta privata conserva l’istruzione, ma la condivisione di una raccolta senza casi riceve 400. La consegna viene ricopiata.',
        'Nel banco precedente i volumi del caso da 450 cm³ sono ricavati dalla percentuale esposta.',
        'Il Core precedente non offre una ricevuta di assegnazione a questo destinatario.',
      ];
      r.esito = 'BASE_RIPRODOTTA';
      console.log(engine, r.esito);
    } catch (e) {
      r.errore = e.message;
      throw e;
    } finally {
      await browser.close();
    }
  }
} finally {
  await l.close('lezione-base.json');
}
