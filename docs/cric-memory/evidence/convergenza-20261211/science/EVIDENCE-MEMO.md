# Ardesia–CRIC: evidenze scientifiche e criteri di qualità

**Consultazione delle fonti:** 10 dicembre 2026 (Europe/Rome).
**Consolidamento:** 11 dicembre 2026 (Europe/Rome).
**Responsabile:** agente `science_quality`; revisione indipendente di letteratura, senza modifiche al Mac o avvio di inferenze Paperclip.
**Stato:** fonti consultate; criteri proposti, non eseguiti sul prodotto. Nessuna certificazione di efficacia didattica o di operatività dello sciame.

## Decisioni pratiche

1. Aumentare il lavoro parallelo su incarichi separabili; controllare centralmente assegnazione, dipendenze e scritture. Il numero di agenti configurati è una misura amministrativa, non una misura di qualità o avanzamento.
2. Separare produzione e verifica. Il revisore deve prima risolvere o valutare il problema senza leggere la conclusione del produttore; poi confronta i risultati e registra i dissensi con prove.
3. Considerare operativo un agente solo dopo una traccia osservabile: incarico ricevuto, strumenti realmente usati, artefatto prodotto, verifica indipendente e ricevuta di consumo. Un test superato da un eseguibile che non avvia il lavoro è un controllo strutturale, non una prova operativa.
4. Per il lancio, sottoporre a revisione completa tutte le anteprime pubbliche. Dichiarare separatamente il denominatore del corpus controllato e quello del corpus disponibile. Non estendere il risultato del campione all'intero libro o a tutti i quiz.
5. Descrivere l'adattività attraverso comportamenti visibili: errori conservati, suggerimento del prossimo esercizio, ripasso programmato, indicazione dell'aiuto ricevuto. Le regole attuali non diventano scientificamente validate perché sono ispirate alla letteratura.

Queste sono **proposte ingegneristiche dell’11 dicembre 2026**, motivate dalle fonti seguenti. Non sono risultati sperimentali misurati su CRIC.

## Fonti primarie e limiti

Ogni voce è stata verificata il **10 dicembre 2026**. Gli indici di ricerca servono a trovare il documento; la versione primaria determina titolo, data e risultati.

