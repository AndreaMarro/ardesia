# START HERE — CRIC, microcorsi e strumenti tutor (2 dicembre 2026)

**Per Astra, Sol, Claude, Gemini, Codex o nuove chat.** Questo indice integra, non riscrive, il dossier del 27 novembre e il raccordo del 1 dicembre. Il ramo originario era documentale; il successore di prodotto descritto sotto contiene una correzione funzionale con prove proprie. Le date e le SHA indicano ciò che è stato osservato, non uno stato live. Prima di ogni lavoro: leggere le head correnti, gli eventuali writer, i gate e le istruzioni applicabili; nessun force/reset/deploy, nessuna promozione DRAFT implicita.

## Ultimo incremento: caso → studio → ritorno

Branch **`fix/cric-collection-continuity-20261202`**, base documentale esatta
`0b1011119cc3816cc65e249e58b78227140046ca`. Il difetto raccolta → lezione è
riprodotto e corretto nel consumer composto. Il caso accompagna lezione,
esempio, pratica e recupero, con ritorno al caso effettivo e alla raccolta;
conserva ricarica e cronologia e non concede accessi aggiuntivi. Leggere il
[contratto](resource-cases.md#continuità-del-riferimento-nello-studio--incremento-2-dicembre-2026)
e la [ricevuta con verifiche, review, limiti e pubblicazione](evidence/collection-continuity-20261202/README.md).

**Codice pubblicato nel branch isolato tramite il connettore GitHub**, commit
`f997c703d90e0ffcaf539ea479b2de3345c6c0a7`, tree identico al commit locale
`2194392c56e5a715b7087272f84b19ea4080a1bc`. L'accesso autenticato è diventato
disponibile durante la sessione, superando il blocco iniziale della CLI.
Seguire [#366](https://github.com/AndreaMarro/ardesia/pull/366),
[#367](https://github.com/AndreaMarro/ardesia/issues/367) e la ricevuta per
l'aggiornamento della candidata: i PASS storici non approvano la nuova head.
CI e integrazione canonica hanno il proprio stato separato. Ownership
della correzione: coordinatore di questa sessione; i tre agenti hanno lavorato
su ricerca, review e prova di compatibilità disgiunte. Nessuna scrittura sui
rami scientifici, #365 o #340.

**Pubblicazione e CI:** la candidata #366 è stata aggiornata alla head del
dossier `bd5609b04835ba4bf3599e5a54b776f5dfc51bb3`; il primo controllo hygiene
ha rilevato tre spazi finali nella documentazione, corretti nel successore.
Leggere la [ricevuta di pubblicazione e CI](evidence/collection-continuity-20261202/CI-PUBLICATION-20261202.md),
poi i check e l'ultimo commento della PR per la head attuale. Il FAIL e i
SUCCESS precedenti restano associati alle rispettive SHA.

## Ordine di lettura minimo
1. [Nuova direttiva di lancio, P0 e criteri](LAUNCH-20261202.md): 10 dicembre 2026; il pilot umano non è prerequisito commerciale, il gate editoriale resta.
2. [Issue #367](https://github.com/AndreaMarro/ardesia/issues/367) e [PR #366](https://github.com/AndreaMarro/ardesia/pull/366): stato verificato e perimetro di ciascun gate; #367 contiene proposte precedenti, leggere la nuova direttiva per la precedenza.
3. [Handoff storico](HANDOFF-ASTRA-CLAUDE.md) e [target/accettazione](PRODUCT-TARGET-AND-ACCEPTANCE.md): mappa dei moduli, installazione, invarianti e limiti; prove riferite alla head esatta.
4. [Radar mercato, e-learning, AI e scienza](RESEARCH-RADAR-20261202.md) e [mappa recupero progetti/strumenti](RECOVERY-MAP-20261202.md): opportunità con evidenze/limiti; non sono adozioni approvate.
5. Solo documenti e codice pertinenti al task; verificare il ramo effettivo. Il canone Cric è officina-di-fisica, non main. Il ramo documentale è discendente di handoff/cric-resource-learning-20261127, a sua volta della candidata #366: non attribuire le sue modifiche ai risultati CI del 27 novembre.

## Mappa di lavoro, dal problema alla prova
| Intento | Decisione e fonte | Codice/contratto nel dossier | Prova/azione |
|---|---|---|---|
| Orientamento immediato, pochi contenitori | [Lancio](LAUNCH-20261202.md), [target §3](PRODUCT-TARGET-AND-ACCEPTANCE.md) | [frontend.py](../multidiscipline/frontend.py), [risorse.js](../multidiscipline/static/js/risorse.js), [CSS](../multidiscipline/static/risorse.css) | [browser-resources](../tests/browser-resources.mjs), [browser-architecture](../tests/browser-architecture.mjs); confrontare scenari home → esercizio/approfondimento → ripresa, non solo screenshot |
| Strumenti live/casi portabili | [resource-cases](resource-cases.md), [recupero](RECOVERY-MAP-20261202.md) | [resource_cases.py](../multidiscipline/resource_cases.py), [resource_frontend.py](../multidiscipline/resource_frontend.py), [risorse-stato.js](../multidiscipline/static/js/risorse-stato.js), [modello tubo](../static/js/banchi/modelli/tubo.js) | [test_resource_cases](../tests/test_resource_cases.py), [test_resource_composition](../tests/test_resource_composition.py), [browser-resources](../tests/browser-resources.mjs); condivisione, stessa versione, revoca, stato |
| Qualità di spiegazioni, rapidità e profondità | [rubrica e gold](LAUNCH-20261202.md), [identità](identita-visiva.md) | [lettore](../static/js/lettura.js), [README](../README.md); individuare i consumer del quesito e l'edizione pubblicabile prima di editare | [lettura.test.js](../tests/lettura.test.js); esempio breve/completo, controcalcolo, grafici/figure, prova di trasferimento |
| Continuità, diario e adattatività | [adaptive-policy](adaptive-policy.md), #343 e #365 | [study.py](../multidiscipline/study.py), [pack.py](../multidiscipline/pack.py), [editions.py](../multidiscipline/editions.py) | [browser-discipline](../tests/browser-discipline.mjs), [contratti](../multidiscipline/contracts/); distinguere Fisica nativa da multidiscipline, non duplicare ledger |
| Riferimento al caso lungo lo studio | [contratto](resource-cases.md), [ricevuta 2 dicembre](evidence/collection-continuity-20261202/README.md) | [risorse-contesto.js](../multidiscipline/static/js/risorse-contesto.js), [composizione pratica](../multidiscipline/frontend.py) | [test route](../tests/resource-context.test.js), [browser risorse](../tests/browser-resources.mjs), [pratica nativa](../tests/browser-resource-native-context.mjs); query, history, bozze, revoca, sessione e ledger |
| Accessi, corsi, acquisto | [lancio](LAUNCH-20261202.md), [guida autore](guida-autore.md), [discipline e convergenza](discipline-e-convergenza.md) | [web.py](../multidiscipline/web.py), [editions.py](../multidiscipline/editions.py); verificare il consumer reale e le autorità esistenti | scenari sintetici ordine/accesso/revoca/cambio sessione e prova autorizzata end-to-end; nessun pagamento reale |
| Stato scientifico e integrazione | [#364](https://github.com/AndreaMarro/ardesia/pull/364), [#365](https://github.com/AndreaMarro/ardesia/pull/365), [#366](https://github.com/AndreaMarro/ardesia/pull/366), [#367](https://github.com/AndreaMarro/ardesia/issues/367) | [verifica_convergenza.py](../tools/verifica_convergenza.py), [registro](resource-learning-validation-20261127.json) | [dossier](evidence/resource-learning-5a590742/README.md); CI SHA/tree esatti, approvazione umana distinta |
| Identità e nome CRIC | [identità attuale](identita-visiva.md), [recupero](RECOVERY-MAP-20261202.md) | [compositore](../tools/componi_identita.py), [segno](../static/identita/segno.svg), [stili](../static/style.css) | prove su home, quesito, diagramma, offerte, mobile; contrasto, riconoscibilità, niente naming imposto |
| MCP e provider AI | [radar](RESEARCH-RADAR-20261202.md), [recupero](RECOVERY-MAP-20261202.md), [contratti attuali](discipline-e-convergenza.md) | [contratti](../multidiscipline/contracts/); [MCP Next](https://github.com/AndreaMarro/ardesia-next/blob/main/packages/mcp-core/README.md), [Creator ADR](https://github.com/AndreaMarro/ardesia-next/blob/main/docs/adr/0015-open-creator-studio.md) | test isolati read-only, scope/revoca, modello e permessi; nessun vincolo provider e nessuna integrazione già certificata |

## Registro aperto e proprietà
- P0: perimetro pubblicabile/approvazioni; flussi essenziali, esempio gold, prova corso/checkout e live; integrazione coerente del corpus solo con evidenza esatta. Dei cinque difetti UX storici, la continuità del riferimento ha ora una correzione locale verificata; restano integrazione e quattro interventi: controlli mobile vicino alla scena, etichette della tavola, nome accessibile dell'istante e contatore guidato nell'uso libero. Il lettore mobile mantiene inoltre un indice lungo: confrontarlo nel prossimo intervento sui contenitori.
- P1: secondo caso riproducibile, export e integrazione leggera tutor, preferenze, ricerca di mercato e confronto di strumenti.
- R&D: artifact portabile (contratto esistente + Creator), desktop/voce/MCP Apps, alternative locali/cloud, altre discipline. JEV/Timestral non identificati con certezza; ampliare l'inventario.
- Aggiornare decisioni, prove, rischio e link nelle issue/PR e doc esistenti. Annotazioni nel codice devono indicare invarianti e rimandare alla fonte; non trasformare commenti in un backlog duplicato. Per riprendere il nuovo incremento leggere anche [NEXT-SESSION-PROMPT](../../docs/ops/NEXT-SESSION-PROMPT.md) e l'ultima voce del [RUNLOG](../../docs/ops/ARDESIA-RUNLOG.md), distinguendo consegna locale e remoto.

## Prompt breve per nuova chat
«Apri AndreaMarro/ardesia, leggi la issue #367 e il file officina-di-fisica/docs/START-HERE-20261202.md dal ramo documentale docs/cric-launch-radar-20261202 (oppure dal suo successore integrato). Leggi LAUNCH-20261202.md e solo i documenti/codice della mappa pertinenti al tuo task. Riconcilia head e gate, mantieni ZERO-LLM nelle funzioni essenziali e pubblicazione DRAFT distinta. Lavora su un incremento P0 in branch isolato, verifica consumer reale e regressioni, lascia fonti, SHA, esiti, limiti e collegamenti. Non richiedere ricostruzione di tutta la storia dalla chat. Obiettivo: prodotto eccellente il 10 dicembre, non una demo da validare prima del lancio.»
