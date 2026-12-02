# START HERE — CRIC, microcorsi e strumenti tutor (2 dicembre 2026)

**Per Astra, Sol, Claude, Gemini, Codex o nuove chat.** Leggere prima questo
indice e la [issue #367](https://github.com/AndreaMarro/ardesia/issues/367), poi
solo i documenti pertinenti al task. Il canone di prodotto è il branch
**`officina-di-fisica`**, non `main` né il ramo documentale originario.
Date, SHA e risultati sotto sono snapshot: prima di scrivere riconciliare
head remote, writer e controlli. Conservare ZERO-LLM, una sola autorità per
stato/accessi/pubblicazione, e la distinzione tra verifica e approvazione.

## Stato consolidato e ultimo incremento

**La PR #366 è stata integrata** il 2 dicembre alle 12:05 Europe/Rome con
merge ordinario `dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e`.
La candidata `c3c62503e0c99b4b7d467c36907e44c364aa57e9` aveva 31/31 check e
9/9 workflow PR SUCCESS; head, checkout di merge verificato e merge canonico
condividono il tree `3f28f19adb5af444fcb5e692262116294ffd1dff`.
[Verifica indipendente prima del merge](evidence/live-bench-usability-20261202/integration/pr366-before-merge.json)
e [ricevuta post-merge datata](evidence/live-bench-usability-20261202/integration/pr366-post-merge.json).
Il controllo HTTPS ha rilevato che il sito pubblico serviva ancora `5d1dc8d…`:
non confondere il codice integrato con una distribuzione verificata. La
procedura di pubblicazione è separata e i gate non sono stati aggirati.

**Incremento successore: fruizione dei banchi live**, branch isolato
`fix/cric-live-bench-20261202`, dalla base canonica `dc54a9a…`.
Corretti nel consumer composto i quattro difetti residui: comandi mobile
vicino alla scena, tavola leggibile, didascalia/nome dell'Istante e contatore
nell'uso libero. Verifica browser locale 26/26, con RED precedente e
regressione intermedia conservati; codice nativo, modelli e contenuti invariati.
Leggere [contratto](resource-cases.md#uso-live-su-telefono--incremento-2-dicembre-2026),
[dossier con review, immagini, comandi e limiti](evidence/live-bench-usability-20261202/README.md)
e [PR #368](https://github.com/AndreaMarro/ardesia/pull/368) per lo stato
corrente della head pubblicata `4153d7a7f080d4bbe9f3d74205a5ee208006a0be`.
Il risultato non attesta efficacia pedagogica, approvazione editoriale,
compatibilità di tutti i dispositivi o prontezza commerciale complessiva.

**Incremento commerciale successivo:** `fix/cric-offer-receipt-20261202`,
dipendente da #368. Il checkout distingue digitale, combinata e soli incontri;
la ricevuta conserva inclusioni e condizioni dello snapshot originale;
le inclusioni tra corsi vengono dal catalogo effettivo. [Contratto](commerce-promise.md)
e [dossier RED/GREEN con review](evidence/commerce-promise-20261202/README.md):
11/11 controlli browser con due account sintetici, conferma manuale e accesso
differenziato; sei test di composizione. Nessuna modifica alle autorità native
di ordini, accessi o pubblicazione. La prova usa 1 EUR fittizio, non verifica
un pagamento reale né approva prezzi, calendario o capienza. Riconciliare la
PR e i suoi gate da [#367](https://github.com/AndreaMarro/ardesia/issues/367)
prima di dichiarare integrazione o distribuzione.

La [mappa di recupero](RECOVERY-MAP-20261202.md#recupero-del-raccordo-documentale-2-dicembre)
riporta anche la ricognizione autenticata di Studio e Lavagna, rimasta nel
ramo documentale: il compositore LaTeX/SVG è un candidato a un esperimento
isolato per i tutor, non una funzione già trasferita in CRIC.

La precedente continuità **caso → lezione → pratica → recupero → ritorno** è
ora nel ramo di prodotto tramite #366. Il [dossier storico](evidence/collection-continuity-20261202/README.md)
conserva provenienza, primi FAIL e controlli; i suoi riferimenti a PR DRAFT,
blocchi di autenticazione e CI in corso descrivono quelle rilevazioni.
Non ripartire dai vecchi branch di lavoro né rifare le correzioni già integrate.

## Ordine di lettura minimo
1. [Nuova direttiva di lancio, P0 e criteri](LAUNCH-20261202.md): 10 dicembre 2026; il pilot umano non è prerequisito commerciale, il gate editoriale resta.
2. [Issue #367](https://github.com/AndreaMarro/ardesia/issues/367), la PR del nuovo incremento e [#366 integrata](https://github.com/AndreaMarro/ardesia/pull/366): stato effettivo e perimetro dei gate. Le proposte precedenti in #367 sono subordinate al mandato del 2 dicembre.
3. [Handoff storico](HANDOFF-ASTRA-CLAUDE.md) e [target/accettazione](PRODUCT-TARGET-AND-ACCEPTANCE.md): mappa dei moduli, installazione, invarianti e limiti; prove riferite alla head esatta.
4. [Radar mercato, e-learning, AI e scienza](RESEARCH-RADAR-20261202.md) e [mappa recupero progetti/strumenti](RECOVERY-MAP-20261202.md): opportunità con evidenze/limiti; non sono adozioni approvate.
5. Solo documenti e codice pertinenti al task, partendo dal canone remoto effettivo. Il ramo `docs/cric-launch-radar-20261202` conserva il punto di ingresso originario e i rimandi, non è una base runtime aggiornata. I PASS valgono per la SHA/tree indicata, non per un nome di branch.

## Mappa di lavoro, dal problema alla prova
| Intento | Decisione e fonte | Codice/contratto nel dossier | Prova/azione |
|---|---|---|---|
| Orientamento immediato, pochi contenitori | [Lancio](LAUNCH-20261202.md), [target §3](PRODUCT-TARGET-AND-ACCEPTANCE.md) | [frontend.py](../multidiscipline/frontend.py), [risorse.js](../multidiscipline/static/js/risorse.js), [CSS](../multidiscipline/static/risorse.css) | [browser-resources](../tests/browser-resources.mjs), [browser-architecture](../tests/browser-architecture.mjs); confrontare scenari home → esercizio/approfondimento → ripresa, non solo screenshot |
| Fruizione del banco live | [contratto](resource-cases.md#uso-live-su-telefono--incremento-2-dicembre-2026), [dossier](evidence/live-bench-usability-20261202/README.md) | [helper](../multidiscipline/static/js/risorse-usabilita.js), [composizione](../multidiscipline/resource_frontend.py), [stili](../multidiscipline/static/risorse.css) | [browser-resource-usability](../tests/browser-resource-usability.mjs): 320/390 px, font effettivo, bozza Istante, resize, concentrazione, percorso guidato |
| Strumenti live/casi portabili | [resource-cases](resource-cases.md), [recupero](RECOVERY-MAP-20261202.md) | [resource_cases.py](../multidiscipline/resource_cases.py), [resource_frontend.py](../multidiscipline/resource_frontend.py), [risorse-stato.js](../multidiscipline/static/js/risorse-stato.js), [modello tubo](../static/js/banchi/modelli/tubo.js) | [test_resource_cases](../tests/test_resource_cases.py), [test_resource_composition](../tests/test_resource_composition.py), [browser-resources](../tests/browser-resources.mjs); condivisione, stessa versione, revoca, stato |
| Qualità di spiegazioni, rapidità e profondità | [rubrica e gold](LAUNCH-20261202.md), [identità](identita-visiva.md) | [lettore](../static/js/lettura.js), [README](../README.md); individuare i consumer del quesito e l'edizione pubblicabile prima di editare | [lettura.test.js](../tests/lettura.test.js); esempio breve/completo, controcalcolo, grafici/figure, prova di trasferimento |
| Continuità, diario e adattatività | [adaptive-policy](adaptive-policy.md), #343 e #365 | [study.py](../multidiscipline/study.py), [pack.py](../multidiscipline/pack.py), [editions.py](../multidiscipline/editions.py) | [browser-discipline](../tests/browser-discipline.mjs), [contratti](../multidiscipline/contracts/); distinguere Fisica nativa da multidiscipline, non duplicare ledger |
| Riferimento al caso lungo lo studio | [contratto](resource-cases.md), [ricevuta 2 dicembre](evidence/collection-continuity-20261202/README.md) | [risorse-contesto.js](../multidiscipline/static/js/risorse-contesto.js), [composizione pratica](../multidiscipline/frontend.py) | [test route](../tests/resource-context.test.js), [browser risorse](../tests/browser-resources.mjs), [pratica nativa](../tests/browser-resource-native-context.mjs); query, history, bozze, revoca, sessione e ledger |
| Accessi, corsi, acquisto | [ricognizione e dati da confermare](COMMERCIAL-READINESS-20261202.md), [contratto della promessa](commerce-promise.md), [guida autore](guida-autore.md) | [presentazione](../multidiscipline/static/js/commerce-promise.js), [composizione](../multidiscipline/frontend.py), [autorità ordini](../server/application/orders.py), [edizioni](../multidiscipline/editions.py) | [browser-commerce-promise](../tests/browser-commerce-promise.mjs), [test composizione](../tests/test_commerce_composition.py), [dossier](evidence/commerce-promise-20261202/README.md): snapshot, tipi di offerta, isolamento e cambio account; nessun pagamento reale |
| Stato scientifico e integrazione | [#364](https://github.com/AndreaMarro/ardesia/pull/364), [#365](https://github.com/AndreaMarro/ardesia/pull/365), [#366](https://github.com/AndreaMarro/ardesia/pull/366), [#367](https://github.com/AndreaMarro/ardesia/issues/367) | [verifica_convergenza.py](../tools/verifica_convergenza.py), [registro](resource-learning-validation-20261127.json) | [dossier](evidence/resource-learning-5a590742/README.md); CI SHA/tree esatti, approvazione umana distinta |
| Identità e nome CRIC | [identità attuale](identita-visiva.md), [recupero](RECOVERY-MAP-20261202.md) | [compositore](../tools/componi_identita.py), [segno](../static/identita/segno.svg), [stili](../static/style.css) | prove su home, quesito, diagramma, offerte, mobile; contrasto, riconoscibilità, niente naming imposto |
| MCP e provider AI | [radar](RESEARCH-RADAR-20261202.md), [recupero](RECOVERY-MAP-20261202.md), [contratti attuali](discipline-e-convergenza.md) | [contratti](../multidiscipline/contracts/); [MCP Next](https://github.com/AndreaMarro/ardesia-next/blob/main/packages/mcp-core/README.md), [Creator ADR](https://github.com/AndreaMarro/ardesia-next/blob/main/docs/adr/0015-open-creator-studio.md) | test isolati read-only, scope/revoca, modello e permessi; nessun vincolo provider e nessuna integrazione già certificata |

## Registro aperto e proprietà
- P0: perimetro pubblicabile/approvazioni; flussi essenziali, esempio gold, offerta realmente erogabile e live; integrazione coerente del corpus solo con evidenza esatta. La continuità è integrata con #366; i banchi live (#368) e la fedeltà della ricevuta hanno prove proprie. Leggere le relative PR prima di dichiararne CI, integrazione o distribuzione. La correzione commerciale non configura prezzi, calendario e capienza. Il lettore mobile mantiene inoltre un indice lungo: confrontarlo nel prossimo intervento sui contenitori.
- P1: secondo caso riproducibile, export e integrazione leggera tutor, preferenze, ricerca di mercato e confronto di strumenti.
- R&D: artifact portabile (contratto esistente + Creator), desktop/voce/MCP Apps, alternative locali/cloud, altre discipline. JEV/Timestral non identificati con certezza; ampliare l'inventario.
- Aggiornare decisioni, prove, rischio e link nelle issue/PR e doc esistenti. Annotazioni nel codice devono indicare invarianti e rimandare alla fonte; non trasformare commenti in un backlog duplicato. Per riprendere il nuovo incremento leggere anche [NEXT-SESSION-PROMPT](../../docs/ops/NEXT-SESSION-PROMPT.md) e l'ultima voce del [RUNLOG](../../docs/ops/ARDESIA-RUNLOG.md), distinguendo consegna locale e remoto.

## Prompt breve per nuova chat
«Apri AndreaMarro/ardesia, leggi la issue #367 e il file officina-di-fisica/docs/START-HERE-20261202.md dal ramo documentale docs/cric-launch-radar-20261202 (oppure dal suo successore integrato). Leggi LAUNCH-20261202.md e solo i documenti/codice della mappa pertinenti al tuo task. Riconcilia head e gate, mantieni ZERO-LLM nelle funzioni essenziali e pubblicazione DRAFT distinta. Lavora su un incremento P0 in branch isolato, verifica consumer reale e regressioni, lascia fonti, SHA, esiti, limiti e collegamenti. Non richiedere ricostruzione di tutta la storia dalla chat. Obiettivo: prodotto eccellente il 10 dicembre, non una demo da validare prima del lancio.»
