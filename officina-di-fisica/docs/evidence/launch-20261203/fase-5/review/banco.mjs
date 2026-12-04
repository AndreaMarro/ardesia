import assert from 'node:assert/strict';
import { banco, route, settled } from './comune.mjs';

export const pubblico = 'Confronta le condizioni dei due blocchi e indica quale parte emerge.';
export const nomeRiservato = 'Promemoria privato del tutor';
export const notaRiservata = 'Usare il ritaglio viola solo se serve una seconda spiegazione.';
export function readingElement(page, id) {
  return page.locator('.reader .meta').filter({ hasText: id });
}
export async function findReading(page, base, id, act) {
  await act('Apri Cerca nel catalogo', () => route(page, base, 'percorsi/cerca'));
  const query = page.locator('form [name=q]');
  await query.waitFor();
  await act('Immetti ID nel catalogo', () => query.fill(id), { id });
  await act('Cerca', () => query.press('Enter'));
  const match = page.locator('[data-result="' + id + '"]');
  await match.waitFor();
  await act('Apri il risultato', () => match.press('Enter'), { id });
  await readingElement(page, id).waitFor();
  await settled(page);
}
export async function fromReader(page, act) {
  const labs = page.locator('.reader a[href^="#laboratori/"]');
  await labs.waitFor();
  await act('Simulazioni della lezione', () => labs.press('Enter'));
  const open = page.locator('a[href^="#banco/' + banco + '/"]').first();
  await open.waitFor();
  await act('Apri il banco di galleggiamento', () => open.press('Enter'));
  await page.getByRole('heading', { name: 'Condizioni di galleggiamento e immersione', exact: true })
    .waitFor();
}
export async function prediction(page, act) {
  await page.getByRole('heading', { name: 'Condizioni di galleggiamento e immersione', exact: true })
    .waitFor();
  await page.locator('[data-predict]').waitFor({ state: 'attached' });
  const radio = page.getByRole('radio', { name: 'Aumenta', exact: true });
  if (await radio.isVisible()) {
    await act('Previsione sul banco guidato', () => radio.check());
    await act('Confronta la previsione', () => page.locator('[data-predict] button').press('Enter'));
  }
  await page.locator('[data-readings]').waitFor();
}
export async function setDensity(page, n, act) {
  const drawer = page.locator('[data-controls]');
  const control = drawer.locator('input[name=x]');
  await control.waitFor({ state: 'attached' });
  if (!await control.isVisible()) {
    await act('Apri i parametri', () => drawer.locator('summary').press('Enter'));
  }
  const preset = page.locator('[data-compare]');
  if (n === 800 && await preset.isVisible()) await act('Seconda misura', () => preset.press('Enter'));
  let turns = 0;
  while (Number(await control.inputValue()) !== n && turns++ < 25) {
    const up = Number(await control.inputValue()) < n;
    await act(
      up ? 'Aumenta densità di un intervallo' : 'Riduci densità di un intervallo',
      () => control.press(up ? 'ArrowRight' : 'ArrowLeft'),
    );
  }
  assert.equal(Number(await control.inputValue()), n);
}
export async function representation(page, view, act) {
  const ctl = page.locator('[data-view="' + view + '"]');
  await ctl.waitFor();
  const before = await page.locator('[data-view][aria-pressed=true]').getAttribute('data-view');
  const enabled = await ctl.isEnabled();
  if (enabled) await act('Scegli ' + await ctl.innerText(), () => ctl.press('Enter'));
  const after = await page.locator('[data-view][aria-pressed=true]').getAttribute('data-view');
  return { prima: before, richiesta: view, disponibile: enabled, dopo: after };
}
export async function values(page) {
  const control = page.locator('[data-controls] input[name=x]');
  await control.waitFor({ state: 'attached' });
  await settled(page);
  const readout = await page.locator('[data-readings]').innerText();
  const match = readout.match(/Frazione immersa in equilibrio\s*(\d+(?:[,.]\d+)?)\s*%/i);
  assert.ok(match, readout);
  const rho = Number(await control.inputValue()), percent = Number(match[1].replace(',', '.'));
  assert.equal(percent, rho / 10);
  const view = await page.locator('[data-view][aria-pressed=true]').getAttribute('data-view');
  return {
    densitaKgM3: rho,
    percentualeImmersa: percent,
    lettureDelBanco: readout,
    vista: view,
    calcolatiDa450: { immersoCm3: 450 * percent / 100, emersoCm3: 450 - 450 * percent / 100 },
  };
}
export async function newCollection(page, name, note, act) {
  const form = page.locator('[data-new-collection]');
  await form.waitFor({ state: 'attached' });
  if (!await form.isVisible()) {
    await act(
      'Apri Nuova raccolta',
      () => page.getByText('Nuova raccolta', { exact: true }).press('Enter'),
    );
  }
  await act('Titolo della raccolta', () => form.locator('[name=title]').fill(name));
  await act('Istruzione del tutor', () => form.locator('[name=note]').fill(note));
  await act('Crea raccolta', () => form.locator('button').press('Enter'));
  await page.getByRole('heading', { name, exact: true }).waitFor();
  return new URL(page.url()).hash.split('/')[1];
}
