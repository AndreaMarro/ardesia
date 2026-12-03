// Lettura indipendente del prototipo locale. Non invia note né cambia il prodotto CRIC.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const http = require('node:http');
const crypto = require('node:crypto');
const appDirectory = path.resolve(process.argv[2]);
const protoDirectory = path.resolve(process.argv[3]);
const { chromium, webkit } = require(require.resolve('playwright', { paths: [appDirectory] }));
(async () => {
  const types = {'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.woff2':'font/woff2'};
  const server = http.createServer(async(req,res)=>{
    const name=new URL(req.url,'http://127.0.0.1').pathname;
    if (!/^\/(confronto\.(html|css|js)|tavole\/[\w.-]+)$/.test(name)) {res.writeHead(404).end();return;}
    try {const file=path.join(protoDirectory,name);res.writeHead(200,{'Content-Type':types[path.extname(file)]});res.end(await fs.readFile(file));} catch {res.writeHead(404).end();}
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const b1 = await chromium.launch();const b2 = await webkit.launch();
  try {
    const t = await b1.newPage({viewport:{width:390,height:844},locale:'it-IT'});
    await t.goto(`http://127.0.0.1:${server.address().port}/confronto.html?modo=passo`);
    const previous='Ipotesi sintetica sulla prova a 800';
    const firstShown=await t.locator('#bilancio').isVisible();assert.equal(firstShown,false);
    await t.locator('#previsione').fill(previous);await t.locator('#mostra').click();
    await t.getByRole('radio',{name:'900 kg/m³',exact:true}).check();
    const afterSwitch={risultatiVisibili:await t.locator('#bilancio').isVisible(), testoDellaPrevisionePrecedentePresente:await t.locator('#previsione').inputValue()===previous, controllo45:await t.locator('#formula2').innerText()};
    await t.locator('#promemoria').fill('TESTO SOLO DOCENTE');await t.locator('#condivisa').fill('Rileggi il livello del liquido');await t.locator('#prepara').click();
    const link=await t.locator('#riferimento').getAttribute('href');const download=t.waitForEvent('download');await t.locator('#copia').click();const file=await (await download).path();
    const s=await b2.newPage({viewport:{width:390,height:844},locale:'it-IT'});await s.goto(link);
    const beforeFile=await s.locator('#restituita').innerText();await s.locator('#ricevi').setInputFiles(file);await s.waitForFunction(()=>document.getElementById('restituita').textContent.includes('Rileggi il livello del liquido'));
    const afterFile=await s.locator('#restituita').innerText();assert.ok(!afterFile.includes('TESTO SOLO DOCENTE'));
    await s.reload();const afterReload={densita:await s.locator('[name=densita]:checked').inputValue(),notaSenzaNuovaImportazione:(await s.locator('#restituita').innerText()).includes('Rileggi il livello del liquido')};
    const price=await s.locator('#offerta').innerText();
    const source=await fs.readFile(path.join(protoDirectory,'confronto.js'));
    console.log(JSON.stringify({osservatoUtc:new Date().toISOString(),contesto:'prototipo Passo servito esclusivamente su loopback, Chromium e WebKit in finestre distinte, nessuna identità o consegna nel Core',sourceJsSHA256:crypto.createHash('sha256').update(source).digest('hex'),bilancioVisibilePrima:firstShown,dopoCambioDa800A900:afterSwitch,trasferimento:{notaArrivaConIlSoloLink:beforeFile.includes('Rileggi il livello del liquido'),notaArrivaConImportazioneFile:afterFile.includes('Rileggi il livello del liquido'),promemoriaPrivatoEscluso:!afterFile.includes('TESTO SOLO DOCENTE'),dopoRicarica:afterReload}, schedaOfferta:{importo39:price.includes('39 €'),seiPosti:price.includes('6 posti'),statoPropostaEsplicito:/ipotesi per valutazione interna/i.test(price),condizioniDaConfermare:/da confermare|attendono conferma/i.test(price),incassiSospesi:/incassi sospesi/i.test(price),data15DicembreEsposta:/15(?:,\s*17 e 22)? (dicembre|dic)/i.test(price)},limiti:'Una sola direzione e sequenza. Non misura comprensione, latenza percepita o prenotazione.'},null,2));
  } finally {await b1.close();await b2.close();await new Promise(resolve=>server.close(resolve));}
})().catch(err=>{console.error(err);process.exitCode=1;});
