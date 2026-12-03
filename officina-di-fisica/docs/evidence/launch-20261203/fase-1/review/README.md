# Dal problema sul galleggiamento al banco pertinente

Nell’esempio C2-E007 lo studente cerca il volume emerso di un blocco. Sul canone di partenza il lettore gli proponeva «La quarta potenza», il laboratorio sulla legge di Poiseuille. La selezione prendeva il primo laboratorio di tutto il corso C2. Sul codice corretto lo studente apre le tre simulazioni della lezione di Archimede e può scegliere «Condizioni di galleggiamento e immersione». Il laboratorio di Poiseuille resta disponibile sull’esempio dei capillari C2-E015. [Prima della correzione](prima-E007.png) · [Dopo la correzione](dopo-E007.png)

## Confronto indipendente

Il controllo ha usato archivi SQLite nuovi, un ospite e un «Quaderno di prova» per revisione. Nel catalogo di prova è stato aggiunto un solo record sintetico, un esempio C6 collegato a C2-L004. Il validatore editoriale ordinario accetta questo collegamento. Il dato aggiuntivo serve a esercitare il riuso previsto dal contratto. Nessuna pubblicazione editoriale ha fatto parte della prova.

| Revisione verificata | C2-E007 in C2 e C6 | Esempio C6 collegato a C2-L004 | Poiseuille in C2-E015 aperto da C6 |
|---|---|---|---|
| [Base ac3084e0](https://github.com/AndreaMarro/ardesia/commit/ac3084e015fea78e346527952bf7ecad6b064c0a) | Propone «La quarta potenza» | Manca il collegamento alle simulazioni | Presente |
| [Prima correzione 19f9647f](https://github.com/AndreaMarro/ardesia/commit/19f9647f7c661eca84be2b191bcae198b7abe5a6) | Propone le simulazioni di C2-L004 | Il filtro aggiuntivo sul corso principale dell’esempio esclude tutte e tre le simulazioni | Presente |
| [Correzione del riuso b4cb4293](https://github.com/AndreaMarro/ardesia/commit/b4cb4293a0529e8d12a1ccfd0a45f3ce69d07649) | Propone le simulazioni di C2-L004 | Raggiunge il banco SIM-C2-L004-03 conservando C6 nel collegamento al catalogo | Presente |
| [Head riesaminata 81d1d455](https://github.com/AndreaMarro/ardesia/commit/81d1d4557ba7fb9c30341843858a8d6eea17ed4a) | Propone le stesse tre simulazioni con il nuovo compositore | Raggiunge lo stesso banco sui due ingressi ufficiali | Presente |

Sono stati aperti i due ingressi ufficiali, `/` per CRIC composto e `/index.html` per Fisica sullo stesso server. Entrambi leggono il record e la proiezione del corso dal Core. Il campo `skill` identifica la stessa lezione anche quando l’esempio appartiene a un altro corso. La prova ha confrontato le tre fonti che descrivono gli esperimenti, ossia il record della lezione, il riepilogo del corso C6 e l’indice delle simulazioni. I conteggi per ognuna delle 56 lezioni concordano e comprendono 181 esperimenti.

Su tutte le revisioni l’ospite è riuscito a leggere C2-E001 e la prima simulazione di C2-L001. Il Core ha risposto 403 per C2-E007 e SIM-C2-L004-03 all’ospite. Nell’archivio del quaderno sintetico, letture registrate, tentativi, run e attività di laboratorio sono rimasti a zero durante la navigazione. Il riscontro riguarda la pertinenza dei collegamenti, l’accesso e la continuità del percorso nelle revisioni indicate. [Ricevuta per revisione, ingresso e ruolo](verifica.json)

Le due fotografie di pagina provengono dal lettore composto nella stessa rotta, a 1280 × 1000 pixel CSS e densità 1. L’immagine comprende l’intera pagina dopo la decodifica della figura e il caricamento dei caratteri. La ricevuta contiene dimensioni dell’immagine, impronte, versione browser e orari UTC.

## Conclusione della review per la PR 375

La revisione tecnica di `81d1d455` conferma la correzione in entrambi gli ingressi. I quaranta controlli del lettore sulle quattro revisioni distinguono il difetto iniziale, il caso di riuso perso dalla prima correzione e il comportamento finale. Su Bernoulli C2-L006 aperto da C6 il collegamento porta a `#laboratori/C6/C2-L006`. Il rientro dalla spiegazione riapre la stessa risposta C2-Q053 v1 nella stessa attività C6. Il runner ordinario conclude dieci controlli, inclusi rientro dal banco, indice e focus, cambio sessione, revoca ed esame sigillato. In questa esecuzione Chromium ha esercitato il gestore di ripristino con un evento sintetico. La cache di navigazione del browser non è stata osservata direttamente. [Runner della head](https://github.com/AndreaMarro/ardesia/blob/81d1d4557ba7fb9c30341843858a8d6eea17ed4a/officina-di-fisica/tests/browser-recovery-return.mjs#L211) · [Ricevuta del rientro C6](rientro-c6.json)

Sulla revisione `b4cb4293` la CI del prodotto cercava ancora un collegamento generico `#lab/…/C6` nel testo di Bernoulli. Il controllo finale richiede sia la destinazione precisa della lezione sia l’assenza di LAB-C2, che appartiene a Poiseuille. Gli assert di ritorno al quesito e al suo passaggio restano esercitati. La CI del corpus aveva anche segnalato un’impronta scientifica sconosciuta. Su `81d1d455` i tree `static/`, `content/` ed `editorial/` hanno gli stessi ID Git della base `ac3084e0`. La correzione passa dal [compositore condiviso](https://github.com/AndreaMarro/ardesia/blob/81d1d4557ba7fb9c30341843858a8d6eea17ed4a/officina-di-fisica/multidiscipline/frontend.py#L33). [Fallimento iniziale di prodotto](https://github.com/AndreaMarro/ardesia/actions/runs/47099110184) · [Fallimento iniziale del corpus](https://github.com/AndreaMarro/ardesia/actions/runs/47099110192)

Gli SHA-256 dei moduli HTTP `/js/app.js` e `/multidiscipline/js/app.js` coincidono rispettivamente con quelli verificati su `b4cb4293` e con i file prodotti localmente da `tools/pubblica_statici.py`. Il compositore rifiuta tutti gli otto casi in cui una delle due ancore è assente o duplicata, su entrambi gli ingressi. Nel primo confronto sulla head finale il titolo del banco del caso sintetico non era visibile entro 12 secondi durante l’esecuzione contemporanea del runner C6. La causa del timeout resta indeterminata. Con lo stesso limite il replay isolato è riuscito in tutti i casi. Dal clic iniziale sul collegamento del caso C6 alla comparsa del titolo sono trascorsi 554 ms su `/` e 584 ms su `/index.html`. Il riscontro riguarda questa esecuzione locale. [Controlli e tempi per ingresso](verifica.json)

## Osservazione editoriale per la fase 3

Aprire l’esempio C2-E007 e confrontare il rettangolo del blocco con lo svolgimento. Il disegno comune a C2-L004 e C2-E007 colloca il blocco fra le ordinate 72 e 166 e il pelo libero dell’acqua a 106. Nella sezione disegnata la frazione di altezza immersa è 60/94, circa 0,64. Lo svolgimento del caso numerico dà correttamente 360/450, ossia 0,80. La didascalia descrive le due parti senza indicare che le proporzioni sono schematiche. Uno studente che volesse verificare la propria stima direttamente sulla figura otterrebbe un risultato diverso. [Figura nel canone](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/static/figures/C2-spinta.svg) · [Lettore osservato](dopo-E007.png)

La review didattica di F3 può scegliere tra esplicitare la natura qualitativa nella didascalia e proporre un disegno in scala specifico per E007. La prova attesa è una lettura univoca dell’80% nel problema e del 90% nella variante, preservando la funzione della figura generica in L004. Una variazione editoriale passa dalla revisione dell’edizione.

## Rientro da C1 a C6 durante il salvataggio del ritmo di lettura

Sul merge del prodotto il primo `collaudo` ha fallito in `tests/browser.mjs`, riga 68. Il test chiude i passaggi con «Mostra tutto» su C1-E018 in C1 e apre immediatamente lo stesso esempio da C6. Ha letto tre blocchi e ne attendeva sette. Il job rilanciato senza cambiare la SHA né l’asserzione ha superato la stessa sequenza. [Primo tentativo](https://github.com/AndreaMarro/ardesia/actions/runs/47109587668/job/144264437291) · [Ripetizione del job](https://github.com/AndreaMarro/ardesia/actions/runs/47109587668/job/144270463558)

Il revisore ha ripetuto il percorso su `ac3084e0` e sul merge `3d16757c`. Trattenendo la risposta alla modifica della preferenza, il Core aveva già registrato `continuous`. Il pannello di destinazione si identificava come C6, esponeva il ritmo `steps` e mostrava i primi tre blocchi. Ricevuta la conferma, il medesimo pannello è passato a sette blocchi. Con la preferenza intenzionale `steps` il nuovo contesto autenticato ha mostrato i tre blocchi attesi. L’intervallo può rendere transitoria la prima lettura del pannello e far fallire il test. Il lavoro salvato è stato ritrovato. [Ricevuta e durate nelle condizioni riprodotte](ritmo/ricevuta.json) · [Runner della controprova](ritmo/ripeti.mjs)

**Astra e revisore UX, fase 4.** Definire ciò che lo studente deve vedere durante un cambio di corso mentre la propria preferenza è in salvataggio. Provare cambio immediato, ricevuta trattenuta e poi consegnata, preferenza intenzionale nei due versi e nuovo login. Rileggere la preferenza nel Core e il contenuto del pannello corrente. Il test originale resta un riferimento per la prima lettura del DOM.

## Riproduzione

Preparare quattro checkout puliti alle revisioni della tabella. Sul checkout finale installare le dipendenze del package con `npm ci` e il Chromium per la sua versione di Playwright. Il secondo parametro è il package finale del compositore. Il quarto e il quinto sono le due revisioni intermedie. Usare directory nuove per i risultati. Il primo runner avvia i server su loopback, verifica ancore, accessi e moduli serviti e rimuove gli archivi di prova. Il secondo comando richiama il test ordinario della head finale. Il suo `report.json` è conservato qui con il nome `rientro-c6.json`. [Runner della review](ripeti.mjs)

```sh
PYTHON=python3.12 node ripeti.mjs /percorso/base/officina-di-fisica /percorso/finale/officina-di-fisica /percorso/risultati /percorso/prima-correzione/officina-di-fisica /percorso/riuso/officina-di-fisica
ASTRA_RECOVERY_RESULTS=/percorso/risultati-rientro node /percorso/finale/officina-di-fisica/tests/browser-recovery-return.mjs
```
