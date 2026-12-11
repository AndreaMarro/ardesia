# Copertina pubblica: correzione hosting circoscritta — 11 dicembre 2026

La release Quaderni `194d0710532b583b89c3da008639741953efa427` serve la copertina WebP con `Content-Type: application/octet-stream`; `HEAD` risponde 501. Il contenuto GET è corretto: 69.912 byte, SHA256 `e8d4ae18e47a22903d85ce82c71a49369080754917c65b97b70436b5b04eb7ed`. Lo stesso file nella landing statica è `image/webp` e risponde 200 anche a HEAD. Sono due distribuzioni distinte.

## Modifica

L'unica modifica di prodotto è in `officina-di-fisica/vercel.json`, sulla base `010fb4a12284b849f28da57fc3ef9e0ea4084539`: una route terminale per il solo percorso esatto `/manuale/copertina.webp`, metodi GET e HEAD, destinazione il file già generato in `public/manuale/copertina.webp`, MIME esplicito `image/webp` e `Cache-Control: no-store`. Resta dopo gli header globali e prima della wildcard che protegge manuale, API, asset, download e figure. Rimuovendo questa sola regola, l'intera configurazione è uguale alla base.

Il server conserva l'allowlist pubblica di tre file e tutti i controlli di accesso. Non cambiano il produttore statico, i byte della copertina, gli assert HTTPS o il release guard. `vercel.json` non appartiene ai 536 file del fingerprint H37; le 533 sorgenti Git non hanno diff e i tre file delle dipendenze di osservazione corrispondono ai loro hash attesi. Non si trasferisce questa verifica a un nuovo runtime: il diario H2b della PR #416 resta uno stream distinto.

La causa della risposta octet-stream è coerente con la wildcard verso `api/index.py` e con `mimetypes.guess_type(...) or 'application/octet-stream'` in `server/manual_assets.py`. La tabella MIME interna del runtime Vercel non è stata interrogata: questa parte è un'inferenza, mentre stato HTTP, header e byte sono osservazioni.

## Due run nativi falliti, entrambi conservati

| Run | Commit del test | Release attesa | Esito osservato |
| --- | --- | --- | --- |
| [48711950924](https://github.com/AndreaMarro/ardesia/actions/runs/48711950924) | `010fb4a` | `010fb4a` | 5 FAIL nella fase release: il dominio serviva `194d071`; il percorso non era iniziato |
| [48715069569](https://github.com/AndreaMarro/ardesia/actions/runs/48715069569) | `010fb4a` | `194d071` | 5 FAIL nella fase path: il guard passa, poi l'assert originale della copertina rifiuta il MIME octet-stream |

Le cinque matrici sono Ubuntu Chromium, Ubuntu Firefox, Windows Firefox, Windows Edge e macOS WebKit. I JSON e gli ZIP originali sono in `push-010fb/` e `dispatch-194d/`; `diagnosis.json` conserva il primo checkpoint senza riscriverlo. `scope-authorization.json` e `native-dispatch-request.json` conservano il successivo perimetro e l'invio; `native-result.json` registra l'esito finale. Il vecchio checkpoint che sospendeva il dispatch resta storico ed è superato dalla ricevuta di autorizzazione, non cancellato.

Nel secondo run l'assert MIME precede ogni `POST /api/demo`, quindi non è stato raggiunto il ramo che crea account sintetici, ripulisce sessioni scadute e tenta una run privata. È una conclusione dal controllo di flusso e dall'assert fallito, non una lettura del database. Il `finally` può comunque tentare `POST /api/logout` in un contesto ancora anonimo: non si dichiara assenza di qualunque POST. Le verifiche successive del percorso sono NOT_RUN.

## Prove proporzionate

- `config-baseline-red.json`: 47/51, quattro scarti attesi per l'assenza della nuova route.
- `config-candidate-green.json`: 51/51. Include GET/HEAD esatti, percorsi capitolo/PDF, varianti di nome, metodi mutanti e conservazione della configurazione restante.
- `existing-routing-test.json` e `.txt`: eseguito il test originale `PublicationBoundary.test_manual_requests_reach_the_function_before_static_fallback`, 1/1 PASS, senza cambiare gli assert e senza avviare i test con database.
- `http-mime-before.json`: GET/HEAD anonimi sulle due copertine pubbliche. Il primo raccoglitore si fermava su HTTPError 501; `probe-initial-error.json` conserva questo errore e la correzione del solo raccoglitore, che ora registra anche risposte non 200 e mantiene exit nonzero.
- `source-binding.json`: SHA dei sorgenti, stessi byte tra `194d` e `010fb`, fingerprint H37 e confine della modifica.
- `independent-review.json`: lettura statica distinta del delta e dei suoi limiti, senza attribuzione di approvazione umana/scientifica.

Riprodurre il modello della configurazione dalla root del repository:

```sh
python3 officina-di-fisica/docs/evidence/public-cover-mime-20261211/verify_routing.py --repo . --report /tmp/cric-cover-routing.json
```

Il modello usa regex Python su path espliciti. Non simula normalizzazione percent-encoding, dot-segment, query o compilazione del provider e non certifica il comportamento Vercel. Il percorso `/manuale/copertina.webp` va verificato con GET e HEAD dopo una build isolata; i percorsi privati devono ancora essere osservati come protetti sul candidato effettivamente distribuito. Il workflow nativo rimane invariato e i dieci FAIL storici non diventano PASS dopo questa patch.

## Preparazione e rilascio

`prepare_quaderni_source.py` è una copia byte per byte del produttore di sorgente già usato per il rilascio `194d`: seleziona 607 file Git dal commit nominato, esegue il produttore statico esistente in una cartella nuova con ambiente minimo e scrive una ricevuta esterna. Non accede al database e non esegue deploy. L'originale prodotto `tools/pubblica_statici.py` continua a generare 232 file pubblici, con la sola allowlist del manuale e senza figure protette.

Il writer di questa PR prepara lo staging riferito alla head committata, confronta i 607 file e i 232 output con il rilascio precedente e consegna le ricevute al coordinatore. Merge, build Vercel, osservazione HTTP del candidato e promozione restano atti separati coordinati da root dopo CI e review; nessun deploy o promozione è stato eseguito dal writer. I backup PDF e lo storico editoriale non vengono riscritti o riestratti.

Fonti ufficiali usate per la semantica del provider: [vercel.json e routes](https://vercel.com/docs/project-configuration/vercel-json), [file statici su Vercel](https://vercel.com/docs/frameworks/backend/flask). Le regole `methods`, `dest`, `headers` e l'assenza di `continue` motivano la proposta; la prova effettiva del provider resta distinta.
