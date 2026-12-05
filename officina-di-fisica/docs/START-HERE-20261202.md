# CRIC · da dove riprendere

## Memoria e stato riconciliato — 5 dicembre 2026

Per riprendere il lavoro con qualunque agente, apri la [memoria comune](https://github.com/AndreaMarro/ardesia/blob/main/docs/cric-memory/README.md), i [principi e le idee di Andrea](https://github.com/AndreaMarro/ardesia/blob/main/docs/cric-memory/PRINCIPLES.md), lo [storico riconciliato](https://github.com/AndreaMarro/ardesia/blob/main/docs/cric-memory/HISTORY.md) e lo [stato con le priorità](https://github.com/AndreaMarro/ardesia/blob/main/docs/cric-memory/STATUS.md). Il [grafo offline](https://github.com/AndreaMarro/ardesia/blob/main/docs/cric-memory/index.html), i [dati aperti](https://github.com/AndreaMarro/ardesia/blob/main/docs/cric-memory/graph.json) e la CLI permettono di risalire da un requisito alle prove, al codice e alle dipendenze. Sono rappresentati anche i 37 risultati attesi del mandato, mantenendo distinti lavoro, prove e accettazione.

Il prodotto canonico osservato è `77ce411d`; R1.1 è `8bee65dd` nella [PR #386](https://github.com/AndreaMarro/ardesia/pull/386), ancora DRAFT. Il dominio pubblico restituisce `ac3084e0` al solo controllo health. La [valutazione R1.1](https://github.com/AndreaMarro/ardesia/blob/main/docs/cric-memory/evidence/r11-audit-20261205/VALUTAZIONE_DIDATTICA_R1_1.md) e le [22 prove visive](https://github.com/AndreaMarro/ardesia/blob/main/docs/cric-memory/evidence/r11-audit-20261205/README.md) documentano le correzioni necessarie; nessuno studente umano è stato osservato. F6, espansione funzionale e incassi restano sospesi.

La CI di riconciliazione sulla revisione `bd36dc01` è [terminata con esito FAILURE](https://github.com/AndreaMarro/ardesia/actions/runs/47434119259): 1.806 test, 17 failure e 28 errori. La precedente indicazione «in esecuzione» è storica. Il registro canonico contiene 3.312 quesiti e 246 attività; la linea avanzata contiene 4.606 quesiti e 302 attività, con 83 attività ancora aperte. La differenza resta da riconciliare e non è già integrata nel prodotto.

**Regola permanente:** ogni sessione sostanziale aggiorna i nodi, le fonti e le relazioni pertinenti, il RUNLOG e NEXT, senza duplicare la storia. Applica il [protocollo portabile](https://github.com/AndreaMarro/ardesia/blob/main/docs/cric-memory/AGENT-PROTOCOL.md). Le sezioni seguenti sono conservate con la propria data e il proprio perimetro; una precedente consegna non prevale sul mandato didattico vigente.


## Incarico vigente · revisione dell’esperienza didattica

**Andrea non accetta ancora ordine, fruibilità e qualità delle spiegazioni del prodotto.** Dal 4 dicembre l’espansione funzionale è sospesa. Le CI e le fasi precedenti conservano il loro valore tecnico, ma non chiudono questa valutazione.

Il lavoro corrente consiste nel riesaminare le schermate reali, confrontare alternative funzionanti e consegnare un percorso didattico esemplare completo in una preview da provare personalmente. La precedente F6 commerciale è in pausa.

**[Leggi il mandato operativo di revisione](REVISIONE-DIDATTICA-20261204.md).** Contiene perimetro, priorità, patrimonio da preservare e criteri di accettazione.

**[Apri il dossier R1 e riproduci la preview](evidence/revisione-didattica-20261204/README.md).** Due alternative sul galleggiamento si confrontano con il lettore attuale. L’audit comprende 51 catture con provenienza distinta; i limiti sono espliciti. La preview della sessione è locale nell’ambiente cloud, senza URL pubblico. **R1 non accettata: decisione di Andrea pendente.**

## Ordine di lettura

1. [Direttiva vigente e accettazione](REVISIONE-DIDATTICA-20261204.md), poi il [mandato integrale originale](MANDATO-CRIC-20261203.md).
2. [Handoff e 37 risultati](HANDOFF-ASTRA-CLAUDE.md), [NEXT](../../docs/ops/NEXT-SESSION-PROMPT.md) e ultimi commenti della [#367](https://github.com/AndreaMarro/ardesia/issues/367).
3. Ref remote, PR concorrenti e versione effettivamente servita prima di aprire un nuovo lavoro. Il canone resta `officina-di-fisica`; R1 è preparata in `revision/cric-esperienza-didattica-20261204`. La memoria è preparata in `docs/cric-esperienza-didattica-20261204` da `docs/cric-launch-radar-20261202`. Non avviare il runtime storico del ramo documentale.

## Baseline da distinguere

Il prodotto all’ingresso della revisione è [`77ce411d`](https://github.com/AndreaMarro/ardesia/commit/77ce411db3b95afd45cb2a3ebe51588cbdded07c); la memoria precedente è [`a7225d86`](https://github.com/AndreaMarro/ardesia/commit/a7225d867f1c26065bfa3f7512c0465d7eee9b90). L’ultima ricevuta pubblica documenta `ac3084e0` in verifica, da rileggere direttamente nell’audit. **Incassi sospesi.** Nessuna nuova spiegazione è approvata soltanto perché disponibile in preview.

Prove storiche, con i rispettivi perimetri e limiti: [F1](evidence/launch-20261203/fase-1/README.md) · [F2](evidence/launch-20261203/fase-2/README.md) · [F3](evidence/launch-20261203/fase-3/README.md) · [F4](evidence/launch-20261203/fase-4/README.md) · [F5](evidence/launch-20261203/fase-5/README.md). [Ultimo rilascio pubblico documentato](evidence/launch-20261203/pubblico/README.md) · [Health pubblico](https://officina-di-fisica.vercel.app/api/health)

## Storia e materiali riutilizzabili

I precedenti ingressi sono conservati [nello START HERE al termine di F5](https://github.com/AndreaMarro/ardesia/blob/a7225d867f1c26065bfa3f7512c0465d7eee9b90/officina-di-fisica/docs/START-HERE-20261202.md). Le loro frasi “prossimo incarico” valgono per la data della consegna. Per il lavoro corrente prevale la direttiva di revisione.

[Ricerche e decisioni](RESEARCH-RADAR-20261202.md) · [Mappa del patrimonio](RECOVERY-MAP-20261202.md) · [Piano commerciale sospeso](LAUNCH-20261202.md) · [Release scaricabile](https://github.com/AndreaMarro/ardesia/releases/tag/cric-verifica-20261203-ac3084e0)
