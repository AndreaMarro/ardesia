# Riprendere un errore più tardi

11 dicembre 2026, Europe/Rome. Candidata sul ramo `feat/cric-recupero-rinvio-20261211`, base prodotto `bbcac2884df669871c2f19eaed1df1f004d672d0`. Autore applicativo: root. Review funzionale e preparazione delle osservazioni: independent_verification, agente nativo distinto.

## Comportamento e compatibilità

Nel diario di studio si può scegliere **Riprendi più tardi** e poi **Riprendi adesso**. La scelta persiste nell’archivio esistente per utente, run e indice del tentativo. Non cambia risposte, aiuti, punteggi, edizioni o le evidenze di riuscita. Il tentativo originale e la cronologia restano leggibili anche durante il rinvio. La pagina Oggi esclude la ripresa automatica dei run rinviati e i suggerimenti per gli errori rinviati. La scelta può essere annullata senza generare un tentativo nuovo.

La migrazione SQL006 aggiunge una sola tabella con chiavi esterne agli utenti e ai tentativi. I contratti v1 e v2 mantengono la struttura precedente. Il consumer studente usa v3, che aggiunge `recoveryChoice` a ciascuna voce e l’elenco `deferredRuns` relativo a tutte le pagine. La scrittura richiede sessione corrente e un errore di proprietà dell’utente in un corso a cui ha accesso. Richieste su altre persone, corsi revocati, prove sigillate, sessioni obsolete e payload inattesi sono respinte. Ripetere la stessa scelta conserva la sua data.

Le etichette descrivono gli **aiuti registrati**, senza dedurre autonomia. Le due frasi server riprendono esattamente la proposta #424, commit `1f01837dbbc94c64321bec93fa5c347ac1b66441`; la PR precedente conserva il proprio esito finché questa candidata non è integrata. Non cambia il criterio che riconosce le evidenze.

## Controprove già eseguite

Quattro test HTTP del diario, tre test di migrazione e nove test delle priorità Node passano. La revisione indipendente in Chromium a 320/390/1440 ha provato rinvio, reload, ripresa, errore 503 e passaggio esplicito C2-Q044→C2-Q041. Hash e righe dello storico originale restano identici attraverso le scelte. La prima esecuzione trovava che Oggi preferiva un run aperto e ignorava il rinvio: il difetto è stato riprodotto e corretto tramite l’elenco completo dei run rinviati, anche fuori dalla prima pagina.

Il [collaudo della preview ospitata](hosted-proof/HOSTED-PR430.md) sulla head `04043e590496cd072a81ea57d34317e1be5b9c31` verifica anche uscita e nuovo accesso, isolamento fra due utenti sintetici, contratti precedenti e compatibilità di rollback. Il precedente fallimento del test vincolato alla vecchia epoch è conservato: la [nuova raccolta](EPOCH.md) mantiene quel test sulla sua installazione storica esatta e aggiunge verifiche distinte sul runtime corrente.

## Nuova raccolta delle prove

[Manifest e request](current-observations/expected-runtime-manifest.json) e [preparazione](preparation-receipt.json) fissano 538 input e runtime `fd7a3e6aee0ccf14e8e2ce4c67a913473be9bd1a9fdf86b83b696fb408c86639`. Undici input differiscono dalla precedente epoch; nessun file dei contenuti cambia. La dipendenza installata dal lock è parte dell’impronta. I nove protocolli scientifici e le due raccolte di layout usano i producer e gli oracoli precedenti, con nuovi percorsi e output. Il workflow `cric-recovery-observations-20261211.yml` è limitato ai push di questo ramo e non pubblica o approva contenuti. La raccolta dei 219 pacchetti usa il runner originale, con il suo limite di quattro worker.

Le prove nuove, la revisione dell’adapter di epoch, il confronto ETL fresh/incrementale, la coesistenza e la CI della SHA effettiva restano gate separati. La preparazione non è una ricevuta PASS e non rinnova firme umane. Le ricevute e i report precedenti devono essere conservati byte per byte.

## Installazione dell’archivio

Non usare `initialize()` in produzione: include l’adozione delle sei soluzioni di seed e non è una migrazione di solo schema. Il percorso richiesto è backup privato, dry run della sola migrazione SQL su copia, confronto di tutte le tabelle precedenti, poi applicazione transazionale sotto il lock già fornito dall’archivio Neon. Occorrono schema iniziale 5, tabella nuova vuota, edizioni e tentativi invariati. Nel database ospitato cambia inoltre il solo marker `settings.hosted_schema`, da 5 a 6; il confronto delle tabelle precedenti ammette esclusivamente questa differenza prevista. Nessuna migrazione di produzione è stata eseguita durante la preparazione. Il ritorno al runtime precedente deve preservare le scelte già registrate.
