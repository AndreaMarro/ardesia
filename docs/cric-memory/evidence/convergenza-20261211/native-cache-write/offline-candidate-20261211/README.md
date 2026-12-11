# Cache-write: candidata offline verificata

**11 dicembre 2026, Europe/Rome. Stato: candidata 4.2.0-cache-write-candidate.1, non installata.**

La diagnosi del pilot è stata trasformata in una patch concreta. Il conteggio delle scritture cache attraversa il produttore, il filtro del protocollo e il parser, con la stessa semantica nel flusso progressivo e nel risultato finale. Sono passati **50 test Python** e **17 gruppi di controprove JavaScript** sui moduli reali copiati. Non sono stati chiamati provider, heartbeat o database; pacchetti installati, policy, run storico e ledger restano invariati. Gli esiti dettagliati sono in [receipt.json](receipt.json), [evidence/python-results.json](evidence/python-results.json) e [evidence/javascript-results.json](evidence/javascript-results.json).

## Cosa cambia

| File o passaggio | Modifica |
| --- | --- |
| Runner Python | Legge `usage.input_tokens_details.cache_write_tokens` soltanto quando il campo esiste. Accetta interi non negativi, senza coercizione da stringhe, booleani o valori nulli. Il limite è input meno letture cache. |
| Aggregazione | Somma una sola ricevuta valida per risposta; blocca ID duplicati e interi non sicuri. Se almeno una risposta non riporta le scritture, omette il totale opzionale. Zero esplicito rimane zero. |
| Ricevute e terminale | Salva la ricevuta prima di promuovere i contatori. Rilegge le ricevute provider e di utilizzo immutabili, controlla il censimento dei dispatch e l'unicità prima di emettere l'unico evento terminale. Un errore di persistenza o riconciliazione impedisce l'evento completo e richiede riconciliazione. |
| Riconciliatore Python | Usa la stessa aggregazione e conserva la sequenza osservata, compresi i valori assenti. Il recupero della consegna mantiene il comportamento precedente. |
| Filtro dello stream | Aggiunge soltanto `cache_write_tokens` all'allowlist. Il comportamento preesistente che elimina i contenuti e conserva un marcatore di tipo non valido rimane intatto. |
| Parser Codex | Mappa il campo validato in `usage.cacheWriteTokens`. Lo tratta come sottoinsieme dell'input nativo, che già esclude le letture cache. Un successivo terminale che non contiene il campo elimina il dato opzionale precedente. Un terminale non valido rimane incompleto e non tariffabile. |

Le patch sono [harness-cache-write.patch](harness-cache-write.patch), [paperclip-upstream.patch](paperclip-upstream.patch) e [adapter-dist-offline.patch](adapter-dist-offline.patch). Quest'ultima serve a riprodurre le prove sui byte installati; l'adozione ordinaria deve passare dai sorgenti TypeScript e dal build del pacchetto. Le dichiarazioni del parser sono aggiornate nella copia offline. `UsageSummary` e la funzione di tariffazione dispongono già del campo opzionale e non sono modificati.

## Provenienza e riproducibilità

Sono stati confrontati gli hash della copia del runner con quelli del pacchetto del pilot ancora presente sul dispositivo: tutti e tre i pin, incluso il profilo invariato, coincidono. Le impronte sono in [evidence/live-harness-pins.json](evidence/live-harness-pins.json). I moduli installati dichiarano versione `2026.1207.0`; i loro metadata non forniscono un `gitHead` e le source map non contengono `sourcesContent`.

