# ARDESIA — Monorepo

## CRIC e microcorsi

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
