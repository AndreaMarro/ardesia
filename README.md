# ARDESIA — Monorepo

## CRIC e microcorsi

**Aggiornamento corrente · 2026-12-11T17:16:42+01:00 (Europe/Rome).**

La landing **#432** e l’app **#430** sono pubblicate. La migrazione SQL006 e l’adozione reale delle **18 soluzioni approvate e dei sette PDF** sono concluse: archivio alla revisione 294, schema 6, con versioni, tentativi e PDF precedenti preservati. La verifica anonima è riuscita; il percorso autenticato ordinario dello studente resta una prova distinta.

[Stato corrente e ricevute](docs/cric-memory/STATUS.md) · [Azioni ancora aperte](docs/ops/NEXT-SESSION-PROMPT.md) · [Memoria del progetto](docs/cric-memory/README.md). Il diario originale e il renderer condiviso restano il riferimento visivo confermato da Andrea; scalabilità e manutenzione sono trattate nei passi aperti, senza inferire capacità hosted dalle prove locali.



La verifica del consumer usa il gestore canonico su una **copia in memoria del readback live**, con rete disabilitata e identità sintetica locale: 18 soluzioni corrispondenti all’approvazione, 13 download pronti, 20 oggetti PDF e 122 parti. Non aggiunge tentativi in produzione e non è un percorso autenticato reale. I file privati finali sono salvati; i 18 contenuti, le 111 formule e i sette PDF restano byte-identici. Nel repository sono presenti soltanto i metadati redatti, senza payload o identificativi di consegna.

La **Page canonica è aggiornata alla sequenza 108**, sugli stessi blocchi e senza cambiare istruzioni. Questa chiusura documentale è una preparazione locale per review e normale PR: il commit locale è autorizzato dopo i gate; push e integrazione Git non sono ancora avvenuti.

### Aggiornamenti precedenti conservati

**Aggiornamento storico · 2026-12-11T15:56:43+01:00 (Europe/Rome).**

La landing #429 resta pubblica sui due alias verificati. La candidata inline `ecf5f6889fec7801146e04b34065c06eb149d2be` comprende 33 file, un PDF e 12 funzioni: QA root con cinque profili e 64 controlli, più sei profili JavaScript Firefox/WebKit e due fallback PASS. Audio reale indisponibile. Trasporto del ramo aggiornato in corso; PR, CI e rilascio restano da root, la candidata non è già pubblicata.

Recupero #430 ancora DRAFT sulla head `86a4a798a5bdc8d04d4c5bc2269a6669a523e0bf`: 958/958 test PASS in 782,906 secondi, package SHA-256 `f4be56575b251eac0d4b6862685ba501e8ae43484662fdade7f50cdff0098950`, preview 86a4 PASS; release HOLD per il locator ambiguo nella CI browser. Quaderni di produzione resta al commit bbcac, schema 5, revisione 292; nessuna release di recupero è dedotta.

Tutte le 18 soluzioni sono approvate esplicitamente sul manifest da841e; pacchetto privato finale e clone 18 v2 PASS, adozione reale non ancora eseguita. Pubblicare le nuove edizioni invalida i download PDF correnti: rigenerazione privata canonica sul clone PASS con sette nuovi PDF e i 13 precedenti conservati. I vecchi conteggi 14 contenuto/2 formule/2 invariati descrivono il confronto storico del dossier, non le 18 adozioni live.

AND-292 si è fermato in sicurezza alle 15:37:13 CET: due wake e un run, race recovery/assegnazione sulla provenienza, agente paused, coda vuota e nessuna richiesta provider osservata. Ledger 3,88542348 USD invariato, eventi senza tariffa 40→41 senza attribuire loro un prezzo. Modello dispatch offline: quattro test PASS; vera candidata richiesta ancora non installata. Credito storico 50 USD del 10 dicembre, scadenza 12 dicembre; saldo corrente non osservato.

