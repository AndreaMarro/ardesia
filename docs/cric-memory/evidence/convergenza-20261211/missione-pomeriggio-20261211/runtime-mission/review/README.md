# Revisione indipendente del pilot AND-291

**Decisione proposta per la candidata v3 dell’11 dicembre 2026: sospendere il nuovo pilot sul binding del produttore.** Il worker deterministico rilegge documento e stato terminale prima del messaggio di completamento. Il coordinatore può comunque ripristinare il comando ordinario con una richiesta differita ancora in attesa, e persino emettere una ricevuta positiva. Una seconda controprova mostra il ripristino prematuro anche con ricevuta del worker assente.

Revisione eseguita da agente nativo Codex. L'intero esercizio usa dati e filesystem locali, un servizio Paperclip simulato e gli snapshot esportati. Chiamate al Mac, chiamate al provider, inferenze e modifiche al runtime installato: zero. La patch originale e la candidata sono rimaste congelate.

## Evidenze e decisioni

| Priorità | Caso | Comportamento verificato e conseguenza |
|---|---|---|
| Bloccante | Un wake nasce dopo l'ultimo campionamento | In `native_terminal_control.py` 104–113 le diagnostiche vengono lette prima del ripristino. Nella controprova la richiesta passa a `deferred_issue_execution` durante la successiva lettura dell'agente, ancora prima del PATCH. Il comando ordinario è ripristinato con il wake pendente. Il controllo finale 132–139 conta solo le righe run. La stessa esecuzione scrive `coordinatorReadBackVerified=true`, `runCountObserved=1`. Una richiesta differita può precedere la creazione della sua riga run. Il mock riproduce l'ordine degli eventi, senza attribuirgli una probabilità né affermare che il provider abbia eseguito lavoro. |
| Alta | Ripristino prima della validazione della ricevuta | Con ticket `done` e un run terminale, rimuovendo soltanto `result.json` il comando ordinario è già ripristinato quando `read("result.json")` fallisce, righe 113–120. Anche le verifiche di stato del run, costo, documento e digest sono successive al ripristino. Il caso è coerente con una terminazione del worker tra rilettura di `done` e scrittura del risultato. |
| Media | Visibilità e completezza dello snapshot | `has_live_runs` lavora per elenco di stati attivi: uno stato assente o sconosciuto è trattato come quiete nel test. La lettura comune è limitata a 100 run di quell'agente, senza prova di completezza per i run ancora attivi. Le diagnostiche sui wake coprono AND-291, mentre il binding temporaneo e il suo ripristino agiscono sull'intero agente. Nello snapshot finale storico erano visibili 100 righe, zero run attivi e zero timer. Questi limiti descrivono ciò che la prova può certificare; nelle ricevute nessun run più vecchio o estraneo è stato dimostrato in attesa. |
| Verificato localmente | Chiusura prima dell’uscita | Il worker esegue PUT documento, GET e verifica del body, PATCH dello stato, GET e verifica di `done`, scrittura di `result.json`, emissione del terminale. Con PATCH che restituisce `done` e successivo GET che restituisce `in_progress`, nessun risultato e nessun messaggio di completamento. Il claim resta acquisito e un eventuale replay non riscrive il documento. |
| Verificato localmente | Un solo riscatto dello stesso lease | Il file creato con `O_CREAT | O_EXCL` ha avuto un solo vincitore su 32 contese simultanee nella stessa directory. Il writer locale esegue flush e fsync. La firma di assegnazione osservata è ammessa, mentre le firme manuale e retry osservate sono rifiutate. Il controller non invoca manualmente lo scheduler. Il claim protegge quel worker e quella directory. Un run avviato dopo il ripristino può usare un altro comando. |

Un periodo di osservazione più lungo riduce la probabilità di sovrapposizione, ma conserva la stessa finestra temporale prima del PATCH. Per ammettere una prova a zero inferenze, occorre un comando deterministico mantenuto per l’intero ciclo delle consegne tardive, preferibilmente su agente dedicato senza capacità provider. Una seconda strada è un’operazione nativa che blocchi le nuove ammissioni per l’agente, dimostri l’esaurimento di richieste differite, pianificate e run, verifichi artefatto e ricevuta e ripristini il binding sotto la stessa esclusione. Una sequenza aggiuntiva di sole GET non fornisce quell’esclusione. Se manca qualunque prova di consegna o copertura della coda, conservare il binding deterministico e uno stato leggibile di verifica pendente. La disponibilità di una primitiva transazionale sul server resta da dimostrare.

## Costi e credito

Prima priorità è mantenere l’ammissione a nuove inferenze a **0 USD** per questa candidata. L’esercizio locale ha usato zero chiamate al provider. La fattura o il saldo attuale del provider non sono stati rilevati.

La fotografia nativa delle 14:12:04 CET riporta 3,88542348 USD osservati, 6,11457652 USD di margine progetto, 8,11457652 USD di margine azienda e nessuna riserva impegnata. Restano 3 ricevute pendenti e 40 eventi globali senza tariffazione. Entrambe le policy con hard stop riportano zero eventi bloccanti nel proprio ambito. Il lotto proposto è preventivato a 1,12 USD e il margine storico d'incertezza da conservare è 1,133 USD. Prima di un'eventuale inferenza, il coordinatore deve verificare saldo e scadenza effettivi del grant, credito disponibile dopo gli impegni e limite residuo autorizzato di 50 EUR complessivi, incluse le spese precedenti. Il grant originario di 50 USD e la data di scadenza riportata come «12 dicembre» non misurano il credito residuo né fissano un'ora. Prima dell'ammissione servono anche il limite del singolo agente e l'isolamento del dispatch. La scadenza commerciale non modifica questi valori.

## Riproduzione

Dalla radice del workspace:

```bash
python -B -m unittest discover -s runtime-mission/export/scheduler-candidate -p 'test_*.py' -v
python -B -m unittest discover -s runtime-mission/review -p 'test_boundary.py' -v
sha256sum -c runtime-mission/review/source-pins.sha256
```

Sette test della candidata sono passati. Cinque test indipendenti sono passati: due confermano claim e comportamento terminale, due riproducono i ripristini prematuri e uno la tolleranza a stati sconosciuti. Nei tre test che riproducono un limite, PASS indica che la condizione contestata è stata osservata. Per accettare una revisione corretta, invertire le rispettive aspettative nella suite di regressione.

Il replay in directory temporanea di `git apply --no-index --check` e poi della patch su sorgenti precedenti ha prodotto i tre file identici byte per byte alla candidata esportata. I riferimenti sono `patch-replay.txt`, `source-pins.sha256`, `original-tests.txt`, `independent-tests.txt` e `test_boundary.py`.
