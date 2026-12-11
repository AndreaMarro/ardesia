# Revisione Ardesia–CRIC

Data (Europe/Rome): 2026-12-11T01:08:41+01:00

Modello: gpt-6-luna

Stato: rapporto del modello, revisione indipendente richiesta. Nessuna pubblicazione o approvazione umana.

# Rapporto di coerenza — memoria State Space e snapshot dello sciame

## Esito sintetico

Le porzioni lette non dimostrano una contraddizione cronologica, ma richiedono di tenere separati **l’ora di osservazione della memoria**, **la finestra degli eventi dichiarata** e **l’ora dello snapshot dello sciame**. Mostrano inoltre due insiemi distinti — il pilot precedente da 35 file e la preview da 39 — e dicono esplicitamente che il nuovo sciame era preparato ma non eseguito.

Restano invece non determinabili da queste sole porzioni: se il pilot abbia comportato inferenza reale o simulata, se il costo stimato sia stato fatturato e se la preview equivalga a una pubblicazione pubblica. Le formulazioni che suggeriscono queste conclusioni andrebbero precisate.

## Fatti leggibili nelle porzioni

- In `review/luna-memory-1.txt`, nodo `EVIDENCE-CONVERGENZA-20261211`: `recorded_at` e `observed_at` sono entrambi `2026-12-11T00:22:00+01:00`; la finestra eventi dichiarata è **10–11 dicembre 2026, Europe/Rome**. Il nodo riporta `work_status: in_progress`, `evidence_status: observed`, `acceptance_status: pending`.
- In `review/luna-memory-2.txt`: snapshot osservato alle `2026-12-11T00:52:36.627533+01:00`; `preview_files: 39`; il pilot precedente è `succeeded`, con `source_files: 35` e `scope: partial review`; il costo è `native_cost_estimated_usd: "0.001389780"`; il nuovo sciame è `prepared; not run`.
- La prima porzione riporta, nella sintesi, una landing di 39 file in preview protetta e sei esempi revisionati. Lo snapshot corrobora il **conteggio di 39 file**, ma nelle porzioni disponibili non documenta autonomamente la distribuzione della preview né i sei esempi.
- La prima porzione afferma che prove simulate, deploy `READY` e campione scientifico hanno ambiti distinti. Non specifica però, nelle porzioni lette, quale modalità d’inferenza abbia usato il pilot precedente.

## Correzioni puntuali

### 1. Ora di osservazione e data degli eventi

**Fonte e porzione:** `review/luna-memory-1.txt`, nodo `EVIDENCE-CONVERGENZA-20261211`, campi `recorded_at`, `observed_at`, `scope.event_window` e `sources[].observed_at`; `review/luna-memory-2.txt`, campo `observed_at`.

**Valutazione — gravità bassa, ambiguità temporale.**
Le date non sono incompatibili: le `00:22` sono l’ora registrata nel nodo e attribuita all’osservazione delle fonti; le `00:52:36.627533` sono l’ora dello snapshot dello sciame. La finestra 10–11 dicembre non assegna, da sola, una data precisa a ciascun evento. Non trattare quindi le `00:22` come ora di svolgimento di tutti gli eventi, né lo snapshot delle `00:52` come nuova prova della loro esecuzione.

**Originale:**
`event_window: "10–11 dicembre 2026 Europe/Rome"`;
`recorded_at` e `observed_at`: `2026-12-11T00:22:00+01:00`.

**Versione proposta:**
> Finestra degli eventi dichiarata: 10–11 dicembre 2026, Europe/Rome; le singole date e ore degli eventi non sono specificate in questa registrazione. Record registrato e osservato il 2026-12-11 alle 00:22:00+01:00. Snapshot dello sciame osservato il 2026-12-11 alle 00:52:36.627533+01:00.

**Verifica necessaria:** confrontare i timestamp con le ricevute primarie del checkpoint per attribuire date e ore ai singoli eventi. Tale verifica non è svolta in questo rapporto.

### 2. Distinguere il pilot da 35 file dalla preview da 39

**Fonte e porzione:** `review/luna-memory-2.txt`, campi `preview_files` e `prior_pilot`; `review/luna-memory-1.txt`, sintesi del nodo `EVIDENCE-CONVERGENZA-20261211`.

**Valutazione — gravità media, rischio di attribuzione errata.**
La porzione distingue un pilot precedente con 35 file sorgente dalla preview di 39 file. Non dice che il pilot abbia usato i 39 file, né che il nuovo sciame sia stato eseguito su quel set: dichiara anzi `prepared; not run`. Il conteggio della preview non va presentato come dimensione del pilot.

**Originale:**
`prior_pilot.source_files: 35`; `preview_files: 39`; `new_swarm: "prepared; not run"`.

**Versione proposta:**
> Il pilot precedente (run `835c956d-5653-4555-95d4-baf72712fa87`) risulta `succeeded`, con 35 file sorgente e ambito `partial review`. La preview riporta 39 file. Il nuovo sciame era preparato, ma non eseguito. Queste porzioni non attestano che il pilot abbia elaborato i 39 file della preview.

**Verifica necessaria:** verificare manifest e ricevuta del pilot per l’elenco dei file effettivamente usati e confrontarli con indice e hash della preview.

### 3. Pilot riuscito non equivale a inferenza reale attestata

