# Collaudo locale della vetrina · 11 dicembre 2026

**Esito:** correzione del focus dello sfogliatore verificata. I 15 controlli eseguiti su ciascuno dei quattro viewport passano: 60/60. Le due prove aggiuntive senza JavaScript passano. Le schermate reali dei quattro viewport sono state osservate; non sono immagini generate o ritoccate.

## Versione, tempi e autorizzazione

Il primo test usa la candidata `e847732ee5e87dfd5f3c134f9fe3a8bd0b1ac3dd`. Il secondo usa gli stessi 39 file con un solo cambiamento: `assets/anteprima.js`, SHA256 `676e1da56b2e42b52effed6888e38c3f65f201889f0f3730a78c50232796ca0c`. Il [manifest](../manifest.json) elenca tutte le impronte; la [ricevuta di assemblaggio](build-receipt.json) conferma la ricostruzione dal builder versionato. I contenuti HTML, CSS, immagini e PDF sono identici tra i due test.

Il collaudo corretto è stato eseguito l’11 dicembre 2026 dalle **00:40:26 alle 00:41:04 CET**; il controllo senza JavaScript dalle **00:45:34 alle 00:45:37 CET**. I JSON conservano gli orari UTC originali e dichiarano `Europe/Rome`. Il coordinatore ha trasmesso il consenso esplicito dell’utente: «Sì, esegui il collaudo locale isolato».

Runtime: Playwright 1.60.0, Chrome for Testing 148.0.7778.96, browser nuovo e contesti separati; nessun profilo, account, cookie o sessione dell’utente. Il server serve soltanto il pacchetto candidato su `127.0.0.1`. Il runner blocca tutte le richieste dei contesti verso altre origini. Non sono state inviate richieste ai contatti, ai notebook o al sito didattico esterno.

## Difetto trovato e correzione

La [prima esecuzione](baseline-e847732.json) ha prodotto 52 PASS e 8 FAIL. È lo stesso difetto, ripetuto nei quattro viewport e in due verifiche dipendenti: quando il pulsante Avanti viene disabilitato all’ultima pagina, Chromium sposta subito il focus sul documento. Il controllo successivo del pulsante attivo non lo riconosce più; le frecce non raggiungono lo sfogliatore.

La correzione memorizza il controllo attivo **prima** di aggiornare la pagina. Al limite il focus passa al pulsante ancora abilitato. La [seconda esecuzione](focus-fix.json) conferma pagina 72, 73 e 74, entrambi i limiti, frecce destra e sinistra, ritorno alla copertina e ripristino del focus. Non è stato modificato il contenuto delle pagine.

## Copertura osservata

| Viewport | Controlli | Schermata dell’apertura |
| --- | ---: | --- |
| Desktop 1440 × 1000 | 15/15 PASS | [Desktop](screenshots/desktop-hero.png) |
| Tablet 768 × 1024 | 15/15 PASS | [Tablet](screenshots/tablet-hero.png) |
| Telefono 390 × 844 | 15/15 PASS | [Telefono](screenshots/mobile-hero.png) |
| Telefono piccolo 320 × 720 | 15/15 PASS | [320 px](screenshots/small-mobile-hero.png) |

Ogni serie verifica risposta HTTP e hash della pagina, caricamento della copertina, assenza di overflow orizzontale, apertura e chiusura del libro, pulsanti e frecce, focus ai limiti, movimento ridotto, apertura di Fluidi dall’ancora, i quattro passaggi dei sei esempi, PDF di tre pagine con hash esatto, accesso al diario dimostrativo, cronologia datata, errori JavaScript e risorse locali. Nessun errore JavaScript, di console o di caricamento locale è stato osservato.

Il [controllo senza JavaScript](no-javascript.json) verifica a 1440 e 320 px che le tre pagine siano visibili in sequenza, i controlli inattivi siano nascosti, il PDF resti collegato e non ci sia overflow.

Ulteriori schermate osservate: [libro aperto](screenshots/desktop-book-open.png), [diario su telefono](screenshots/mobile-diary.png), [spiegazione di Fluidi](screenshots/mobile-fluidi.png), [cronologia del diario](screenshots/desktop-diary-timeline.png). Le [impronte dei PNG](screenshots-manifest.json) corrispondono ai file originali del Mac. Sono conservate qui 8 delle 18 schermate della seconda esecuzione; il report elenca tutte quelle acquisite.

## Revisione visiva e limiti

Nei campioni osservati i titoli, i controlli e il corpo del testo sono leggibili; menu e contenuti restano nel viewport. La composizione su desktop e tablet conserva il rapporto tra testo, ritratto e copertina; sui telefoni la copertina scende sotto l’introduzione. A 320 px il menu va a capo senza sovrapposizioni. La pagina del libro mantiene l’impaginazione originale: sul telefono il testo dell’intera pagina è piccolo, perciò l’apertura del PDF con possibilità di ingrandire resta necessaria per una lettura comoda.

Il diario locale è una dimostrazione dichiarata con dati inventati. Questo test **non** verifica il funzionamento del notebook reale o della destinazione esterna `https://quaderni-ardesia-cric.vercel.app/studente.html#quaderno/esempio`. Non verifica apprendimento, conversioni, tutte le pagine del manuale o tutti i quesiti. Non è una certificazione WCAG: nessun lettore di schermo, Safari, Firefox o dispositivo fisico è stato provato. I controlli sono in Chromium con viewport simulati.

La preview HTTPS precedente resta protetta da SSO. Il suo stato non viene trasformato in PASS dal test locale; nessuna protezione è stata rimossa. La promozione pubblica della nuova candidata è ancora **NOT_RUN** e attende la verifica delle prove da parte del coordinatore.

## Riproduzione e integrità del rapporto

`verify-local.mjs` è una copia portabile del runner: cambia soltanto la configurazione dei percorsi e l’etichetta dell’autorizzazione, non le verifiche. La sintassi è controllata; il report allegato deriva dal runner originale eseguito sul Mac, non da una nuova esecuzione della copia portabile. Per riprodurre, usare Node24 e Playwright1.60.0, un browser nuovo e impostare `CRIC_PLAYWRIGHT_MODULE`, `CRIC_TEST_SOURCE`, `CRIC_TEST_OUTPUT` e `CRIC_TEST_ORIGIN` su percorsi e origine locali autorizzati. `CRIC_CHROMIUM` è opzionale.

Le esportazioni JSON conservano tutte le osservazioni e gli orari; sostituiscono soltanto la directory personale nel percorso dell’eseguibile con `<HOME>`. Ogni export riporta SHA256 del JSON originale. SHA256 del runner originale corretto: `4cf4528a2c82661716cf4f58958893b0b3fefa7b27799001eca30d51f90ce3c5`; runner baseline: `b5e073faf7709d60011a50d805d001e7043d27829ea9f6a0f7df6f34cb8b514c`.
