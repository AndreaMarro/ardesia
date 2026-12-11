## Tre verifiche CRIC — chiusura dell’11 dicembre 2026

Responsabile: root. Registrazione del resoconto: 11 dicembre 2026, ore 10:39:33 CET (Europe/Rome). Date di eventi e osservazioni distinte sotto.

### Integrazione e verifica

- **#425 pubblicata su https://cric.studio/**: merge `b8dd41d8d1c19555565e5803d464a38cc6ccb47f`; deployment `dpl_3jNrSjzLC7qw7UxoXkxJrztxaYTR`. Alias corretto osservato alle 09:18:40 CET. Verifica HTTP 09:18:42–44: 27 file con hash conformi e otto esclusioni 404.
- **Percorso pubblico dopo il rilascio, 09:20:32–49 CET**: WebKit e Chromium a 390 × 844 px, libro a pagina 73 → prova C2 → spiegazione → ritorno dal link e con Indietro, pagina 73 conservata. Nessun errore di pagina/console/HTTP né overflow negli stati misurati. Sono browser emulati, non una prova umana su telefono fisico. La correzione conserva apertura e pagina del libro; nel percorso provato la spiegazione C2 si richiude con Indietro.
- **#426 integrata** alle 10:29:38 CET nel merge `69d5089faa2e7e99f036762aa01fe871623e1bf5`, head revisionata `0763b961211861e5a3e3a8019f5d722a9a34e3b1`. Merge ordinario vincolato alla head, nessun bypass. Prima del merge: stato CLEAN e ultime esecuzioni per nome 10 SUCCESS, CodeRabbit SKIPPED.
- **CI sul merge esatto**: [ci 48754586992](https://github.com/AndreaMarro/ardesia/actions/runs/48754586992) e [CRIC memory 48754586932](https://github.com/AndreaMarro/ardesia/actions/runs/48754586932), entrambe SUCCESS, **8/8 job riusciti**. Ultimo job concluso alle 10:35:56; osservazione terminale alle 10:36:17. Lettura dei sorgenti alle 10:30:15: checkout pulito e albero dei file identico fra head revisionata e merge.

### Risultati didattici e limiti

| Verifica | Risultato attestato | Limite |
| --- | --- | --- |
| Sei nuove spiegazioni C1–C6 | Lettura nativa in sola lettura alle 08:49:07: tutti i sei target live v1, candidate v2 nei sorgenti `bbcac288`; 991 heads, 991 versioni e 13 fascicoli invariati. | Nessuna adozione v2. La visita con un account iscritto non è ancora attestata. Il manuale integrale statico è distinto dai 13 fascicoli. |
| C2 facoltativo, Q044 → Q041 | Stesso codice del runtime pubblicato, ambiente isolato con utente sintetico. Payload v1 corrispondenti allo snapshot di produzione. Torna al quaderno e ricarica conservano primo tentativo e retest; il risultato successivo non riscrive l’errore precedente. | Nessun comando esplicito di rinvio persistito. La categoria proposta non dimostra la causa personale dell’errore. Risultato circoscritto alla coppia provata. |
| Diversità del ragionamento | Q044: ripartizione delle portate senza accumulo, risultato 22 mL/s. Q041: accumulo nel tempo, risultato 3 L. | Non è certificata ogni coppia del catalogo. #424 modifica due frasi server e non introduce questo comportamento. |
| Primo pilot NotebookLM C2 | Profilo Andrea autorizzato; nove fonti selezionate, una domanda nuova su due tubi identici in serie/parallelo a pari Δp nel modello di Poiseuille; rapporti parallelo/serie corretti e citazione 6 C2-dispensa.pdf aperta. | Non è la prova di un secondo studente. Nessun import, nota, invito o condivisione. I 18 input preparati restano un lotto separato non eseguito. |

**Accesso iscritto:** browserAuth ha restituito unavailable; l’UI osservata prima della lettura dell’orologio delle 10:28:29 mostra il login ordinario. È un limite dello strumento disponibile, non la dimostrazione di un malfunzionamento del login del prodotto. Per completare: account già abilitato → Microcorsi → Fascicoli PDF → Esercizi con soluzioni C1–C5 e Simulazioni C6, senza avviare o riprendere prove. I PDF non stampano la versione del singolo quesito; la v1 è attestata dall’archivio.

### Errori conservati e rettifiche

Il primo PR contract ha fallito alle 09:31:12 per il campo owner con un ruolo operativo anziché un login GitHub. Corretto soltanto il corpo della PR al login dell’autore osservato, AndreaMarro; [nuovo contratto SUCCESS alle 09:36:57](https://github.com/AndreaMarro/ardesia/actions/runs/48746383476/job/149850933808), stesso head. Il vecchio FAIL resta nella cronologia.

Il [primo job web](https://github.com/AndreaMarro/ardesia/actions/runs/48745517018/job/149848022867) è fallito alle 09:32:59 per HTTP 403 del repository APT Microsoft durante l’installazione delle dipendenze browser; i collaudi successivi erano SKIPPED. Un solo nuovo tentativo del job, senza modifiche a codice, workflow o protezioni: [SUCCESS alle 09:42:42](https://github.com/AndreaMarro/ardesia/actions/runs/48745517018/job/149850939970). Il successo successivo non modifica l’esito originale.

Nel dossier sono conservati anche i primi errori dei protocolli C2/mobile e la correzione del raccoglitore che classificava genericamente i 3xx. Nel percorso pubblico concluso, quattro risposte 304 senza Location sono risposte di cache; nessun redirect 301/302/303/307/308 osservato. Non è stato attribuito retroattivamente uno status preciso al primo errore che non l’aveva registrato.

### Riferimenti e coordinamento

- [Dossier integrato: prove, ricevute, originali e perimetro](https://github.com/AndreaMarro/ardesia/blob/69d5089faa2e7e99f036762aa01fe871623e1bf5/docs/cric-memory/evidence/convergenza-20261211/percorsi-20261211-0847/README.md).
- [Rilascio #425 e prove pubbliche](https://github.com/AndreaMarro/ardesia/blob/69d5089faa2e7e99f036762aa01fe871623e1bf5/docs/cric-memory/evidence/convergenza-20261211/release-425/README.md).
- [Convergenza e incarichi](https://chatgpt.com/space/page_d508e072e97c8191adc5e8ce4573dd8a), sequenza 91; [Mappa](https://chatgpt.com/space/page_fd335b009744819183a6b600bcdde880), sequenza 29. Modifiche lette nuovamente e hash corrispondenti; fotografie precedenti conservate.

La memoria mantiene 251 nodi e 926 relazioni, 33 test locali PASS; 1.362 destinazioni, 936 verificate localmente, zero errori noti e 426 non verificate dal crawler. Le sei v2, #424, libro #405 e cache-write conservano titolari e gate separati. Nessuna approvazione umana attribuita.

Osservazione delle automazioni alle 10:30:44: presidio orario paused/is_enabled=false, ultimo aggiornamento 08:43:44; rapporto delle 10 completed alle 10:06:30, consegna al destinatario unknown. Nessuna automazione riattivata o duplicata. Queste automazioni e i collaboratori della sessione non sono lo sciame Paperclip: la nuova richiesta di Andrea su Paperclip viene verificata separatamente con osservazioni native correnti, senza attribuirgli i test di questa consegna.

## Paperclip e sciame — aggiornamento del 11 dicembre 2026, ore 10:46:49 CET

Nuova richiesta di Andrea ricevuta durante la chiusura. Diagnosi in sola lettura di root/mobile_journey_test; root ha letto rapporto, ricevuta completa e manifest. Osservazione API: **10:40:32.803–10:42:26.791 CET**; processo riconfermato alle **10:44:39.746**. Dodici GET native, tutte HTTP 200; nessuna richiesta a modelli, invocazione di worker, modifica di ticket, configurazione o budget.

**Paperclip è acceso; lo sciame non sta lavorando nella fotografia osservata.** Processo Node in ascolto su loopback 3100. Tutti i 30 stati agenti: 27 idle, 3 paused, zero running. Nessun run running/queued negli ultimi 100 restituiti; ultimo run AND-290 concluso alle **03:52:35 CET**. Tutti i 289 ticket del progetto restituiti: 246 done, 29 in_review, 8 blocked, 4 backlog, 1 todo, 1 cancelled; zero in_progress.

| Elemento | Stato osservato |
| --- | --- |
| Timer heartbeat | 0 abilitati su 30 |
| Attivazione su richiesta | Solo vision e openai2 hanno wakeOnDemand=true; entrambi paused |
| Motivi delle pause | vision: setup; openai2: manual; Luna link/QR: pauseReason nullo, ultimi run adapter_failed, causa amministrativa non accertata |
| Campagne locali controllate | Quattro, tutte scadute il 10 dicembre alle 23:00 CET |
| Contratto dell’ultimo rapporto | Scaduto l’11 dicembre alle 04:16:49 CET |
| File STOP controllati | Quattro percorsi, nessun file presente |
| Unico todo | AND-282 non assegnato, senza checkout/run, riferimenti ancora a #405/#406/#407 |

**Costi:** overview nativa 3,88542348 USD contabilizzati, limite del progetto runtime 10 USD e dell’azienda 12 USD, stato ok e nessun incidente attivo. È un contatore interno, non un saldo provider o una fattura. La vista qualità dei costi rimane incompleta: la prima pagina contiene 25 eventi missing_price e hasMoreEvents=true, mentre le policy overview riportano unpricedEventCount=0. I tre pendingRunCount corrispondono a receipt_unavailable su **un run succeeded e due cancelled, tutti terminati**: non sono esecuzioni in attesa di partire. Nessuna attestazione di riconciliazione completa o nuovo via libera alla spesa.

È pronta una **bozza non applicata** per raccordare AND-282 alle consegne e ai residui effettivi. Il riavvio deve partire da un incarico libero e aggiornato con responsabile, input/versione, risultato, controprova e contratto nuovo entro i limiti vigenti; i contratti scaduti o consumati restano tali. La diagnosi non ha riattivato timer o modelli. Il lavoro delle tre verifiche CRIC è degli agenti di questa chat, distinto da Paperclip e dalle automazioni ChatGPT.

Provenienza: dossier locale `paperclip-current-20261211-1042`, 16 file nel manifest; ricevuta SHA-256 `04059b9fa10dddc7beb82140f0aba4da3f1d4f2eefe4fa7e6483326ff2d182ad`; manifest SHA-256 `36305b027b01d604892e33e4ef0e8e8295f33b307c41bf1fe0e1a42a7014df90`. Limiti: ultimi 100 run, prima pagina dei problemi di costo, nessuna causa amministrativa inventata per Luna.