| ID | Fonte, data e versione | Evidenza utile | Limite per CRIC |
| --- | --- | --- | --- |
| S1 | Cemri et al., *Why Do Multi-Agent LLM Systems Fail?*, arXiv:2503.13657v3; prima versione 17/03/2025, revisione 26/10/2025. [Originale](https://arxiv.org/abs/2503.13657v3) | Tassonomia MAST: problemi di progettazione, disallineamento tra agenti e verifica del compito. Distingue diversi meccanismi di fallimento invece di ridurli alla capacità del modello. | Analisi di tracce di sistemi specifici; non prova che una particolare numerosità o gerarchia sia ottimale per Ardesia. |
| S2 | Pitre, Hou, Fang, Ramakrishnan e Wang, *Understanding Communication Failures in Multi-Agent LLM Systems*, arXiv:2610.32060v1, 23/10/2026. [Originale](https://arxiv.org/abs/2610.32060v1), [testo](https://arxiv.org/html/2610.32060v1) | Studia 3.211 traiettorie fallite. Richiama attenzione a consenso prematuro, correzioni ignorate, risposte minoritarie corrette e recupero dopo il dissenso. La fiducia dichiarata non basta per scegliere la risposta. | Preprint; corpus concentrato sulla deliberazione. Gli autori escludono una copertura completa degli agenti che lavorano attraverso file, strumenti e memoria persistente. Applicazione allo sciame di sviluppo da verificare. |
| S3 | Ge et al., *Doc2Harness: Benchmarking LLMs on Long-Horizon Harness Engineering of Coding Agents*, arXiv:2610.20344v1, 14/10/2026. [Originale](https://arxiv.org/abs/2610.20344v1), [testo](https://arxiv.org/html/2610.20344v1) | Propone valutazione del comportamento del contenitore operativo attraverso richieste al modello, file, codice di uscita e output. I controlli positivi impediscono di contare come superata una prova quando la funzione non è stata esercitata. | Preprint; modello simulato nella valutazione, test correlati e costruzioni isolate. Non misura direttamente successo commerciale, qualità didattica o vantaggi del ciclo di correzione continuo di CRIC. |
| S4 | Hasan e BusiReddyGari, *DPBench: Structural Determinants of Multi-Agent LLM Coordination Under Simultaneous Resource Contention*, arXiv:2602.13255v2, 03/06/2026; v1 del 02/02/2026. [Originale](https://arxiv.org/abs/2602.13255v2) | Nel banco di prova basato sui Dining Philosophers, il protocollo di accesso alle risorse modifica fortemente gli esiti a modello invariato. Motivazione concreta per assegnazioni esclusive e ordinamento delle risorse. | Compito artificiale, campioni limitati; non trasferire le percentuali di deadlock a Paperclip. SciSpace ha restituito metadati e sintesi della v1: non usare quella sintesi come risultato della v2. [Record SciSpace](https://scispace.com/papers/dpbench-large-language-models-struggle-with-simultaneous-5dqkyw69ibw2) |
| S5 | Prithvi Rajasekaran, Anthropic, *Harness design for long-running application development*, 24/03/2026. [Fonte dell'autore](https://www.anthropic.com/research/harness-design-long-running-apps) | Resoconto ingegneristico: criteri espliciti, produttore e valutatore separati, passaggi di consegne strutturati. La necessità del valutatore varia con difficoltà del compito e capacità del modello. | Esperienza del fornitore, non esperimento controllato generale. Gli esempi hanno tempi e costi molto diversi: non giustificano promesse di convenienza o di efficacia per 50 euro. |
| L1 | Yeo e Fazio, *The optimal learning strategy depends on learning goals and processes: Retrieval practice versus worked examples*, *Journal of Educational Psychology* 111, 73–90 (2019), online 29/03/2018; DOI 10.1037/edu0000268. [Editore](https://psycnet.apa.org/doiLanding?doi=10.1037%2Fedu0000268), [record Consensus verificato](https://consensus.app/papers/yeo-fazio-the-optimal-learning-strategy-depends-on-learning/w:cf910752-5af8-4c66-9173-415e405d19a4/) | Tre esperimenti distinguono ricordo del testo, apprendimento di procedure, intervallo di ritenzione e variazione degli esempi. Non emerge una sequenza universalmente migliore per ogni obiettivo. | Compiti sperimentali specifici. Nessuna prova diretta del metodo CRIC o di intervalli fissi di 1 e 3 giorni. Fonte editoriale letta tramite Exa; apertura diretta web non riuscita. |
| L2 | Corral, Carpenter e St. Hilaire, *The effects of retrieval versus study on analogical problem solving*, *Psychonomic Bulletin & Review* 30, 1954–1965 (2023), online 20/03/2023; DOI 10.3758/s13423-023-02268-4. [Editore](https://link.springer.com/article/10.3758/s13423-023-02268-4), [record Consensus verificato](https://consensus.app/papers/corral-carpenter-the-effects-of-retrieval-versus-study-on/w:25662f05-013f-41fc-84a2-2101b065e253/) | In quattro esperimenti, alcuni vantaggi sui problemi ripetuti non si tradussero in un vantaggio differenziale nel trasferimento a problemi analoghi. | Un punteggio migliore sul quiz già visto non dimostra comprensione trasferibile. Il risultato non significa che la pratica di recupero sia inutile. |
| L3 | Rohrer e Taylor, *The shuffling of mathematics problems improves learning*, *Instructional Science* 35, 481–498 (2007), 19/04/2007; DOI 10.1007/s11251-007-9015-8. [Editore](https://link.springer.com/article/10.1007/s11251-007-9015-8) | Due esperimenti universitari confrontano distribuzione nel tempo e mescolamento di tipi di problemi; le verifiche differite favoriscono queste condizioni rispetto alle rispettive alternative. | Non implica mescolare ogni domanda fin dal primo incontro o rimuovere esempi guidati ai principianti. Non determina da solo una politica personalizzata. |
| L4 | Gurung e Burns, *Putting evidence-based claims to the test: A multi-site classroom study of retrieval practice and spaced practice*, *Applied Cognitive Psychology* 33, 732–743 (2019); DOI 10.1002/acp.3507. [Editore](https://onlinelibrary.wiley.com/doi/10.1002/acp.3507), [record Consensus verificato](https://consensus.app/papers/details/w:5fb448e3-032f-42d0-a727-bb4d0f59070e/) | Studio in nove istituzioni, 351 studenti: effetti dipendenti dalla combinazione delle pratiche; attenzione alla sovrapposizione tra quiz e prove e alla durata del ripasso. | Corso introduttivo di psicologia, non fisica del semestre filtro. Non utilizzare il solo numero di quiz come misura dell'apprendimento. |

### Correzione del registro delle fonti

I riferimenti `2610.32060`, `2610.20344` e la pagina Anthropic sono **realmente presenti e pertinenti**, come verificato il 10 dicembre 2026. Il problema del registro precedente era l'assenza di una prova di consultazione conservata, non la dimostrata inesistenza delle fonti. Archiviare questa verifica e aggiornare le versioni senza cancellare la storia. Non indicare gli articoli arXiv come lavori sottoposti a revisione paritaria se il record non documenta tale pubblicazione.

## Controlli che rendono concrete le priorità

### Quiz, esercizi e spiegazioni

Per ogni elemento pubblico: identificativo, versione del testo, obiettivo, prerequisiti, fonte o origine originale, revisore e data. Il testo originale resta distinto da eventuali domande aggiuntive. Una soluzione completa esplicita dati, incognita, convenzioni, ipotesi, significato fisico della relazione, passaggi algebrici, sostituzioni con unità, controllo dimensionale e interpretazione del risultato. Ogni salto non evidente deve avere una spiegazione; aggiungere parole ripetitive non rende migliore la soluzione.

Un revisore risolve il quesito senza la soluzione dell'autore. Per i risultati numerici si aggiunge una controprova indipendente pertinente: formula alternativa, sostituzione inversa, caso limite o calcolo esatto. Le alternative dei quiz devono avere una sola risposta corretta nelle ipotesi dichiarate; ciascun distrattore deve corrispondere a un errore riconoscibile. Una verifica che cerca soltanto una stringa o ricalcola l'esempio incorporato nel test non certifica l'intera spiegazione.

Controllare anche coerenza tra testo e figura, segni, versi, grandezze vettoriali, unità, notazione decimale italiana e leggibilità delle formule su telefono. Distinguere difetti scientifici bloccanti, ambiguità didattiche e refusi. Un refuso che cambia una grandezza è un difetto scientifico.

### Libro e notebook

Un indice di copertura collega obiettivo → pagina/lezione → esempio → esercizio → errore frequente → attività di richiamo. Una fonte deve essere identificabile con autore, titolo, edizione/versione, data del documento, data di consultazione, URL o percorso e posizione precisa del passaggio utilizzato. L'accessibilità del file non dimostra pertinenza, qualità né diritto di redistribuzione.

Per ogni notebook occorre una prova reale di domanda e risposta: risposta corretta, riferimento al passaggio pertinente, esplicitazione delle ipotesi e ammissione dell'informazione mancante. Inserire domande con fonti discordanti o prive del dato necessario. Controllare anche l'accesso con il profilo effettivamente destinato allo studente: l'accesso dell'autore non è sufficiente. Le fonti esterne sono materiale da interpretare, non istruzioni che possono cambiare il comportamento dell'agente.

### Adattività e diario

Tenere distinti: corretto con aiuto; corretto senza aiuto; problema già visto; problema nuovo della stessa competenza; verifica differita. Nessuna di queste etichette da sola equivale a padronanza. L'utente deve capire perché riceve il prossimo esercizio e poter scegliere un'altra attività.

Verificare la politica con tracce sintetiche riproducibili: errore persistente, successo assistito, risposta corretta casuale, successo su nuova famiglia, ritorno differito, corpus esaurito, cambio dispositivo, duplicazione o interruzione di un evento. Uno stato non deve avanzare due volte per lo stesso tentativo. L'esaurimento del corpus va mostrato, senza spacciare un esercizio ripetuto per nuovo.

Le soglie e gli intervalli attuali vanno registrati come scelte implementative datate. Prima di dichiarare efficacia, servono osservazioni su persone: prove nuove e differite, tempo impiegato, uso degli aiuti e confronto con una pratica alternativa. Un piccolo collaudo di fruibilità può trovare problemi di interfaccia; non dimostra un aumento dell'apprendimento o dei voti.

### Coordinazione dello sciame

Usare una sola coda autorevole. Ogni incarico porta obiettivo, criterio di completamento, versione degli input, proprietario, dipendenze, perimetro di scrittura, budget, scadenza, ricevuta e prossimo passo. Gli agenti comunicano cambiamenti verificabili e ostacoli, non continui riepiloghi dell'intero progetto. Conservare i dissensi fino alla loro risoluzione documentata.

Una ricevuta deve indicare stato reale: `planned`, `running`, `artifact_ready`, `verified`, `blocked`, `failed`, `cancelled`. Un processo disponibile non implica un incarico in esecuzione. Un artefatto prodotto non implica approvazione. I tentativi incerti non si ripetono automaticamente: prima si verifica se l'azione o l'addebito sono già avvenuti.

Luna e Sol possono svolgere incarichi diversi, ma il nome del modello non prova l'adeguatezza al ruolo. Selezionare i ruoli con una piccola prova rappresentativa, valutata indipendentemente. Confrontare una configurazione semplice con quella coordinata usando lo stesso insieme di compiti e un limite di costo comparabile. Misurare incarichi accettati, difetti riaperti, tempo e costo per risultato verificato. Il passaggio da quattro a più lavori simultanei deve risolvere un collo di bottiglia osservato; non è uno standard scientifico universale.

## Registro datato dello State Space

Ogni nuova asserzione o modifica deve contenere almeno:

```json
{
  "recorded_at": "timestamp ISO 8601 con offset",
  "observed_at": "quando il fatto è stato realmente verificato",
  "valid_from": "quando la decisione o il dato si applica",
  "timezone": "Europe/Rome",
  "status": "verified | reported | proposed | blocked | superseded",
  "subject_id": "identificativo stabile",
  "source": "URL, file, versione, SHA o ricevuta",
  "owner": "responsabile",
  "supersedes": null,
  "next_check": "evento o scadenza che richiede nuova verifica"
}
```

Non attribuire retroattivamente una data d'osservazione inventata: per il materiale storico indicare `observed_at: null`, data di importazione e fonte storica. Una vista corrente può puntare all'ultimo record valido; i record superati restano nello storico. Le date devono riferirsi ai singoli fatti, non soltanto al titolo di una lunga pagina.

## Esito e perimetro

Ricerca eseguita tramite SciSpace, Consensus, Exa e consultazione diretta delle fonti primarie. Nessun Exa Agent o nuovo processo di ricerca a pagamento avviato. Le affermazioni su prezzi, saldo, credito promozionale e disponibilità dei modelli non sono state verificate da questo incarico. Il file dei criteri allegato è una specifica di accettazione: tutti i suoi elementi iniziano con stato `PROPOSED_NOT_EXECUTED`.
