# Consolidamento della sessione CRIC dell’11 dicembre 2026

**Registrazione: 2026-12-11T11:16:33.143198+01:00 · responsabile: root · base: `69d5089faa2e7e99f036762aa01fe871623e1bf5`.** Questa è la ricevuta del consolidamento richiesto da Andrea, con ricostruzione dell’intera sessione e confronto con le quattro chat recenti pertinenti. Ogni prova conserva la propria data. L’integrazione di questo nuovo incremento si legge nella PR e nelle Page; non viene anticipata qui.

[Stato corrente](../../../STATUS.md) · [checkpoint](../checkpoint.json) · [Convergenza](https://chatgpt.com/space/page_d508e072e97c8191adc5e8ce4573dd8a) · [provenienza delle acquisizioni](source-manifest.json) · [direttive recuperate dalle chat](chat-directives.json).

## Come riprendere senza ricostruire la chat

La Mappa resta l’ingresso. La riorganizzazione prevista di Convergenza presenta una sola tabella operativa; il salvataggio delle Page sarà attestato separatamente. Il checkpoint e i record Git conservano i dati e i collegamenti alle prove. RUNLOG conserva la cronologia e NEXT indica il prossimo incremento. Il Piano V4 resta l’unico piano strategico; il [principio unificatore](../../../sources/PRINCIPIO-UNIFICATORE-20261211.md) accompagna i quattro documenti esistenti.

Si aggiorna la riga corrente pertinente, si registra un breve evento datato e si collega l’artefatto. I blocchi storici restano fotografie: non riaprono un rilascio, non assegnano un incarico e non trasformano una vecchia bozza in stato attuale. I nodi 95 e 97 sono riusati; il pilot Notebook rimane nel nodo 98, già documentato, senza duplicarlo.

## Indice dell’intera sessione e dei suoi antecedenti necessari

Tutti gli orari della tabella sono dell’11 dicembre 2026, Europe/Rome. “Concluso” riguarda soltanto il perimetro indicato.

| Area e ultimo evento pertinente | Esito e limite | Prova canonica |
| --- | --- | --- |
| Direttive, principio e ripresa oltre l’estratto; acquisizione 05:45 | Allegati (3), (4), (5), dossier delle workspace e principio recuperati. Nessuna trascrizione integrale dichiarata accessibile. | [Ripresa e acquisizione](../resume-20261211/README.md), [mandato](../MANDATO-20261211.md) |
| Sciame e consegna nativa, 02:49–03:53 | Nove rapporti storici distinti; AND-289 consegna deterministica senza provider; AND-290 tre richieste Luna con rapporto nativo riuscito e configurazione ripristinata. Non controller continuo. | [Handoff v4](../handoff-v4/OBSERVED-NATIVE.md), [pilot AND-290](../model-report-v4/README.md) |
| Diario personale #416, merge 07:04:55 | Pubblicato dal merge esatto `bbcac288`; cinque profili HTTPS e CI riusciti, con confine ospite/demo conservato. Non adozione editoriale dei sei v2. | [Ricevuta #416](../release-416/release-receipt.json) |
| Demo #419, fonti #420, hosting #421 | Consegne integrate e pubblicate; vecchi FAIL d’identità/MIME conservati. Successiva prova #416 chiude l’identità della propria release, senza riscrivere il FAIL #421. | [#419](../release-419/release-receipt.json), [#420](../release-420/release-receipt.json), [#421](../release-421/merge-421.json) |
| Home #423 e memoria #422,07:17–07:54 | Fonti alternative raggiungibili, 27 hash/8 esclusioni e percorso tastiera verificati. Memoria #422 integrata e CI sul merge riuscita. | [#423](../release-423/release-receipt.json), [handoff #422](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7612690239) |
| Libro C3.12, candidata privata 05:33 e review 05:39 | TeX/PDF completati: sola pagina 115/233 del manuale e 17/33 del capitolo modificate. Adozione in #405, integrazione della copertina e revisione editoriale restano distinte. | [Ricevuta senza contenuti privati](../resume-20261211/book-resume-receipt.json) |
| Cache-write, candidata offline | 50 test Python e 17 gruppi di test JavaScript; chiusura sorgenti/dipendenze e build supportato restano da completare. Nessuna installazione o hotpatch del runtime. | [Prontezza del build isolato](../native-cache-write/offline-candidate-20261211/runtime-build-readiness.json) |
| Archivio iscritti, 08:49:07 | Sei target v1 nell’archivio servito, v2 nei sorgenti. 991 heads, 991 versioni, 13 fascicoli invariati. Lettura nativa, distinta dalla visita autenticata. | [Audit e percorso di sola lettura](../percorsi-20261211-0847/README.md) |
| Recupero C2, 08:52:20 | Q044 → Q041 su consumer/API/persistenza reali isolati: uscita e reload conservano i tentativi; cambia il ragionamento. Nessun rinvio persistito esplicito o diagnosi individuale dimostrata. | [Chiusura C2](../percorsi-20261211-0847/c2/closure-receipt.json) |
| NotebookLM C2, acquisizione 08:52:01 | Primo pilot reale concluso nel profilo autorizzato Andrea: nove fonti, una domanda nuova, citazione 6 aperta. Non secondo lettore, non tutti i notebook o lotto di 18. | [Ricevuta redatta del pilot](../percorsi-20261211-0847/notebook/live-pilot-receipt.json) |
| #424, osservazione 09:11 | Bozza con due frasi server; due check falliti sulla propria head. Non introduce il comportamento C2, non è pubblicata. | [Lettura della PR](../percorsi-20261211-0847/pr424-readonly-current.json) |
| Ritorno mobile #425,09:11–09:20 | Pubblicato: un controller modificato, pagina 73 conservata dopo C2 e ritorno. 27 hash, 8 esclusioni, 2 percorsi pubblici WebKit/Chromium 390×844 conformi. Emulazione, non telefono fisico. | [Rilascio #425](../release-425/README.md) |
| Memoria #426,10:29–10:36 | Merge `69d5089`; dieci check premerge SUCCESS e CodeRabbit SKIPPED; CI sul merge: tutti gli 8 job riusciti. Nessun deployment applicativo. | [Merge](memory-426/merge-receipt.json), [CI terminale](memory-426/postmerge-ci-terminal.json) |
| Accesso e automazioni, 10:30 e fine turno precedente | BrowserAuth indisponibile; takeover manuale richiesto, login non osservato. Oraria in pausa su richiesta esplicita; rapporto delle 10 completato, consegna non attestata. | [Ricevuta redatta](memory-426/auth-and-automation-closure.json), [handoff](auth-handoff.json), [direttive](chat-directives.json) |
| Paperclip, API 10:40–10:42 e processo 10:44 | Servizio acceso; 27 idle/3 paused, nessun worker attivo nel campione; contratti scaduti. Diagnosi conclusa, ripresa non avviata, bozza AND-282 non applicata. | [Rapporto](paperclip/REPORT.md), [ricevuta](paperclip/receipt.json), [manifest](paperclip/manifest.json) |

## Chiusura della #426 e correzioni conservate

Head verificata `0763b961211861e5a3e3a8019f5d722a9a34e3b1`; merge normale alle 10:29:38 CET in `69d5089faa2e7e99f036762aa01fe871623e1bf5`. Il readback successivo trova checkout pulito e diff nullo tra head verificata e merge. I workflow [CI 48754586992](https://github.com/AndreaMarro/ardesia/actions/runs/48754586992) e [CRIC memory 48754586932](https://github.com/AndreaMarro/ardesia/actions/runs/48754586932) sono SUCCESS; osservazione terminale 10:36:17.638296 CET, 8 job riusciti.

Il primo contratto fallì perché il campo owner conteneva il ruolo di esecuzione anziché il login GitHub. Corretto soltanto il corpo della PR a `AndreaMarro`; nessuna modifica alla head. Restano [corpo originale](memory-426/body-before-owner-correction.md), [corpo corretto](memory-426/body-owner-corrected.md), [ricevuta](memory-426/owner-correction-receipt.json) e [log del FAIL](memory-426/pr-contract-failed.log).

Il primo job web fallì nell’installazione delle dipendenze Playwright per una risposta APT 403. I controlli precedenti del job erano riusciti; il browser non era arrivato all’esecuzione. Conservati [diagnosi e log](memory-426/diagnostics-web/README.md) e [unico retry del job](memory-426/targeted-web-rerun.json), riuscito alle 09:42:42. Nessun workflow o criterio abbassato.

La [review indipendente](memory-426/status-readonly-20261211-102934/README.md) distingue la lettura premerge 10:29:34–37 dal controllo required 10:29:58–10:30:00. Le ricevute non vengono fuse in una falsa osservazione simultanea. L’errore precedente di whitespace nello staging della #426 e i sette originali subscriber restano già nel dossier delle tre verifiche.

## Accesso, oraria e rapporto delle 10

La richiesta manuale di controllo per l’autenticazione è stata eseguita nel turno terminato con la risposta dell’assistente delle 10:49:33 CET. Il tool non ha restituito l’istante esatto del takeover: quel dato rimane ignoto. La richiesta non attesta un login. Il punto di ripresa è Microcorsi → Apri i materiali → Fascicoli PDF, secondo l’audit statico conservato; evitare avvio/ripresa di tentativi e marcatura delle letture. [Nota di provenienza](auth-handoff.json).

La chat recuperata riporta la richiesta di Andrea di interrompere l’attività ripetuta alle 08:42:35 CET; la ricevuta nativa osservata alle 10:30:44 riporta `paused`, aggiornata 08:43:44.735755. La pausa è una decisione dell’utente. Il rapporto puntuale delle 10 ha run concluso 10:06:30.911419, dopo avvio 10:03:32.215286; il corpo restituito era troncato e la consegna al destinatario non è attestata. Nessuna nuova pianificazione o riattivazione eseguita.

## Paperclip: perché la diagnosi non equivale a lavoro in corso

Le 12 letture HTTP sono tutte 200. Node PID 17989 su loopback 3100 è vivo. Dei 30 agenti, 27 sono idle e 3 paused; 0 timer heartbeat attivi. Le sole due configurazioni wake-on-demand attive appartengono ad agenti in pausa. Nessun run attivo o in coda negli ultimi 100; ultimo successo AND-290 alle 03:52:35. Le 289 issue restituite hanno 0 in progress; l’unica todo AND-282 non ha assegnatario o esecuzione e conserva riferimenti di release vecchi. [Bozza di riconciliazione non applicata](paperclip/AND-282-reconciliation-draft.md).

I quattro contratti di campagna sono scaduti il 10 dicembre alle 23:00 CET e l’ultimo contratto modello l’11 dicembre alle 04:16:49.282077 CET. Nessuno dei quattro file STOP controllati era presente; questa assenza non rinnova i contratti. La causa amministrativa della pausa Luna link/QR non è dimostrata dal precedente errore adapter.

La contabilità interna riporta 3,88542348 USD; cap del progetto 10 USD e della società 12 USD. Non sono fattura o saldo del provider. Overview senza incidente/unpricedEvent, ma la prima pagina di qualità contiene 25 missing_price e altre pagine: riconciliazione incompleta. L’overview riporta pendingRunCount=3. Il controllo qualità elenca tre run con receipt_unavailable, tutti terminali: uno riuscito e due cancellati. Non risultano run attivi o in coda nel campione osservato. Il progetto microcorsi separato con cap 2 USD/spesa 0 non va confuso con quello runtime.

La richiesta storica di 50 EUR resta registrata separatamente dalle configurazioni USD. La ripresa ha responsabile **da assegnare**: coordinamento root, scelta di un risultato ancora mancante, AND-282 da riconciliare, input/versione e contratto validi, costo/riserve e criterio di uscita. Nessun avvio, nuovo modello, modifica di budget o timer è avvenuto in questo consolidamento.

## Le quattro chat pertinenti e ciò che aggiungono

Le ricerche mirate del [registro degli estratti](chat-directives.json) riguardano i due fili intitolati «Completa la candidata CRIC» — lavoro principale con allegati e attività ricorrente —, «Prompt CRIC commerciale» e «dot». «Aggiornamento Paperclip» è una fonte supplementare sul ciclo e sul budget. Andrea ha chiarito di intendere le quattro chat CRIC/Paperclip; il lavoro CAE resta fuori da questo dossier.

Il recupero è per estratti, non trascrizione integrale. I breadcrumb del contesto aiutano a distinguere i fili, ma il servizio non certifica l’ordinamento globale né l’attribuzione completa di ogni frammento al titolo. La prima ricerca generica aveva restituito chat troppo vecchie e non è stata conteggiata come copertura utile; le query mirate root hanno recuperato le direttive. Il subagente non poteva interrogare Personal Context: il suo controllo delle precedenze è una review degli estratti di root, non un recupero indipendente.

Confermati prezzi 39/55 EUR, materiali inclusi e date da definire; solo anteprime pubbliche; clip brevi mute ammesse e niente video doppiati; priorità a chiarezza della landing, fonti, libro, spiegazioni complete, adattività, italiano e qualità visiva. Il principio unificatore è già canonico. Il mandato a coordinare più agenti rimane; il numero configurato non dimostra l’esecuzione. La nuova informazione operativa principale è la provenienza esplicita dello stop orario.

## Integrità, revisione e limiti

La review in sola lettura conclusa 11:08:32 ha esaminato 62 file e verificato i manifest 7/7, 11/11 e 16/16. La selezione comprende 49 originali e una copia redatta: dopo il packaging, 48 copie espanse sono identiche; il log restante conserva i byte originali nello ZIP e una copia leggibile normalizzata. Nella ricevuta auth sono omessi soltanto due identificativi di chat private; hash dell’originale e campi omessi sono nel manifest, originale mantenuto esterno. I token nei log GH sono già mascherati. Nessun PDF privato, URL Notebook privato o dato studente è aggiunto.

Il manifest distingue copie identiche, eventuali sole normalizzazioni di whitespace richieste dal gate e derivazione redatta. Quando una copia leggibile richiede normalizzazione, l’originale sicuro è conservato nello ZIP associato; i manifest nativi restano riferiti ai propri byte originali. Le ricevute storiche non vengono modificate.

Le prove di memoria verificano schema, riferimenti, build e parità delle viste; non attestano apprendimento, approvazione umana o funzionamento dello sciame nel futuro. Nuova CI e stato finale di questo consolidamento vengono registrate nella PR e nelle Page, evitando un ciclo di commit che pretendano di attestare il proprio merge.

## Segnalazione sopraggiunta sul diario — 2026-12-11T11:25:01.563291+01:00

Andrea segnala che un diario visto e apprezzato il giorno precedente non è più reperibile. Root ha assegnato un confronto in sola lettura tra artefatti, cronologia e percorsi attuali. Il diario preciso e la causa non sono ancora identificati: nessuna rimozione o regressione tecnica viene dichiarata già provata. [Richiesta e perimetro](diary-user-report.json). La verifica prosegue separatamente dalla chiusura documentale delle prove precedenti.
