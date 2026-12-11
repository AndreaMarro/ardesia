# Diagnosi dell'invocazione saltata

**Osservazione:** 11 dicembre 2026, 00:19:17 CET, Europe/Rome.
**Operazioni di questa revisione:** letture del codice nativo, della ricevuta di invocazione e delle API; nessuna modifica o invocazione.

## Causa verificata

La ricevuta `live-v1/invoke-receipt.json` registra alle 00:18:15 CET la risposta `{ "status": "skipped" }` senza identificativo di run.

Nel server installato:

- `dist/routes/agents.js`, route `/agents/:id/heartbeat/invoke`: l'endpoint legacy imposta sempre `source: "on_demand"`; `triggerDetail: "manual"` è un dettaglio del trigger e non elimina i controlli della policy.
- `dist/services/heartbeat/queue.js`: dopo i controlli di budget e invocabilità, un'origine diversa da `timer` con `policy.wakeOnDemand=false` produce `heartbeat.wakeOnDemand.disabled` e ritorna `null`.
- Il ritorno `null` è tradotto dalla route legacy in HTTP 202 con `status: skipped`.
- `dist/services/heartbeat-policy.js`: il valore esplicito `runtimeConfig.heartbeat.wakeOnDemand` ha precedenza sugli alias e sul valore predefinito.

Il controllo ha quindi trovato una policy nativa disabilitata per l'avvio su richiesta. Non è un errore del saldo e non si risolve cambiando `reason`, `forceFreshSession` o `triggerDetail`.

## Stato reale alle 00:19:17 CET

| Oggetto | Risultato |
| --- | --- |
| Luna link, QR e risorse | `idle` |
| `heartbeat.enabled` | `false` |
| `heartbeat.wakeOnDemand` | `false` |
| `maxConcurrentRuns` | `1` |
| GET heartbeat-runs filtrato per questa Luna | Lista vuota |
| AND-275 | `todo`, assegnato alla Luna corretta |
| `executionRunId` dell'incarico | `null` |
| Directory `live-spool` del runner | Assente |

Queste osservazioni confermano che l'invocazione non ha creato un run o avviato il runner. Questa revisione non ha letto direttamente la riga del database delle richieste saltate; la causa è determinata dalla condizione del codice e dalla configurazione effettivamente restituita dall'API.

## Modifica minima proposta

Abilitare **solo** `runtimeConfig.heartbeat.wakeOnDemand=true` per la Luna del pilot, conservando tutti gli altri campi, in particolare `enabled=false` e `maxConcurrentRuns=1`. Non cambiare i tetti, gli arresti di spesa o le policy native.

Subito dopo la modifica, rileggere i run e l'incarico prima di invocare nuovamente: il cambiamento potrebbe rendere eseguibile una richiesta sospesa. Se esiste già un run, osservare quello. Non avviare un secondo tentativo solo perché la prima risposta conteneva `skipped`.

Il coordinatore principale effettua l'eventuale modifica e il dispatch. L'agente di revisione non li ha effettuati.