Direttive acquisite ora, con ora dell’evento utente non nota: tutte le funzioni chiare inline nella landing senza ingresso nell’app; fare lavorare molto lo sciame con ownership distinta e consegne verificabili; ricordare la scalabilità. La Page Convergenza esistente è riportata da root alla seq105; nessuna Page o nuovo nodo creato. Scalabilità è un requisito da considerare e verificare, non una capacità misurata già attestata. Notebook: 15 casi con fonti pubbliche, zero nuove interrogazioni NotebookLM per blocco autorizzativo automatico; pilot C2 precedente conservato.

[Stato canonico](docs/cric-memory/STATUS.md).



Ultimo raccordo: la nuova head `f30bee712cd3c67ef72cbb6bc65885141f217030` aggiunge sopra ecf5 soltanto workflow CI dedicato e README; manifest del build identico. Trasporto in corso, nessuna PR ancora. Per il recupero la suite 958 PASS resta valida, ma la release è HOLD: la CI Officina ha trovato un locator browser ambiguo fra due CTA; il reviewer lo riproduce e corregge solo l’harness.

Sette PDF canonici sul clone PASS: 323 pagine, 8.986.742 byte, manifest `6072c393b48325c186d81ad0f62c2bf123aa768b4bacaaa38a28349073dfae4f`; 13 download correnti HTTP200 e 13 PDF precedenti intatti. Operatore atomico 18 edizioni più sette PDF provato sul clone con rollback byte-identico secondo root. Nessuna adozione o scrittura di produzione.

La review mirata di scalabilità trova accesso puntuale e lettura per utente indicizzati; ogni pagina elabora comunque la storia completa e `deferredRuns` cresce senza limite proprio. Nessuna misura di capacità, latenza o concorrenza hosted: questi sono limiti concreti da osservare, non un blocco funzionale dimostrato. La ricevuta della Page Convergenza seq105 è acquisita senza creare un’altra Page.

### Aggiornamenti precedenti conservati

**Aggiornamento storico · 2026-12-11T15:14:19+01:00 (Europe/Rome).** La landing #429 è pubblicata sui due alias cric.studio e ardesia-cric-medicina.vercel.app: 28 hash, otto esclusioni e due percorsi pubblici PASS; CI post merge 48791311480 e memoria 48791311536 SUCCESS. Il recupero #430 resta DRAFT sulla head `04043e590496cd072a81ea57d34317e1be5b9c31`: preview di collaudo PASS, epoch fd7a congelata in verifica, full suite/nuova CI/rilascio in attesa. Quaderni di produzione resta al commit `bbcac2884df669871c2f19eaed1df1f004d672d0`, schema 5, revisione 292.

Credito storico: 50 USD disponibili nella chat del 10 dicembre, scadenza 12 dicembre; saldo attuale non osservato. Il ledger Paperclip di 3,88542348 USD non è un saldo. Nessuna nuova inferenza pagata. Preflight process offline: prima review NO-GO, v2 in correzione, nessun worker o wake installato. Notebook: 15 casi con fonti pubbliche, zero nuove interrogazioni NotebookLM per blocco della revisione automatica dell’autorizzazione; pilot C2 precedente conservato. Editoriale: 18 proposte private, 14 revisioni di contenuto, due ricomposizioni formule e due invariati; tutti i 18 target di produzione ancora v1, nessuna adozione. HTML/ZIP definitivi aggiornati, hash registrati nei metadati editoriali; prova root dell’HTML offline PASS a 320/390/1440 px con 18 quesiti e 111 formule, zero richieste esterne. Clone di adozione in corso; nessuna adozione reale.

Per ricevute e prossimi passi: [stato canonico](docs/cric-memory/STATUS.md).

