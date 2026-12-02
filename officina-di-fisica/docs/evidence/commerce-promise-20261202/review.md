# Review indipendente — promessa commerciale e ricevuta

Data: 2 dicembre 2026, 11:48 UTC. Reviewer: `trace_collection_continuity`.

**Esito: nessun finding aperto nel runtime esaminato.** L’incremento corregge la promessa del checkout e rende visibili i dati già registrati nella ricevuta, conservando l’autorità commerciale esistente. Questo giudizio riguarda la versione locale identificata dalle impronte sotto; non certifica pubblicazione, CI successiva o prontezza commerciale complessiva.

## Perimetro e versione

- Worktree: `/workspace/scratch/4b0b9a73354c/ardesia-cric-commerce`.
- Branch: `fix/cric-offer-receipt-20261202`; HEAD/base di confronto: `bb19c0e87a8e1514c63c04433ca139cdb6e962c9`.
- La patch commerciale è ancora non committata nel worktree al momento della lettura.
- Review di `multidiscipline/frontend.py`, `multidiscipline/static/js/commerce-promise.js`, `multidiscipline/static/discipline.css`, test browser/composizione e documento mirato, tutti sotto `officina-di-fisica/`.
- Nessuna modifica del reviewer a runtime, test, repository o remoto. L’unico file scritto dal reviewer per questo incarico è questa ricevuta, nello scratch di review. Il dossier del primo incremento non è stato toccato.

## Risultati della lettura

| Aspetto | Verifica e conclusione |
| --- | --- |
| Autorità unica | Il nuovo modulo importa soltanto `esc` e `link` da `/js/ui.js`; non definisce sessione, cache, storage, API o ledger propri. La composizione reale contiene un solo import del helper e un solo import del modulo UI condiviso. |
| Promessa per tipo | `commerce-promise.js:23` usa le chiavi native `digitale`, `combinata`, `incontri`. Gli incontri dichiarano confermato l’ordine descritto e negano l’inclusione dei materiali digitali. Nessuna prenotazione, data o capienza viene inventata. La frase usa conferma dell’ordine di verifica oppure conferma dell’accredito secondo la modalità esistente. |
| Ricevuta storica | `commerce-promise.js:6` mostra soltanto `snapshot.description` e `snapshot.terms`. La composizione conserva `const s = o.snapshot` e il prezzo `${euro(o.cents)}` del consumer nativo. Nessuna ricostruzione dalla configurazione corrente; i campi storici vuoti sono omessi. |
| Escaping | Descrizione e condizioni passano attraverso `esc` prima di entrare nel markup. I nomi degli attributi sono costanti private. La promessa usa `textContent`; i titoli delle inclusioni passano attraverso `link`, con identificativi codificati. |
| Inclusioni C6 | `commerce-promise.js:14` legge `course.includes` e `state.courses`, senza dati commerciali o lista C1–C5 codificati nel componente. Il riepilogo è nascosto per incontri. Le inclusioni correnti non vengono aggiunte alla ricevuta: lo snapshot nativo non contiene `includes`. |
| Accessi e account | La concessione resta nella transazione nativa di `server/application/orders.py`; il consumer non concede accessi. La prova finale conferma accesso per combinata e diniego per incontri, oltre all’isolamento degli ordini e al cambio account nello stesso contesto browser. |
| Composizione | Cinque nuove ancore in `_ACCOUNT` passano dal controllo esistente di occorrenza unica. L’import avviene una sola volta e il helper è nella whitelist `FILES`; non compare un secondo `ui.js`. I test rifiutano per ogni nuova ancora sia assenza sia duplicazione. |
| Presentazione | L’unica regola CSS aggiunta conserva a capo e consente il ritorno di stringhe lunghe nelle due parti della ricevuta. La schermata finale a 390 px mostra il payload HTML come testo leggibile e non presenta overflow orizzontale. |

Il confronto byte per byte con la base ha confermato invariati nove file di riferimento: `static/js/account.js`, `static/js/ui.js`, `static/js/app.js`, `server/application/orders.py`, `server/adapters/orders.py`, `server/store.py`, `server/web.py`, `multidiscipline/web.py` e `content/catalog.json`. Il diff runtime osservato è limitato ai tre file commerciali sopra elencati.

## Evidenza eseguita direttamente dal reviewer

1. Composizione in memoria di `js/account.js`: un import del helper, un import da `/js/ui.js`, zero import relativi di UI, una chiamata `orderSnapshot(s)`, una chiamata `updateOfferPromise(...)`, asset pubblico registrato.
2. `python3 -B -m unittest tests.test_commerce_composition -v`, eseguito nella directory `officina-di-fisica`: **2 test PASS, exit 0**. Il secondo test copre dieci varianti delle cinque ancore, mancanti o duplicate; usa soltanto directory temporanee.
3. Confronto delle nove autorità native con `git show bb19c0e8:<path>`: tutti i byte identici.
4. Confronto di tutte le impronte `fingerprintsAfter` del report GREEN finale con i file correnti, uguaglianza `fingerprintsBefore == fingerprintsAfter` e confronto dell’impronta del test browser: **tutti corrispondenti**.
5. Lettura del report finale e ispezione visiva di `green-final/confirmed-receipt-390.png`.
6. `git diff --check bb19c0e8` limitato ai tre file già tracciati del diff runtime/orchestrazione: **exit 0, output vuoto**. Non trasferisce un giudizio di hygiene sull’intero ramo o sui file non tracciati.

