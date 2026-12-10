# Paperclip e verifica ottica — 9 dicembre 2026

[Ingresso memoria](../../README.md) · [Checkpoint](checkpoint.json) · [Rapporto AND-3 leggibile](and3/report.md) · [Ricevute AND-2](run-receipts-initial.json) · [Ricevuta AND-3](and3/run-receipt.json) · [RUNLOG](../../../ops/ARDESIA-RUNLOG.md#sessione-20261209-paperclip-ottica)

## Risultato concreto

Paperclip ha completato AND-2 e AND-3 tramite Codex sul Mac. AND-2 ha identificato 19 impronte coincidenti e una differente su 20 file, in static/js/banchi/modelli/lente.js. Il coordinatore ha verificato che tutti i 38 input fossero invariati.

AND-3 ha poi scritto ed eseguito un test indipendente basato su frazioni BigInt. La head della PR #395 produce **143 falsi stati «a fuoco» sulla griglia UI**, dovuti all’arrotondamento binario esattamente sul bordo della tolleranza stretta. La candidata corregge il confronto e passa la stessa griglia di **1.160.166 stati più 17 casi discriminanti** senza errori. I cinque test Node originali forniti sono PASS. Nessun errore è rilevato nelle categorie q, m e tipo di immagine.

Il curatore ha letto il rapporto, le ricevute JSON e il test, e ha verificato i dieci hash degli artefatti/copie; non ha rieseguito i test del prodotto. La review e l’integrità degli input eseguite dal coordinatore sono separate dal lavoro del worker.

## Identità e perimetro

[PR #395](https://github.com/AndreaMarro/ardesia/pull/395) osservata aperta; head 4a35df2e6e7cd32c7a6435e7a90884842df827ca, base prodotto 77ce411db3b95afd45cb2a3ebe51588cbdded07c. Il merge tree CI 7590f843a6123fcbd1e2cc572525e2e8ea98ca6b è distinto dalle copie provate. Memoria main 0910deb95825505589a578b2cb87a66de2d71d60.

La patch originaria rende lo schermo regolabile a passi di 0,05 cm e distingue infinito, virtuale, fuori corsa, a fuoco e fuori fuoco. Le equazioni di models.C5 restano q = fp/(p-f), m = -q/p. La correzione candidata mantiene la soglia stretta e aggiunge una guardia di arrotondamento scalata alle grandezze; non cambia le equazioni o aggiorna i pin storici.

| Versione di lente.js | SHA-256 |
|---|---|
| Baseline attestata | 5488291f98987538c4fc8483a61e2c058e45605c66391a7ccbdd2b9fb8787566 |
| Head PR #395 originale | 9ce9d6c7c459583a64b288100673fcdf97d45cd647f08969de87604fa4c07baa |
| Candidata di AND-3 | 507968894afce56c49b0305e2c9719780f2b3987493ddd2aea3dc572bff51cf6 |

Per ingressi programmatici arbitrari entro circa un’ULP dal bordo, la candidata sceglie conservativamente «fuori fuoco». Il dominio UI dichiarato è coperto integralmente dalla griglia; non è un modello di profondità di campo.

## Conteggi senza doppioni

La griglia comprende p=5..50 e f=5..25 a passo 1, schermo k/20 con k=100..1300: 46 × 21 × 1201 = 1.160.166 stati. I 17 casi aggiuntivi comprendono i rami fisici, la corsa dello schermo, la singolarità e le tacche vicine al fuoco.

Tre esempi aggiuntivi riproducono falsi positivi già compresi fra i 143 stati UI. Il report originale contiene così 146 errori per ciascuna delle categorie sharp, focusState e readings, ossia 438 confronti falliti: **non sono 438 stati UI distinti**. La candidata ha zero errori su tutte le categorie.

Le ricevute [originale](and3/original-verification.json) e [candidata](and3/candidate-verification.json) conservano risultati e casi; [test](and3/optics-regression.mjs), [patch](and3/lente-focus.patch), [candidata](and3/candidate/static/js/banchi/modelli/lente.js) e [manifest](and3/artifact-manifest.json) permettono di rileggerli. Le quattro dipendenze minime della candidata sono copie identiche ai blob della head e ai digest della ricevuta del worker. Il report originale è conservato integralmente in [JSON/base64](and3/report.original.base64.json), con hash originale verificato. La copia Markdown rimuove soltanto una riga vuota terminale segnalata dal controllo whitespace; il manifest distingue i due hash. Test, patch e modulo non sono normalizzati.

## Esecuzioni, errori e consumo

Il run AND-3 riuscito, 0c6e3cc0-ff4d-4e04-ae23-1f13d95fb1a1, è durato dalle 19:19:38 alle 19:25:03 Europe/Rome. Sono invariati i 22 input del manifest e tutti i 23 file tracciati dello snapshot locale; le quattro dipendenze copiate coincidono con la head. [Verifica del coordinatore](and3/input-validation.json).

La prima consegna AND-2 affermava che entrambe le continuazioni fossero state fermate prima del modello. La rilettura corregge l’affermazione: cadbbba0 è riuscita con una seconda inferenza; soltanto 28f07e72 è stata rifiutata prima del modello.

| Inferenze riuscite e contabilizzate | Input non in cache | Input in cache | Output |
|---|---:|---:|---:|
| Diagnosi AND-2, 11a4e904 | 40.913 | 295.680 | 4.205 |
| Prima continuazione AND-2, cadbbba0 | 30.759 | 301.952 | 1.981 |
| **Totale corretto AND-2** | **71.672** | **597.632** | **6.186** |
| AND-3 riuscito, 0c6e3cc0 | 31.047 | 809.856 | 13.862 |

Le ricevute riuscite registrano subscription_included e sono pronte. L’uso consuma la quota dell’abbonamento; costUsd null non è una fattura API a zero.

AND-3 conserva tre tentativi falliti: 47bb553c per il percorso del worktree, 17dfef90 per la configurazione pubblica OpenSSL richiesta da Node, poi 43acdbc9 per inattività del monitor. **43ac ha avviato il modello:** la sua ricevuta è unavailable/unpriced e gli zeri token sono placeholder, non una misura di consumo nullo. Non è quindi disponibile un totale completo del consumo di tutti i tentativi AND-3. Le correzioni sono circoscritte; l’ultima riguarda il parametro effettivo outputInactivityTimeoutMs=300000 e il timeout totale di 600 secondi, senza ampliare i permessi. [Ricevute dei tentativi](and3/setup-receipts.json); lo snapshot running contenuto in quel file precede la ricevuta terminale separata.

I tre vecchi eventi non prezzati restano nella storia. AND-1 è ancora bloccato e openai2 in pausa. La [chiusura AND-3](closure-receipt.json), letta alle 19:34:19 Europe/Rome, registra done, worker idle, nessun run attivo, heartbeat.enabled=false e wakeOnDemand=false. Nessuna autonomia generale o capacità di chiusura universale è dedotta dai run riusciti.

## Prova browser mirata completata

Il coordinatore ha riprodotto nella UI originale in 3D l’asimmetria: p=30, f=5, schermo=6,05 mostra «a fuoco», mentre p=30, f=12, schermo=20,05 mostra «fuori fuoco» pur essendo entrambi sul bordo esatto. Il PASS del primo caso nella ricevuta indica la riproduzione del difetto osservato: il contratto fisico richiede «fuori fuoco».

La patch è applicata soltanto a un export browser isolato. Il confronto prima/dopo riguarda 1.320 file e trova una sola modifica, lente.js, con SHA candidata esatta. [Ricevuta di applicazione](browser-patch-receipt.json).

La [ricevuta browser](browser-receipt.json) è la copia JSON fornita dal coordinatore in scratch, con SHA-256 ce8cebb87016c54d228364ebe5704c938614d8381bd0e3082aebaee4e85beef1. Non è dichiarata identica nei byte a una copia Mac serializzata separatamente. Contiene undici osservazioni: due originali e **nove candidate, tutte conformi**, quattro in 3D e cinque nella modalità Tavola 2D selezionata tramite il pulsante visibile. Sulla candidata, p=30, f=5, schermo=6,05 è «fuori fuoco» in entrambe le modalità; schermo=6 è «a fuoco». I casi di immagine virtuale, infinito, fuori corsa e il default sono conformi. Il registro consoleErrors è vuoto. L’ultima osservazione risale alle 19:30:08 Europe/Rome.

Non è stata simulata la perdita WebGL; geometria, grafica e schermate non sono misurate indipendentemente. Il protocollo storico di 22 casi LAB3D-06…10 e il profilo completo restano NOT_RUN sulla nuova candidata. Un test Node focalizzato o queste osservazioni UI non rinnovano la ricevuta globale. Conservare le vecchie prove; rinnovare le attestazioni solo sulla revisione effettiva. Restano distinti CI della head, merge tree, base integrata, approvazione umana e rilascio.

## Correzione pubblicata in draft

La [draft PR #397](https://github.com/AndreaMarro/ardesia/pull/397) è aperta sulla head d8c9b0cbb1c85478c4cffb61ddf0565034105772, con un commit e due file sopra la head 4a35df2 della #395. Questa dipendenza è tecnica: passo 0,05 e focusState sono introdotti dalla #395. Il curatore ha riletto i metadati e i due blob via GitHub, verificato i Git blob SHA e confrontato i byte con il modulo e il test archiviati: identici. [Ricevuta della PR](code-pr-receipt.json).

La pubblicazione in draft non è integrazione. Le prove locali attestano i byte dichiarati; CI della nuova head, merge tree e base integrata restano da osservare. Nessun merge, rilascio o aggiornamento dei pin.

## Memoria e prossimi passi

La copia documentale deriva da 92 blob verificati di main 0910 (6,4 MB), più i tre generati originali recuperati per il diff. Nessun clone del prodotto. Baseline validate 241 nodi/870 relazioni e 33 test originali PASS. La candidata finale supera validate/build/check con 242 nodi/874 relazioni. Il controllo delle fonti dei record verifica 100 destinazioni su 246, senza errori locali; 146 remote non verificate, zero richieste HTTP. La scansione Markdown della copia parziale segnala le stesse 127 destinazioni locali assenti della baseline, senza nuovi errori: non è dichiarata una verifica completa dei link del repository. La [ricevuta di validazione memoria](memory-validation.json) distingue i controlli documentali dalle prove applicative e dai check remoti ancora da osservare. Il tentativo di stato tecnico --offline --print dichiara «non sono in un repo git»; i riscontri GitHub sono separati.

1. **WORK-CORPUS-RECONCILE:** leggere il diff e i check della [draft PR #397](https://github.com/AndreaMarro/ardesia/pull/397), head d8c9b0cb, sopra la #395. Dipendenza: ownership e normale flusso PR. Prova: patch minima, test archiviato e ricevute collegate ai byte realmente integrabili; nessun trasferimento automatico delle prove a una nuova revisione.
2. **WORK-CORPUS-RECONCILE:** rinnovare consumer e profilo completi prima dei pin. Primo passo: confrontare il protocollo storico di 22 casi con il runtime candidato. Dipendenza: runtime completo. Prova: ricevute e gate sulla revisione esatta, distinti dal test Node e dalle nove osservazioni mirate.
3. **WORK-PAPERCLIP-LOCAL-BOOTSTRAP:** approfondire la ricevuta mancante di 43ac soltanto con accounting effettivamente disponibile. Primo passo: leggere la chiusura AND-3 done e lo stato idle già attestati, senza rilanciare il job. Prova: consumo recuperato oppure indisponibilità mantenuta esplicita; nessuna riattivazione automatica di AND-1.
4. **WORK-MEMORY-MAINTENANCE:** consegnare questa memoria nel normale flusso PR/check e rileggerne la disposizione. Primo passo: applicare la patch sulla base canonica corrente e risolvere eventuali delta senza sovrascrivere altre linee. Prova: record, RUNLOG e NEXT coerenti, viste generate e check sulla head effettiva.

I passi organizzano il lavoro esistente e non autorizzano spese, messaggi a terzi, promozione di DRAFT o produzione.
