# Decisione indipendente sul pilot Paperclip process v2

**GO circoscritto a una sola assegnazione board supervisionata del worker deterministico v2 su un task nuovo, privato e autonomo.** Lo stesso agente deve rimanere process, privo di account, comando, adapter alternativi o fallback che possano raggiungere provider. Il coordinatore mantiene una finestra effettiva a scrittore unico su task, grafo e configurazione. Il GO riguarda il tentativo; il suo successo richiede le ricevute native successive. L'ammissione alle inferenze rimane zero.

Revisore nativo Codex, 11 dicembre 2026, Europe/Rome. Sono stati letti i sorgenti correnti e riprodotte in isolamento le controprove decisive del primo NO-GO. Il lavoro non ha contattato il Mac, Paperclip reale, il provider o un account privato e non ha installato software. Le sole richieste HTTP hanno raggiunto il server finto su loopback dell'esercizio locale.

| Sorgente | SHA-256 |
|---|---|
| worker_v2.py | bb099f2784eab31fd8aae1a093373418794b16a0704796b9089774038762bc36 |
| test_worker_v2.py | ac31a8d5344a427d1e2f4412a17750ab2e18eddd9a3eb5c41c76d7fd2a930d5a |
| REVIEW-v2.md | 3b116809ec0c153316dd6f31c06dc52db3f5810b45d8dcb47f46ba619b17d3d7 |

## Cosa chiude i tre rilievi della v1

| Rilievo | Prova ed esito |
|---|---|
| Due ID del task in conflitto | Ripetuto il caso nativo top-level discordante dal contesto con gli altri dati coerenti. Ora è respinto prima di claim e checkout. Vale anche per un altro identificativo di esecuzione nel contesto o per un identificativo esplicitamente estraneo nel wake diagnostico. |
| Retry come primo claim | Il caso originale con fonte assignment, retryOfRunId e retryReason è respinto prima di ogni scrittura. Il percorso normale richiede l'assegnazione board issue.update, ragione issue_assigned, trigger system, un solo wake rivendicato e zero coalescenze. Al termine è vietato interpretare un eventuale secondo no-op come parte del singolo run. |
| Propagazione della chiusura del figlio a un padre assegnato | Il task ora deve essere privo di padre, figli e relazioni di blocco. Un padre aggiunto dopo la rilettura del documento impedisce il PATCH a done. Un grafo alterato esattamente quando il PATCH è in corso viene individuato dal controllo successivo: il ticket risulta già done, il claim è conservato e non viene emesso alcun risultato locale. Questo è il limite operativo residuo in assenza di confronto atomico delle relazioni sul server. L'operatore deve garantire accessi e scrittore unico durante la prova, compreso il controllo finale. |

## Altre controprove

- I token dell'agente devono poter leggere il proprio run, task, diagnostica wake e diagnostica del sottoalbero con i permessi già previsti. Un 403 simulato separatamente su ciascuna delle due diagnostiche interrompe il worker prima del claim e di ogni mutazione. I permessi effettivi della futura esecuzione sono ancora da osservare. Se un campo necessario è redatto o una lettura è negata, conservare l'esito con lo stesso perimetro di accesso; nessun retry operativo e nessuna promozione a board.
- Il claim esclusivo esegue fsync del file e della directory. La seconda apertura lascia intatto il primo contenuto. STOP inserito alla rilettura del documento impedisce la successiva chiusura. Un esito interrotto può conservare checkout o documento già scritti; il recupero del caso dubbio è una rilettura senza riassegnazione.
- L'interprete Python reale con -I -S, guardia attiva e processo separato ha consegnato al solo listener finto su 127.0.0.1:3100. L'altro test mirato ha confermato il rifiuto delle operazioni esterne di rete o processo elencate nella suite. Il sorgente fissato pulisce l'ambiente ereditato e conserva i tre valori necessari alla sessione locale. Non viene invocato un modello. La prova vale per quel sorgente e quella configurazione; le decisioni dello scheduler e i permessi lato server vanno osservati nativamente.
- Il percorso di successo scrive soltanto checkout del task, documento dello stesso task e done sullo stesso task. La rilettura finale del task e del sottoalbero precede il risultato locale. Sette pin congelati, controlli sull'idempotenza e invarianti di produzione sono vincolati: anche con contratto riemesso su un campione fittizio, un flag di idempotenza negativo o una migrazione che dichiari contatto con la produzione fermano il claim.
- L'agente accetta l'unico wake del suo task se agentId e runId nell'evento diagnostico sono assenti ma il run nativo contiene tutte le identità coerenti prescritte. Il codice non confronta un id evento con il wakeupRequestId del run. È un limite di correlazione, distinto dalla possibilità di eseguire il worker. Per attestare il singolo dispatch la board deve confrontare identificativo nativo della richiesta di wake, identificativo del run e checkout, cumulativamente con l'assegnazione osservata e il totale dei run. Se la correlazione non risulta disponibile, la corretta classificazione è «worker consegnato, singolo dispatch non comprovato».
- Il limite temporale globale è controllato dal worker. La durata massima della lease di venti minuti è una verifica della board sul contratto fissato; impostarla prima dell'assegnazione. Nessuna configurazione di agente produttivo richiede ripristino.

## Prova e accettazione sul sistema nativo

Prima dell'unica assegnazione, verificare digest del worker/contratto/set, proprietà e permessi della cartella privata, scope e visibilità effettivi del task, assenza di qualunque relazione o destinatario e run/wake già presenti. Mantenere un solo operatore con responsabilità della finestra; identificare gli eventuali altri scrittori che renderebbero indimostrato questo vincolo. Usare il solo agente process dedicato con timer spenti e zero capacità provider.

Dopo l'esecuzione, confrontare wake, run, agente, identità del task, claim, checkout e digest del documento. Richiedere done riletto prima dell'uscita e del terminale nativo. Contare ogni run, incluso già concluso/no-op, e controllare sia i run sia le richieste di wake pianificate o differite. Verificare assenza di attività nuova nei produttori con accesso ai provider e conservare separatamente il delta ledger e gli eventuali eventi unpriced. Una modifica concorrente, una firma diversa, un nuovo destinatario, un 403 o un run aggiuntivo impediscono di attestare la prova come riuscita. Non dedurre il saldo dell'organizzazione dalla ricevuta del worker.

## Riproduzione

Dalla directory runtime-mission/process-preflight:

```bash
sha256sum -c independent-review-v2/source-pins.sha256
python -B -m unittest discover -s independent-review-v2 -p 'test_decision.py' -v
python -B -m unittest -v test_worker_v2.WorkerTests.test_audit_hook_denies_external_socket_and_exec test_worker_v2.WorkerTests.test_isolated_worker_round_trips_real_loopback_http
```

Nove nuove controprove e due test mirati dell'autore sono passati, senza skip. I log sono independent-tests.txt e transport-tests.txt. La review v1 conserva il proprio esito e i propri sorgenti. Questa decisione è limitata a un pilot deterministico e non autorizza altri run, spesa o riattivazione dei produttori.
