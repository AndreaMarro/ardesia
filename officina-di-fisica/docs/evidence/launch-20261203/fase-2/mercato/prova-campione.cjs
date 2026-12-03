// Eseguire con il percorso assoluto di officina-di-fisica come unico argomento.
const path = require('node:path');
const { chromium } = require(require.resolve('playwright', { paths: [path.resolve(process.argv[2])] }));
const assert = require('node:assert/strict');
(async () => {
  const url = 'https://www.unitestpro.it/simulazione-semestre-filtro-fisica';
  const browser = await chromium.launch();
  try {
    const context = await browser.newContext({ locale: 'it-IT', serviceWorkers: 'block' });
    const blockedMethods = new Set();
    await context.route('**/*', route => {
      const method = route.request().method();
      if (['GET', 'HEAD'].includes(method)) return route.continue();
      blockedMethods.add(method);
      return route.abort();
    });
    const page = await context.newPage();
    const res = await page.goto(url, {waitUntil:'domcontentloaded', timeout:25000});
    const rifiuta = page.getByRole('button', {name:'Rifiuta', exact:true});
    if (await rifiuta.isVisible()) await rifiuta.click();
    await page.getByRole('button', {name:'Inizia la simulazione'}).click();
    const main = page.locator('main');
    const question1 = await main.innerText();
    assert.match(question1, /Quesito 1 di 31/);
    assert.match(question1, /50:00|49:5\d/);
    assert.match(question1, /20 novembre 2025/);
    const countChoices = await page.getByRole('radio').count();
    await page.getByRole('button', {name:'Successivo', exact:true}).click();
    await main.getByText(/^Quesito 2 di 31/).waitFor();
    await page.getByRole('button', {name:'Precedente', exact:true}).click();
    await main.getByText(/^Quesito 1 di 31/).waitFor();
    console.log(JSON.stringify({osservatoUtc: new Date().toISOString(), fonte:url, browser: await browser.version(), ambiente:'contesto ospite effimero, metodi di rete consentiti GET/HEAD, cookie facoltativi rifiutati se proposti', statoHttp:res.status(), azioni:['Avvio dal pulsante pubblico','Successivo','Precedente'], osservazioni:{numeroQuesiti:31, tempoInizialeMinuti:50, quesitoInizialeConProvenienza:true, opzioniRadioEsposte:countChoices, navigazioneSecondoEritornoAlPrimo:true}, metodiBloccati:[...blockedMethods], limite:'Prima coppia di quesiti, senza consegna, account o pagamento. Nessuna verifica di tutto il corpus, qualità complessiva, voto, effetto o quote di mercato.'}, null, 2));
  } finally { await browser.close(); }
})().catch(err => {console.error(err.message); process.exitCode = 1;});
