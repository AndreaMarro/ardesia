# Verifica pubblica #425 — ritorno al libro

Registrata l’11 dicembre 2026 dopo la pubblicazione comunicata da root alle 09:18:40 CET. Prova eseguita dalle **09:20:32 alle 09:20:49 CET**, dopo una prima interruzione del raccoglitore descritta sotto.

## Esito

**WebKit e Chromium, 390 × 844 px: PASS 2/2.** Dalla landing pubblica si apre il libro alla pagina 73, si raggiunge la prova C2 e si apre la spiegazione. Il collegamento di ritorno conserva pagina 73. Anche due passaggi Indietro, attraverso la prova, riportano alla stessa pagina 73. Nessun overflow, errore di pagina/console/HTTP, richiesta esterna o metodo diverso da GET/HEAD nei due percorsi conclusi.

Deployment atteso fornito da root: `dpl_3jNrSjzLC7qw7UxoXkxJrztxaYTR`. Merge fornito: `b8dd41d8d1c19555565e5803d464a38cc6ccb47f`. Il browser non legge l’identità interna del deployment: verifica autonomamente il controller effettivamente servito e il percorso. In ciascun motore, tre body dell’asset risultano 200, 4.466 byte e SHA256 `d9375b6c1c8a7297b3af3f419cdb4857716cfcf58a637264b5721b0ff28005bc`.

## Primo tentativo e raccolta delle risposte

Il primo processo termina con errore del raccoglitore: Playwright segnala `Response body is unavailable for redirect responses`. Script, preparazione e console originali sono conservati in `first-attempt-redirect-body/`; nessun profilo era concluso. Il raccoglitore viene corretto esclusivamente per registrare i 3xx senza leggerne il body e gestire le promise. I due profili non conclusi vengono rieseguiti; nessun asset del prodotto viene modificato.

La successiva osservazione registra **due HTTP304 per motore, tutti senza Location**: risposte di cache, non redirect. Il nome provvisorio del campo grezzo `assetRedirects` raggruppa tutti i 3xx; `response-classification-addendum.json` ne chiarisce il significato senza riscrivere il rapporto originale. Il primo processo non aveva catturato status e Location, quindi il messaggio generico non consente di attribuirgli retroattivamente uno status preciso. Nel percorso concluso non sono osservati redirect301/302/303/307/308 dell’asset.

## Ambito

Il protocollo è un sottoinsieme del collaudo esistente della #425, fissato alla head `35356d8c3074e18f081c13b43b0a3d35a2469d83`. Solo percorso pubblico da ospite, con browser automatizzati e viewport mobile; nessun telefono fisico, sessione di abbonato o prova umana. L’apertura della spiegazione C2 può richiudersi con Indietro: la correzione pubblicata conserva la pagina del libro. Non vengono creati tentativi personali, inviati moduli commerciali o modificati dati degli studenti.

`public-report.json` conserva le osservazioni e gli hash nativi; sei screenshot mostrano pagina73 prima della prova, dopo il collegamento e dopo Indietro, per entrambi i motori. `manifest.json` fissa tutti gli originali, incluso il primo tentativo fallito. Il controllo indipendente di root dei27hash pubblici e8esclusioni è una prova separata, non rieseguita qui.
