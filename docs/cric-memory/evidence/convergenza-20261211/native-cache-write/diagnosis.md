# Cache-write del pilot AND-290: diagnosi del percorso nativo

**2026-12-11T04:16:59+01:00 — Europe/Rome. Revisore: Astra / notebook_sources.**
Stato: diagnosi in sola lettura; proposta non implementata.

## Risposta

**Il core installato di Paperclip dispone già di `usage.cacheWriteTokens`, lo conserva nelle ricevute e può tariffarlo separatamente. Il protocollo JSONL dell’adapter `codex_local` installato non lo acquisisce.** Aggiungere soltanto `cache_write_tokens` all’evento emesso dal nostro runner non risolverebbe il problema.

L’installazione letta è etichettata **2026.1207.0**. I percorsi seguenti sono relativi a:

`/Users/andreamarro/.npm/_npx/43414d9b790239bb/node_modules/@paperclipai/`

La versione del package non implica che i byte coincidano con una distribuzione upstream intatta: gli hash effettivi sono nella ricevuta.

## Dove si perde il contatore

| Passaggio | Evidenza letta | Esito |
| --- | --- | --- |
| Produttore del pilot | `bounded_runner.py`, righe 215–222, 238 e 410–414, nella copia del pilot | Estrae, somma ed emette soltanto input, cache-read e output. Le risposte provider complete restano salvate. |
| Riconciliazione del pilot | `model_entrypoint.py`, righe 160–218 | Legge separatamente `cache_write_tokens` e conserva la sequenza osservata; non la inserisce nell’evento nativo del runner. |
| Filtro dello stream | `adapter-utils/dist/usage-checkpoint.js`, righe 3–29 e 100–111 | L’allowlist non contiene `cache_write_tokens`. Il campo verrebbe eliminato prima del parser progressivo. |
| Parser Codex | `adapter-codex-local/dist/server/parse.js`, righe 23–50 e 81–91 | Riconosce soltanto `input_tokens`, `cached_input_tokens`, `output_tokens`. Anche la lettura finale diretta ignora le scritture. |
| Collegamento adapter | `adapter-codex-local/dist/server/execute.js`, righe 1176–1215 e 1383–1393 | Lo stream passa dal filtro al parser; il risultato finale usa lo stesso parser. Entrambe le vie devono conservare il dato. |

Il filtro ammette altri nomi di contatori usati da adapter diversi, ma il parser Codex non li interpreta. Non costituiscono quindi un’alternativa già supportata per questo evento.

## Il supporto già presente nel core

`adapter-utils/dist/types.d.ts`, righe 21–28, definisce `UsageSummary.cacheWriteTokens?` come **sottoinsieme di `inputTokens`**. Quest’ultimo comprende input ordinario e scritture cache, ma esclude le letture cache. I token di scrittura non vanno aggiunti una seconda volta al totale.

`server/dist/services/usage-receipts.js` accetta il campo nello schema alla riga 27; conserva la ricevuta completa nelle righe 125–132; proietta `...receipt.usage` in `usageJson` alla riga 233; somma le scritture fra tentativi alle righe 720–724. Il passaggio finale del run riusa la ricevuta acquisita (`heartbeat/runtime-execution.js`, righe 732–740). Il merge della proiezione precedente in `heartbeat/run-lifecycle.js`, righe 783–786, conserva il campo anche se la normalizzazione dei tre totali in `run-state.js` non lo ricopia.

`server/dist/services/codex-pricing.js`, righe 31–38, calcola già:

- input ordinario = `inputTokens - cacheWriteTokens`;
- letture cache = `cachedInputTokens`;
- scritture cache = `cacheWriteTokens`;
- output = `outputTokens`.

La funzione mantiene `costStatus: "estimated"` e registra se le scritture sono state riportate. Non ricalcola una ricevuta che possiede già un costo, secondo le guardie alle righe 16–25.

La persistenza può usare il JSONB nativo `run_usage_receipts.receipt_json` e `heartbeatRuns.usageJson`. **Non serve un secondo registro contabile.** `cost_events` non dispone di una colonna separata per il numero di scritture: registra il costo e la provenienza, mentre il dettaglio dei token resta nella ricevuta del run. Non deduco che ogni vista aggregata esponga già il nuovo conteggio.

## Effetto numerico sul campione, senza modificare la storia

I tre consumi osservati sono 1.108 / 2.594 / 3.503 token in ingresso, 33 / 31 / 2.898 in uscita e 0 / 2.462 / 3.500 scritture cache. Tutte le scritture risultano `ttl_30m_tokens`; le letture cache sono zero.

