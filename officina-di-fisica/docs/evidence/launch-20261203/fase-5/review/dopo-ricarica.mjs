// Controllo distinto: dopo un ACK realmente perso, il tutor ricarica prima di ritentare dalla propria UI.
import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { banco, lab, prefix, read, settled, sha256 } from './comune.mjs';
const [pkg, out, stage = 'head', device] = process.argv.slice(2);
const l = await lab(pkg, out);
l.report.fase = stage;
const deniedStorage = device === '--storage-negato';
const deniedDigest = device === '--digest-negato';
const needsCoreReconciliation = deniedStorage || deniedDigest;
async function probe(engine, browser, reload = true) {
  const tutor = await l.actor(browser, 'tutor-ricarica'),
    student = await l.actor(browser, 'allievo-ricarica');
  const send = (person, route, body) => read(person.context, l.base, prefix + route, body, person.key);
  const need = async (p) => {
    const ans = await p;
    assert.equal(ans.http, 200);
    return ans.body;
  };
  const spec = await need(send(tutor, '/spec/' + banco));
  const doc = await need(
    send(tutor, '/cases', {
      requestId: randomUUID(),
      title: 'Condizioni del confronto',
      case: spec.initialCase,
    }),
  );
  const coll = await need(
    send(tutor, '/collections', {
      requestId: randomUUID(),
      title: 'Due volumi',
      note: 'Nota per il tutor',
      caseIds: [doc.id],
    }),
  );
  const p = tutor.p;
  if (deniedStorage) {
    await p.addInitScript(() => {
      const original = Storage.prototype.setItem;
      Storage.prototype.setItem = function (key, value) {
        if (this === sessionStorage) {
          window.__f5ScrittureNegate = (window.__f5ScrittureNegate || 0) + 1;
          throw new DOMException(
            'Session storage non scrivibile nel dispositivo sintetico',
            'QuotaExceededError',
          );
        }
        return original.call(this, key, value);
      };
    });
  }
  if (deniedDigest) {
    await p.addInitScript(() => {
      SubtleCrypto.prototype.digest = function () {
        window.__f5DigestNegati = (window.__f5DigestNegati || 0) + 1;
        return Promise.reject(
          new DOMException('Digest indisponibile nel dispositivo sintetico', 'NotSupportedError'),
        );
      };
    });
  }
  await p.goto(l.base + '/#raccolta/' + coll.id);
  const f = p.locator('[data-deliver]'), submit = f.locator('button');
  await f.waitFor();
  const instruction = 'Indica la parte che rimane fuori dall’acqua.';
  const target = p.getByLabel('Email del destinatario');
  const detail = p.getByLabel('Istruzione per lo studente');
  await target.fill(student.email);
  await detail.fill(instruction);
  const endpoint = prefix + '/collections/' + coll.id + '/deliver';
  const commands = [];
  p.on('request', (req) => {
    if (new URL(req.url()).pathname === endpoint && req.method() === 'POST') {
      commands.push(req.postDataJSON());
    }
  });
  const committed = Promise.withResolvers(), release = Promise.withResolvers();
  await p.route('**' + endpoint, async (intercepted) => {
    try {
      const real = await intercepted.fetch();
      committed.resolve({
        http: real.status(),
        body: await real.json(),
        sha256: sha256(await real.body()),
      });
      await release.promise;
      await intercepted.abort('failed');
    } catch (e) {
      committed.reject(e);
    }
  }, { times: 1 });
  await submit.press('Enter');
  let first, pending;
  try {
    first = await committed.promise;
    assert.equal(first.http, 200);
    pending = await need(send(student, '/deliveries'));
    assert.deepEqual(pending.received.map((x) => x.id), [first.body.id]);
  } finally {
    release.resolve();
  }
  await p.getByRole('button', { name: 'Riprova consegna', exact: true }).waitFor();
  const deviceState = await p.evaluate(({ email, instruction }) => {
    const entries = Object.entries(sessionStorage);
    const text = JSON.stringify(entries);
    return {
      scrittureNegate: window.__f5ScrittureNegate || 0,
      digestNegati: window.__f5DigestNegati || 0,
      emailInChiaro: text.includes(email),
      istruzioneInChiaro: text.includes(instruction),
    };
  }, { email: student.email, instruction });
  assert.equal(deviceState.emailInChiaro, false);
  assert.equal(deviceState.istruzioneInChiaro, false);
  if (deniedStorage) assert.ok(deviceState.scrittureNegate > 0);
  if (deniedDigest) assert.ok(deviceState.digestNegati > 0);
  if (reload) {
    await p.reload();
    await f.waitFor();
    await settled(p);
  }
  const deliveryRows = p.locator('[data-sent-deliveries] > li');
  assert.equal(await deliveryRows.count(), reload ? 1 : 0);
  const row = reload ? await deliveryRows.first().innerText() : '';
  const before = {
    destinatarioInForm: (await target.inputValue()) === student.email,
    istruzioneInForm: (await detail.inputValue()) === instruction,
    primaRicevutaVisibile: row.includes(instruction) && row.includes(student.email),
    pulsante: await submit.innerText(),
    annuncio: await p.locator('[data-delivery-status]').innerText(),
  };
  await target.fill(student.email);
  await detail.fill(instruction);
  const response = p.waitForResponse(
    (resp) => new URL(resp.url()).pathname === endpoint && resp.request().method() === 'POST',
    { timeout: 3500 },
  ).catch(() => null);
  await submit.press('Enter');
  const next = await response;
  if (next) assert.equal(next.status(), 200);
  const actual = await need(send(student, '/deliveries'));
  const count = l.execute(
    'SELECT count(*) FROM resource_collection_deliveries WHERE owner=? AND recipient=? AND collection_id=?',
    tutor.uid,
    student.uid,
    coll.id,
  )[0][0];
  const record = {
    motore: engine,
    versione: browser.version(),
    dispositivoConScritturaSessione: !deniedStorage,
    digestDisponibile: !deniedDigest,
    ricaricaPrimaDelSecondoSubmit: reload,
    ...deviceState,
    primaRispostaCore: 200,
    primaSHA256: first.sha256,
    giaArrivataPrimaDelloScarto: true,
    dopoLaRicarica: before,
    submitUgualeDopoRicarica: next ? next.status() : null,
    requestHash: commands.map((req) => sha256(req.requestId)),
    postAlRitentativo: commands.length - 1,
    stessaChiave: commands.length < 2 ? null : commands[0].requestId === commands[1].requestId,
    conteggioCore: count,
    consegneVisibili: actual.received.length,
    unica: count === 1 && actual.received.length === 1,
  };
  if (record.unica && !['osserva', 'sviluppo'].includes(stage)) {
    const newCopy = p.getByRole('button', { name: 'Assegna una nuova copia', exact: true });
    if (next) {
      await p.getByText('Consegna registrata nel Core.', { exact: false }).waitFor();
      await target.fill(student.email);
      await detail.fill(instruction);
    }
    if (needsCoreReconciliation) {
      if (!(await newCopy.isVisible())) await submit.press('Enter');
      await newCopy.waitFor();
      record.annuncioRiconciliazione = await p.locator('[data-delivery-status]').innerText();
      assert.match(record.annuncioRiconciliazione, /già registrata nel Core/);
      assert.equal((await need(send(student, '/deliveries'))).received.length, 1);
    }
    const newIntent = needsCoreReconciliation ? newCopy : submit;
    record.gestoDiInvioVolontario = await newIntent.innerText();
    const newAck = p.waitForResponse((resp) =>
      new URL(resp.url()).pathname === endpoint && resp.request().method() === 'POST'
    );
    await newIntent.press('Enter');
    const intentional = await newAck;
    assert.equal(intentional.status(), 200);
    const explicitReceipt = await intentional.json();
    assert.notEqual(first.body.id, explicitReceipt.id);
    assert.notEqual(commands[0].requestId, commands.at(-1).requestId);
    const both = await need(send(student, '/deliveries'));
    assert.equal(both.received.length, 2);
    record.intentoNuovo = {
      nuovaChiave: true,
      dueRicevute: both.received.length,
      nuovoRiferimento: true,
    };
  }
  l.report.profili.push(record);
  console.log(engine, count, before.primaRicevutaVisibile, record.stessaChiave);
}
try {
  for (const engine of (process.env.F5_MOTORI?.split(',') || ['chromium', 'webkit'])) {
    const browser = await l.pw[engine].launch();
    try {
      if (needsCoreReconciliation) await probe(engine, browser, false);
      await probe(engine, browser);
    } finally {
      await browser.close();
    }
  }
} finally {
  await l.close(
    deniedStorage ? 'limite-storage.json' : deniedDigest ? 'limite-digest.json' : 'dopo-ricarica.json',
  );
}
if (!['osserva', 'sviluppo'].includes(stage)) {
  assert.ok(l.report.profili.every((x) => x.unica && x.intentoNuovo?.dueRicevute === 2));
}
