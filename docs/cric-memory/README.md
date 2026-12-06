# CRIC — memoria del progetto e grafo delle prove

**Ingresso per qualsiasi agente, modello o chat.** Questa memoria collega intenzioni, decisioni, codice, prove, problemi e storia. Non sostituisce il Core, i registri del corpus o il RUNLOG. È una fotografia documentata al **6 dicembre 2026**: prima di agire riconcilia le fonti correnti.

**Aggiornamento della serata 5–6 dicembre:** [summa unica e fonti](sources/ARDESIA-SUMMA-20261206.md) · [episodio nel RUNLOG](../ops/ARDESIA-RUNLOG.md#sessione-20261205-06-summa) · [Piano unico Ardesia](https://chatgpt.com/space/page_6bc21ec3547c8191b5f109cf64959fed). Nel grafo cerca `SESSION-20261205-06-SUMMA`, `DECISION-ARDESIA-UNIFIED-DIRECTION` e `DECISION-AGENTS-GRADUAL-250`. La Page può richiedere accesso al proprietario; la summa in Git resta leggibile autonomamente.

## Da quale ramo leggerla

La fonte canonica di questa memoria è **`main`**. I rami `officina-di-fisica` e `docs/cric-launch-radar-20261202` hanno storie diverse: l’ingresso può rimandare qui senza che la CLI sia presente nel loro checkout. Per usare i comandi sotto, apri un checkout separato della linea `main` che contiene questa consegna. Mantieni il checkout del prodotto sul ramo necessario all’incarico e non copiare il grafo in registri concorrenti.

Un agente con accesso soltanto a GitHub può leggere direttamente questo ingresso, l’[indice testuale](INDEX.md), i [record aggregati](graph.json) e le fonti dei nodi. Un agente senza shell deve dichiarare che i comandi non sono stati eseguiti. La consultazione del grafo non richiede un account Graphiti, Figma, Neon o un plugin specifico.

## Comincia da qui

1. Leggi [AGENTS.md](../../AGENTS.md) e genera lo stato tecnico con `python3 bin/state/project_state.py`. Se un servizio non è accessibile, conserva `UNAVAILABLE`: non trasformarlo in un esito negativo o positivo.
2. Leggi [situazione e priorità](STATUS.md), poi i [principi di Andrea](PRINCIPLES.md). Il mandato vigente dà priorità alla comprensibilità e all'esperienza didattica su tutti i sei microcorsi. La [summa del 6 dicembre](sources/ARDESIA-SUMMA-20261206.md) collega visione, tre piani, strumenti e stato reale dell’avvio; preparazione commerciale, pubblicazione e incassi restano atti distinti.
3. Recupera soltanto il contesto del tuo incarico con i comandi sotto. Apri le fonti dei nodi pertinenti, verifica ramo, SHA, ambiente e proprietà dei file prima di modificarli.
4. Alla chiusura applica il [protocollo di aggiornamento](AGENT-PROTOCOL.md). Il lavoro non finisce con una nota in chat: deve lasciare una modifica verificabile e collegata nel repository.

## Dove trovare ciò che serve

| Cerchi | Apri |
| --- | --- |
| Che cosa vuole Andrea, con fonte e limiti | [Principi e idee](PRINCIPLES.md) e [mandati recenti](sources/USER-DIRECTIVES-20261205.md) |
| Che cosa è integrato, provato, aperto o sospeso | [Stato osservato](STATUS.md) |
| Come siamo arrivati qui, inclusi errori e correzioni | [Storia ragionata](HISTORY.md), [riconciliazione verificabile](evidence/github-reconciliation-20261205.json) e [RUNLOG esistente](../ops/ARDESIA-RUNLOG.md) |
| Mandato originale e i suoi 37 risultati | [Mandato integrale a revisione fissa](https://github.com/AndreaMarro/ardesia/blob/37862c5d76233ec6ac9e0b03b88bb3c6d9978d73/officina-di-fisica/docs/MANDATO-CRIC-20261203.md), [matrice dei 37 risultati dopo F5](https://github.com/AndreaMarro/ardesia/blob/docs/cric-launch-radar-20261202/officina-di-fisica/docs/HANDOFF-ASTRA-CLAUDE.md#dal-mandato-a-ciò-che-è-disponibile) e [START HERE storico e operativo](https://github.com/AndreaMarro/ardesia/blob/docs/cric-launch-radar-20261202/officina-di-fisica/docs/START-HERE-20261202.md) |
| Lavoro C1–C6, quaderni e prontezza per il 10 dicembre | [Mappa di lavoro, prototipi e verifiche](evidence/c1-c6-20261205/README.md) |
| Valutazione concreta di R1.1 | [Rapporto completo](evidence/r11-audit-20261205/VALUTAZIONE_DIDATTICA_R1_1.md) e [22 prove visive](evidence/r11-audit-20261205/README.md) |
| Percorsi nel grafo, dipendenze e rimandi inversi | [Viewer offline](index.html), [JSON](graph.json) e [indice testuale con backlink](INDEX.md) |
| Come aggiornare senza creare un altro archivio disperso | [Contratto per gli agenti](AGENT-PROTOCOL.md), [schema](SCHEMA.md) e [decisione architetturale](decisions/ADR-001-memory.md) |
| Che cosa è stato controllato e che cosa no | [Copertura e limiti](COVERAGE.md), [ricevute di verifica](VALIDATION.md) |

Il viewer è un file HTML autonomo: scaricalo e aprilo nel browser. GitHub mostra il sorgente HTML; non esegue il viewer nella pagina del file. Il JSON e la CLI funzionano senza account, API key, database o modelli. Una preview condivisa, quando presente, è solo una copia del grafo e non una fonte di stato più aggiornata.

## Recupero rapido per un agente

Esegui dalla root del checkout della linea `main` che contiene i file della memoria:

```bash
python3 bin/cric_memory.py context "R1.1" --limit 8
python3 bin/cric_memory.py query "corpus" --limit 8 --json
python3 bin/cric_memory.py show WORK-R11-FEEDBACK
python3 bin/cric_memory.py show WORK-MANDATE-07
python3 bin/cric_memory.py neighbors WORK-R11-FEEDBACK --depth 1
python3 bin/cric_memory.py path CRIC-PR-002 WORK-R11-FEEDBACK
```

La ricerca è deterministica e lessicale. I legami sono espliciti, versionati e motivati dalle fonti. La ricerca non genera nuove relazioni mediante un modello. Il contesto è limitato per evitare di rileggere l'intero archivio a ogni incarico. Il campo `source_hash` permette di confrontare le proiezioni con i record da cui sono state generate.

## Tre stati che non vanno confusi

**Lavoro** indica se una modifica è proposta, in corso, integrata o sospesa. **Prove** indica che cosa sappiamo e da quale osservazione. **Accettazione** indica se la decisione umana pertinente è stata presa. Un nodo può essere integrato e tecnicamente verificato, con accettazione didattica ancora in attesa. Una nota di un agente che dichiara un successo resta una dichiarazione finché la prova pertinente non è stata esaminata.

Le fonti fissate a SHA descrivono quella revisione. I link ai rami servono per lavorare oggi, ma possono cambiare. Il grafo conserva entrambe le funzioni. La storia non viene cancellata quando una nuova priorità la supera.