Applicando **soltanto la rate card installata** — 0,10 USD/M input ordinario, 0,125 USD/M scrittura e 0,50 USD/M output — si ottiene:

| Quantità | Valore |
| --- | ---: |
| Input complessivo, già comprensivo delle scritture | 7.205 |
| Scritture cache, sottoinsieme dell’input | 5.962 |
| Input ordinario residuo | 1.243 |
| Output | 2.962 |
| Stima nativa originale da conservare | 0,002201500 USD |
| Ricalcolo controfattuale con il conteggio distinto | 0,00235055 USD |
| Differenza aritmetica | 0,00014905 USD |
| Limite conservativo già documentato | 0,00328225 USD |

È una controprova aritmetica con `Decimal`, **non una fattura, una tariffa corrente verificata o una rettifica applicata**. La stima originale, le ricevute e il run AND-290 rimangono invariati. Il cap di 0,05 USD e la riserva storica di 1,133 USD non richiedono modifiche per questa diagnosi.

Il core dispone di una sola tariffa cache-write e non di contatori distinti per TTL. Questo limite va mantenuto esplicito: il caso osservato è omogeneo a 30 minuti; durate miste richiederebbero una valutazione successiva, senza fingere che il contratto attuale le rappresenti.

## Proposta minima per un incremento futuro

1. **Produttore:** includere il conteggio validato delle scritture nell’unico evento terminale di utilizzo, dopo averlo riconciliato con le ricevute provider immutabili. Si propone il campo wire `usage.cache_write_tokens`; oggi non è riconosciuto. L’assenza deve rimanere distinta dallo zero. La modifica va introdotta in una nuova versione fissata del pacchetto, preservando gli artefatti del pilot concluso.
2. **Filtro:** aggiungere quel solo campo numerico all’allowlist di `adapter-utils/src/usage-checkpoint.ts`, corrispondente al modulo installato letto. Conservare il comportamento che rende visibili al parser i tipi invalidi senza trattenere il loro contenuto.
3. **Parser:** in `adapter-codex-local/src/server/parse.ts`, validare intero sicuro non negativo e `cache_write_tokens <= input_tokens - cached_input_tokens`; mappare il valore opzionale in `usage.cacheWriteTokens`. Aggiornare dichiarazioni e test tramite il normale build del package. Stream e lettura finale devono produrre lo stesso risultato.
4. **Core esistente:** riusare schema, spool, ricevuta, tariffazione e idempotenza attuali. Non introdurre un secondo evento per aggiustare AND-290, non importare una fattura inesistente e non riscrivere il ledger storico.

I percorsi `src` derivano dalle source map installate. Nessuno di questi file è stato modificato.

## Controprove offline da eseguire prima dell’adozione

Le prove funzionali seguenti sono **proposte, non eseguite**:

- Passare l’evento AND-290 arricchito al filtro/parser attuale e mostrare la perdita del campo; la versione corretta deve preservare 5.962 scritture in entrambi i percorsi.
- Verificare l’invariante: 7.205 input + 0 cache-read + 2.962 output = **10.167 token**, senza aggiungere nuovamente le scritture.
- Caso con cache-read: input 100, letture 20, scritture 30, output 10 → input nativo 80, letture 20, scritture 30; totale 110.
- Distinguere campo assente e zero; rifiutare stringhe, frazioni, negativi e scritture superiori a input meno letture. Una proiezione filtrata non deve trasformare un valore invalido in uno zero valido.
- Spezzare il JSONL in chunk e passare da `onUsage`, `flush` e completamento: il conteggio deve arrivare identico allo schema e al merge finali.
- Chiamare soltanto la funzione pura di tariffazione su una ricevuta sintetica: atteso 0,00235055 USD con questa rate card, e costo preesistente invariato.
- Sommare tre ricevute uniche una volta; verificare che consegna e recupero non generino una seconda emissione o inferenza.

Queste controprove si possono eseguire su copie fissate dei moduli con callback in memoria, senza provider, database reale, heartbeat, credenziali o policy.

## Limiti dell’ispezione

La diagnosi deriva dai sorgenti installati letti e dalle ricevute già conservate. Nessuna chiamata nativa, nuova inferenza, esecuzione del codice produttivo, modifica al runtime, al database, alle policy o alla contabilità. La sola esecuzione numerica è stata l’aritmetica decimale sopra riportata. Non è richiesta una nuova sospensione globale del lavoro.
