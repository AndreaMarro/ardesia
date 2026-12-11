import assert from 'node:assert/strict';

// The original private curriculum assertions are preserved verbatim from
// browser-pubblicazione.mjs at f7629793f417707272de58e77a8653552690fcda.
export async function publishedPrivateJourney({context,page,base,capture,PNG,requireGL,flat,errors}) {
  const searchResponse = await context.request.get(base+'/api/v1/catalog/search?q=lente');
  assert.equal(searchResponse.status(),200);
  assert.ok((await searchResponse.json()).items.some(entry => entry.course === 'C5'));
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
  await panel.getByRole('button',{name:'Rivedi questi 7 s sulla pista'}).click();
  const bank = panel.locator('[data-banco]');
  const clock = bank.getByLabel('Istante sulla pista (s)',{exact:true});
  const canvas = bank.locator('canvas');
  if (requireGL) await canvas.waitFor({state:'visible'});
  const states = [];
  let turningFrame;
  for (let t=1; t<=11; t++) {
    await clock.press('ArrowRight');
    if ([4,9,10,11].includes(t)) states.push(await bank.locator('[data-lettura]').innerText());
    if (t === 4 && requireGL) turningFrame = PNG.sync.read(await canvas.screenshot());
  }
  assert.deepEqual(states,['A 4 s · posizione +12 m · distanza percorsa 12 m','A 9 s · posizione +2 m · distanza percorsa 22 m',
    'A 10 s · posizione 0 m · distanza percorsa 24 m','A 11 s · posizione −2 m · distanza percorsa 26 m']);
  const render = await bank.locator('canvas:visible').count() ? 'WebGL2' : 'tavola 2D';
  let changedPixels;
  if (requireGL) {
    assert.equal(render,'WebGL2');
    const finishFrame = PNG.sync.read(await canvas.screenshot());
    assert.deepEqual([finishFrame.width,finishFrame.height],[turningFrame.width,turningFrame.height]);
    let count = 0;
    for (let i=0; i<finishFrame.data.length; i+=4)
      if (Math.abs(finishFrame.data[i]-turningFrame.data[i])+Math.abs(finishFrame.data[i+1]-turningFrame.data[i+1])+Math.abs(finishFrame.data[i+2]-turningFrame.data[i+2])>50) count++;
    changedPixels = count / (finishFrame.width*finishFrame.height);
    assert.ok(changedPixels>0.001,'Il carrello deve muoversi anche nel fotogramma WebGL.');
  }
  if (flat) {assert.equal(render,'tavola 2D'); await bank.locator('[data-pista-piana] svg').waitFor();}
  await capture('pista');
  await page.goto(base+'/#laboratori');
  const search = page.getByRole('searchbox',{name:'Cerca un argomento'});
  await search.fill('lente');
  const link = page.locator('a[href^="#banco/SIM-C5-L10-02/"]');
  await link.press('Enter');
  await page.locator('[name=prediction]').first().check();
  await page.locator('[data-predict] button').press('Enter');
  await page.locator('[data-guide]').waitFor();
  assert.ok((await page.locator('[data-readings]').innerText()).length>0);
  await capture('lente');
  await page.getByRole('link',{name:'Torna all’attività'}).press('Enter');
  assert.equal(await search.inputValue(),'lente');
  await page.waitForFunction(() => document.activeElement?.getAttribute('href')?.startsWith('#banco/SIM-C5-L10-02/'));
  assert.deepEqual(errors,[]);
  return {render,changedPixels,states,keyboardFocus:true,restoredAnswer:true};
}
