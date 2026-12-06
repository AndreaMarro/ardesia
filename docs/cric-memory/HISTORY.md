# CRIC — storico riconciliato e stato verificato

**Seguito del 6 dicembre:** la [summa della serata](sources/ARDESIA-SUMMA-20261206.md) e l’[episodio unico nel RUNLOG](../ops/ARDESIA-RUNLOG.md#sessione-20261205-06-summa) collegano i tre piani, la visione generale e lo stato reale degli agenti. Nel grafo: `SESSION-20261205-06-SUMMA`. Le sezioni seguenti conservano la storia precedente e i suoi perimetri.

**Ricognizione in sola lettura del 5 dicembre 2026.** Il prodotto canonico è `77ce411d`; la memoria documentale è `38356502`; la proposta R1.1 è `8bee65dd`, nella PR #386 ancora aperta in bozza. Il lavoro scientifico avanzato è conservato a `4e9a37eb`; la sua riconciliazione separata è a `bd36dc01` e l’ultima CI è terminata con esito negativo. La valutazione diretta dell’esperienza didattica resta aperta nelle fonti consultate. [Canone][S01] · [Memoria][S02] · [PR #386][S03] · [Nuovo mandato][S04] · [CI di riconciliazione][S29]

Questo documento distingue ciò che è integrato, ciò che è stato verificato entro un perimetro, ciò che è una proposta editoriale e ciò che è stato reso pubblico. È un ingresso storico utilizzabile per la nuova memoria a grafo. I dati strutturati corrispondenti sono in [ricevuta strutturata](evidence/github-reconciliation-20261205.json).

## 1. Metodo e limiti della ricognizione

Sono stati letti via connettore GitHub gli head dei rami interessati, i metadati delle PR e dei workflow, i registri del corpus e i dossier delle fasi. I numeri del corpus sono stati ricalcolati sugli ID dei registri: non sono copiati dai riepiloghi di chat. Il log completo del nuovo fallimento è stato letto per stabilire esito, numero dei test e perimetro interrotto. Nessun test del prodotto è stato eseguito nuovamente in questo sottocompito.

Il coordinatore /root ha eseguito il 5 dicembre un GET a [api/health](https://officina-di-fisica.vercel.app/api/health): la risposta indica `commit: ac3084e015fea78e346527952bf7ecad6b064c0a`, `edition: 1.1.0`, `product: officina-di-fisica`. È una verifica live circoscritta all’health, comunicata a questo sottocompito; non ripete i cinque percorsi HTTPS, la modalità di tutte le offerte o la valutazione didattica. Il pacchetto offline è attestato da un commento di consegna e da un workflow riuscito; non è stato riscaricato o avviato qui. Le prove storiche con identità sintetiche e gli audit degli agenti non diventano per questo studi con persone reali. [Rilascio storico][S19] · [Consegna offline][S26] · [Workflow offline][S27]

L’utente attribuisce la linea di lavoro storica a «Sol 6.2 massimo». Questa attribuzione è conservabile come informazione della conversazione. Dai soli nomi degli autori GitHub non si deduce quale modello abbia prodotto ciascun commit. I dossier F2 e successivi descrivono invece esplicitamente l’attività di Astra e dei revisori distinti. [Dossier F2][S14]

## 2. Situazione corrente: sei linee da tenere separate

| Linea | Riferimento verificato | Stato e significato |
|---|---|---|
| Prodotto canonico | `officina-di-fisica@77ce411db3b95afd45cb2a3ebe51588cbdded07c` | Merge della PR #384, fase 5. È la base tecnica da preservare. |
| Memoria vigente | `docs/cric-launch-radar-20261202@38356502d48d439e59bbe2de6562c687adae9f00` | Merge della PR #387: il mandato di revisione didattica prevale sui prompt precedenti incompatibili. |
| Preview didattica | `revision/cric-esperienza-didattica-20261204@8bee65dd82c0e6921ccaf4a10f791f04967d4e25` | R1.1, PR #386 aperta DRAFT. CI prodotto e corpus riuscite; accettazione del titolare pendente. |
| Corpus avanzato | `review/cric-converged-runtime@4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa` | Registro avanzato 4.606 quesiti e 302 attività. Integrazione completa pendente; 83 attività aperte. |
| Riconciliazione del corpus | `review/cric-corpus-reconciliation-20261204@bd36dc0128874b0bd3a332f7565e4c87b70d831d` | Linea isolata di recupero delle prove storiche. CI diagnostica terminata FAILURE. |
| Pubblico, health del 5 dicembre | `ac3084e015fea78e346527952bf7ecad6b064c0a` | SHA ed edizione confermate dal GET di /root. Modalità verifica e incassi sospesi restano attestati dai documenti; non ripetuto l’intero percorso pubblico. |

Fonti: [prodotto][S01], [memoria][S02], [preview][S03], [registro avanzato][S09], [riconciliazione][S28], [stato CI][S29], [rilascio][S19].

La lista delle PR aperte letta via API contiene **#340 e #386, entrambe DRAFT**. La #340 conserva precedenti direzioni di prodotto; non è un via libera per integrarle tutte. Le affermazioni «unica PR aperta #340» nei dossier restano vere soltanto per la loro data di osservazione.

## 3. Il lavoro sul corpus: perché 3.312/246 e 4.606/302 sono entrambi veri

### Il checkpoint realmente integrato

La PR #364, integrata il **26 novembre 2026** nel commit `7c29ccc18ad3b42ceecfca509ef57f786bd2c496`, porta il checkpoint a **3.312 quesiti e 246 attività**. La PR dichiara che i nuovi materiali restano DRAFT, che le edizioni e i 991 contenuti pubblicati sono preservati e che le 93 domande d’esame mantengono le protezioni. Otto ulteriori bozze non sono comprese nel conteggio dei completati. Il mandato generale resta dichiarato incompleto. [PR #364][S07]

Il registro del **canone corrente `77ce411d`** conferma direttamente:

| Misura ricalcolata | Canone `77ce411d` |
|---|---:|
| Lotti dei quesiti | 206 |
| ID quesito unici | 3.312 |
| Lotti delle altre attività | 43 |
| ID attività unici | 246 |

Il SHA-256 del testo originale del registro letto da GitHub è `e83e2ca0ef40f4d02f881d992c3b349d2f771ab00d7b0bdec7c81fad99d7e308`. [Registro canonico][S08]

Le prove preparatorie citate dalla PR #364 sono riferite a una specifica SHA precedente. La stessa PR avverte che non sostituiscono i controlli sulla sua head effettiva. Anche questa distinzione va mantenuta nello storico.

### Il lavoro avanzato conservato

Il ramo `review/cric-converged-runtime` è fermo al commit **`4e9a37eb` del 27 novembre 2026, 10:36:01 UTC**. Il suo registro contiene **303 lotti e 4.606 ID quesito unici; 60 lotti e 302 ID attività unici**. Il riepilogo per ID è datato 27 novembre alle 11:35:06, ora italiana. [Registro avanzato][S09] · [Stato per ID][S10]

| Corso | Attività ancora `NOT_FULLY_REVIEWED` |
|---|---:|
| C2 | 22 |
| C3 | 27 |
| C4 | 21 |
| C5 | 13 |
| **Totale** | **83** |

Le altre attività hanno stati riferiti a runtime ed epoche differenti: fra gli altri `1EFC`, `3ED5`, `CB9`, `2096`, `7C72`, `FE5D`, `53BD`, `3C17` e `F357`. Il documento non dichiara un’approvazione universale sulla versione finale: specifica `PENDING_REMAINING_ACTIVITIES_UNIFIED_RUNTIME_AND_CANONICAL_CI`, `humanApproval: NOT_RUN` e `publicationAction: NONE`. [Stato per ID][S10]

Il replay dei quesiti documenta **4.606 ID, 303 lotti, 2.993 verifiche EXACT_ORACLE e 1.613 AI_CONCEPTUAL**. Il suo ambito è `SCIENCE_ONLY`, il runtime è fissato dal digest `cb9fc66d…` e il registro dal digest `a5228a23…`. Il registro finale a `4e9a37eb` ha invece digest `fbed370b…`. La ricevuta del replay è una prova storica legata ai propri input; non certifica da sola tutta l’integrazione dell’ultimo ramo. [Ricevuta scientifica][S11]

La differenza fra i registri è **1.294 quesiti e 56 attività**. Non significa che sia necessario riscriverli: il patrimonio esiste. Non significa neppure che siano tutti pronti da pubblicare nel canone. Il lavoro richiesto è ricostruire provenienza, compatibilità, prove necessarie e disposizione editoriale di ciascuna parte.

### Il problema tecnico ancora aperto

Il vecchio run **45980368706** appartiene a `744ff81f2de491d0f00b55e668fa42164ca0c8ae`, non alla head finale `4e9a37eb`. Risulta FAILURE. Il dossier di riconciliazione conserva il dato storico: **1.805 test, 37 failure e 40 errori**, con passi successivi saltati. [Run storico][S12] · [Dossier di riconciliazione][S28]

Il 4 dicembre è stata aperta una linea separata. Il primo incremento corregge il checkout di `.github`, il recupero delle fixture esatte di 150 quesiti C3/C4/C5 e il contratto V2 delle prove isolate. Il commit successivo `bd36dc01` recupera soltanto i 33 gruppi reader necessari, corrispondenti a 179 reader e 10 schede, con prova di equivalenza ai rapporti congelati. Il piano storico dei 240 non viene inventato. [Dossier][S28] · [Handoff][S26]

**L’ultima CI non è più in esecuzione.** Il run **47434119259**, sulla head `bd36dc01`, è terminato il 4 dicembre alle **22:22:31 UTC** con FAILURE. Il log riporta **1.806 test, 17 failure e 28 errori**. Gli errori riguardano anche guardie di identità tra runtime, prove e fixture storiche; non si possono interpretare automaticamente come 45 difetti fisici distinti o come una misura della qualità didattica. Il passaggio browser/coesistenza non produce i file attesi e l’upload dichiara che non sono stati trovati artefatti. [Run corrente][S29] · [Log del job][S30]

Il commento di handoff delle 22:03 UTC dice correttamente «in esecuzione all’ultima lettura». È stato superato temporalmente dall’esito terminale delle 22:22, che ora deve essere collegato come nuovo evento senza falsificare il commento precedente.

## 4. Le «prime cinque fasi» di Astra: ricostruzione esatta

Le F1–F5 sono **cinque fasi del piano precedente in sette fasi**. Non sono i cinque punti dell’incarico UX del 4 dicembre. Questi ultimi costituiscono un nuovo mandato di lavoro dopo il giudizio negativo del titolare. [Handoff][S06] · [Mandato UX][S04]

| Fase | Prodotto integrato | Memoria integrata | Oggetto |
|---|---|---|---|
| F1, 3 dicembre | [#375](https://github.com/AndreaMarro/ardesia/pull/375), `3d16757c` | [#376](https://github.com/AndreaMarro/ardesia/pull/376), `249dfe7e` | Baseline, matrice 37 risultati, primo incontro C2 e correzione dei rinvii. |
| F2, 3 dicembre | [#377](https://github.com/AndreaMarro/ardesia/pull/377), `62d2c037` | [#378](https://github.com/AndreaMarro/ardesia/pull/378), `8c835bf7` | Ricerca applicata, confronto, riuso, decisioni e rinvii dal codice. |
| F3, 3 dicembre | [#379](https://github.com/AndreaMarro/ardesia/pull/379), `63fe9b69` | [#380](https://github.com/AndreaMarro/ardesia/pull/380), `3f5a97cc` | Esempi, figure, rubrica, diario e punti percentuali. |
| F4, 3 dicembre | [#381](https://github.com/AndreaMarro/ardesia/pull/381), `4f17d7b8` | [#382](https://github.com/AndreaMarro/ardesia/pull/382), `c5ebeafb` | Continuità del lettore, dettaglio, accessibilità, identità. |
| F5, 4 dicembre | [#384](https://github.com/AndreaMarro/ardesia/pull/384), `77ce411d` | [#385](https://github.com/AndreaMarro/ardesia/pull/385), `a7225d86` | Caso del tutor, consegna, ricevute, ripresa e interoperabilità. |

Le SHA complete, gli istanti UTC dei merge e i limiti sono nel JSON associato.

### F1 — una lezione sintetica ha individuato problemi reali

Il campione di densità C2-E001 conduce a L001, L004 ed E007. Il percorso prova letture, osservazioni, accessi e ritorno al quaderno con identità distinte. La risposta iniziale «360 cm³ emersi», la consegna e la correzione vengono ritrovate dopo reload e da un secondo browser.

La lezione fa emergere il rinvio estraneo a Poiseuille sotto il materiale di galleggiamento. La correzione usa la competenza della lezione, preservando Poiseuille dove pertinente. Sono conservati anche i limiti: la raccolta non assegnava ancora il caso di galleggiamento, il cursore tornava a 250 mentre la nota conservava 900, la figura schematica non rappresentava quantitativamente l’80%. Sono problemi affidati alle fasi successive, non cancellati dal PASS della lezione. [Dossier F1][S13]

### F2 — ricerca con esiti e scelte, ancora senza domanda validata

La fase produce dodici percorsi del lettore e sette controprove, tre direzioni grafiche e didattiche, un confronto offline, un inventario di 21 repository approfonditi e 42 percorsi corrispondenti a 41 blob distinti. Il confronto del modello locale comprende 36 risposte in nove situazioni e quattro condizioni.

Le proposte commerciali e i costi in ore sono scenari. La domanda CRIC e la disponibilità a pagare restano da misurare. Il lavoro di F2 è riutilizzabile per decidere come spiegare e consegnare, non dimostra efficacia didattica con studenti. Anche il fallimento provocato dal commento in un file protetto è preservato: i rinvii sono spostati in AGENTS e nei test per ripristinare i byte della base scientifica. [Dossier F2][S14]

### F3 — correzione scientifica circoscritta e nuove spiegazioni in proposta

La correzione integrata distingue percentuale e punti percentuali. Passare dal 25% all’80% dà 55 punti percentuali; dall’80% al 90% dà 10 punti, equivalenti al 12,5% di aumento relativo. Il banco non deve confondere le due quantità.

La rubrica applica nove criteri a tre risorse, per 27 confronti. Le nuove spiegazioni e figure sono proposte editoriali, con v2 in un archivio sintetico separato. Le v1 pubblicate rimangono quelle autorizzate. Il diario Fisica viene provato con 16 identità sintetiche e tempi controllati; i fascicoli C6 restano sigillati fino alla consegna. Questi riscontri non misurano ritenzione reale a 24 o 72 ore. [Dossier F3][S15]

### F4 — miglioramenti reali del lettore, successivamente giudicati insufficienti

La race di C1-E018 al rientro in C6 viene corretta: il lettore conserva il gesto di mostrare tutto o il passaggio deliberato anche durante una risposta HTTP tardiva. E007 ed E003 possono essere aperti dal quaderno con lettura breve v1 e dettaglio, preservando edizione e diritto. Vengono controllate figure, testo e stampa.

Andrea sceglie il nome CRIC, anche sulla scheda tutor. Non si può trasformare questa scelta di naming o la riuscita dei test in accettazione dell’interfaccia complessiva: il giudizio del 4 dicembre la riapre esplicitamente. [Dossier F4][S16] · [Mandato vigente][S04]

### F5 — il caso assegnato può essere riaperto con le condizioni corrette

La consegna del caso di galleggiamento conserva modello, unità, parametri, vista e revisione. A 450 cm³ e 900 kg/m³ lo studente ritrova 405 cm³ immersi e 45 emersi. Le controprove sulla conferma persa e sulla ricarica correggono duplicazioni reali e verificano l’idempotenza del comando.

Le prove comprendono MCP con widget e testo, client HTTP, PDF originale e annotato, isolamento, revoca ed edizione cambiata. Il dossier esplicita però **partecipanti 0 e sedute 0**, un solo Mac fisico e assenza di lavagna, penna e host MCP commerciale. Conserva anche la tavola larga su 320 CSS px senza WebGL. La funzionalità è un patrimonio da preservare; l’esperienza umana resta da valutare. [Dossier F5][S17]

## 5. Dal pubblico del 3 dicembre a R1.1

Il rilascio del 3 dicembre porta `ac3084e0` sul dominio in modalità verifica. Il verbale documenta cinque controlli HTTPS riusciti e la dispensa C6 di otto pagine. La PR #374 collega START HERE da README e AGENTS di main. Sono atti distinti: disponibilità tecnica, navigazione per gli agenti e autorizzazione commerciale non coincidono. [Rilascio][S19] · [Ingresso main][S20]

L’archivio della PR #383 fotografa 370 PR, 361 rami e altri riferimenti al 3 dicembre. Sono numeri di uno snapshot storico, non un conteggio sempre corrente. Conservare quell’archivio è utile per recuperare un lavoro; attribuirgli attualità senza data crea nuovi equivoci. [Archivio][S18]

Il 4 dicembre Andrea rifiuta qualità della spiegazione, ordine e fruibilità. La direttiva vigente sospende espansione e avvio automatico della F6 commerciale, richiede alternative realmente utilizzabili e un percorso esemplare completo. L’accettazione richiede la prova diretta di Andrea sulla versione identificata. Gli stati editoriali APPROVED preesistenti mantengono il proprio oggetto: non vengono cancellati e non diventano approvazioni della nuova esperienza. [Mandato][S04] · [Memoria integrata #387][S21]

### R1

La candidata `4679f883` propone A «Racconto continuo» e B «Spiegazione affiancata», con confronto al lettore originale E007. Il percorso comprende intuizione, forze, passaggi matematici, figure, previsione, variazione, errori, problema nuovo e ripresa. Lo stato usa documenti nativi del Core; non crea voti, letture o padronanza per il solo uso della preview.

Il primo tentativo aggiungeva gli otto file al bundle scientifico e ne alterava l’impronta. Dopo il fallimento i file sono spostati in `preview/revisione`, serviti soltanto dal launcher separato. Il dossier conserva il negativo. R1 resta una preview locale, non un rilascio pubblico né un’edizione pubblicata. [Dossier R1][S22]

### R1.1

R1.1 recupera selettivamente tre ragionamenti di C2-L004, Q032/Q033/Q034, dalla linea scientifica avanzata. Non importa quei record o i relativi crediti. Porta le forze dopo la definizione di acqua spostata e l’equilibrio, la figura quantitativa dopo la derivazione, esplicita il calcolo mentale e distingue i feedback.

I workflow prodotto **47404693572** e corpus **47404693645** sono entrambi terminali SUCCESS sulla head `8bee65dd`. La PR #386 resta aperta DRAFT. Il dossier scritto prima di quei risultati dice ancora «da eseguire sul nuovo commit» per alcuni controlli: questo è uno stato storico della stesura, da collegare agli esiti successivi senza riscrivere le vecchie ricevute. [Dossier R1.1][S23] · [CI prodotto][S24] · [CI corpus][S25]

La consegna offline è documentata nel commento del 4 dicembre e nel workflow **47432566003**, anch’esso SUCCESS. L’attestazione indica `CRIC_R1_1_OFFLINE.zip`, **33.007.876 byte**, SHA-256 `2e402ef15b7fd8ca6f26122320a5798bccf781e33e549aa60794254443c989ac`. La prova browser reale è collocata nell’artefatto CI, mentre il browser locale supplementare era bloccato dall’ambiente. La disponibilità offline non risolve da sola le quattro domande didattiche del titolare. [Consegna][S26] · [Workflow][S27]

## 6. Rettifiche necessarie nella navigazione degli agenti

| Punto ambiguo o superato | Rettifica utile, conservando lo storico |
|---|---|
| Corpo iniziale della #367: canone `63fe9b69`, prossimo incarico F4 | Etichettarlo come stato di allora e portare in testa lo stato corrente con data e fonti. I commenti successivi conservano l’evoluzione. |
| START HERE e mandato nella memoria corrente descrivono soprattutto R1 `4679f883` | Aggiungere l’ingresso corrente R1.1 `8bee65dd`, i suoi run e l’audit successivo. Non attribuire a R1.1 ricevute di R1. |
| Handoff offline: nuova CI scientifica «in esecuzione» | Collegare il terminale FAILURE del run 47434119259, con head, log e lavoro residuo. |
| «Unica PR aperta #340» nei paragrafi d’ingresso storici | Dichiarare la data di validità e lo stato corrente #340 + #386 DRAFT. |
| Numeri 3.312/246 e 4.606/302 presentati senza ramo | Registrare sempre ramo/SHA, registro, ambito, stato di integrazione e pubblicazione. |
| «Prime cinque fasi concluse» | Specificare F1–F5 del piano storico, con perimetri e limiti; i risultati UX sono riaperti dalla direttiva successiva. |
| CI verde o pacchetto offline usati come chiusura del progetto | Conservare assi distinti: verifica tecnica, contenuto editoriale, distribuzione, accettazione personale ed efficacia con studenti. |

Il nuovo grafo dovrebbe collegare **principio → mandato → decisione → implementazione → prova → limite → lavoro successivo**, con data e provenienza per ogni relazione significativa. Il grafo è una proiezione della documentazione e delle fonti: non deve promuovere autonomamente stati, cancellare gli esiti negativi o moltiplicare contenuti per aumentare il numero di nodi.

## 7. Fonti primarie selezionate

- **S01 — Canone applicativo riscontrato tramite API del ramo officina-di-fisica.** [Apri fonte](https://github.com/AndreaMarro/ardesia/commit/77ce411db3b95afd45cb2a3ebe51588cbdded07c). Classe: `live_metadata`.
- **S02 — Revisione del ramo documentale riscontrata tramite API.** [Apri fonte](https://github.com/AndreaMarro/ardesia/commit/38356502d48d439e59bbe2de6562c687adae9f00). Classe: `live_metadata`.
- **S03 — PR #386 aperta DRAFT: R1.1 e base del prodotto.** [Apri fonte](https://github.com/AndreaMarro/ardesia/pull/386). Classe: `live_metadata_and_pr_body`.
- **S04 — Mandato vigente di revisione didattica.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/REVISIONE-DIDATTICA-20261204.md). Classe: `immutable_document`.
- **S05 — START HERE dopo la direttiva didattica.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/START-HERE-20261202.md). Classe: `immutable_document`.
- **S06 — Handoff e matrice dei 37 risultati attesi.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/HANDOFF-ASTRA-CLAUDE.md). Classe: `immutable_document`.
- **S07 — PR #364: checkpoint del corpus integrato.** [Apri fonte](https://github.com/AndreaMarro/ardesia/pull/364). Classe: `live_metadata_and_pr_body`.
- **S08 — Registro canonico: 3.312 quesiti e 246 attività.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/77ce411db3b95afd45cb2a3ebe51588cbdded07c/officina-di-fisica/editorial/batches/registry.json). Classe: `direct_source_recount`.
- **S09 — Registro avanzato: 4.606 quesiti e 302 attività.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa/officina-di-fisica/editorial/batches/registry.json). Classe: `direct_source_recount`.
- **S10 — Stato per ID della linea avanzata: 83 attività aperte.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa/officina-di-fisica/editorial/reviews/full-corpus-work-status-20261126.json). Classe: `immutable_receipt_and_recount`.
- **S11 — Ricevuta del replay scientifico dei 4.606 quesiti.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa/officina-di-fisica/editorial/reviews/full-question-science-replay-20261127/receipt.json). Classe: `immutable_receipt`.
- **S12 — Run storico 45980368706, terminato con esito FAILURE.** [Apri fonte](https://github.com/AndreaMarro/ardesia/actions/runs/45980368706). Classe: `live_ci_metadata`.
- **S13 — Dossier F1: baseline, matrice e lezione C2.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/evidence/launch-20261203/fase-1/README.md). Classe: `immutable_evidence_index`.
- **S14 — Dossier F2: ricerca applicata, confronti e decisioni.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/evidence/launch-20261203/fase-2/README.md). Classe: `immutable_evidence_index`.
- **S15 — Dossier F3: spiegazioni, figure, rubrica e diario.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/evidence/launch-20261203/fase-3/README.md). Classe: `immutable_evidence_index`.
- **S16 — Dossier F4: continuità del lettore, accessibilità e identità.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/evidence/launch-20261203/fase-4/README.md). Classe: `immutable_evidence_index`.
- **S17 — Dossier F5: tutor, consegne, Core e interoperabilità.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/evidence/launch-20261203/fase-5/README.md). Classe: `immutable_evidence_index`.
- **S18 — PR #383: archivio storico dei riferimenti GitHub.** [Apri fonte](https://github.com/AndreaMarro/ardesia/pull/383). Classe: `live_metadata_and_pr_body`.
- **S19 — Attestazione storica del rilascio pubblico.** [Apri fonte](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7374579365). Classe: `historical_deploy_attestation`.
- **S20 — PR #374: ingressi da README e AGENTS di main.** [Apri fonte](https://github.com/AndreaMarro/ardesia/pull/374). Classe: `live_metadata_and_pr_body`.
- **S21 — PR #387: precedenza del nuovo mandato e preview R1.** [Apri fonte](https://github.com/AndreaMarro/ardesia/pull/387). Classe: `live_metadata_and_pr_body`.
- **S22 — Dossier R1 nella candidata 4679f883.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/4679f883f55fded6e8dfa83a217f1f8c0444d7aa/officina-di-fisica/docs/evidence/revisione-didattica-20261204/README.md). Classe: `immutable_evidence_index`.
- **S23 — Dossier R1.1 nella candidata 8bee65dd.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/8bee65dd82c0e6921ccaf4a10f791f04967d4e25/officina-di-fisica/docs/evidence/revisione-didattica-20261204/r1-1/README.md). Classe: `immutable_evidence_index`.
- **S24 — CI del prodotto R1.1, terminata con esito SUCCESS.** [Apri fonte](https://github.com/AndreaMarro/ardesia/actions/runs/47404693572). Classe: `live_ci_metadata`.
- **S25 — CI del corpus R1.1, terminata con esito SUCCESS.** [Apri fonte](https://github.com/AndreaMarro/ardesia/actions/runs/47404693645). Classe: `live_ci_metadata`.
- **S26 — Handoff del 4 dicembre, ore 22:03 UTC: offline e riconciliazione.** [Apri fonte](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7425475986). Classe: `historical_session_attestation`.
- **S27 — Workflow offline, terminato con esito SUCCESS.** [Apri fonte](https://github.com/AndreaMarro/ardesia/actions/runs/47432566003). Classe: `live_ci_metadata`.
- **S28 — Dossier della riconciliazione scientifica separata.** [Apri fonte](https://github.com/AndreaMarro/ardesia/blob/bd36dc0128874b0bd3a332f7565e4c87b70d831d/officina-di-fisica/docs/evidence/corpus-reconciliation-20261204/README.md). Classe: `immutable_evidence_index`.
- **S29 — Run di riconciliazione 47434119259, terminato con esito FAILURE.** [Apri fonte](https://github.com/AndreaMarro/ardesia/actions/runs/47434119259). Classe: `live_ci_metadata`.
- **S30 — Log del job 145394802137: 1.806 test, 17 failure e 28 errori.** [Apri fonte](https://github.com/AndreaMarro/ardesia/actions/runs/47434119259/job/145394802137). Classe: `live_job_log`.

[S01]: https://github.com/AndreaMarro/ardesia/commit/77ce411db3b95afd45cb2a3ebe51588cbdded07c
[S02]: https://github.com/AndreaMarro/ardesia/commit/38356502d48d439e59bbe2de6562c687adae9f00
[S03]: https://github.com/AndreaMarro/ardesia/pull/386
[S04]: https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/REVISIONE-DIDATTICA-20261204.md
[S05]: https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/START-HERE-20261202.md
[S06]: https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/HANDOFF-ASTRA-CLAUDE.md
[S07]: https://github.com/AndreaMarro/ardesia/pull/364
[S08]: https://github.com/AndreaMarro/ardesia/blob/77ce411db3b95afd45cb2a3ebe51588cbdded07c/officina-di-fisica/editorial/batches/registry.json
[S09]: https://github.com/AndreaMarro/ardesia/blob/4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa/officina-di-fisica/editorial/batches/registry.json
[S10]: https://github.com/AndreaMarro/ardesia/blob/4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa/officina-di-fisica/editorial/reviews/full-corpus-work-status-20261126.json
[S11]: https://github.com/AndreaMarro/ardesia/blob/4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa/officina-di-fisica/editorial/reviews/full-question-science-replay-20261127/receipt.json
[S12]: https://github.com/AndreaMarro/ardesia/actions/runs/45980368706
[S13]: https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/evidence/launch-20261203/fase-1/README.md
[S14]: https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/evidence/launch-20261203/fase-2/README.md
[S15]: https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/evidence/launch-20261203/fase-3/README.md
[S16]: https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/evidence/launch-20261203/fase-4/README.md
[S17]: https://github.com/AndreaMarro/ardesia/blob/38356502d48d439e59bbe2de6562c687adae9f00/officina-di-fisica/docs/evidence/launch-20261203/fase-5/README.md
[S18]: https://github.com/AndreaMarro/ardesia/pull/383
[S19]: https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7374579365
[S20]: https://github.com/AndreaMarro/ardesia/pull/374
[S21]: https://github.com/AndreaMarro/ardesia/pull/387
[S22]: https://github.com/AndreaMarro/ardesia/blob/4679f883f55fded6e8dfa83a217f1f8c0444d7aa/officina-di-fisica/docs/evidence/revisione-didattica-20261204/README.md
[S23]: https://github.com/AndreaMarro/ardesia/blob/8bee65dd82c0e6921ccaf4a10f791f04967d4e25/officina-di-fisica/docs/evidence/revisione-didattica-20261204/r1-1/README.md
[S24]: https://github.com/AndreaMarro/ardesia/actions/runs/47404693572
[S25]: https://github.com/AndreaMarro/ardesia/actions/runs/47404693645
[S26]: https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7425475986
[S27]: https://github.com/AndreaMarro/ardesia/actions/runs/47432566003
[S28]: https://github.com/AndreaMarro/ardesia/blob/bd36dc0128874b0bd3a332f7565e4c87b70d831d/officina-di-fisica/docs/evidence/corpus-reconciliation-20261204/README.md
[S29]: https://github.com/AndreaMarro/ardesia/actions/runs/47434119259
[S30]: https://github.com/AndreaMarro/ardesia/actions/runs/47434119259/job/145394802137



## Memoria e audit di questa conversazione

Il [rapporto R1.1](evidence/r11-audit-20261205/VALUTAZIONE_DIDATTICA_R1_1.md) e le [22 catture conservate](evidence/r11-audit-20261205/README.md) aggiungono la verifica esperta svolta dopo la restituzione del browser. Rimangono aperti incoerenza della figura B, feedback che attribuisce un ragionamento non osservato, ripresa visiva errata e limite dello stato delle forze. La [richiesta successiva di Andrea](sources/USER-DIRECTIVES-20261205.md#memoria-e-grafo) porta a collegare patrimonio, storia e lavori futuri in questa memoria versionata. Il [protocollo](AGENT-PROTOCOL.md) estende gli obblighi già presenti nel RUNLOG e nel protocollo AgentMemory, senza creare un servizio autorevole concorrente.
