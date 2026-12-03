# CRIC sul dominio pubblico · 3 dicembre 2026

Alle **10.49 ora di Roma** il dominio ha iniziato a servire `ac3084e015fea78e346527952bf7ecad6b064c0a` in modalità **verifica**. Andrea ha autorizzato questo rilascio e ha mantenuto sospesi gli incassi. Le sei schede C1–C6 espongono complessivamente 18 varianti da 1 € di prova. L’ospite apre C2-E001. C2-L008, C2-Q071 e le dispense C2 e C6 richiedono il diritto di accesso e rispondono 403 all’ospite. [Sito pubblico](https://officina-di-fisica.vercel.app) · [Versione servita](https://officina-di-fisica.vercel.app/api/health) · [Accessi e download](accessi-e-fascicoli.json)

## Cinque percorsi HTTPS completati

Il workflow manuale del ramo `officina-di-fisica` è terminato alle **10.53** con cinque successi al primo tentativo. Per ogni browser la SHA attesa, il commit del test e le tre letture di health coincidono. In ciascun percorso la risposta e il focus da tastiera sono stati ritrovati dopo il ricaricamento. Sono stati controllati i digest dei cinque archivi e quattro schermate per profilo. [Esecuzione GitHub](https://github.com/AndreaMarro/ardesia/actions/runs/47080065985) · [Ricevute per browser](cinque-profili.json) · [Codice del test](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/tests/browser-pubblicazione.mjs)

| Sistema | Browser | Esito |
|---|---|---|
| Windows 2025 | Edge | PASS |
| Windows 2025 | Firefox | PASS |
| Ubuntu 24.04 | Chromium | PASS, WebGL2 con il 3,49% dei pixel cambiati tra inversione e arrivo |
| Ubuntu 24.04 | Firefox | PASS |
| macOS 15 | WebKit | PASS |

Il precedente controllo sul push aveva letto `5d1dc8dc` e si era fermato prima dell’apertura del quaderno. La nuova esecuzione ha percorso l’app dopo l’assegnazione del dominio. [Workflow precedente](https://github.com/AndreaMarro/ardesia/actions/runs/47017038244) · [Ricevute del push](../ci/https-push-373.json)

## Materiali e continuità dello studio

La dispensa C6 scaricata dal quaderno di prova sul dominio pubblico ha **otto pagine A4**, 12 titoli di lezioni ed esempi e 15.923 caratteri di testo normalizzato. Il suo SHA-256 è `0abb08b41e1669cd4e7fb8a4a94b9b53e0164ca6b453f36ba03344f8d49afaed`. Tutti i 13 fascicoli scaricati corrispondono byte per byte ai file di rilascio. Il PDF di tre pagine apparteneva al deployment precedente. [Download pubblici e impronte](accessi-e-fascicoli.json) · [Originali del commit](https://github.com/AndreaMarro/ardesia/tree/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/materials) · [Misura precedente](../canone/dispensa-dominio.json)

In due quaderni sintetici sul dominio pubblico, il passaggio da un quesito C6 alla spiegazione C2 e al banco ha riaperto la stessa attività, lo stesso esercizio, la sua edizione e la risposta. Su C2-Q056 si è riaperto anche il secondo passaggio dello svolgimento. Il ritorno ha prodotto zero scritture di apprendimento aggiuntive. Entrambe le prove si sono concluse con il logout verificato. [Percorso con cinque quesiti](c6-ordinario.json) · [Ritorno al secondo passaggio](c6-svolgimento.json) · [Runner](../prova-ritorno-https.mjs)

## Distribuzione e ripristino

I 485 file caricati nel deployment di produzione corrispondono al tree dell’app `bcb86267642935b72f10183896bef1b731474521`. La prova autenticata è stata eseguita sul deployment `dpl_8Y86YtU1WgHjP4ndXwm8jp2MVcJK` prima di assegnargli il dominio. Dopo la promozione, le risposte HTTP di 191 indirizzi, compresi la home CRIC e l’ingresso Fisica, coincidono byte per byte con la build. [Prima, promozione e lettura dopo il workflow](distribuzione.json) · [Impronte dei percorsi statici](statici.json)

Il punto di recupero è il deployment `dpl_ECuzyuYTFAtkE2iohMWQy7dTr6Wa`, commit `5d1dc8dc7b601aef959d10d564c75462be74708d`. Prima del cambio è stata salvata una copia privata del database di produzione. Il ripristino in isolamento ha superato i controlli di integrità, chiavi esterne e conteggi di tutte le tabelle. Durante il collaudo il codice precedente ha riletto la risposta C1-Q027 v2 salvata prima e la C2-Q071 v1 scritta sulla candidata. Dopo il cambio lo stesso quaderno le ha riaperte dal dominio pubblico. Per un rientro del codice si riassegna il deployment precedente mantenendo il database corrente. [Ricevuta del ripristino e quattro letture del quaderno](ripristino.json) · [Procedura operativa](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/docs/verifica-prodotto/pubblicazione-vercel.md)

### Procedura per il ripristino

Per tornare al codice precedente, un operatore autorizzato si posiziona nel progetto Vercel `officina-di-fisica`, rileva il commit corrente e riassegna il deployment verificato. Il comando di promozione cambia il dominio di produzione. La SHA attesa dopo il rientro è `5d1dc8dc7b601aef959d10d564c75462be74708d`. La lettura anonima deve restituire `verifica` e `ospite=true`.

```sh
curl -fsS https://officina-di-fisica.vercel.app/api/health
vercel promote dpl_ECuzyuYTFAtkE2iohMWQy7dTr6Wa --scope andreas-projects-6d4e9791 --yes
curl -fsS https://officina-di-fisica.vercel.app/api/health
curl -fsS https://officina-di-fisica.vercel.app/api/state | jq '{mode, ospite: (.user == null)}'
```

Per provare il recupero dei dati in isolamento, il titolare mette a disposizione la copia privata e la relativa ricevuta. Dalla directory privata contenente i due file, verificare l’impronta e ripristinare in una directory nuova. L’atteso è `ok` per l’integrità e zero righe per le chiavi esterne. La sostituzione del database di produzione richiede la riconciliazione delle scritture successive. [Ricevuta pubblica senza dati di quaderno](ripristino.json)

```sh
jq -r '.sha256 + "  " + .file' ricevuta-privata.json | shasum -a 256 -c -
umask 077
cric_prova="$(mktemp -d "$PWD/verifica-XXXXXXXX")"
sqlite3 'file:officina-pre-ac3084e0.sqlite3?mode=ro&immutable=1' ".backup '$cric_prova/archivio.sqlite3'"
sqlite3 "file:$cric_prova/archivio.sqlite3?mode=ro&immutable=1" 'PRAGMA integrity_check'
sqlite3 "file:$cric_prova/archivio.sqlite3?mode=ro&immutable=1" 'PRAGMA foreign_key_check'
```

La proposta per i sei posti della coorte C2 Fluidi e l’eventuale nuova edizione di C2-Q071 restano decisioni di Andrea. [Scheda del 10 dicembre](../decisione-10-dicembre.md) · [Coordinamento #367](https://github.com/AndreaMarro/ardesia/issues/367)
