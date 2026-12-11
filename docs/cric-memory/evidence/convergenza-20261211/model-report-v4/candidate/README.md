# Rapporto con modello e consegna v4 — candidato isolato

11 dicembre 2026. Owner del codice: `science_quality`; revisione e preparazione operativa: root Astra. Checkpoint di coordinamento indicato dal root: `26a0e4c994ae4a3f196396cad20bc0979f818fbc`.

**Stato: codice e input preparati, prove offline disponibili. Nessun binding operativo, ticket, dispatch, richiesta provider o modifica ad agenti/policy/timer è stato eseguito per questo candidato.** Le prove con risposte simulate non sono inferenze e non sono una dimostrazione del percorso composto in Paperclip.

## Un solo lavoro

Controverifica avversaria dei tre esempi già pubblici alle pagine 72–74: vasca e pressione relativa/assoluta, manometro a U, pistoni di Pascal. Gli ID sono `CRIC-EX72-REVIEW`, `CRIC-EX73-REVIEW`, `CRIC-EX74-REVIEW`.

Le istruzioni del root sono preservate byte per byte in `root-review-targets.json`. Non sono contenuti recuperati da NotebookLM, né una seconda raccolta delle domande AND-279. Non sono stati aggiunti altri oracoli. Il campo `dispatch_authorized:false` in quel documento descrive la preparazione alle 03:27:52 e resta immutato: il permesso del futuro singolo avvio deve appartenere a un nuovo binding e a una ricevuta di review root specifici.

Il PDF ha SHA-256 `b14b5c8d264206a90342dc997aefc40776f870532ea057e3928e0efc260a28a9`, fornito dal payload pubblico già verificato. I byte sono rimasti invariati nei successivi rilasci indicati dal coordinatore. La ricevuta di pubblicazione inclusa è quella di #413, osservata a suo tempo: non viene ridatata come controllo fresco di #414.

Il builder estrae le tre pagine con `pdftotext -layout -nopgbrk`, senza correggerne il testo: **3584 e 2010 caratteri** nelle due letture obbligatorie. L'archivio conserva il PDF, il testo estratto completo e le due porzioni esatte. Il manifest collega hash, intervalli e pagine. Le tre destinazioni bibliografiche sono lette dalle annotazioni del PDF; i loro contenuti **non sono stati aperti**. L'estrazione non certifica impaginazione, leggibilità visiva o resa delle formule.

## Componenti e modifica minima

| File | Ruolo |
| --- | --- |
| `bounded_runner.py` | Copia isolata del runner già usato. Cambiano versione, import del profilo, nome del ruolo e rifiuto della CLI diretta. I corpi di `Runner`, `FixedHttp` e dei controlli economici sono conservati. Il diff è in `retained-runner.diff`. |
| `pilot_profile.py` | Un solo produttore Luna memoria `cd239dc3-848b-4cb7-98ee-57bb96c695cb`; il nuovo ticket viene vincolato una volta per processo dal contratto verificato. Modello, prezzi, limiti e compito non sono scelti dal modello. |
| `input_broker.py` | Schema distinto per i soli estratti C2, archivio esatto, controllo degli hash e due letture complete. Il broker storico dei 39 file non è stato modificato. |
| `delivery_contract.py` | Planner v4 conservato identico alla versione `a7852248…` già verificata. |
| `native_delivery_probe.py` | Copia del trasporto ristretto `NativeOnly` già usato nella prova nativa. Il suo `main` senza modello non viene invocato dall'entrypoint nuovo. |
| `model_entrypoint.py` | Collega i controlli prima di ogni intento POST, verifica le ricevute, registra il rapporto nativo e conferma soltanto la consegna. Non è un orchestratore o uno scheduler. |
| `build_inputs.py` | Prepara localmente l'archivio e il manifest. Nessuna rete, creazione ticket o modifica di agenti. |
| `test_model_report.py` | Prove della composizione con API/provider esplicitamente simulati e l'archivio PDF reale. Nessun uso di credenziali. |

Il nuovo entrypoint estende `Runner.preflight`: prima esegue il controllo originale di budget, identità, STOP, scadenza e ricevute; poi raccoglie lo stato nativo fresco e applica il contratto v4. Questo avviene **prima** della scrittura di ogni `*-dispatch.json`, non dentro il client dopo l'intento. Il documento deve essere ancora assente prima di ciascuna richiesta al modello.

I due canali rimangono separati. `FixedHttp` usa la chiave OpenAI gestita esclusivamente per `api.openai.com`, senza redirect, proxy o retry. `NativeOnly` usa la chiave Paperclip gestita solo per le proprie route loopback. Il modello vede un solo strumento di lettura; non dispone del client di consegna, di shell, scritture prodotto o navigazione.

## Limiti economici conservati

