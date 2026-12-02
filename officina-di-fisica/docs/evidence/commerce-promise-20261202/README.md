# Promessa dell’offerta e ricevuta — evidenze del 2 dicembre 2026

**Ricevuta locale dell’incremento commerciale:** checkout distinto per materiali, incontri e combinata; ricevuta con descrizione e condizioni storiche; inclusioni tra corsi derivate dal catalogo. Il [contratto](../../commerce-promise.md) descrive il consumer, i limiti e l’autorità esistente.

Il [GREEN finale](green-final/commerce-promise-report.json) riporta **11/11 controlli PASS** in Chromium 158.0.8127.0. Il [RED](red/commerce-promise-report.json) conserva **sei asserzioni fallite su dieci** prima della patch: i tre problemi di presentazione erano promessa indistinta, dati dello snapshot non mostrati e inclusioni del corso completo non rappresentate. Isolamento, conferma manuale e accessi differenziati erano già funzionanti sulla base. Sei asserzioni fallite non indicano sei difetti del server.

## Identità della prova e riallineamento

| Riferimento | Identità e significato |
| --- | --- |
| Base visibile durante RED e GREEN | `bb19c0e87a8e1514c63c04433ca139cdb6e962c9`; il campo `head` dei report precede il commit della patch. |
| Primo commit dell’autore | `fa0905b0733aed2a7617e9114a79e8834801c2b9`, registrato nell’handoff storico. |
| Base del riallineamento | `4153d7a7f080d4bbe9f3d74205a5ee208006a0be`, indicata dal coordinatore come head pubblica della PR #368. Lo stato remoto non è stato nuovamente interrogato per assemblare questo dossier. |
| Implementazione riallineata | `32810565228ca34e4ff25a7d49d87ec7817e91e0`, figlia della base sopra. |
| Checkout verificato per il dossier | `0ea34276f646ffa404e9d36e93ae54093db34ca7`, tree `08a56dbe74cd50c621867ab7a4c502c9bb230f23`, branch `fix/cric-offer-receipt-20261202`; aggiunge il raccordo documentale. Identifica il checkout prima dell’aggiunta di questo dossier. |

Il reviewer ha verificato **sette fonti della patch identiche** fra manifest originario, primo commit dell’autore, implementazione riallineata e checkout corrente. Le **otto impronte runtime del GREEN** e l’impronta del test browser corrispondono ai file correnti; le impronte prima/dopo la prova sono uguali. I sottoalberi nativi `static`, `server`, `content` ed `editorial` hanno lo stesso tree sulla base dei report, su `4153d7a7` e su `0ea34276`. Il [manifest del dossier](manifest.json) registra hash, confronti, origine e forma di ciascun artefatto.

Questi confronti legano la prova locale alla patch riallineata: **non sono una nuova esecuzione browser sulla nuova SHA** e non trasferiscono risultati di CI o deploy. La [review originale](review.md) e l’[handoff dell’autore](HANDOFF.md) sono conservati come ricevute datate: le loro indicazioni di versione non committata, primo commit e passi successivi descrivono quel momento. Il [manifest locale prima del riallineamento](provenance/prealignment-manifest.json) conserva anche riferimenti a prove intermedie non selezionate in questo dossier.

## Prove selezionate

| Prova | Risultato, autore e portata |
| --- | --- |
| [RED raw](red/commerce-promise-report.json) | Autore `verify_launch_learning`, 11:41:47.291–11:41:50.345 UTC: FAIL, 6 asserzioni fallite / 4 superate. |
| [GREEN finale raw](green-final/commerce-promise-report.json) e [output browser](green-final/browser-output.txt) | Stesso autore, 11:47:12.562–11:47:16.164 UTC: 11/11 PASS, nessun errore JavaScript; exit 0 riferito dall’autore. Vero server composto, SQLite temporaneo e due account sintetici. |
| [Composizione](unit-composition.txt) | Log dell’autore: 6 test PASS in 1.077 s, due commerciali e quattro di composizione risorse; ancore commerciali assenti/duplicate rifiutate e sintassi degli asset composta verificata. Non è una nuova prova su una candidata scientifica esterna. |
| [Review indipendente](review.md) | Nessun finding aperto nel runtime esaminato. Il reviewer ha eseguito separatamente i due test commerciali, letto il GREEN e confrontato le impronte; non ha rieseguito il browser. |
| [Checkout incontri a 390 px](green-final/meetings-checkout-390.png) | Cattura del GREEN finale: il checkout dichiara che i materiali digitali non sono inclusi. |
| [Ricevuta confermata a 390 px](green-final/confirmed-receipt-390.png) | Cattura del GREEN finale: descrizione e condizioni dello snapshot, payload HTML mostrato come testo, nessun overflow orizzontale nel controllo. |

