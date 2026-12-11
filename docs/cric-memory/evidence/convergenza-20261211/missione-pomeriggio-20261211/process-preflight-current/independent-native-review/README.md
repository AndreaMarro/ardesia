# Review indipendente della candidata Paperclip board-only

**GO circoscritto alla candidata offline e alla successiva verifica in istanza isolata. Nessun rilievo bloccante nel perimetro del primo dispatch di un processo dedicato, privato e verificato come isolato.** Il giudizio non attesta un pilot nativo riuscito, installazione, recupero generale senza duplicazioni o idempotenza dell’intero scheduler.

Registrazione: 2026-12-11T16:04:37+01:00, Europe/Rome. Revisore: ruolo nativo Codex Sol 6.1 medium. Patch esaminata: `26128277e1356354e6970ae4132b8bdd9329a4de857f915a5c3f77976a2ad78d`, build Paperclip 2026.1207.0. Nessuna scrittura in mission-report, nessuna installazione, chiamata Paperclip, assegnazione, restart, inferenza o ripetizione del pilot.

## Identità verificata e prove

Ho ricevuto da runtime i due JS originali completi e li ho verificati localmente: recovery `288ff53d771b5016558803b76029ec906e4dc2070c51414b1354c7df56ca5582`, route issue `bbbfd0f1ac76b9c71bc64e381173a75f46e4867b233cab434eb97c48799d1927`. Ho rigenerato una copia della candidata in questa sottocartella: patch, pin e slice risultano identici a quelli sottoposti a review. Le due nuove impronte coincidono con il manifest dell’autore. `node --check` passa su entrambi i JS completi modificati. La [ricevuta di verifica](source-verification.json) conserva il confronto.

Ho riprodotto i sei test Node dell’autore e aggiunto sette controprove mirate: **13 test complessivi, tutti PASS**. I [risultati](test-results.txt) distinguono i due harness. Gli estratti sono byte-identici a quelli ricavati nuovamente dai JS completi; l’enqueue e le letture di agente/guardie sono sostituiti da registratori o stub. Non si tratta di una prova dell’intero server con database e scheduler reali.

## Comportamento sostenuto dal codice

La nuova esclusione è nel ramo `todo` senza alcun `latestRun`, dopo le guardie già esistenti di onboarding, wake accodato e budget. Richiede `visibility=private`, `scope=board`, `parentId=null`, assegnatario corrispondente, agente della stessa azienda, adapter `process` e flag esattamente booleano `explicitBoardAssignmentOnly=true`. Per tale caso il recovery non genera il wake di sistema concorrente. Il ramo della route conserva il proprio enqueue originario e aggiunge `triggeredBy` dall’attore della richiesta; l’attore agente resta agente, senza trasformarsi in board.

Con l’interleaving provato, il codice originario produce due intenzioni di enqueue — recovery sistema e route — mentre la candidata opt-in ne produce soltanto una dalla route board. Questa è la proprietà dimostrata; i test non verificano il conteggio persistente delle richieste native dopo tutti gli altri meccanismi del server. Il test sull’assegnazione invariata assume il booleano `assigneeChanged=false`; ho letto anche il calcolo reale basato sulla differenza fra assegnatari prima/dopo, ma non ho simulato mutazioni DB concorrenti.

Opt-out, adapter con provider, azienda differente, task aperto, task figlio, scope non board, flag falso o stringa e assegnatario non corrispondente conservano il recovery del ramo originario. Le controprove confermano che budget bloccato, wake già accodato e onboarding interrompono prima del nuovo lookup agente. Il diff non cambia le altre corsie recovery o la funzione del budget. L’aggiunta del metadato `triggeredBy` interessa anche i normali eventi di assegnazione della route; i controlli di ammissione e budget a valle non sono stati rieseguiti come sistema completo.

Il guard worker non è modificato: SHA-256 `bb099f2784eab31fd8aae1a093373418794b16a0704796b9089774038762bc36`, uguale al pin della review v2. Le verifiche di sorgente board, identità run/task, singolo wake non accorpato, assenza di retry e grafo isolato precedono il claim e il checkout. Questo controllo è stato letto e confrontato per hash; non ho creato un nuovo run.

## Limiti concreti e precondizioni del GO

1. **Isolamento completo separato.** L’helper esclude i task con padre, ma non controlla figli o dipendenze. Una controprova con dipendenze continua a essere esclusa dal recovery iniziale. Il GO riguarda quindi il processo dedicato con task autonomo e grafo isolato verificati dal preflight e dal worker; il flag non è una validazione generale della topologia. Non estendere il risultato ad altri task assegnati allo stesso processo senza rivalutarli.
2. **Crash prima dell’enqueue: chiusura sicura con perdita di liveness.** Se la route si interrompe dopo l’assegnazione e prima dell’enqueue, il recovery opt-in non crea un evento sostitutivo, anche ripetendolo. La controprova produce zero enqueue; un processo ordinario nello stesso scenario ne produce uno. Non esiste qui una consegna durevole, un’intenzione transazionale o una ripresa automatica garantita. Il documento dell’autore è stato corretto per attribuire questa conseguenza alla candidata opt-in.
3. **Primo dispatch soltanto.** Il nuovo guard non è raggiunto quando esiste già un run. Retry, riaperture, commenti, recovery successivo e comportamento dopo il terminale restano nei rami originari; non è provata una proprietà di esecuzione unica generale. Una seconda esecuzione nativa, anche se il worker non scrivesse, deve restare conteggiata come tale.
4. **Il prossimo riscontro deve essere nativo e isolato.** Occorre verificare configurazione effettiva del processo, autenticazione board, singolo evento e run persistenti, provenienza e diagnostiche non troncate, consegna prima del terminale e contabilità separata. Questo è il confine del giudizio offline, non un’autorizzazione implicita a installare o rilanciare il pilot.

Non ho individuato un difetto nuovo che richieda modificare la patch prima di una prova in istanza isolata entro queste precondizioni. La nuova candidata evita il conflitto iniziale osservato in AND-292 senza indebolire i controlli del worker; le sue garanzie restano più strette di un sistema generale di dispatch idempotente.
