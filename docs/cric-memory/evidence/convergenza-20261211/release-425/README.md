# Ritorno alla pagina del libro — rilascio #425

**Registrazione: 2026-12-11T09:26:42.169472+01:00. Responsabile: root.** La [PR #425](https://github.com/AndreaMarro/ardesia/pull/425) è integrata nel commit `b8dd41d8d1c19555565e5803d464a38cc6ccb47f` e pubblicata su [cric.studio](https://cric.studio/). Il sito è stato osservato sul nuovo deployment alle 09:18:40 CET; il percorso pubblico è concluso alle 09:20:49 CET.

## Problema e comportamento risultante

Sulla release #423, tornando dalla prova C2 il libro ripartiva dalla copertina. Il controller conserva ora apertura e pagina nella stessa scheda, mediante una preferenza temporanea che contiene soltanto un booleano e un indice. Il ritorno tramite collegamento, Indietro e ricarica ritrova la pagina; una chiusura volontaria resta chiusa. Il primo accesso in un contesto vuoto parte dalla copertina. Storage non disponibile o dati malformati non impediscono di usare il libro.

La modifica riguarda **un file pubblico su 27**, `assets/anteprima.js`. Le altre 26 impronte coincidono con la release precedente. Il percorso non conserva risposte o tentativi personali. L'apertura della spiegazione C2 dopo Indietro non è conservata da questa modifica.

## Prove e integrazione

- [Dieci controlli della PR riusciti](premerge.json); CodeRabbit SKIPPED, distinto dai PASS.
- [Merge ordinario](merge-receipt.json), senza admin, forzature o modifiche alle protezioni.
- [Due workflow post-merge riusciti](postmerge-final.json), riferiti al commit integrato.
- [Build dal sorgente esatto](preparation-receipt.json) e [27 file del provider conformi](stage-verification.json); home protetta letta con hash corretto. La proiezione Vercel non espone metadata Git: la provenienza è dimostrata separatamente dai byte del checkout, della build e del provider.
- [Una promozione](promotion-receipt.json), seguita dalla verifica dell'alias.
- [27 hash pubblici e otto esclusioni 404](public-byte-audit.json), tutti conformi.
- [Due percorsi pubblici riusciti](public-browser/public-report.json): WebKit e Chromium a 390 × 844 px, pagina 73 → prova C2 → ritorno mediante collegamento e Indietro. Nessun errore, overflow, richiesta esterna o metodo di scrittura osservato.
- [Revisione indipendente](independent-review/REVIEW.md) e controesempio su JSON malformato e chiavi estranee allo storage.

Il primo raccoglitore pubblico si è interrotto leggendo il body di una risposta senza body disponibile. Il messaggio generico parlava di redirect; la prova conclusa ha osservato risposte **304 di cache**, prive di Location. [Originali e precisazione](public-browser/response-classification-addendum.json) sono conservati. Sono stati rieseguiti soltanto i due profili non conclusi, senza modificare il prodotto.

Le prove sono emulazioni nei motori indicati, non una sessione su telefono fisico o uno studio con persone. Non attestano accesso di uno studente, adozione delle sei v2 o accettazione editoriale.

[Ricevuta completa](release-receipt.json) · [Manifest delle prove pubbliche](public-browser/manifest.json) · [Ritorno alle tre verifiche](../percorsi-20261211-0847/README.md).
