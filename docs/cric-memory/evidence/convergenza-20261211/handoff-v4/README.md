# Paperclip: contratto di consegna v4

**Aggiornamento 2026-12-11T03:03:27+01:00 · Europe/Rome.** La [prova nativa successiva](OBSERVED-NATIVE.md) ha concluso AND-289 l’11 dicembre alle 02:49:16 CET, senza richieste a modelli. Questa pagina conserva diagnosi e contratto; [l'analisi precedente](README-before-native-completion.md) è archiviata senza modifiche. La consegna circoscritta di un rapporto è verificata; un adapter generico o un ciclo continuo non sono distribuiti.

## Diagnosi e limiti della prova

Il worker v3 esegue prima `astra_entrypoint.py` e il runner che produce il rapporto; soltanto dopo chiama `native_handoff_v3.py`. Quest’ultimo richiede `status: in_review`, lascia l’assegnazione al produttore e nomina un revisore nel commento. Per `astra-synthesis`, l’identificativo `LEAD` nel commento coincide inoltre con quello dell’agente autore.

Il preflight del runner esistente controlla identità, incarico, input e budget; non controlla che la successiva consegna abbia un percorso di revisione nativo. Il costo può quindi essere sostenuto prima di scoprire che il passaggio finale è invalido. Il fake dei test v3 accetta la modifica di stato senza applicare questo vincolo del server.

La versione installata di `@paperclipai/server` è **2026.1207.0**. La funzione effettiva `assertInReviewReviewPath` richiede, per una nuova transizione scritta da un agente verso `in_review`, un seguito operativo riconosciuto: interazione pendente, approvazione collegata, assegnatario umano, partecipante corrente tipizzato oppure monitor. Un nome scritto nel commento non soddisfa la regola.

Il rapporto originale di AND-287 era stato prodotto; il successivo PATCH ha restituito HTTP 422. **Il corpo di quella risposta non fu conservato.** L’attribuzione del 422 al percorso di revisione mancante resta perciò un’inferenza, coerente con l’intento registrato, il codice installato e la controprova locale. Non è presentata come lettura di un messaggio di errore mai salvato.

La ricevuta del coordinatore dell’11 dicembre alle 02:12:11 CET conserva la distinzione: consegna circoscritta di AND-287 recuperata, run originale ancora `failed`, gate AND-280–283 non chiusi. La v4 non riscrive questa storia e non rilancia la vecchia sintesi.

## La modifica minima proposta

La prima implementazione supporta soltanto **un nuovo incarico di produzione del rapporto**, distinto dal gate finale. Non prova a creare approvatori, cambiare policy o trasformare un ticket ampio di prodotto in un rapporto già concluso.

| Stato | Significato | Cosa non implica |
| --- | --- | --- |
| Modello completato | Il runner ha un risultato e ricevute d’uso riconciliate | Rapporto consegnato al destinatario |
| Artefatto registrato | Un documento nativo del ticket contiene gli stessi byte del rapporto e una revisione identificabile | Approvazione del contenuto |
| Consegna confermata | L’API ha confermato la chiusura del solo nuovo incarico di rapporto | Chiusura del gate finale |
| Gate finale invariato | Stato, assegnazione e policy del gate coincidono con il riferimento fissato | Approvazione umana o rilascio |

Il modulo `delivery_contract.py` prepara operazioni; non dispone di client HTTP o SDK. Il documento nativo è leggibile dal sistema e ha una revisione precisa: un semplice percorso locale scritto in un commento non basta.

### Correzione del tipo di ticket — 11 dicembre 2026, 02:38 CET

La review del coordinatore ha trovato un errore reale nelle fixture precedenti: `scope: task` non appartiene all’enum installato `board`, `channel`, `agent`, `chat`. I 34 test offline e le 7 verifiche del primo candidato non coprivano la creazione del ticket e quindi non avevano rilevato questo blocco.

Il contratto ora deve dichiarare esplicitamente `issueScope: board`; la lettura nativa del ticket deve riportare lo stesso valore. Titolo, descrizione, identità, policy e gate distinto restano fissati. La nuova controprova usa il vero `createIssueSchema` installato: il vecchio payload `task` viene respinto sul campo `scope`, il nuovo payload `board` è sintatticamente ammesso. Non viene creato alcun ticket.

Il gate finale deve comunque avere un proprietario: è stata aggiunta una regressione che rifiuta anche un gate senza proprietario il cui fingerprint sia stato correttamente fissato. Le ricevute e i sorgenti precedenti sono conservati con suffisso `-pre-scope-fix`; non sono stati corretti retroattivamente.

### Correzione del payload di chiusura — 11 dicembre 2026, 02:44 CET

La prova HTTP del coordinatore su AND-288 ha confermato creazione del documento, rilettura identica e conflitto della seconda scrittura; la chiusura ha restituito 422. La route installata ammette `expectedExecutionPolicy` soltanto insieme a una modifica della sola policy, mentre il candidato lo inviava con stato e commento. Lo schema di validazione da solo non rilevava questa incompatibilità; la precedente review era insufficiente su questo punto.

Il PATCH di consegna ora contiene esclusivamente `status`, `comment` e `commentClientRequestId`. Restano il preflight e i controlli nativi di autorizzazione, blocco di esecuzione e revisione richiesta. Non viene dichiarata una garanzia generale di confronto atomico dello stato. I sorgenti e le ricevute precedenti sono conservati con suffisso `-pre-policy-fix`; il run nativo fallito non è riclassificato come riuscito. L’esito HTTP descritto è stato raccolto dal coordinatore; questa correzione non effettua altre chiamate.

### Prima di qualsiasi richiesta al modello

Il contratto deve essere fissato dal coordinatore e avere un hash noto al launcher. Il preflight verifica identità di azienda, progetto, agente, run e ticket; scope `board` esplicito; modalità legacy; date e freschezza delle osservazioni; hash del nuovo entrypoint e del contratto; lease monouso appartenente al run; titolo e descrizione circoscritti del rapporto; nuova creazione del ticket dopo la soglia autorizzata; proprietario e stato; assenza di policy di esecuzione o revisione da aggirare; gate finale distinto, aperto, con proprietario e fingerprint invariato.

Il rapporto resta un ticket autonomo, senza parent o relazioni di blocco che possano sbloccare altri lavori. Il collegamento al gate è esplicito nel contratto e nel documento. Il coordinatore interpreta la consegna; il worker non risveglia un presunto revisore.

I vecchi wrapper sono vincolati a ticket storici e non diventano controller generici. La v4 propone un **solo dispatch esplicito del nuovo launcher**, timer spento e concorrenza massima uno. `wakeOnDemand` dovrà essere abilitato soltanto per questo nuovo binding preparato dal root: il pilot precedente mostrava che lasciarlo spento impediva la creazione del run. Il lease atomico ammette un solo run per contratto e non viene azzerato automaticamente. La v4 non cambia alcuna configurazione di agente da sola.

Questi controlli si aggiungono ai guard del runner già esistente: budget nativi, prezzi, riserva, STOP, limiti di turno, input e output, riconciliazione degli esiti incerti e spool immutabile. Non li sostituiscono. Il callback previsto da `call_bounded_provider` deve restare quello del runner limitato; la funzione non è un nuovo motore di contabilità.

### Dopo il rapporto

Il piano prevede soltanto:

1. Verifica recente che il documento `report` del nuovo ticket sia assente.
2. `PUT /api/issues/<report>/documents/report`, con contenuto e `baseRevisionId: null`, seguito da lettura del documento registrato. Il servizio installato rifiuta una revisione base nulla su un documento esistente e non bloccato. La route imposta però automaticamente `create_new_document` per gli agenti: un documento bloccato può generare una nuova chiave. Il probe deve quindi verificare chiave, identità e `lockedAt: null` del proprio nuovo documento e rifiutare qualsiasi risultato inatteso. La prova del coordinatore ha confermato 409 sul documento non bloccato; non dimostra l’assenza di ogni possibile modifica concorrente.
3. Confronto esatto dei byte, identificativo del documento e revisione; verifica delle ricevute del produttore e degli input fissati.
4. Nuovo preflight sulle condizioni native.
5. Un solo `PATCH` sul ticket del rapporto, con `status: done`, commento circoscritto e UUID di correlazione. Nessuna assegnazione, policy, dipendenza o modifica del gate viene inviata.
6. Conferma della risposta reale e nuovo confronto del gate. Un piano preparato rimane `NOT_EXECUTED` finché questa conferma non esiste.

`expectedExecutionPolicy` è riservato alle modifiche della sola policy e `expectedStatusVersion` alla promozione backlog→todo. Nessuno dei due viene usato per la consegna. Il preflight non è un confronto atomico generale dello stato: valgono i controlli nativi sull’esecuzione corrente, sulle revisioni richieste e la verifica finale. Una modifica concorrente resta un motivo per fermarsi e riconciliare il risultato.

Le intenzioni delle scritture e gli esiti devono restare nello spool immutabile del futuro executor. Un timeout non autorizza un secondo PATCH alla cieca né nuove inferenze. `safe_error` conserva stato HTTP, hash del corpo e pochi codici diagnostici consentiti, senza salvare testo libero, credenziali o header. Un errore di consegna lascia distinti il risultato del modello, il rapporto e il gate.

## Due modalità, senza risultati inventati

- `model_report`: risultato effettivo del modello completato, uso riconciliato e limiti del runner preservati.
- `delivery_probe`: rapporto deterministico di test, `model: not_requested`, zero richieste provider. Il modulo rifiuta qualsiasi callback provider in questa modalità. La prova non dichiara che un modello abbia lavorato.

La fixture `offline-probe-fixture.json` contiene identità e date di test, chiaramente etichettate. Non è un contratto di lancio, non identifica utenti o ticket reali e non autorizza operazioni.

## Verifiche svolte

- **37 test Python offline**, comprendenti divieto del callback prima del preflight, vecchio ticket, scope esplicito, gate senza proprietario, launcher errato, secondo run sullo stesso lease, policy umane, dipendenze, gate modificato, artefatto assente o diverso, errore nativo e modalità senza provider. Le cifre finali e gli hash sono in `offline-test-report.json`.
- **11 prove sul codice installato**, eseguendo la vera funzione estratta dal pacchetto con dipendenze dati controllate, la restrizione iniziale della route sulle modifiche della sola policy e i veri schemi di validazione. Il vecchio intento senza percorso di revisione viene respinto; il vecchio tipo `task` è rifiutato e il payload `board` è ammesso dallo schema di creazione. Il vecchio PATCH con `expectedExecutionPolicy` è respinto dalla condizione effettiva della route; il nuovo la supera. Ricevuta in `installed-source-proof.json`.
- **Lettura del servizio documenti installato**, registrata nella stessa ricevuta con hash del file ed estratti: esistente + revisione nulla viene respinto, assente + revisione non vuota viene respinto, conflitto sulla chiave duplicata viene conservato. Non è contata come esecuzione di una transazione.
- Review indipendente di `science_quality`: il controllo iniziale ha rilevato il blocco da `wakeOnDemand=false` e l’assunzione non provata su `baseRevisionId:null`. La candidata è stata corretta; l’eventuale ricevuta successiva conserva il perimetro della nuova review.

**Esito successivo verificato:** AND-289 ha completato la consegna HTTP l’11 dicembre alle 02:49:16 CET. La [ricevuta finale](native-corrected/restoration-and-final.json) conferma documento, ticket, run e gate invariato. AND-288 e il suo retry restano falliti. Le 37 prove offline e le 11 verifiche del sorgente hanno un perimetro distinto dalla prova nativa; nessuna delle tre evidenze certifica un ciclo continuo.

## Controllo proposto allora ed eseguito successivamente

La proposta seguente era il passo successivo dell'analisi offline ed è stata eseguita con AND-289. Prima di un futuro pilot con modello, mantenere come prerequisito la prova nativa su un nuovo ticket esclusivamente destinato alla consegna, con gate distinto e invariato. Il root potrà preparare binding, contratto e input dopo la review di questa candidata; nessuna operazione è già autorizzata dalla fixture.

La prova dovrà dimostrare un run nativo reale senza provider, documento registrato e riletto, conflitto o rifiuto di una scrittura su una revisione già presente, chiusura della sola consegna, gate invariato, run concluso e ripristino del binding precedente con timer e wake spenti. Non va eseguita sul broad feature ticket né sui vecchi AND-274–287.

Solo dopo questa prova, il pilot utile proposto dal root usa il checkpoint corrente dopo la sua integrazione, fissando SHA e manifest degli input nel nuovo contratto: date, fonti, stato reale e distinzione fra agenti configurati ed esecuzioni. Il ticket di rapporto resta distinto da AND-283, gli input vanno fissati e la riserva deve essere al massimo **0,05 USD**, con policy native preservate. La vecchia landing e gli otto rapporti non devono essere riesaminati per produrre attività ridondante.

## Riproduzione delle prove locali

Nella directory di questo dossier:

```bash
python3 -m unittest -v test_delivery_contract.py
```

La controprova Node usa l’installazione già presente, senza pacchetti nuovi o rete:

```bash
node probe_installed_guard.mjs /percorso/@paperclipai/server /percorso/@paperclipai/shared offline-probe-fixture.json installed-source-proof.json
```

Il programma registra versione e hash del sorgente osservato. Non riutilizza credenziali, profili browser o sessioni di agenti.
