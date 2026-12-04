// Controprova del comando di assegnazione sul Core autentico. Browser, sessioni e DB sono separati per replay.
import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { banco, lab, prefix, read, sha256 } from './comune.mjs';
import { nomeRiservato, notaRiservata, pubblico } from './banco.mjs';
const [pkg, out, stage = 'head'] = process.argv.slice(2);
const l = await lab(pkg, out);
l.report.fase = stage;
async function probe(engine, browser) {
  const r = { motore: engine, versione: browser.version() };
  l.report.profili.push(r);
  const tutor = await l.actor(browser, 'tutor'),
    student = await l.actor(browser, 'allievo'),
    stranger = await l.actor(browser, 'altro'),
    denied = await l.actor(browser, 'senzacorso', false);
  const send = (person, route, body) => read(person.context, l.base, prefix + route, body, person.key);
  const expect = async (promise, status = 200) => {
    const a = await promise;
    assert.equal(a.http, status, JSON.stringify(a.body).slice(0, 200));
    return a.body;
  };
  const specResult = await send(tutor, '/spec/' + banco);
  r.specHTTP = specResult.http;
  if (stage === 'base') {
    assert.equal(r.specHTTP, 404);
    r.inboxHTTP = (await send(student, '/deliveries')).http;
    assert.equal(r.inboxHTTP, 404);
    r.esito = 'FUNZIONE_ASSENTE';
    return;
  }
  const spec = await expect(Promise.resolve(specResult));
  assert.equal(spec.schema, 'cric.resource-case/1');
  assert.equal(spec.resource.id, banco);
  assert.match(spec.resource.sha256, /^[a-f0-9]{64}$/);
  assert.match(spec.model.sha256, /^[a-f0-9]{64}$/);
  assert.equal(spec.parameters.find((p) => p.key === 'x').unit, 'kg/m³');
  assert.equal(spec.parameters.find((p) => p.key === 'volume').unit, 'cm³');
  r.specifica = {
    edizione: spec.resource.version,
    risorsaSHA256: spec.resource.sha256,
    modello: spec.model,
    acqua: spec.medium,
    unita: spec.parameters.map((p) => [p.key, p.unit]),
    viste: spec.views,
  };
  const offGrid = await send(tutor, '/validate', {
    case: { ...spec.initialCase, parameters: { x: 800, volume: 451 } },
  });
  const staticTime = await send(tutor, '/validate', { case: { ...spec.initialCase, time: 1 } });
  assert.equal(offGrid.http, 400);
  assert.equal(staticTime.http, 400);
  r.condizioniNonRappresentabili = { volume451: offGrid.http, istante1S: staticTime.http };
  r.creditiPrima = {
    tutor: await l.ledger(tutor),
    allievo: await l.ledger(student),
    estraneo: await l.ledger(stranger),
    senzacorso: await l.ledger(denied),
  };
  const cases = [];
  for (const [density, view] of [[900, 'diagram'], [800, 'side']]) {
    const value = { ...spec.initialCase, parameters: { x: density, volume: 450 }, view };
    const entry = await expect(
      send(tutor, '/cases', {
        requestId: randomUUID(),
        title: nomeRiservato + ' ' + density,
        note: notaRiservata,
        case: value,
      }),
    );
    assert.deepEqual(entry.case, value);
    cases.push(entry);
  }
  const collection = await expect(
    send(tutor, '/collections', {
      requestId: randomUUID(),
      title: nomeRiservato + ' di raccolta',
      note: notaRiservata,
      caseIds: cases.map((c) => c.id),
    }),
  );
  const deliveries = '/collections/' + collection.id + '/deliver';
  const command = {
    requestId: randomUUID(),
    revision: collection.revision,
    recipient: student.email,
    instruction: pubblico,
  };
  const bad = { ...command, requestId: randomUUID(), recipient: denied.email };
  await expect(send(tutor, deliveries, bad), 403);
  const lonely = await expect(send(denied, '/deliveries'));
  assert.equal(lonely.received.length, 0);
  assert.equal((await read(denied.context, l.base, '/api/item/' + banco)).http, 403);
  const strangerOwner = await send(stranger, '/collections/' + collection.id);
  assert.equal(strangerOwner.http, 404);
  r.nessunDirittoCreato = {
    scrittura: 403,
    risorsaDopo: 403,
    postaRicevuta: 0,
    raccoltaPrivataEstranea: strangerOwner.http,
  };
  const page = tutor.p;
  await page.goto(l.base + '/#raccolte');
  await page.locator('[data-new-collection]').waitFor({ state: 'attached' });
  const committed = Promise.withResolvers(), release = Promise.withResolvers();
  const path = prefix + deliveries;
  await page.route('**' + path, async (route) => {
    if (route.request().method() !== 'POST') return route.continue();
    try {
      const response = await route.fetch();
      const bytes = await response.body();
      committed.resolve({
        http: response.status(),
        hash: sha256(bytes),
        length: bytes.length,
        data: await response.json(),
      });
      await release.promise;
      await route.abort('failed');
    } catch (e) {
      committed.reject(e);
    }
  }, { times: 1 });
  const attempt = page.evaluate(async ({ path, command, key }) => {
    try {
      const result = await fetch(path, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-Astra-Request': '1',
          'X-Officina-Session': key,
        },
        body: JSON.stringify(command),
      });
      return { ricevutaHTTP: result.status };
    } catch (e) {
      return { erroreBrowser: e.name };
    }
  }, { path, command, key: tutor.key });
  let first, pending;
  try {
    first = await committed.promise;
    assert.equal(first.http, 200);
    pending = await expect(send(student, '/deliveries'));
    assert.equal(pending.received.length, 1);
    assert.equal(pending.received[0].id, first.data.id);
  } finally {
    release.resolve();
  }
  const loss = await attempt;
  assert.ok(loss.erroreBrowser);
  const id = first.data.id;
  const rows = l.execute(
    'SELECT count(*) FROM resource_collection_deliveries WHERE owner=? AND request_id=?',
    tutor.uid,
    command.requestId,
  )[0][0];
  assert.equal(rows, 1);
  const again = await expect(send(tutor, deliveries, command));
  assert.deepEqual(again, first.data);
  const others = await Promise.all([send(tutor, deliveries, command), send(tutor, deliveries, command)]);
  assert.ok(others.every((x) => x.http === 200 && x.body.id === id));
  // Intentional change with the same id is a conflict. The old receipt stays intact.
  const different = await send(tutor, deliveries, {
    ...command,
    instruction: pubblico + ' Cambia la figura.',
  });
  assert.equal(different.http, 409);
  const list = await expect(send(student, '/deliveries'));
  assert.deepEqual(list.received, pending.received);
  r.confermaPersa = {
    httpOriginale: first.http,
    byteOriginali: first.length,
    sha256Originale: first.hash,
    requestHash: sha256(command.requestId),
    ricevutaHash: sha256(id),
    giaPresentePrimaDelloScarto: true,
    erroreBrowser: loss.erroreBrowser,
    ritornoIdentico: true,
    copieInDb: rows,
    reinviSimultanei: others.map((x) => x.http),
    comandoDifferente: different.http,
  };
  const reopened = await l.relog(browser, student);
  const readNew = (route, body) => send(reopened, route, body);
  const firstView = await expect(readNew('/deliveries/' + id));
  assert.deepEqual(firstView.cases.map((c) => c.case.parameters.x), [900, 800]);
  assert.deepEqual(firstView.cases.map((c) => c.case.view), ['diagram', 'side']);
  assert.ok(firstView.cases.every((c) => c.case.parameters.volume === 450));
  assert.equal(firstView.instruction, pubblico);
  const text = JSON.stringify(firstView);
  assert.ok(
    !text.includes(nomeRiservato) && !text.includes(notaRiservata) && !text.includes(tutor.email),
  );
  const otherOpen = await send(stranger, '/deliveries/' + id);
  assert.equal(otherOpen.http, 404);
  assert.ok(!JSON.stringify(otherOpen.body).includes(pubblico));
  const otherOwn = await send(student, '/cases/' + cases[0].id);
  assert.equal(otherOwn.http, 404);
  const wrongRole = await send(student, '/deliveries/' + id + '/revoke', {});
  assert.equal(wrongRole.http, 404);
  r.destinatario = {
    nuovoContesto: true,
    sessioneRuotata: reopened.key !== student.key,
    ricevute: (await expect(readNew('/deliveries'))).received.length,
    istruzioneCorretta: true,
    notaETitoliPrivatiAssenti: true,
    estraneoAncheConC2: otherOpen.http,
    casoPersonaleTutor: otherOwn.http,
    revocaNonProprietario: wrongRole.http,
    casi: firstView.cases.map((i) => ({
      edizione: i.case.resource.version,
      modello: i.case.model,
      parameters: i.case.parameters,
      view: i.case.view,
    })),
  };
  const edited = await expect(
    send(tutor, '/collections/' + collection.id, {
      revision: collection.revision,
      title: nomeRiservato + ' modificato',
      note: 'Nota aggiornata',
      caseIds: [cases[1].id],
    }),
  );
  const fixed = await expect(readNew('/deliveries/' + id));
  assert.deepEqual(fixed, firstView);
  const stale = await send(tutor, deliveries, { ...command, requestId: randomUUID() });
  assert.equal(stale.http, 409);
  r.revisioneCongelata = {
    inviata: collection.revision,
    attuale: edited.revision,
    casiLettiDopo: fixed.cases.length,
    nuovoComandoObsoleto: stale.http,
  };
  const live = l.execute('SELECT live FROM heads WHERE id=?', banco)[0][0];
  const newV = live + 100;
  l.execute(
    "INSERT INTO versions(id,v,payload,actor,stamp) SELECT id,?,json_set(payload,'$.version',CAST(? AS INTEGER)),'fixture-sintetica',stamp FROM versions WHERE id=? AND v=?",
    String(newV),
    String(newV),
    banco,
    String(live),
  );
  l.execute('UPDATE heads SET live=? WHERE id=?', String(newV), banco);
  try {
    const newSpec = await expect(readNew('/spec/' + banco));
    assert.equal(newSpec.resource.version, newV);
    const mismatch = await readNew('/deliveries/' + id);
    assert.equal(mismatch.http, 409);
    assert.ok(!JSON.stringify(mismatch.body).includes(pubblico));
    const none = await expect(readNew('/deliveries'));
    assert.equal(none.received.length, 0);
    r.edizione = {
      originaria: live,
      fixture: newV,
      apertura: mismatch.http,
      visibili: none.received.length,
      sostituzioneSilenziosa: false,
    };
  } finally {
    l.execute('UPDATE heads SET live=? WHERE id=?', String(live), banco);
    l.execute('DELETE FROM versions WHERE id=? AND v=?', banco, String(newV));
  }
  l.execute("DELETE FROM access WHERE user=? AND course='C2'", student.uid);
  try {
    const lost = await readNew('/deliveries/' + id);
    const none = await expect(readNew('/deliveries'));
    assert.equal(lost.http, 403);
    assert.equal(none.received.length, 0);
    assert.ok(!JSON.stringify(lost.body).includes(pubblico));
    r.dirittoRevocato = {
      apertura: lost.http,
      visibili: none.received.length,
      banco: (await read(reopened.context, l.base, '/api/item/' + banco)).http,
    };
    assert.equal(r.dirittoRevocato.banco, 403);
  } finally {
    l.execute("INSERT INTO access VALUES(?, 'C2', 'verifica')", student.uid);
  }
  const restored = await expect(readNew('/deliveries/' + id));
  assert.deepEqual(restored, firstView);
  const teacher2 = await l.relog(browser, tutor);
  const afterLogout = await expect(send(teacher2, deliveries, command));
  assert.deepEqual(afterLogout, first.data);
  const revoke = await expect(send(teacher2, '/deliveries/' + id + '/revoke', {}));
  assert.ok(revoke.revoked);
  const second = await expect(send(teacher2, '/deliveries/' + id + '/revoke', {}));
  assert.deepEqual(second, revoke);
  const retryAfter = await expect(send(teacher2, deliveries, command));
  assert.ok(retryAfter.revoked && retryAfter.id === id);
  const retired = await readNew('/deliveries/' + id);
  assert.equal(retired.http, 404);
  assert.equal((await expect(readNew('/deliveries'))).received.length, 0);
  r.ritiro = {
    revocaRipetuta: true,
    reinviataDopoRevoca: retryAfter.revoked,
    nuovaApertura: retired.http,
  };
  // Two independent authenticated contexts send the same brand-new command at once.
  const race = {
    requestId: randomUUID(),
    recipient: stranger.email,
    revision: edited.revision,
    instruction: 'Confronta il primo caso.',
  };
  const simultaneous = await Promise.all([
    send(tutor, deliveries, race),
    send(teacher2, deliveries, race),
  ]);
  assert.deepEqual(simultaneous.map((x) => x.http), [200, 200]);
  assert.deepEqual(simultaneous[0].body, simultaneous[1].body);
  const raceInbox = await expect(send(stranger, '/deliveries'));
  assert.equal(raceInbox.received.length, 1);
  const count = l.execute(
    'SELECT COUNT(*) FROM resource_collection_deliveries WHERE owner=? AND request_id=?',
    tutor.uid,
    race.requestId,
  )[0][0];
  assert.equal(count, 1);
  r.concorrenza = {
    primoInvioDaDueSessioni: simultaneous.map((x) => x.http),
    ricevutaIdentica: true,
    righe: count,
    ricevuteDestinatario: raceInbox.received.length,
  };
  r.creditiDopo = {
    tutor: await l.ledger(tutor),
    allievo: await l.ledger(student),
    estraneo: await l.ledger(stranger),
    senzacorso: await l.ledger(denied),
  };
  assert.deepEqual(r.creditiDopo, r.creditiPrima);
  r.esito = 'PASS';
  console.log(engine, r.esito);
}
try {
  for (const engine of (process.env.F5_MOTORI?.split(',') || ['chromium', 'webkit'])) {
    const browser = await l.pw[engine].launch();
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
  await l.close('ricevute-core.json');
}
