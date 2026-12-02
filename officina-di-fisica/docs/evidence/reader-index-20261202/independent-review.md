# Review indipendente — indice del lettore CRIC

Data: 2 dicembre 2026. Reviewer: agente `/root/reader_continuity_audit`, distinto dall'autore del fix. Esame in sola lettura del prodotto; unico file scritto: questa review. Nessun browser, suite generale o corpus ripetuti dal reviewer.

## Esito

**Nessun finding bloccante nel perimetro esaminato.** Il cambiamento risolve la causa individuata senza sostituire l'indice nativo, i blocchi editoriali o le autorità di stato. Questo giudizio è una review tecnica dei file identificati sotto e delle prove locali lette; non attribuisce una futura CI, un merge, un deploy, un'approvazione editoriale o un'efficacia pedagogica.

Base locale e canone osservato: `3c31fe930efe7ab6cc62a15d8894df9735bdc234`. Branch di lavoro: `fix/cric-reader-index-20261202`. Alla review i cinque file erano modifiche locali; l'identità della candidata è data dalle impronte, non dalla sola HEAD della base.

## Difetto e correzione esaminati

Il nativo `static/js/app.js:material()` crea già un `details` chiuso fino a 640 CSS px e aperto da 641. Il controllo `matchMedia` era letto una sola volta. Il precedente screenshot mobile della continuità era stato acquisito dopo una navigazione a 1280 px e il successivo resize a 390: documenta un cambio di viewport, non ogni apertura mobile.

Il nuovo `installReaderIndex(root)` conserva lo stesso disclosure e i suoi link. La media query aggiorna il default finché l'utente non attiva esplicitamente il summary. La scelta manuale resta nel DOM della pagina tramite WeakMap; non viene salvata in localStorage, nel quaderno o nel ledger. La ricarica usa nuovamente il default responsive. Se il focus si trova nel details, summary compreso, la chiusura automatica è differita: non nasconde il controllo attivo e non inverte due volte l'azione nativa del summary.

Il cambiamento è composto in `multidiscipline/frontend.py`. Le due ancore sono univoche: primo materiale e riattacco del fragment dopo il banco. L'asset è incluso nella allowlist pubblica. Il client nativo e la sua singola istanza di `ui.js` restano intatti.

## Controlli di review

| Rischio | Esame e conclusione |
| --- | --- |
| Chiusura differita dopo uscita dalla pagina | `arrange()` controlla `disposed` e `details.isConnected` anche quando viene raggiunto tramite microtask. Un focusout già accodato non modifica il fragment dopo il dispose. |
| Due toggle sul summary | `choose()` registra soltanto `manual`, senza scrivere `open`, chiamare click o prevenire l'azione nativa. Il focus nel summary rientra nel differimento. Enter e spazio sono esercitati dal test browser. |
| Perdita del comportamento dopo banco | Il router dispone l'helper prima di staccare il DOM e lo reinstalla dopo `main.replaceChildren(prior.fragment)`. Il WeakMap conserva la scelta del medesimo details; un nuovo listener ricalcola il default automatico. Il test copre due ritorni e identità del nodo. |
| Listener duplicati o permanenti | Il disposer è idempotente e rimuove i tre listener. Il call site materiale precede l'attesa del lettore facoltativo; l'installazione rifiuta il DOM scollegato. Nessun observer globale aggiunto. |
| Perdita di contesto o accessi | L'helper non tocca route, href, API o sessione. Il test confronta i link e il caso contestuale e usa il breadcrumb nativo per il ritorno al corso. Non introduce un ritorno alla run né una nuova autorità di navigazione. |
| Alterazione di contenuti o prove | I sorgenti nativi `static`, `server`, `content`, `editorial` non hanno differenze rispetto alla base. Il test confronta ledger e versioni prima/dopo. |
| Composizione silenziosamente errata | Il test Python aggiunto copre ancore mancanti e duplicate per entrambi i punti, con errore esplicito; preserva il singleton `ui.js`. Il reviewer ha letto il test, non lo ha rieseguito. |

## Evidenza locale letta e verificata

- Baseline corretta: `reader-index-baseline-20261202/report.json`, terminata `2026-12-02T16:11:45.740Z`: 6 PASS, 4 FAIL pertinenti ai comportamenti responsive. Il precedente `reader-index-red-20261202` includeva anche assunzioni errate del test ed è conservato separatamente; non viene usato come unica prova RED.
- GREEN: `reader-index-green-20261202/report.json`, terminata `2026-12-02T16:13:00.830Z`: **10/10 PASS**, Chromium `158.0.8127.0`, nessun errore JavaScript riportato.
- Il programma browser ha la stessa SHA256 nella baseline corretta, nel GREEN e nel file corrente: `163d2dde988396e6924e3854f99a553f0c0e1ea5d7e77a7adb0af7e369e7c6fe`.
- Il reviewer ha ricalcolato le impronte dei file correnti e confrontato tutti gli input del GREEN: corrispondono ancora. Le impronte prima/dopo il GREEN sono identiche; ledger e versioni sono identici.
- I report conservano 0 reads, attempts, runs e lab_events; le 991 heads e le 991 versions hanno impronte invariate. Non sono nuove approvazioni o pubblicazioni.
- Immagini a 390 px osservate direttamente: `reader-index-baseline-20261202/reader-390.png` e `reader-index-green-20261202/reader-390.png`. Il titolo passa da 771,328125 a 335,421875 CSS px dall'inizio del documento; l'indice da 477,90625 a 42 CSS px. L'overflow orizzontale misurato è 0 in entrambi. A 320 px il report registra gli stessi valori verticali. Il reviewer non ha prodotto un secondo run visuale.

SHA256 dei report originali:

| Report | SHA256 |
| --- | --- |
| Baseline corretta | `ffbfa28bdb63760104b517816069a0ea7801edf6566cad030e1bfb3c9daa3a60` |
| GREEN | `e7876126afe262896998dc92bf3a333a9cadb72905128f7f7e01824873116580` |

## Impronte della candidata esaminata

Percorsi relativi a `officina-di-fisica/`:

| File | SHA256 |
| --- | --- |
| `multidiscipline/frontend.py` | `ca3236d1e1e5ac6c56f682f2097a1b24771e5c108ced0e19383976148a108bad` |
| `multidiscipline/static/js/lettore-indice.js` | `b7a04998ca01f0917fa975cb339bede09c963f7b5355598acf3923f26d33ae61` |
| `tests/browser-reader-index.mjs` | `163d2dde988396e6924e3854f99a553f0c0e1ea5d7e77a7adb0af7e369e7c6fe` |
| `tests/test_reader_index_composition.py` | `fdc9b8928a60f1e50c2983d2b564e9a51e668f694705e3b0d454ead5fd05c2d2` |
| `tests/browser-architecture.mjs` | `5fc9b952ec97016a5023e001b817ddfdd7066abea41018fa6af49080cbabedb7` |

## Limiti e prossima verifica

Le prove coprono il consumer composto corrente, non tutte le tecnologie assistive o i dispositivi fisici. Il nuovo test è collegato al runner `browser-architecture.mjs`; la CI obbligatoria e la sua associazione a SHA/tree restano da leggere sulla futura PR. Nessuna prova del corpus o di distribuzione HTTPS è stata eseguita da questo reviewer.

L'eventuale ritorno esplicito spiegazione → quesito privato e la conservazione del contenitore C6 sono problemi distinti, da riprodurre e progettare separatamente: non sono implicitamente risolti da questo fix. La qualità scientifica e pedagogica del contenuto mostrato è fuori da questa review della navigazione.