## Prove browser eseguite dall’autore e lette dal reviewer

Non ho rieseguito la suite browser: distinguo l’esecuzione dell’autore dalla mia verifica del report, del codice e delle impronte.

| Ricevuta raw | Esito letto | Portata |
| --- | --- | --- |
| `review/commerce-promise/red/commerce-promise-report.json` | FAIL, 6 controlli falliti e 4 superati; 11:41:47–11:41:50 UTC | Riproduce promessa indistinta, inclusioni C6 assenti e snapshot non mostrato. Autorità degli ordini e concessione degli accessi già funzionanti sulla base. |
| `review/commerce-promise/green-attempt-1/commerce-promise-report.json` | 10/10 PASS; 11:43:35–11:43:38 UTC | Evidenza intermedia, precedente alla precisazione della frase incontri e all’aggiunta dello scenario di cambio account. Non è il report finale. |
| `review/commerce-promise/green-final/commerce-promise-report.json` | **11/11 PASS**, nessun errore JavaScript; **11:47:12.562–11:47:16.164 UTC** | Chromium **158.0.8127.0**; vero server composto, SQLite temporaneo e account sintetici, sempre modalità verifica. |

I percorsi della tabella sono relativi a `/workspace/scratch/4b0b9a73354c/`. Una riproduzione locale equivalente usa `ASTRA_CHROME=/tmp/chromium`, una directory `ASTRA_RESULTS` dedicata e `node tests/browser-commerce-promise.mjs`; l’autore ha riferito exit 0 sul GREEN finale.

Il GREEN finale controlla inclusioni C6 da catalogo, promessa per incontri/combinata, ricevuta in attesa, conservazione dopo mutazione dell’offerta corrente, isolamento dei due account, conferma manuale tramite UI autore, accesso protetto soltanto per combinata, ricevuta confermata a 390 px, logout/login dell’altro account nello stesso browser, assenza di errori/iniezione e stabilità dei file durante la prova.

SHA-256 del report GREEN finale: `68ad4ac046bc1ce9315acd9e7abab01f8c6bb7b4296d06561a13257c2074f179`.

## Limiti mantenuti espliciti

- Il test resta in modalità verifica: l’importo esposto è sempre 1 € fittizio. Cambiare in configurazione 39→99 non dimostra una variazione del prezzo esposto in modalità reale. La prova attesta conservazione dell’importo fittizio e dello snapshot; il mantenimento della lettura da `o.cents` è verificato anche nel codice.
- Le condizioni mostrate nel browser sono quelle fittizie fissate dal server. Non sono stati eseguiti bonifici, usati dati bancari reali o verificati contenuti della configurazione di produzione.
- Il test di cambio account copre logout e login attraverso la UI nello stesso contesto, oltre a due contesti separati. Non costituisce una nuova prova esaustiva delle notifiche di sessione fra schede; questa patch non modifica quei meccanismi.
- Gli snapshot storici senza descrizione o condizioni non vengono completati con dati correnti. Le inclusioni C6 restano una rappresentazione del catalogo al checkout, non una nuova proprietà storica dell’ordine.
- La prova del consumer usa Chromium; non attribuisce risultati a browser o viewport ulteriori, alla candidata dopo nuovi cambiamenti, né alla CI remota.
- Prezzi, calendario, posti, valutazione delle bozze scientifiche e conferma della prontezza commerciale restano fuori da questo incremento.

## Impronte della versione esaminata

Percorsi relativi alla radice del worktree commerciale; SHA-256.

| File | SHA-256 |
| --- | --- |
| `officina-di-fisica/multidiscipline/frontend.py` | `564f64ec0dd2ef70be8a9d8d2346a5a735b12f51fde1008df513971c1bf71df9` |
| `officina-di-fisica/multidiscipline/static/discipline.css` | `ed05024f6ecb1ae64fbc5bd456bab20c2ef0c54ecfeb646409aaf0f5786088ca` |
| `officina-di-fisica/multidiscipline/static/js/commerce-promise.js` | `baae1620607d0cf1a634d62c207d9499d2b6bda0e7a2eeb9918fd2b10c9c3080` |
| `officina-di-fisica/tests/browser-commerce-promise.mjs` | `b7d1c2f6c64510532f8806e5887413a224504f5a5588ab112c30bc6cd85d3eb1` |
| `officina-di-fisica/tests/test_commerce_composition.py` | `f541e59f987ffd72b73e0cb5476257e1d7fe7e62c40022529e845d78fe753df2` |
| `officina-di-fisica/tests/browser-architecture.mjs` | `639e7fe992d9d4bbfc57eafdd8d6af97353a057d2ffa4cc69c0af250b6966d9a` |
| `officina-di-fisica/docs/commerce-promise.md` | `2395e9abdd9ac3b0b834bca679ca7bb7bb34b22402c01228ca0b6d57896963cf` |
