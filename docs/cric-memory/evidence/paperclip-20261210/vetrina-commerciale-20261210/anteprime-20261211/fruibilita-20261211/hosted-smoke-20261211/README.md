# Smoke della vetrina pubblica · 11 dicembre 2026

**Esito:** 5/5 controlli mirati superati sul sito pubblico, dalle 00:53:55 alle 00:53:58 CET. Fonte del sito: `08227b5b959fa33e3adceae7f7d6e151e0d5991f`, manifest dei 39 file SHA256 `1761137f3aab155975162c1a7d8e095f5a40f02e7b9a2c2ab3d0bbc22c973374`. [Rapporto eseguito](report.json), [runner esatto](verify-hosted.mjs), [ricevuta di pubblicazione](../production-release-20261211.json).

Il controllo risolve il rischio di differenze tra server locale e hosting: Chromium nuovo, un contesto privo di account o profilo personale, viewport 1440 × 1000, origine pubblica consentita e richieste esterne bloccate. Nessun contatto, autenticazione o notebook esterno è stato aperto. Non sono stati ripetuti i 60 controlli locali.

1. La home risponde 200 e il suo HTML coincide con la candidata.
2. Il libro apre le pagine 72–74; le tre immagini sono caricate e decodificate, ciascuna 738 × 1080 pixel. Le frecce funzionano, il focus passa al controllo attivo al limite e torna alla copertina alla chiusura.
3. La navigazione al diario risponde 200, con HTML identico e indicazione dei dati inventati.
4. Il PDF è esattamente l’estratto di 132.342 byte già verificato, con SHA256 `fad2978f55bdc5cf5951689511c70929e0046cdd874503a5b9fcefda4874a890`.
5. Non sono stati osservati errori JavaScript, richieste fallite o tentativi verso origini di autenticazione.

Le schermate [libro a pagina 74](hosted-book.png) e [diario](hosted-diary.png) sono catture originali del sito pubblico, osservate direttamente. Le impronte sono in `artifacts.json`.

## Correzione del test e limiti

La [prima esecuzione](first-run.json) controllava interazioni e risposte ma scattava lo screenshot prima del caricamento lazy della pagina 74. L’immagine appariva bianca: quel risultato non è stato accettato come prova visiva. Il runner è stato corretto aggiungendo un’attesa con timeout e una verifica del caricamento e della decodifica di tutte e tre le immagini. La seconda esecuzione e le schermate mostrate qui sono quelle con questa verifica. Il codice del sito non è stato modificato.

Un solo viewport Chromium sul sito pubblico: non è una certificazione WCAG o un controllo di Safari, Firefox, lettori di schermo o dispositivi fisici. Le destinazioni esterne e la qualità dell’intero corpus restano fuori dal perimetro. La ricevuta del rilascio conserva il precedente checkpoint HTTP delle ore 00:50, quando questo smoke non era ancora stato eseguito.

## Igiene della PR

Il job hygiene della SHA `08227b5` ha individuato una riga vuota aggiuntiva a fine file in quattro file documentali. La correzione rimuove soltanto quelle righe; non cambia osservazioni, risultati, JavaScript del sito o manifest dei 39 file. Le verifiche CI devono essere lette sulla nuova head e sulla base aggiornata; il risultato precedente non è presentato come verde.
