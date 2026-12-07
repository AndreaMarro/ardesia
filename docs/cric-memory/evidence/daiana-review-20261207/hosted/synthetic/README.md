# Collaudo HTTPS della candidata Daiana · PASS

Lo script `run-hosted.mjs` avvia un Chromium di test in un contesto effimero e isolato. Non usa il browser personale. Accetta soltanto l'origine HTTPS della candidata indicata dal coordinatore e un commit completo: una destinazione immutabile `officina-di-fisica-….vercel.app` oppure l'alias esatto `cric-daiana-andreamarro.vercel.app`. L'origine deve sempre coincidere con quella dello share link privato. Si ferma prima dei tentativi sintetici se `/api/state` non dichiara `verifica` o se il commit differisce.

**Esecuzione autorizzata conclusa: 15 gruppi PASS** il 7 dicembre 2026, dalle 12:34:23 alle 12:37:01 Europe/Rome (11:34:23–11:37:01 UTC), con Chromium `153.0.8010.0`. L'origine verificata è `https://cric-daiana-andreamarro.vercel.app`; il commit atteso, osservato all'inizio e riconfermato alla fine è `76072e798031e168569f8437b6faaf5e963382e5`.

La ricevuta corrente è [report.json](runs/candidate-76072e79-proxy-trust/report.json). `preparation.json` conserva il checkpoint storico `PREPARED_NOT_RUN` precedente all'autorizzazione: non è il risultato finale. I report di esecuzione e le schermate sono conservati senza modifiche. `PUBLIC-MANIFEST.json` elenca con SHA256 i soli file destinati alla pubblicazione.

Lo script non salva link con query, cookie, storage state o HAR e blocca richieste verso altre origini. Le prove contengono origine, commit e percorsi privi della query privata di accesso. Nessun partecipante umano: il test crea un quaderno sintetico attraverso l'API demo esistente solo dopo aver verificato la modalità `verifica` e la SHA completa. Al termine richiede il logout di quella sola sessione e chiude il Chromium effimero.

Riusa fonti del progetto identificate in `preparation.json`: contratto della release, percorso quiz/recupero HTTPS, controllo R1.2, test dell'hub recuperato e controllo browser Dots C2. Le funzioni `reused-*.mjs` mantengono le asserzioni selezionate, adattando avvio del server e contesto alla candidata. C2 riusa sei riscontri iniziali e una sola riprova, senza attribuirsi la vecchia esecuzione completa di dodici varianti. Le impronte dei 13 PDF nativi e dei due PDF Dots sono preparate senza scaricare o rigenerare alcun file; il nuovo quaderno C5 ha 25 pagine, il pilota ottica due.

## Risultato e limiti

Sono passati: health/manifest e stato di verifica; accessi nativi C1–C6 e apertura reale delle sei pagine; confronto byte per byte tramite SHA256 dei 13 PDF nativi e dei due PDF Dots; catalogo DRAFT da 4913 record e sei quesiti resi con soluzione; prototipo C2 con sei feedback iniziali e una riprova; appunti dell'hub con reload, modifica ed esportazione; quiz C1 con feedback sul segno e ripresa; percorso R1.2 con due strutture, feedback, salvataggio nel Core e ripresa dopo reload. Le viste campionate non hanno overflow orizzontale a 390 CSS px; R1.2 verifica anche 320 px. Non sono emersi errori JavaScript di pagina, risposte HTTP di pagina con stato almeno 400 o richieste fuori origine rilevate dal driver.

Il corpus resta DRAFT: le approvazioni umana e scientifica risultano `NOT_RUN`. Sei esempi visualizzati non certificano la correttezza scientifica dei 4913 record. Le prove usano un solo Chromium sintetico e viewport CSS, non telefoni fisici né una matrice completa di browser. Il prototipo C2 si azzera intenzionalmente al reload e non viene presentato come salvataggio nativo nel Core. L'esportazione dell'hub conserva riferimenti e metadati degli allegati, non il loro contenuto. Non sono richieste alla produzione e non modificano i sorgenti applicativi.

## Due arresti di ambiente conservati

| Ricevuta | Ora UTC | Confine | Esito |
| --- | --- | --- | --- |
| `runs/candidate-76072e79/report.json` | 11:30:48 | Accesso protetto iniziale | `ERR_EMPTY_RESPONSE`: il browser non applicava esplicitamente il proxy del runtime. |
| `runs/candidate-76072e79-proxy/report.json` | 11:32:49–11:32:56 | Accesso protetto iniziale | `ERR_CERT_AUTHORITY_INVALID`: mancava nel profilo Chromium isolato la CA già configurata nel runtime. |
| `runs/candidate-76072e79-proxy-trust/report.json` | 11:34:23–11:37:01 | Percorso completo | PASS, 15 gruppi; SHA iniziale e finale identica. |

