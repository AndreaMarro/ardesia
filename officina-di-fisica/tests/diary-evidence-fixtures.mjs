// Fault injection is confined to one diary entry; native observations remain distinct.
import assert from 'node:assert/strict';

export async function verifyDiaryPresentation(page, { base, payload, originRun, shell = '', minutes = '5' }) {
  assert.ok(['127.0.0.1', 'localhost'].includes(new URL(base).hostname), 'disposable loopback fixture only');
  const version = shell ? 'v3' : 'v1';
  const pattern = '**/api/' + version + '/courses/C1/error-diary?*';
  const native = payload.items.find(item => item.run === originRun);
  assert.equal(native?.assisted, false);
  assert.equal(native.observed.reviewedAt, null);
  const unknown = 'Aiuti nella risposta iniziale: informazione non disponibile.';
  const noHelp = 'Nessun aiuto registrato per la risposta iniziale.';
  const cases = [
    ['native false', () => {}, noHelp, /^Riprova dal /],
    ['assisted omitted', item => { delete item.assisted; }, unknown, /^Riprova dal /],
    ['assisted null', item => { item.assisted = null; }, unknown, /^Riprova dal /],
    ['reviewedAt omitted', item => { delete item.observed.reviewedAt; }, noHelp, /^Informazioni sul ripasso non disponibili\.$/],
    ['reviewedAt invalid', item => { item.observed.reviewedAt = 'invalid'; }, noHelp, /^Informazioni sul ripasso non disponibili\.$/],
    ['reviewedAt outside Date range', item => { item.observed.reviewedAt = 8640000000001; }, noHelp, /^Informazioni sul ripasso non disponibili\.$/],
    ['due omitted', item => { delete item.observed.due; }, noHelp, /^Data del prossimo ripasso non disponibile\.$/],
    ['due invalid', item => { item.observed.due = 'invalid'; }, noHelp, /^Data del prossimo ripasso non disponibile\.$/],
    ['at omitted', item => { delete item.at; }, noHelp, /^Riprova dal /],
    ['at invalid', item => { item.at = 'invalid'; }, noHelp, /^Riprova dal /],
    ['other observations invalid', item => {
      item.observed.transferAt = 'invalid'; item.observed.delayedAt = 8640000000001;
    }, noHelp, /^Riprova dal /],
    ['explicit review at zero', item => { item.observed.reviewedAt = 0; }, noHelp, /^Ripasso registrato il /],
  ];
  const observations = [], errors = [];
  const recordError = error => errors.push(error.message);
  page.on('pageerror', recordError);
  try {
    for (const [label, mutate, support, review] of cases) {
      const altered = structuredClone(payload);
      mutate(altered.items.find(item => item.run === originRun));
      let interceptions = 0;
      await page.route(pattern, route => {
        interceptions += 1;
        return route.fulfill({ status: 200, json: altered });
      });
      try {
        await page.goto(base + (shell || '/') + '?diary-evidence=' + observations.length + '#studio/diario/C1/1/' + minutes);
        await page.locator('#diary-total').waitFor();
        assert.equal(interceptions, 1, label + ': altered ' + version + ' response reached the actual consumer');
        assert.equal(await page.locator('.diary-entry').count(), payload.items.length, label + ': preserve other entries');
        const card = page.locator('.diary-entry[data-run="' + originRun + '"]');
        if (await card.getAttribute('open') === null) await card.locator(':scope > summary').click();
        await card.getByText('Tentativi e aiuti', { exact: true }).click();
        const text = await card.innerText();
        assert.ok(text.includes(support), label + ': accurate support state');
        assert.doesNotMatch(text, /Risposta iniziale autonoma|Invalid Date|Invalid time value/);
        if (support === unknown) assert.ok(!text.includes(noHelp));
        const reviewText = await card.locator('.diary-review').innerText();
        assert.match(reviewText, review, label);
        if (label.startsWith('at ')) assert.equal(await card.locator('.diary-date').innerText(), 'Data non disponibile');
        if (label === 'other observations invalid') {
          assert.ok(text.includes('Alcune date del percorso non sono disponibili.'));
          assert.doesNotMatch(text, /Risposta senza aiuti registrati su una famiglia diversa il |Un’ulteriore famiglia risolta senza aiuti registrati a distanza il /);
        }
        if (label === 'explicit review at zero') {
          assert.ok(text.includes('Ripasso con risposta corretta il '));
          assert.match(reviewText, /1970/);
        }
        observations.push({ case: label, responseAltered: label !== 'native false', shell: shell || 'legacy',
          endpointVersion: version, interceptions, passed: true, entriesVisible: payload.items.length, support, review: reviewText });
      } finally {
        await page.unroute(pattern);
      }
    }
    assert.deepEqual(errors, []);
  } finally {
    page.off('pageerror', recordError);
    await page.goto(base + (shell || '/') + '#studio/diario/C1/1/' + minutes);
    await page.locator('#diary-total').waitFor();
  }
  return observations;
}