**Fonte e porzione:** `review/luna-memory-1.txt`, sintesi (“pilot reale da leggere nel checkpoint”) e limitazione in `scope.limitation`; `review/luna-memory-2.txt`, `prior_pilot.status` e `prior_pilot.scope`.

**Valutazione — gravità media, qualificazione non dimostrata dalle porzioni.**
`status: succeeded` attesta, nel testo disponibile, l’esito registrato del pilot; `scope: partial review` ne delimita l’ambito. Questi campi non bastano a stabilire se l’esecuzione abbia usato inferenza reale o simulata. La frase “pilot reale” è quindi più specifica di quanto confermi lo snapshot qui letto. La limitazione sulle prove simulate non identifica quali prove o run fossero simulati.

**Originale:**
`pilot reale da leggere nel checkpoint`;
`status: "succeeded"`, `scope: "partial review"`.

**Versione proposta:**
> Pilot precedente registrato come `succeeded`, con ambito `partial review`. Le porzioni disponibili non specificano se l’inferenza del pilot fosse reale o simulata; non dedurlo dal solo stato di successo.

**Verifica necessaria:** controllare la ricevuta del run e le relative prove d’esecuzione. Fino a quel controllo, eliminare o qualificare “reale”.

### 4. Costo stimato non equivale a fattura

**Fonte e porzione:** `review/luna-memory-2.txt`, `prior_pilot.native_cost_estimated_usd`.

**Valutazione — gravità media, rischio di interpretazione contabile.**
Il campo qualifica il valore come **stimato**. Nella porzione non compaiono una fattura, un addebito consuntivo o una conferma di pagamento.

**Originale:**
`native_cost_estimated_usd: "0.001389780"`.

**Versione proposta:**
> Costo nativo stimato del pilot: USD 0,001389780. È una stima riportata nello snapshot; le porzioni disponibili non attestano fattura, addebito consuntivo o pagamento.

**Verifica necessaria:** consultare una ricevuta di billing o un documento contabile prima di usare il valore come costo fatturato o consuntivo.

### 5. Preparazione, `READY` e pubblicazione sono stati distinti

**Fonte e porzione:** `review/luna-memory-2.txt`, `new_swarm` e `preview_files`; `review/luna-memory-1.txt`, sintesi sulla preview protetta e limitazione su deploy `READY`.

**Valutazione — gravità media, rischio di sovrastimare lo stato di rilascio.**
Il nuovo sciame risulta **preparato ma non eseguito**. La prima porzione riporta una preview protetta e distingue il deploy `READY` dagli altri ambiti; il solo numero di file, però, non prova una pubblicazione pubblica. Né `READY` né “preview protetta” devono essere riscritti come “pubblicato” senza una prova specifica.

**Originale:**
`new_swarm: "prepared; not run"`;
la sintesi parla di landing “distribuita in preview protetta”; la limitazione menziona un “deploy READY”.

**Versione proposta:**
> La preview protetta della landing è riportata nella sintesi con 39 file. Il nuovo sciame era preparato, ma non eseguito. Lo stato `READY` del deploy, la disponibilità della preview e la pubblicazione pubblica sono condizioni distinte; queste porzioni non attestano una pubblicazione pubblica.

**Verifica necessaria:** controllare la ricevuta di deploy per lo stato effettivo, la destinazione e l’eventuale visibilità pubblica. La lettura del solo snapshot non basta a stabilirli.

### 6. Stato complessivo della memoria e dipendenza della sintesi Astra

**Fonte e porzione:** `review/luna-memory-1.txt`, campi `work_status`, `evidence_status`, `acceptance_status`; `review/luna-memory-2.txt`, `Astra_synthesis`.

**Valutazione — nessuna contraddizione, ma stati da non appiattire.**
`observed` qualifica lo stato dell’evidenza registrata; non significa che il lavoro sia concluso o accettato. Il record dichiara `in_progress` e `pending`; il pilot precedente è riuscito nel proprio ambito parziale; il nuovo sciame non è stato eseguito. La nota che la sintesi Astra “depends on eight complete reports” esprime una dipendenza, non dimostra da sola che gli otto rapporti siano stati completati o consegnati.

**Versione proposta:**
> Record osservato; lavoro ancora `in_progress`, accettazione `pending`. Il pilot precedente risulta riuscito nel solo ambito indicato (`partial review`); il nuovo sciame era preparato ma non eseguito. La sintesi Astra è indicata come dipendente da otto rapporti completi; il loro completamento e la loro consegna non sono attestati da queste porzioni.

## Limiti della revisione

La copertura è limitata alle porzioni richieste di `review/luna-memory-1.txt` e `review/luna-memory-2.txt`. I percorsi di checkpoint, manifest, ricevute e audit citati nel record non sono stati letti né verificati qui. Di conseguenza, il rapporto valuta la coerenza interna e la precisione delle formulazioni disponibili: non certifica l’esecuzione del pilot, la modalità d’inferenza, i costi effettivi, il deploy, la pubblicazione o il completamento delle dipendenze di Astra.

## Ricevuta delle letture effettive

- review/luna-memory-1.txt — SHA256 `33e94cb0864b63aafc2fb97cec923ff3266b8f6eea51ea3963a679aa4d6df282`; offset 0, caratteri 4899.
- review/luna-memory-2.txt — SHA256 `0b879cb338a5cf333b59d60a556f5d234fdc32fc3383086e751d31b2292f8c0a`; offset 0, caratteri 690.
