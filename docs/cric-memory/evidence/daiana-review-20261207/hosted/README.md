# Prove della candidata ospitata per Daiana

Candidata applicativa `76072e798031e168569f8437b6faaf5e963382e5`, deployment Vercel `dpl_CFQVA3KgDSKk8pDuxAyZvwvHL5ym`, ambiente preview protetto. Ingresso: [quaderno della revisione](https://cric-daiana-andreamarro.vercel.app/daiana/). La SHA dell'applicazione resta immutata mentre questo ramo documentale conserva le prove successive alla pubblicazione.

## Stato delle prove

La [ricevuta Vercel](deployment.json) documenta READY e build. Il [preflight HTTP](http-preflight.json) verifica health, stato e manifest con SHA frontend/backend corrente e modalità `verifica`. Il [percorso nel browser connesso](live-browser.json) comprende ingresso protetto, C2, Studio, quaderno sintetico e persistenza dopo reload. Lo [screenshot del quaderno della revisione](hub-live-desktop.jpg) è stato osservato nel browser reale e ispezionato dal curatore; non rappresenta una valutazione umana.

Il [report sintetico finale](synthetic/runs/candidate-76072e79-proxy-trust/report.json) è **PASS in 15 gruppi** il 7 dicembre, dalle **12:34:23 alle 12:37:01 Europe/Rome**, su Chromium `153.0.8010.0`. SHA attesa, osservata e finale: `76072e798031e168569f8437b6faaf5e963382e5`. Zero errori di pagina, zero richieste fallite e nessuna richiesta esterna intercettata. Zero partecipanti umani; nessuna osservazione dell'apprendimento.

| Ambito effettivamente provato | Copertura e limite |
| --- | --- |
| Versione e accesso | Health, manifest, modalità `verifica`, quaderno sintetico; nessun account reale o chiamata alla produzione. |
| Sei corsi | Apertura C1–C6 a 390 CSS px; non una revisione di ogni risorsa o una prova su telefono fisico. |
| PDF | 13 nativi e due Dots consegnati, confronto dimensione/SHA-256; C5 Dots 25 pagine `601f172d…` distinto dal 24 pagine della ricevuta storica. |
| Corpus | Catalogo DRAFT da 4.913 record: 4.606 quesiti, 302 schede e cinque casi C6; sei esempi resi, uno per corso. Nessuna approvazione scientifica complessiva. |
| C2 | Sei feedback iniziali e una riprova coerente; prototipo separato, reset previsto al reload, nessuna persistenza Core attribuita. |
| Hub e quiz | Appunti, impressione, modifica, reload, export con soli metadati degli allegati; quiz nativo con errore di segno e ripresa. |
| R1.2 e Core | Due strutture, feedback specifici, salvataggio/ripresa reale e allineamento dato/colore/forza; viste a 390 e 320 CSS px. |

Il [dossier dell'harness](synthetic/README.md) conserva i dettagli, le fonti/hash degli script e i due arresti iniziali di ambiente: `ERR_EMPTY_RESPONSE` senza proxy applicato; poi `ERR_CERT_AUTHORITY_INVALID` per la CA assente nel profilo isolato. Entrambi precedono health/state e qualunque POST/demo: zero scritture applicative. La correzione usa proxy e CA già configurati dal runtime, mantenendo TLS verificato; nessun profilo personale viene modificato. La [allowlist originale](synthetic/PUBLIC-MANIFEST.json) identifica 28 file, comprese 18 schermate, tre report e i moduli dell'harness. Sono copiati soltanto quei file e il manifest; profili, cookie, storage state e directory di trust private sono esclusi. La preparazione `PREPARED_NOT_RUN` rimane uno snapshot storico, distinto dal risultato finale.

## CI terminale della candidata

La [ricevuta CI](ci-status.json), osservata alle 12:10:08 UTC, contiene 29 nomi distinti di check, 30 esecuzioni riuscite (PR contract due volte) e otto run SUCCESS, compreso il corpus. Sono esiti automatici, distinti dai 15 gruppi hosted e dall’accettazione umana. I cinque profili HTTPS sono smoke della release pubblica storica ac3084e0, non verifiche di questa preview. La memoria è stata integrata con PR392; il failure web emerso sul suo merge main8a2f è conservato nel [seguito separato](../ci/README.md), senza trasferire il verde della candidata a main.

## Inventario delle attività e limite della revisione

La [riconciliazione per ID](open-activity-reconciliation.json) distingue **385 attività storiche uniche = 302 schede registrate + 83 attività non completamente revisionate**. Tutte le 83 sono presenti nei sorgenti nativi della candidata: C2 22, C3 27, C4 21, C5 13. Sono fuori dal catalogo separato delle 302 schede, non contenuti scomparsi. La ricevuta collega ID, titolo, edizione, file/hash e route; il curatore ha riconfermato unicità, conteggi e hash dei quattro file sorgente. Le 83 interazioni individuali hosted non sono state collaudate e la presenza non chiude la revisione scientifico-editoriale.

## Accesso e ripristino

L'alias anonimo redirige all'accesso Vercel. Il grant privato corrente scade il **14 dicembre 2026 alle 12:28:07 Europe/Rome**; l'alias permane. I token, cookie e link con credenziali sono esclusi da questo dossier. La protezione SSO del progetto risulta `all_except_custom_domains`; il coordinatore ha riconfermato domini custom assenti e configurazione del progetto invariata dal 3 dicembre.

Per tornare a questa preview dopo una revisione successiva, riassegnare **solo** l'alias `cric-daiana-andreamarro.vercel.app` al deployment `dpl_CFQVA3KgDSKk8pDuxAyZvwvHL5ym` e verificare `/api/health` e manifest alla SHA `76072e79`. Per ritirare l'accesso, revocare il grant temporaneo. Queste sono istruzioni per un eventuale ripristino, non azioni già eseguite. Nessuna modifica dell'alias di produzione o migrazione database è necessaria; la produzione rimane sulla release precedente secondo il riscontro del coordinatore.

Il [manifest](manifest.json) identifica origine, dimensioni e SHA-256 dei file. Il primo deployment fallito per dimensione è conservato nel checkpoint e nel ramo prodotto; non è il deployment corrente. Accettazione scientifico-editoriale, decisioni di Andrea/Daiana e lancio commerciale restano separati dalle prove tecniche.