Per riprendere il lavoro su CRIC, partire dal mandato e dalle consegne raccolti nello START HERE. Il codice di prodotto è sul ramo `officina-di-fisica`. [START HERE per gli agenti](https://github.com/AndreaMarro/ardesia/blob/docs/cric-launch-radar-20261202/officina-di-fisica/docs/START-HERE-20261202.md) · [Coordinamento #367](https://github.com/AndreaMarro/ardesia/issues/367)

**Memoria aggiornata per persone e agenti:** [ingresso unico](docs/cric-memory/README.md) · [principi](docs/cric-memory/PRINCIPLES.md) · [storia](docs/cric-memory/HISTORY.md) · [stato e lavori aperti](docs/cric-memory/STATUS.md) · [grafo offline](docs/cric-memory/index.html) · [dati aperti](docs/cric-memory/graph.json). Il viewer va scaricato e aperto nel browser; GitHub ne mostra il sorgente. Ogni sessione aggiorna la memoria secondo il [contratto per gli agenti](docs/cric-memory/AGENT-PROTOCOL.md).

> Le sezioni storiche seguenti conservano l’impostazione e le consegne del monorepo. Non usarle per dedurre che vecchi componenti, prezzi, guardrail o attività siano lo stato operativo corrente. Per priorità e autorizzazioni leggere AGENTS, il canone pertinente e la memoria datata.

## Consegna REA · 20 ottobre 2026

[**Apri l'indice della consegna**](docs/deliveries/2026-10-20-rea/README.md):
codice, cinque incrementi, evidenze MCP, schermate, pacchetti e checksum.
**Checkpoint di revisione con gate Studio fallito; programma ancora aperto.**

Piattaforma didattica **local-first** per docenti: lavagna minimal (solo il docente) + **marketplace di plugin immutabili** + **AI metodologica** (mappa il metodo del docente, suggerisce, NON insegna, NO-training). Monorepo unico: si lavora su tutto da qui.

> **Modello di business (ratificato):** ZERO-fee sulle lezioni — il docente tiene il 100%. Ricavi = abbonamento **SaaS ~EUR15/mese** + **marketplace 70/30**. Niente tassa-Superprof. Visione completa: `docs/` + PDF v2 (`ardesia-vault/20-ARDESIA-VISIONE-E-BUSINESS-v2.pdf`).

## Layout
| Path | Cos'e | Stack | Sorgente (storia preservata) |
|---|---|---|---|
| `packages/engine/` | Motore didattico: grafo-del-metodo, retrieval, recap, CRM (lessonos) | Python (uv) | `lessonos@auto/main` |
| `apps/studio/` | Lavagna + ToolHost (host dei plugin) | TS/React | `maestro-studio@auto/main` |
| `plugins/elab-tutor/` | **NUOVO**: ELAB come primo plugin (simulatore Arduino + tutor). WIP decoupling. | TS/React | `elab-tutor@main` (edb11e83) |
| `ops/tools/` | **FABBRICA**: loop autonomo, gate, metrics, bridge. NON spedita agli utenti. | shell/py | `maestro-tools@main` |
| `docs/` | Spec, wiki, governance | md | bootstrap |

## Regola d'oro: FABBRICA != PRODOTTO
`ops/` = il sistema che COSTRUISCE (loop su modelli cheap, gira sul Mac mini, mai consegnato agli utenti). `apps/` + `packages/` + `plugins/` = il PRODOTTO (local-first; GDPR Mode A vincola SOLO questo a runtime). Non mischiare.

## Come lavorare
- **Engine:** `cd packages/engine` (uv) — gate: `bash packages/engine/eval/gate.sh`
- **Studio:** `cd apps/studio` (npm) — gate: `bash apps/studio/eval/gate.sh`
- **Plugin elab:** `cd plugins/elab-tutor` (npm)
- **Fabbrica:** `ops/tools/` (factory-metrics.py, gate, bridge)

## Guardrail
MAI toccare `eval/gate.sh` - MAI auto-merge a `main` - MAI deploy senza OK Andrea - GDPR (PII/corpus/secret fuori da repo/CI/nodi-agente) - moat-plugin(ELAB) != piattaforma(ARDESIA).

## Note
- Il prodotto **standalone `elab-tutor`** (repo separato) resta in **STANDBY**; qui vive la sua incarnazione-**plugin** (`plugins/elab-tutor`), da decoupling progressivo.
- Mappa di navigazione dettagliata: **`ARDESIA-MAP.md`**.

## Consegne coordinate — 26 ottobre 2026

[Indice del lavoro degli stream Ardesia](handoffs/swarm-v2/README.md): codice, PR, prove riproducibili, provenienza e gap; snapshot datati distinti dallo stato attuale di GitHub.