I primi due tentativi si sono fermati durante la navigazione iniziale, prima di health/state e prima di qualunque POST dell'harness: zero quaderni demo creati e zero scritture applicative da quei tentativi. I report originali restano immutati; il link privato è già oscurato. Il driver finale applica il proxy già configurato nel runtime e importa la sua CA pubblica in uno store NSS temporaneo dedicato al test. Il fingerprint della CA è registrato nel rapporto; TLS rimane verificato, senza ignorare errori di certificato. Il profilo personale non viene usato né modificato. La directory `private-runtime-trust` e il diagnostico locale `network-boundary.json` sono esclusi dalla pubblicazione.

## Ordine e primo errore

1. Accesso protetto, health e manifest con SHA esatta, modalità `verifica`.
2. Quaderno sintetico attraverso l'API demo esistente; nessun account reale.
3. Apertura delle pagine native C1–C6 e overflow a 390 px.
4. Consegna dei 13 PDF nativi e confronto SHA256 con i file locali.
5. Consegna dei due PDF Dots in `/materiali-revisione/` e confronto SHA256 con le edizioni sorgente da 25 e due pagine.
6. Catalogo DRAFT da 4913 record e un quesito visualizzato con soluzione per ciascun corso.
7. Prototipo C2 portata: sei riscontri iniziali distinti, una riprova con risposta e controllo coerenti, assenza di overflow a 390 px e azzeramento previsto dopo reload.
8. Note dell'hub, reload, modifica ed esportazione.
9. Quiz nativo C1, feedback sul segno e ripresa dopo reload.
10. R1.2: due layout, feedback, salvataggio e ripresa dal Core; health finale invariato.

Alla prima frontiera fallita conserva rapporto parziale e, dopo aver accertato la modalità di verifica, una schermata. Non prosegue agli altri casi. Chiude la sola sessione demo creata. Un campione del catalogo non certifica la correttezza scientifica dell'intero corpus, né sostituisce la revisione umana.

## Riproduzione autorizzata

Per una nuova esecuzione il coordinatore deve indicare la candidata e il file privato correnti. Il file può contenere l'URL in testo semplice oppure un oggetto JSON con campo `url`, `shareableUrl`, `shareableLink` o `link`. Non incollare il link nella riga di comando. Il comando eseguito usa questa forma; scegliere una directory di evidenze nuova per conservare i risultati precedenti.

```sh
CRIC_RUN_HOSTED=AUTHORIZED \
CRIC_TARGET_ORIGIN='https://cric-daiana-andreamarro.vercel.app' \
CRIC_EXPECTED_COMMIT='76072e798031e168569f8437b6faaf5e963382e5' \
CRIC_SHARE_LINK_FILE='/percorso/privato/share-link.txt' \
CRIC_EVIDENCE_DIR='/workspace/scratch/85e1051e6e7d/hosted-checks/runs/candidata' \
node /workspace/scratch/85e1051e6e7d/hosted-checks/run-hosted.mjs
```

`CRIC_APP_ROOT` può selezionare il checkout locale corrispondente; serve la dipendenza Playwright del progetto. `ASTRA_CHROME` può selezionare un eseguibile; il valore predefinito è l'adapter Chromium funzionante della precedente sessione. Il driver usa gli eventuali proxy e CA già configurati nel runtime; l'importazione della CA richiede `certutil` e uno store NSS isolabile. Le impronte delle fonti e dei moduli riusati sono controllate prima dell'accesso. Il rapporto finale e le schermate sono scritti soltanto nella directory di evidenza indicata. Non viene modificato alcun file del repository.

Le 18 schermate pubblicabili rappresentano sei corsi, sei esempi di corpus, C2, hub, quiz/recupero e R1.2. Sono schermate del contenuto pagina, senza barra degli indirizzi. Due esempi (hub mobile e ripresa R1.2) sono stati anche esaminati visivamente dopo l'esecuzione. La scansione dei file nella allowlist verifica l'assenza del link privato e dei suoi valori sensibili, anche codificati. La scelta dei file è esplicita: non copiare ricorsivamente la directory dei run.