Tre POST al massimo; input serializzato massimo 24000 byte; riserva 50000 token per POST; output 2048/2048/8192. Il massimo input/cache-write impiegato è 0,25 USD/M, l'output0,50USD/M, sulla base della ricevuta già verificata dal coordinatore `pricing-primary-20261211.json` nel dossier originale. Non è stata svolta una nuova ricerca delle tariffe per questo candidato.

La riserva è **0,043644 USD**, entro il cap 0,05 USD. Il margine storico di 1,133 USD e le ammissioni native di azienda/progetto/agente rimangono invariati. I pending receipt, da soli, non introducono un falso HOLD. Incidenti attivi, uso effettivamente non valorizzato, cap insufficienti, STOP, esiti provider ignoti o scadenza fermano il lavoro. La disponibilità del modello viene verificata dal GET già previsto nel run, non dichiarata dai test.

Ogni risposta provider conserva ID, modello, tier e ricevuta d'uso. Un risultato incompleto conserva i consumi conosciuti ma non diventa un rapporto completato. Un esito incerto conserva lo stato ignoto e non autorizza retry.


## Correzione del trasporto CLI — 11 dicembre 2026, 03:43 CET

La lettura del vero adapter installato `2026.1207.0` ha confermato un blocco del primo candidato: `codex_local` passa al command custom argomenti in stile `exec --json`, preceduti dalle opzioni del trasporto. Il primo entrypoint accettava soltanto argomenti vuoti. Inoltre l'import del vecchio probe intercettava `--version` prima del nuovo main e stampava il nome sbagliato; il difetto è stato osservato realmente col comando locale.

`transport_argv.py` ora riconosce soltanto la forma prodotta dall'installazione letta, con modello Luna e sforzo medium fissati, prefisso delle sole variabili nominate e l'eventuale profilo di osservabilità dello stesso RunID. Nessun valore ricevuto configura il modello, un percorso, l'ambiente, il prompt o gli strumenti. Prompt da argv, `resume`, modello diverso, profilo estraneo, rete disabilitata e argomenti aggiuntivi sono respinti prima di un provider. Anche il prompt standard passato su stdin resta fuori dagli input del modello: valgono solo contratto, istruzioni root e archivio fissati.

La versione propria viene gestita prima degli import del probe, che rimane byte-identico. Le nuove regressioni coprono entrambe le cause. `adapter-transport-inspection.json` distingue la lettura di tre GET native, i sorgenti installati e l'esecuzione della funzione pura che costruisce gli argomenti da un vero run del nuovo adapter: quest'ultimo non è ancora avvenuto. Il log della vecchia prova non conteneva `commandArgs`; non viene presentato come ricevuta dell'argv completo.

## Uso riconciliato: significato preciso

`usageReconciled:true` viene costruito soltanto dopo avere verificato tutti i tre intenti, le tre risposte complete, gli ID provider distinti, i limiti per turno, le tre ricevute d'uso, gli aggregati e le due letture effettive. Un file vuoto, troncato, incoerente o un rapporto diverso viene respinto. I conteggi cache-write eventualmente presenti restano annotati nel riepilogo; non viene inventato un nuovo campo di costo nativo.

Questa riconciliazione riguarda **ricevute d'uso complete**. Il riepilogo dichiara separatamente `nativePricing:OBSERVE_SEPARATELY_AFTER_NATIVE_RUN` e `providerInvoice:NOT_OBSERVED`. Non equivale a una fattura o al saldo del provider. L'evento aggregato d'uso viene emesso una volta dal runner, anche se la consegna fallisce dopo il modello. Il finale del vecchio probe che emetteva zero token non viene riusato.

## Consegna e portata reale del recupero

Il rapporto e `result.json` vengono salvati e sincronizzati prima delle operazioni native. Seguono registrazione sul solo nuovo ticket, GET dei byte e della revisione, nuovo preflight v4 e un PATCH circoscritto a stato/commento/correlazione. Il gate finale viene soltanto letto e confrontato. Nessun percorso di approvazione viene inventato; nessuna policy, assegnazione o dipendenza viene cambiata.

Non si ripete il PUT volutamente conflittuale del probe: quella era una controprova sul documento di test. Gli intenti e gli esiti delle nuove richieste native sono separati dalle ricevute del modello.

**`--deliver-existing` è limitato allo stesso run ancora `running`. Non è un recupero nativo generico dopo la fine del processo.** Un nuovo heartbeat ha un altro RunID e il lease monouso lo rifiuta; un run terminale non supera il preflight di una nuova consegna. I test di retry simulano esplicitamente lo stesso run attivo. Dimostrano che in quel perimetro non viene richiamato il provider né ripetuto il PUT già riuscito.

Se un PATCH ha raggiunto il server ma la risposta è andata persa, lo stato già `done`, il documento identico, il piano precedente e il gate invariato permettono una riconciliazione di sola lettura. Se la registrazione è incerta e il documento risulta ancora assente, non viene ripetuta alla cieca. Nessuna di queste condizioni avvia un ciclo modello.

