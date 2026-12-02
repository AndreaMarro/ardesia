# Review tecnica del piano di integrazione #368 / #369

Rilevazione: 2 dicembre 2026, 12:33 UTC. Reviewer: `trace_collection_continuity`. Incarico in sola lettura; questa nota è l’unico file scritto e si trova fuori dal repository.

**Esito: piano tecnicamente ammissibile, alle condizioni indicate.** Un merge ordinario della candidata completa #369 può integrare entrambi gli incrementi senza modificare le head e senza un passaggio intermedio della base. L’attesa dei gate di entrambe le PR, incluso ciascun corpus, resta necessaria. Questa review non autorizza il merge e non attesta che i gate pendenti siano terminati.

## Prova indipendente del grafo

Checkout letto: `/workspace/scratch/4b0b9a73354c/ardesia-cric-commerce`. Working tree pulito alla lettura.

| Ruolo | Commit | Parent / tree verificati con Git |
| --- | --- | --- |
| Base canonica registrata | `dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e` | Base comune delle candidate. |
| Head #368 | `4153d7a7f080d4bbe9f3d74205a5ee208006a0be` | Parent diretto `dc54a9a…`; tree `2dd7619122a8540052cb358ef44bfca9f807af71`. |
| Head #369 | `baefdfd46e10d04e9a1d5b15006659140b038643` | Parent diretto `4153d7a7…`; tree `fc7400d470f627c650d76eb1bfd7a9bc25f14171`. |
| Merge virtuale #369 | `9e51f178f41b4fdc98e34d7d8eb6152119fb5c7f` | Parent `dc54a9a…` e `baefdfd…`; stesso tree `fc7400d…`. |

I controlli `git merge-base --is-ancestor` per base→368, base→369 e 368→369 hanno restituito tutti exit 0. La merge-base fra le due head è esattamente `4153d7a7…`. Usate SHA complete: il solo prefisso `9e51` non identificava correttamente il commit nel clone; l’oggetto completo è stato successivamente letto e verificato.

Nel tree #369, `tests/browser-architecture.mjs` importa una volta ciascuno `browser-resource-usability.mjs` e `browser-commerce-promise.mjs`. Cinque file principali del primo incremento sono byte-identici a #368: `multidiscipline/resource_frontend.py`, `multidiscipline/static/js/risorse-usabilita.js`, `multidiscipline/static/js/risorse.js`, `multidiscipline/static/risorse.css`, `tests/browser-resource-usability.mjs`. Il diff del compositore `multidiscipline/frontend.py` aggiunge i soli hook/import/asset commerciali, preservando quelli precedenti. Percorsi relativi a `officina-di-fisica/`.

La ricevuta del collega `review/pr369-ci-20261202.json`, osservata alle 12:27:20 UTC, lega il collaudo riuscito al checkout `9e51f178…` e al tree `fc7400d…`; registra ancora il corpus pendente. Ho letto questa ricevuta e verificato separatamente gli oggetti Git; non ho monitorato nuovamente la CI né eseguito le suite.

## Regole applicabili

`AGENTS.md` root richiede gate reali sulla SHA/merge tree, verifica sulla base integrata, rispetto delle protezioni e una disposition verificabile per ogni PR. Consente `CLOSED_SUPERSEDED` soltanto con un sostituto realmente integrato e vieta di chiudere una PR sulla sola ancestry di un ramo ancora non integrato. `officina-di-fisica/AGENTS.md` identifica il branch `officina-di-fisica` come canone CRIC.

Il piano rispetta queste regole se root dichiara prima la nuova strategia nel body/issue, conserva entrambi gli incrementi e le relative prove, attende tutti i gate di entrambe le candidate e registra la disposition solo dopo l’integrazione effettiva.

## Confronto delle due sequenze

| Sequenza | Conseguenza tecnica |
| --- | --- |
| Integrare una volta #369 completa | Conserva fino all’azione la coppia base/head già verificata `dc54a9a…` / `baefdfd…`. Il merge ordinario mantiene entrambe le head nella storia canonica; il tree atteso è quello completo già collaudato. Restano obbligatori i gate pendenti e i controlli post-merge. |
| Integrare #368, poi #369 | Il primo merge ordinario crea un nuovo commit sulla base di #369. Il merge virtuale e il contesto dei check successivi cambiano; la protezione strict può richiedere l’aggiornamento della head. Va nuovamente verificata la candidata su quella base, anche se il tree risultante fosse identico. È una sequenza valida, ma introduce un passaggio intermedio che il grafo attuale non rende necessario. |

## Rischi concreti e condizioni prima dell’azione

1. **Il badge merged non prova i gate.** GitHub documenta che una PR può essere riconosciuta come integrata indirettamente quando i suoi commit diventano raggiungibili dalla base, anche se le protezioni di quella specifica PR non erano soddisfatte. Perciò il piano deve conservare l’attesa esplicita di tutti i gate #368 e #369; non basta che GitHub possa chiudere automaticamente #368.
2. **Il nuovo body richiede un nuovo controllo di contratto.** `.github/workflows/pr-contract.yml` ascolta `pull_request.edited` e valida i metadati correnti legati alla head. Dopo l’aggiornamento del body attendere il nuovo esito; il PASS riferito al body precedente non certifica la dipendenza riscritta.
3. **La base deve essere riconciliata subito prima del merge.** Verificare che canone, head, merge virtuale e gate siano ancora quelli attesi. Se un altro writer avanza la base, il piano va rivalutato sul nuovo merge tree: non trasferire il PASS per sola uguaglianza di contenuto.
4. **Preservare la storia.** Usare un merge commit ordinario che mantenga `4153d7a7…` e `baefdfd…` come antenati. Una strategia che riscrive i commit renderebbe inapplicabile questa prova di ancestry.

## Ricevuta dopo l’integrazione

- Leggere la SHA effettiva del merge sul canone `officina-di-fisica`. Con base invariata, verificarne i parent e il tree atteso `fc7400d470f627c650d76eb1bfd7a9bc25f14171`; la SHA finale può differire da quella del merge virtuale per i metadati del commit.
- Provare sulla SHA canonica effettiva l’ancestry di entrambe le head complete, e conservare risultato e riferimento al merge #369.
- Rileggere lo stato effettivo #368. Se GitHub la marca merged, registrare l’integrazione indiretta e i suoi gate pre-merge. Altrimenti, soltanto dopo la prova sul canone, chiuderla con stato GitHub `closed` e disposition documentata `CLOSED_SUPERSEDED`, collegata a #369 e alla SHA integrata. Non chiamarla merged se GitHub non lo dichiara.
- Verificare CI post-merge e percorso consumer sulla base integrata come richiede AGENTS. La conclusione di questo lavoro resta distinta da deploy, collaudo HTTPS della produzione e approvazioni scientifiche/editoriali.

## Fonte esterna mirata

[GitHub Docs — Pull request merges, sezioni Merge your commits e Indirect merges](https://docs.github.com/en/pull-requests/reference/pull-request-merges), consultata il 2 dicembre 2026. La documentazione conferma conservazione dei commit con il merge ordinario e il possibile riconoscimento delle integrazioni indirette. Il comportamento va comunque letto sulle PR effettive dopo l’azione.

Nessuna modifica a branch, policy, workflow, PR, issue o gate è stata eseguita dal reviewer.