Sono conservati anche gli stderr del server, vuoti nelle due esecuzioni: [RED](red/server-stderr.txt) e [GREEN](green-final/server-stderr.txt). La mancanza di output in questi file non costituisce da sola una prova del comportamento.

Il GREEN copre dati C6 dal catalogo, promessa per incontri/combinata, ricevuta in attesa e confermata, conservazione dopo modifica dell’offerta corrente, escaping, isolamento dei due account, conferma tramite UI autore, accesso al materiale protetto solo per combinata e cambio account nello stesso contesto browser. Il controllo aggiunto sul cambio account non era presente nel RED: i report conservano le distinte impronte dei test. La sorgente finale è nel repository; il file esatto del test RED non è incluso in questo dossier.

## Integrità degli originali e normalizzazione

I report JSON, le due immagini, review, handoff, manifest originario e stderr vuoti sono copie **byte per byte** degli originali nello scratch `review/commerce-promise`. I log leggibili sono pubblicati con estensione `.txt`; il manifest conserva la mappatura ai nomi originali.

`git diff --no-index --check /dev/null <originale>` ha segnalato una nuova riga vuota finale soltanto in `green-final/browser.log:52` e `unit-composition.log:12`. Le rispettive copie pubblicate rimuovono **esattamente un LF finale**, senza modificare alcun altro byte. Gli originali completi sono in [raw-before-eof-normalization.zip](raw-before-eof-normalization.zip), rispettivamente `originals/green-final/browser.log` e `originals/unit-composition.log`. Non è stata normalizzata nessuna ricevuta raw.

Lo ZIP è riproducibile: elementi ordinati, metodo `ZIP_STORED`, timestamp fisso `1980-01-01 00:00:00`, piattaforma Unix, modo `100644`, nessun commento o campo extra. Due costruzioni in memoria sono risultate identiche; ogni membro estratto corrisponde all’originale. Il manifest registra SHA-256 e dimensioni sia raw sia pubblicate. Esclude il proprio hash e non crea cicli fra ricevute.

## Riproduzione e limiti

Dal package `officina-di-fisica`, con dipendenze disponibili:

```sh
python3 -m unittest tests.test_commerce_composition tests.test_resource_composition -v
ASTRA_CHROME=/tmp/chromium ASTRA_RESULTS=/percorso/evidenze node tests/browser-commerce-promise.mjs
```

Il runner [browser-architecture](../../../tests/browser-architecture.mjs) importa una volta il [test commerciale](../../../tests/browser-commerce-promise.mjs). La [composizione](../../../multidiscipline/frontend.py) usa un [helper di presentazione](../../../multidiscipline/static/js/commerce-promise.js); prezzo, stato, snapshot, ordini e concessione degli accessi restano nativi.

- La fixture usa sempre **modalità verifica, 1 € fittizio e nessun IBAN**. Cambiare in configurazione 39→99 non cambia il prezzo esposto in questa modalità: la prova riguarda conservazione dell’importo fittizio e dello snapshot, non prezzi o pagamenti reali.
- Le condizioni mostrate sono quelle di verifica fissate dal server. Non sono stati verificati bonifici, riconciliazioni bancarie, dati commerciali o accessi di produzione.
- Le inclusioni correnti compaiono nel checkout; non vengono ricostruite retroattivamente nelle ricevute, perché lo snapshot non contiene `includes`. I campi storici vuoti non vengono inventati.
- Non vengono concessi nuovi giudizi su efficacia didattica, contenuti DRAFT, prezzi da approvare, calendario, capienza, browser ulteriori o prontezza del lancio.
- Questa ricevuta non attesta CI sulla nuova head, integrazione o distribuzione. Lo stato successivo va riconciliato dalla [issue #367](https://github.com/AndreaMarro/ardesia/issues/367) e dalla PR del nuovo incremento. Il dossier precedente sui banchi live resta invariato.

Assemblaggio e verifica di integrità: `trace_collection_continuity`, 2 dicembre 2026. Nessun commit, aggiornamento remoto o modifica runtime eseguito per preparare questo dossier.
