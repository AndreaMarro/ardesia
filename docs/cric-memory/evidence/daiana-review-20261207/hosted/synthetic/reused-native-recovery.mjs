// Extracted unchanged path logic from tests/browser-pubblicazione.mjs.
import assert from 'node:assert/strict';
export async function nativeRecovery({page, base, capture}) {
  await page.goto(base+'/#corso/C1');
  const priorities = page.getByRole('link',{name:'Vai agli esercizi prioritari'});
  await priorities.waitFor();
  await capture('corso');
  await priorities.click();
  await page.getByRole('link',{name:'Aree di segno opposto'}).click();
  await page.locator('#single').click();
  await page.locator('#response [name=value]').fill('-2');
  await page.getByRole('button',{name:'Verifica risposta',exact:true}).click();
  await page.getByRole('button',{name:'Prova il ritorno di 7 s'}).press('Enter');
  const panel = page.locator('.campo-recupero');
  const field = panel.getByLabel('Spostamento finale (m)',{exact:true});
  await field.fill('+2'); await field.press('Enter');
  const feedback = panel.locator('#campo-riscontro');
  await feedback.getByText(/Modulo corretto, segno errato/).first().waitFor();
  await page.reload();
  await page.waitForFunction(() => document.activeElement?.id === 'campo-riscontro');
  assert.equal(await field.inputValue(),'+2');
  await capture('ripresa');

return {restoredAnswer: true, expectedFeedback: 'Modulo corretto, segno errato'};
}
