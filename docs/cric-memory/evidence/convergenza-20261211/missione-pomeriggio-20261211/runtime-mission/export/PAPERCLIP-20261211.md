# CRIC · Paperclip e credito API, 11 dicembre 2026

Campagna AND-273. Osservazioni fra le 13:48 e le 14:12 CET. Il coordinatore CRIC è responsabile del passaggio di consegne. Gli importi del ledger sono in USD. Le due verifiche di runtime hanno usato zero inferenze.

## Stato operativo e rilascio

- Paperclip 2026.1207.0 risponde su loopback. Commit `89c6e38ad182962d6deb99f58580b822131316f2`. Processo e database attivi, backup delle 13:19 CET recente. Il volume dati disponeva di circa 3,2 GiB liberi.
- Prima delle prove erano registrati 30 agenti, 27 inattivi e 3 in pausa. Nessun run attivo. Tutti i timer erano disabilitati. Dei 28 agenti `codex_local`, nessuno consentiva risvegli su richiesta. AND-290 era l'ultima esecuzione precedente, alle 03:52:35 CET. Dopo le prove il riepilogo è 26 inattivi, 3 in pausa e 1 in errore per l'ultima esecuzione effettiva. Coda osservata vuota, comandi e impostazioni precedenti ripristinati. La fotografia finale è in `native-state-20261211.json`.
- AND-282 è `todo` e senza agente assegnato. Il tentativo di avanzamento ha restituito HTTP 422 per i gate AND-280 e AND-281. Il documento nativo `mission-20261211-https-baseline` è stato depositato e riletto. IDs documento `561b6811-ff3d-4e94-8a9d-944cc941afe4`, revisione `30e6e2af-7813-470e-9ad7-22e08db80294`. I tre ingressi HTTPS pubblici osservati rispondono 200. La #406 è integrata dalle 01:14:57 CET, commit `cd0aa7d35beed94da00faeed447c9e1981e6a2d4`. La decisione sulla candidata resta al coordinatore. [#406](https://github.com/AndreaMarro/ardesia/pull/406) · [Ricevuta #428](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7616310731)
- AND-280 richiede una revisione indipendente dei delta reali, dei confini pubblico/riservato, della privacy, dei link, dell'idempotenza e del comportamento visivo. AND-281 richiede una revisione indipendente sullo stesso sorgente di sei anteprime, spiegazioni, UI a quattro formati, leggibilità DSA/ADHD, offerta, attribuzione delle recensioni, QR e link. Entrambi sono in backlog.

## Ricevute native e comportamento del scheduler

| Evidenza | Riscontro |
|---|---|
| AND-291 `efdcb93d-815c-43b0-b821-884e62e83e11` | `succeeded` alle 13:54:40 CET. Una chiamata autenticata GET `/v1/models` ha restituito HTTP 200 alle 13:54:38 con `gpt-6.2-astra`, `gpt-6.2-sol`, `gpt-6.1-sol`, `gpt-6-luna`. Il catalogo riportava 100 modelli. Nessuna inferenza. Ricevuta contabile nativa `3bb7206e-b3e5-4314-86c7-33959ea4df18`, uso zero, costo stimato `0.000000000` USD. |
| AND-291 `c4ca44b7-11a1-43f7-9202-92d096e3d46a` | Dopo il primo run il ticket era ancora attivo. `issue.deliberate_wait_disposition_repair` ha avviato un altro worker. Il claim esclusivo lo ha fermato prima della GET. Paperclip marca questo evento `unpriced`. |
| AND-291 `ca92b960-9d80-4f56-8037-67e325b99ae7` | Riapertura del ticket per la controprova terminale. Dopo l'abilitazione temporanea del wake, `issue.assigned_work_invariant` ha avviato un run di automazione. Il worker attendeva `on_demand` e l'ha respinto sull'identità prima di qualsiasi azione provider. |
| AND-291 `cff990b1-16d7-40dd-a081-36aa7c0b11cc` | Retry automatico di errore transitorio. Dopo il ripristino, il worker precedente ha rifiutato l'associazione issue/progetto prima di ammettere richieste al provider. |
| AND-291 `5793ff89-ba19-4379-b885-185bc2d5e3d9` | La chiamata di invoke aveva risposto `skipped`. Un run manuale differito è poi apparso. Il worker precedente l'ha rifiutato allo stesso controllo di scope. |
| AND-291 documenti | `runtime-preflight` `ac73484d-3f89-4e96-8bc5-446f7f37860b` e `scheduler-findings` `9cfa01dd-c104-4e28-8a66-2d5f3fe6cd98` riletti integralmente. SHA256 della ricevuta iniziale `c719096017e3395b98922b005c6bfc1f447cb50a5f88f04ab7c0005842c895a6`. Ticket conservato `done`, senza esecuzione o checkout, e azioni native di recupero vuote. |

La diagnostica wakes ha registrato un risveglio saltato mentre `wakeOnDemand=false`. Il problema osservato riguarda la combinazione riapertura di un ticket assegnato, abilitazione temporanea dei risvegli e invoke manuale. Un esito `skipped` può precedere una riga di esecuzione differita. La prima prova dimostra l'autenticazione e l'accesso al catalogo del progetto. Il modello effettivamente usato e l'effort vanno provati per ciascuna futura inferenza. Il catalogo non espone il saldo promozionale.