Sono stati recuperati i sorgenti ufficiali al tag `v2026.1207.0`, commit [`89c6e38ad182962d6deb99f58580b822131316f2`](https://github.com/paperclipai/paperclip/tree/89c6e38ad182962d6deb99f58580b822131316f2). Il confronto dell'intero AST JavaScript, dopo rimozione dei tipi e normalizzazione delle sole coordinate e rappresentazioni letterali, coincide esattamente per entrambi i moduli modificati: `parse.ts` e `usage-checkpoint.ts`. Anche le copie TS candidate corrispondono ai dist candidati. Questo dimostra la corrispondenza di quei file; non certifica l'intera installazione o la riproducibilità di un build completo. Si veda [evidence/source-correspondence.json](evidence/source-correspondence.json).

I sette file modificati e le dipendenze pure lette sono fissati in [file-pins.json](file-pins.json). Tutte e tre le patch sono state controllate con `git apply --check`, applicate soltanto a copie temporanee dei baselines esatti e confrontate con gli hash candidati risultanti.

Il pacchetto isolato completo è nella cartella di lavoro `work/cache-write-resume-20261211`. Contiene `baseline`, `upstream`, le due copie candidate, fixture e prove. Per rigenerarlo dai baselines già acquisiti, senza accesso di rete:

```bash
python prepare_candidate.py
python tests/test_cache_write.py
node --expose-internals tests/check_modules.cjs
```

La cartella `delivery` contiene il dossier redatto e le patch. Non contiene il pacchetto del pilot completo o i suoi archivi di lettura. I test Python riusano il broker e le fixture storiche presenti nei baselines privati; per eseguirli partendo dal solo dossier bisogna prima recuperare quei file secondo i pin. Il driver JavaScript estrae dai moduli fissati soltanto le tre funzioni pure `asString`, `parseObject`, `parseJson` per risolvere la dipendenza del parser e usa la copia integrale invariata del modulo `shared/money`; non replica il calcolo dei costi.

## Controprove e risultati

Sono state riusate 34 regressioni della composizione originale, comprese letture effettive dello ZIP ammesso, limiti, STOP, budget, autorizzazioni fissate, consegna e recupero. Le 16 nuove prove Python coprono campi assenti e nulli, zero, valori invalidi, limite dopo cache-read, overflow della somma, copertura parziale, ID duplicati, errori di scrittura della ricevuta e manomissione simulata delle ricevute prima del terminale. Le risposte e l'API native sono fixture in memoria; le primitive di rete Python sono interdette.

Le 17 controprove JavaScript eseguono il filtro, il parser, il callback progressivo esatto estratto dall'adapter e le proprietà di contabilizzazione dei suoi tre ritorni finali. Coprono tutti i confini di spezzatura del terminale riprodotto, ultima riga senza newline, doppio `flush`, snapshot cumulativi ripetuti, valore assente dopo un dato presente, terminale invalido successivo, esclusione dei contenuti, contatori legacy identici e parità delle copie TypeScript trasformate. Il processo completo dell'adapter non è avviato.

Il replay usa soltanto contatori e hash delle tre ricevute storiche: non include risposte testuali, ID provider, credenziali o identità native. I valori sono preservati in [fixtures/provider-usage-redacted.json](fixtures/provider-usage-redacted.json).

| Quantità osservata | Valore |
| --- | ---: |
| Input complessivo, già comprensivo delle scritture | 7.205 |
| Letture cache | 0 |
| Scritture cache | 5.962 |
| Input ordinario residuo | 1.243 |
| Output | 2.962 |
| Totale token, senza aggiungere le scritture una seconda volta | 10.167 |
| Costo storico da conservare | 0,002201500 USD |
| Stima controfattuale della rate card installata invariata | 0,002350550 USD |

Il modulo reale `priceCodexReceipt` restituisce la stima attesa con provenienza `openai-standard-2026-09-30`. Una ricevuta che possiede già `costUsd`, `costUsdExact` oppure `cacheAdjustedCostUsd` viene restituita intatta. La prova è in [evidence/pricing-observation.json](evidence/pricing-observation.json): non è una fattura, una verifica delle tariffe correnti o una rettifica applicata.

## Cosa manca per l'adozione ordinaria

Serve la revisione della patch seguita dal build e typecheck normali del monorepo alla revisione fissata, con generazione delle dichiarazioni e delle source map. L'ambiente corrente consente la trasformazione TS e il confronto strutturale, ma non dispone del compilatore e del grafo completo di dipendenze: **quel build non è stato eseguito**. Non va aggirato modificando direttamente i dist installati.

Occorre poi creare un nuovo pacchetto del runner con pin, binding e revisione propri, usando uno spool nuovo. Le ricevute storiche prive del campo non soddisfano la nuova riconciliazione: devono restare preservate, senza riscrittura o riuso come se fossero una nuova esecuzione. Le fixture di autorizzazione usate dai test sono dichiaratamente simulate e non autorizzano alcun run nativo.

Alla successiva esecuzione nativa autorizzata andranno osservati l'accettazione dello schema, la ricevuta e il merge finale. Qui lo schema nativo è stato letto, non eseguito: mantiene il proprio limite di 2.147.483.647 token, distinto dal limite dell'intero sicuro del protocollo; il pilot limitato è molto al di sotto. Non è stato creato un secondo evento contabile per correggere il pilot concluso.

Il contratto di costo attuale mantiene una sola tariffa per le scritture e non distingue TTL. Il campione storico è omogeneo a 30 minuti. Con durate miste o copertura incompleta non si deve dedurre una tariffazione esatta: quando manca un contatore, il totale opzionale resta assente e la stima legacy mantiene esplicita la propria assunzione.
