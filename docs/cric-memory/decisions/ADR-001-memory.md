# ADR-001 — Memoria versionata, grafo esplicito, proiezioni facoltative

**Data:** 5 dicembre 2026. **Decisione implementativa:** scelta dall'agente per eseguire il mandato di memoria; non è una presunta approvazione umana della didattica. [Mandato](../sources/USER-DIRECTIVES-20261205.md#memoria-e-grafo) · [Protocollo](../AGENT-PROTOCOL.md)

## Problema

Il progetto possiede mandati, RUNLOG, handoff, registri scientifici e prove su rami diversi. Un nuovo agente può leggere un vecchio «in esecuzione», confondere il corpus avanzato con quello integrato oppure scambiare un PASS tecnico per qualità didattica. Aggiungere un'altra cartella di riassunti senza relazioni riprodurrebbe il problema.

La memoria deve essere leggibile da persone e agenti, funzionare da un clone, conservare fonti e storia, dichiarare incertezze e recuperare un contesto limitato. Il Core didattico non deve acquisire un secondo ledger o una dipendenza da modelli per funzionare.

## Decisione

Usare **Markdown + record JSON tipizzati in Git + CLI Python senza dipendenze esterne + viewer HTML offline**. Gli ID sono stabili. Le relazioni distinguono motivazione, dipendenza, prova, localizzazione, contraddizione e supersessione. La build genera JSON aggregato, indice con backlink e viewer, con hash degli input. Il RUNLOG già esistente rimane il registro delle sessioni.

La CLI recupera nodi, vicinati e percorsi in modo deterministico. La ricerca è lessicale, non una promessa di comprensione semantica. Il viewer presenta contesti limitati e una lista testuale accessibile; evita di mostrare l'intero patrimonio come un groviglio di punti.

La fotografia documentale non sostituisce lo stato tecnico generato. Ogni prova mutabile porta ambito, data e revisione. I tre assi sono **lavoro / evidenza / accettazione**. La CI verifica l'integrità della rappresentazione, non la verità scientifica né l'approvazione umana.

## Alternative esaminate

| Alternativa | Utilità possibile | Decisione attuale |
| --- | --- | --- |
| Solo Markdown | Leggibile e facile da versionare. | Conservato, ma insufficiente da solo per relazioni tipizzate, backlink e interrogazioni. |
| Graphiti | Grafo temporale incrementale e recupero ibrido; offre anche Relate incorporato e persistibile su file, oltre ai backend server. | Non adottato come autorità. Possibile proiezione futura per proporre relazioni da grandi volumi di episodi, con revisione prima di entrare in Git. |
| Neon/Postgres | Tabelle condivise, vincoli e traversate con CTE ricorsive; `pgvector` per similarità se serve. | Nessun database creato. Eventuale proiezione remota ricostruibile quando esista un bisogno misurato di accesso condiviso. |
| Figma/FigJam | Vista sintetica modificabile per discussione umana. | Proiezione illustrativa eventuale; il grafo completo rimane aperto e portabile. |

Fonti primarie consultate: [Graphiti](https://github.com/getzep/graphiti), [server MCP](https://github.com/getzep/graphiti/blob/main/mcp_server/README.md), [Neon: CTE ricorsive](https://neon.com/postgresql/tutorial/recursive-query), [Neon: pgvector](https://neon.com/docs/extensions/pgvector). Il supporto di PostgreSQL o pgvector non prova un'integrazione nativa Graphiti–Neon. Il server MCP/REST di riferimento Graphiti non va considerato automaticamente una distribuzione condivisa pronta per la produzione.

La ricerca con SciSpace ha individuato il [preprint Zep/Graphiti del 2025](https://arxiv.org/abs/2501.13956) e un [lavoro del 2026 su un server MCP basato su grafo](https://sensors.myu-group.co.jp/sm_pdf/SM4521.pdf). I risultati dei loro esperimenti non sono un benchmark di CRIC e non autorizzano stime di miglioramento o costi per questo progetto.

## Quando riconsiderare

Prima di aggiungere Graphiti, embedding o un database remoto, misurare su domande reali: recupero delle decisioni vigenti, precisione dei collegamenti, falsi positivi, tempo per trovare la prova, aggiornamento dopo contraddizioni e costo di manutenzione. Una proiezione deve indicare SHA/hash di origine, poter essere cancellata e ricostruita, e non contenere l'unica copia di una decisione.

La regola «ogni agente aggiorna» si attua con istruzioni negli ingressi, aggiornamento nello stesso flusso di lavoro, controlli automatici e review. Nessun sistema può garantire che una chat senza accesso al repository obbedisca. Non vengono creati daemon, scheduler, agenti permanenti o automazioni di pubblicazione.
