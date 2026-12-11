# Estratto del libro: collegamenti descritti

Registrato l’11 dicembre 2026, ore 02:07 CET. Stato di questa ricevuta: candidata verificata in locale, non ancora pubblicata.

## Il cambiamento

Le tre pagine pubbliche del capitolo sui fluidi spiegano ora che cosa apre ciascuna fonte esterna: argomento, accesso pubblico e lingua inglese. La landing mantiene le descrizioni delle destinazioni già introdotte con la PR #409. L’estratto contiene soltanto le pagine stampate 72–74; i rimandi attivi che uscivano da queste tre pagine vengono rimossi dal PDF dell’anteprima.

Il cambiamento pubblico consiste in quattro file: `estratto-fluidi.pdf` e `assets/estratto-{1,2,3}.png`. Gli altri 23 file della candidata sono identici alla versione #409. Restano identici anche i nove HTML, CSS, JavaScript, costi, sei prove, diario dimostrativo, copertina blu e gialla e immagine decorativa della pagina in apertura. Non viene distribuito il manuale completo.

| Pagina stampata | Tema | Fonte descritta nel libro |
| --- | --- | --- |
| 72 | Stevino e la scelta dello zero | Pressione e profondità — capitolo pubblico in inglese |
| 73 | Due colonne per misurare la pressione | Pressione relativa, assoluta e manometri — capitolo pubblico in inglese |
| 74 | Pascal e il costo del guadagno di forza | Principio di Pascal e rapporto fra forze e aree — capitolo pubblico in inglese |

Le annotazioni del PDF comprendono sei rimandi interni alle tre pagine e tre indirizzi esterni. Le destinazioni interne puntano all’inizio della pagina inclusa. Restano tre segnalibri e nessun file allegato. Le 27 annotazioni dirette fuori dall’estratto sono omesse; i testi e le immagini delle pagine originali restano identici.

## Provenienza e perimetro

- Base prodotto: PR [#409](https://github.com/AndreaMarro/ardesia/pull/409), sorgente `b97e5846b6f4bdb44d9d7a1f38c97a5cf3e6686f`, merge `10e90f9747cf2f1ccf36495e4ffd600138f07dec`.
- La pubblicazione della base è stata eseguita dal coordinatore alle 01:40:22 CET dell’11 dicembre 2026; deployment `dpl_85BegzfDAedjdbs9oyLfxnvTCPPP`. Questa ricevuta non ripubblica quella versione.
- Manifest della base: `e206aea92e313d810e71cd8d6b9e9840b7a68411b3830c51209546c95c5625b5`.
- Candidata sorgente del libro fornita da `content_audit`: `manuale-link-descritti.pdf`, 233 pagine, SHA-256 `daaaf53051429530eb7849e30d63f98748efb21478922c43fc60e2a0b4b063fe`.
- TEX sorgente: `manuale-link-descritti.tex`, SHA-256 `915ee1c6c695b2c9d0e698e3b97eebae6915c8880bffd7fea68b3daf3e88db27`.
- Il manuale completo e la sua copertina non fanno parte di questo incremento. L’integrazione dei sorgenti completi resta in carico a `content_audit`; la #405 non viene modificata.
- Manifest di questa candidata: `02fff4da5253279bf6a87258a975b81873637778fd1694722de1500c664eedba`.
- Estratto: 130180 byte, tre pagine, SHA-256 `b14b5c8d264206a90342dc997aefc40776f870532ea057e3928e0efc260a28a9`.

Il dossier conserva solo i quattro nuovi asset pubblici e le prove del cambiamento. La copia completa del sito viene assemblata dal dossier precedente; non è mantenuta una seconda copia versionata dei 23 file invariati.

## Verifiche svolte

1. Estrazione con PyMuPDF 1.26.6 dalla sorgente esatta; confronto del testo e dei pixel a ingrandimento 1,7× con le pagine 72–74. Due esecuzioni hanno prodotto gli stessi byte del PDF e delle tre immagini.
2. Controverifica indipendente di `content_audit` alle 02:00:19 CET: tre pagine, sei destinazioni interne valide nel campione, tre URI attese, tre segnalibri, nessun allegato; testo e pixel uguali alla sorgente. Ricevuta in [independent-excerpt-check.json](independent-excerpt-check.json).
3. Assemblaggio riproducibile: 27 file corrispondenti al manifest, quattro cambiamenti e 23 file invariati. [build-receipt.json](build-receipt.json) e [static-delta-report.json](static-delta-report.json) conservano il checkpoint iniziale. Il `NOT_YET_RUN` di quest’ultimo descrive lo stato alle 01:59, precedente al collaudo seguente.
4. Chromium 148 nuovo, senza account o profilo utente, dalle 02:05:49 alle 02:05:57 CET: **9/9 controlli mirati superati**. Verificati 1440, 390 e 320 pixel, caricamento delle tre immagini, frecce, focus ai bordi e alla chiusura, assenza di overflow orizzontale, accesso ai materiali e byte del PDF. Nessuna richiesta esterna o errore di pagina. Server effimero e browser chiusi dopo il test. [browser/report.json](browser/report.json).
5. Esame visivo dei cinque screenshot effettivi: tutte le pagine a 1440 pixel e pagina 73 a 390 e 320 pixel. Non sono stati osservati tagli o sovrapposizioni; la didascalia va a capo sullo schermo da 320 pixel. [browser/visual-review.json](browser/visual-review.json). I flag automatici `visuallyReviewed: false` nel rapporto originario restano intatti: questa revisione è una ricevuta successiva separata.

Il controllo è circoscritto all’incremento. Non certifica le 233 pagine, l’intero sito o la conformità WCAG. Le annotazioni del PDF sono state verificate strutturalmente, senza clic in un lettore PDF. I raster su telefono sono anteprime di pagina; il PDF permette di ingrandire il testo.

## Riproduzione

Dal checkout del repository, con questo dossier accanto a `offerta-20261211`:

```bash
python3 docs/cric-memory/evidence/paperclip-20261210/vetrina-commerciale-20261210/anteprime-20261211/rimandi-libro-20261211/build.py /percorso/nuovo/sito
```

Il builder rifiuta una destinazione esistente, controlla il manifest della base e verifica tutti i 27 hash finali. Non richiede installazioni o rete.

Per rigenerare l’estratto dalla precisa sorgente fornita dall’owner del libro:

```bash
python3 extract_preview.py /percorso/manuale-link-descritti.pdf /percorso/nuova/estrazione
```

La rigenerazione richiede PyMuPDF 1.26.6 e la sorgente PDF con l’hash indicato. Non è una promessa di identità binaria fra ricompilazioni LaTeX eseguite in ambienti diversi.

Il test browser usa soltanto una installazione Playwright già disponibile:

```bash
PLAYWRIGHT_MODULE=/percorso/playwright/index.mjs node verify_book_browser.mjs /percorso/sito manifest.json /percorso/risultati
```

Il server temporaneo espone solo i file del manifest su `127.0.0.1`, viene chiuso al termine e non richiede un account. L’argomento opzionale `https://cric.studio` esegue un controllo pubblico mirato con lo stesso browser nuovo; deve essere usato soltanto dopo la pubblicazione di questi byte.

## Rilascio

Il prossimo passaggio è la normale PR con i gate del repository, poi l’eventuale rilascio dei soli 27 file e la verifica HTTPS contro questo manifest. Le ricevute di integrazione e pubblicazione devono essere aggiunte con la loro data reale. Il deployment precedente da conservare per il ripristino è `dpl_85BegzfDAedjdbs9oyLfxnvTCPPP`.
