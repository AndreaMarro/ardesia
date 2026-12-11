# Paperclip e sciame — stato nativo

Registrazione: 2026-12-11T10:44:39.801248+01:00. API osservata fra 2026-12-11T10:40:32.803211+01:00 e 2026-12-11T10:42:26.791194+01:00. Diagnosi in sola lettura.

**Paperclip è acceso, lo sciame non sta lavorando.** Il processo Node PID 17989 ascolta sulla porta loopback 3100; tutte le 12 letture native rispondono 200. Dei 30 agenti,27 sono idle e 3 paused. Nessun agente running e nessun run running/queued negli ultimi 100 restituiti. L’ultimo run resta AND-290, concluso alle 03:52:35 CET dell’11 dicembre.

Tutti i 30 timer heartbeat sono disabilitati. I soli due wakeOnDemand=true appartengono a vision e openai2, entrambi in pausa: vision per setup, openai2 per pausa manuale. Luna link/QR è la terza pausa, registrata all’01:31:39 CET; pauseReason è nullo e i suoi ultimi run risultano adapter_failed. Non attribuiamo una causa amministrativa che l’API non espone.

Le quattro campagne locali osservate erano scadute il 10 dicembre alle 23:00; il contratto dell’ultimo rapporto è scaduto oggi alle 04:16:49. Nessuno dei quattro STOP controllati è presente. Quindi i limiti di avvio e i timer spenti spiegano perché il servizio acceso non produca nuovo lavoro automatico; non risulta un tetto economico esaurito.

Il progetto ha 289 ticket restituiti: 246 done, 29 in_review, 8 blocked, 4 backlog, 1 todo e 1 cancelled, nessun in_progress. L’unico todo è AND-282, non assegnato, con riferimenti ancora a vecchie candidate; non è un incarico pronto da inviare. La piccola attività libera è preparare la sua rettifica documentale sulla base delle ricevute correnti, senza modelli o rilanci. La bozza separata non è stata applicata.

Il budget overview registra 3, 88542348USD, cap progetto 10USD e azienda 12USD, status ok e nessun incidente attivo. Non è un saldo provider o una fattura. La qualità dei costi rimane distinta: la prima pagina di data-quality contiene 25 missing_price e segnala altre pagine. I 3 pendingRunCount sono receipt_unavailable; la lettura dei run esatti conferma 1 succeeded e 2 cancelled, tutti terminati. Non sono tre agenti in coda.

Nessun invio, modello, riavvio, modifica di configurazione o budget. Il passo successivo è un incarico circoscritto su un residuo reale e un contratto nuovo, con owner, versione, prova e limite già verificati; non riaccendere tutto lo sciame o riusare i contratti consumati.