Dopo un fallimento terminale, il coordinatore board deve recuperare il solo rapporto già pagato mediante il normale percorso nativo autorizzato, conservando lo stato originario del run. Questo candidato non implementa tale controller. Nessuna richiesta di nuovo consenso all'utente è implicata dal limite tecnico.

## File operativi che deve preparare root dopo la review

Non sono presenti in questo pacchetto: `model-contract.json`, `live-config.json`, `root-model-review.json`, `model-binding.json`. Non sono prodotti dai test fuori dalle directory temporanee.

1. **Nuovo ticket e contratto.** Il ticket deve essere `board`, nuovo, autonomo, senza parent, blocchi o policy da riclassificare, assegnato al produttore Luna. Titolo `Rapporto · …` e descrizione circoscritta devono includere `cric-delivery-v4:<contractUUID>`. Il gate finale distinto deve avere proprietario e stato aperto; il suo fingerprint viene letto realmente. Il contratto ha schema `cric.report-delivery.v4`, `mode:report_only`, `workMode:model_report`, `dispatchMode:single_explicit`, `deliverable:bounded_report`, `issueScope:board`, i sei UUID richiesti, date con timezone, hash del manifest, entrypoint, descrizione e gate, secondo il planner conservato.
2. **`live-config.json`.** Schema conservato `cric.readonly-swarm.v2`; campi esatti richiesti da `validate_config`: `pilot_id`, `company_id`, `project_id`, `agent_id`, `issue_id`, `task:luna-c2-excerpt`, `archive`, `manifest`, `archive_sha256`, `manifest_sha256`, `expires_at`, `read_plan`. Gli input sono `inputs.zip` e `input-manifest.json` nella directory distribuita; il piano viene copiato dal manifest. La scadenza coincide col contratto e non supera 11 dicembre 2026 alle 23:59:59 CET.
3. **`root-model-review.json`.** Ricevuta effettiva del root, dopo lettura del codice: `decision:APPROVED_FOR_SINGLE_MODEL_REPORT`, `recordedAt`, `contractSHA256`, `configSHA256`, `codeSHA256` per gli esatti otto `CODE_FILES`, `inputManifestSHA256`, `maxProviderUsd:"0.05"`. Non è una firma crittografica né un'autorizzazione dedotta dal documento storico dei target.
4. **`model-binding.json`.** Schema `cric.model-report-binding.v4`, `dispatchAuthorized:true`, digest canonici di contratto/config, mappa `codeSHA256` identica alla review e hash dei byte di `root-model-review.json`. Il root è il writer di questa autorizzazione; il worker può soltanto verificarla.

La directory distribuita deve essere figlia di `harness-v2`; l'adapter deve usare il nuovo `model_entrypoint.py` come command, quella directory come cwd, modello `gpt-6-luna`, timer spento, wake per il solo dispatch preparato e concorrenza 1. Il coordinatore prepara backup/configurazione, osserva eventuali avvii già avvenuti prima di un invoke esplicito e ripristina il binding dopo il termine. Il root ha aggiunto separatamente `prepare_model_report.py`, di cui rimane unico writer: contiene preparazione nativa e modifica del command solo dopo la propria autorizzazione; non è stato eseguito da science_quality. Nessuno script di dispatch è stato eseguito.

Un file `STOP` nei livelli di guardia viene rispettato prima di ulteriori richieste al modello. I token runtime restano forniti da Paperclip; non vanno copiati nei quattro file operativi.

## Verifiche e limiti

La ricevuta `offline-test-report.json` registra l'esecuzione e gli hash finali. Le34prove coprono composizione positiva con ZIP reale, v4 prima degli intenti, mutazione di gate/input fra i turni, autorizzazione root, vecchio ticket/policy umana, budget e STOP, riserva, esiti ignoti/incompleti, ricevute parziali, aggregazione d'uso, rapporto/documento diverso, lease monouso, consegna nello stesso run, rifiuto del nuovo RunID e del run terminale, riconciliazione in sola lettura.

Un primo test iniettava la corruzione del ZIP prima della lettura dello strumento e attendeva l'eccezione del preflight successivo: il broker fermava correttamente il lavoro prima, con `BadZipFile`. L'iniezione è stata spostata dopo la prima lettura per verificare la condizione realmente voluta, senza cambiare il controllo di produzione né allentare l'asserzione sul secondo intento assente.

La prova nativa AND-289 resta una prova precedente della consegna deterministica, raccolta dal root. Le prove qui presenti non ripetono autenticazione o transazioni reali e non attestano ancora un'inferenza seguita dalla consegna v4 nel runtime nativo. Nessun rapporto del modello, risultato NotebookLM, fattura o ricevuta provider è inventato nel pacchetto.

Riproduzione locale:

```bash
python3 -m unittest -v test_model_report.py
python3 model_entrypoint.py --version
```

Il secondo comando stampa solo la versione. L'entrypoint ordinario senza binding e review effettivi fallisce; la CLI diretta del runner copiato è disabilitata.