L'istanza registra a parte `issue.deliberate_wait_disposition_repair` quando un worker esce con l'incarico ancora senza disposizione durevole. AND-289 documenta una precedente esecuzione nativa riuscita con consegna e chiusura prima dell'uscita. Il tentativo odierno di ripetere la controprova su AND-291 non è riuscito. L'ammissione rimane sospesa finché l'isolamento di un solo canale di dispatch resta da dimostrare.

## Contabilità e credito

| Voce | Stato osservato |
|---|---|
| Origine del grant | 50 USD promozionali. Verifica diretta riferita nella cronologia del 10 dicembre alle 06:21 CET con scadenza riportata come «12 dicembre» e ricarica automatica disattivata. Il documento primario di quella sessione non è stato recuperato nel workspace operativo. |
| Saldo e scadenza esatta oggi | Importo residuo, ora e fuso non osservati. La pagina Billing dell'organizzazione richiede accesso. Il saldo provider rimane da accertare. |
| Tetto autorizzato | 50 EUR complessivi, con spese precedenti incluse. Serve un valore residuo valutato nella valuta del provider. |
| Policy native | Tetto mensile progetto 10 USD e tetto mensile azienda 12 USD. Costo osservato 3,88542348 USD. Margini interni rispettivamente 6,11457652 e 8,11457652 USD. Entrambi gli hard stop sono attivi. |
| Costi impegnati e incertezze | 0 USD di riserva nativa, 3 ricevute pendenti. Accounting Health contava 36 eventi globali senza tariffazione all'avvio, 37 dopo la prima prova e 40 al termine. Le policy applicabili indicano 0 eventi che bloccano l'ammissione. Le quattro nuove righe senza tariffa restano nella cronologia. |
| Rettifica del conteggio cache | Costo storico AND-290 0,002201500 USD. La ricostruzione con 5.962 token cache-write e rate card installata produce 0,002350550 USD, una differenza ipotetica di 0,000149050 USD. Le ricevute originali restano immutate. |

La tariffazione effettiva si riconcilia a partire dai dati dell'organizzazione e dalle ricevute per richiesta. La riserva storica di 1,133 USD va conservata. Nessun cap è stato aumentato. L'attuale ammissione a nuove inferenze resta sospesa. [Fatturazione OpenAI](https://platform.openai.com/settings/organization/billing/credit-grants) · [Costi e grant](https://help.openai.com/en/articles/10478918-reviewing-api-usage-and-costs) · [API prepaid](https://help.openai.com/en/articles/8264644-setting-up-and-managing-prepaid-api-billing)

## Patch cache-write e percorso di adozione

Il controllo nativo ha confermato i due file del runner Python e i tre file del pacchetto installato fissati dalla candidata. Nel checkout isolato sono riusciti nuovamente 50 test Python, 17 gruppi JS e `git apply --check` sui sorgenti upstream. Usare le due patch già preparate da questa revisione. Il build mirato di `shared`, `adapter-utils` e `adapter-codex-local`, il typecheck, l'impacchettamento e un nuovo runner con spool separato restano passaggi distinti. I pacchetti in esecuzione sono rimasti intatti. [Sorgenti Paperclip](https://github.com/paperclipai/paperclip/tree/89c6e38ad182962d6deb99f58580b822131316f2)

Per la prossima finestra, approvare un solo canale di dispatch per ticket, registrare il claim prima di elaborare ed esigere un documento riletto e una disposizione duratura prima dell'uscita. Osservare sia le righe run sia `/issues/:id/diagnostics/wakes`. Mantenere il binding isolato fino a quando sono assenti run o richieste di wake differiti, pianificati o attivi. Fermare una richiesta incerta senza replay. Il lavoro produttivo in workspace isolati può proseguire con i ticket e le prove già esistenti, mentre Paperclip conserva le ricevute. [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/) · [Anthropic, harness di lunga durata](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) · [Paperclip, run](https://github.com/paperclipai/paperclip-docs/blob/main/docs/reference/cli/run.md)

La patch `scheduler-assignment-only.patch` usa il dispatcher nativo dell'assegnazione come unico avvio e accetta soltanto la sua firma, osservata nei record di oggi. Sette controprove locali coprono i casi previsti dal candidato. La revisione indipendente in `../review/README.md` riproduce due difetti bloccanti. Il controller ripristina il comando ordinario prima di validare la ricevuta e può farlo con un wake sopraggiunto fra l'ultima lettura e il PATCH. La candidata è sospesa. Per riprendere serve un esecutore deterministico isolato per l'intero ciclo oppure una barriera nativa che unisca validazione, quiescenza e ripristino sotto la stessa esclusione.

```bash
python -B -m unittest discover -s scheduler-candidate -p 'test_*.py' -v
```

Per una nuova prima ondata con quattro modelli, usare richieste distinte con modello ed effort espliciti. La documentazione Responses descrive una modalità beta con modelli root compatibili e delegati, mentre il contratto di oggi richiede prezzi, strumenti e ownership attribuibili a ciascun worker. Le specifiche proposte sono in `AND-273-pilot-contracts.json`. [Multi-agent Responses](https://developers.openai.com/api/docs/guides/responses-multi-agent) · [Multi-agent Agents API](https://developers.openai.com/api/docs/guides/agents-api/multi-agent) · [Tariffe](https://developers.openai.com/api/docs/pricing)
