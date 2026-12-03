# START HERE — CRIC, microcorsi e strumenti tutor (2 dicembre 2026)

**Per Astra, Sol, Claude, Gemini, Codex o nuove chat.** Leggere prima questo
indice e la [issue #367](https://github.com/AndreaMarro/ardesia/issues/367), poi
solo i documenti pertinenti al task. Il canone di prodotto è il branch
**`officina-di-fisica`**, non `main` né il ramo documentale originario.
Date, SHA e risultati sotto sono snapshot: prima di scrivere riconciliare
head remote, writer e controlli. Conservare ZERO-LLM, una sola autorità per
stato/accessi/pubblicazione, e la distinzione tra verifica e approvazione.

## Ripresa del 3 dicembre

La base di questo incremento è `b8ec983`. Le PR #366 e #368–#371 sono integrate. La cronologia sotto conserva letture riferite a commit precedenti. Per la SHA effettivamente integrata, la CI e il dominio leggere il [registro di coordinamento](https://github.com/AndreaMarro/ardesia/issues/367) e il [dossier del 3 dicembre](https://github.com/AndreaMarro/ardesia/tree/docs/cric-launch-radar-20261202/officina-di-fisica/docs/evidence/launch-20261203).

Il [ritorno al quesito](../tests/browser-recovery-return.mjs) riapre la run autorizzata con corso, indice ed edizione. Il [checkout](commerce-promise.md) verifica che la ricevuta corrisponda al riepilogo accettato. La [scheda C2](COMMERCIAL-READINESS-20261202.md) propone una coorte, quattro date e un perimetro digitale preciso. Il [collaudo della distribuzione](verifica-prodotto/pubblicazione-vercel.md) distingue l’archivio della preview dal servizio pubblico. I contenuti in revisione seguono la filiera autore esistente.

## Stato consolidato e incrementi del 2 dicembre

**Canone riletto: 3c31fe930efe7ab6cc62a15d8894df9735bdc234**, tree
fc7400d470f627c650d76eb1bfd7a9bc25f14171. Le PR #366, #368 e #369 sono
integrate. La candidata completa #369 includeva la head #368; GitHub ha
riconosciuto anche il suo merge indiretto. I 14 check push avviati sul canone
sono SUCCESS: 26 controlli dei banchi live, 11 commerciali e 219 anteprime
del corpus; 991 pubblicati invariati, humanApproval NOT_RUN, newlyPublished 0.
[Ricevute della chiusura precedente](https://github.com/AndreaMarro/ardesia/blob/f7d8da4ad21161af299565cb665bf387a2802b70/officina-di-fisica/docs/evidence/launch-followthrough-20261202/README.md) e
[risultato post-merge esatto](https://github.com/AndreaMarro/ardesia/blob/f7d8da4ad21161af299565cb665bf387a2802b70/officina-di-fisica/docs/evidence/launch-followthrough-20261202/ci/pr369-post-merge-final.json).
Questi PASS non si trasferiscono agli incrementi seguenti.

**Lettore responsive:** il difetto riprodotto è l'indice che resta esteso
dopo un passaggio da desktop a mobile; l'arrivo diretto da telefono aveva già
il default corretto. La correzione conserva il controllo nativo, la scelta
manuale, il focus e il passaggio corrente dopo il banco. A 320/390 px il
titolo passa da 771 a 335 CSS px nel caso misurato. [Dossier](evidence/reader-index-20261202/README.md):
10/10 scenari mirati, quattro regressioni native, otto test Python e 291
Node locali. Le prime fixture errate, la baseline corretta e la revisione
indipendente restano consultabili. Nessun dato di apprendimento aggiunto dal
test mirato, nessuna nuova preferenza o duplicazione del lettore.

**Verifica HTTPS della versione:** [PR #370](https://github.com/AndreaMarro/ardesia/pull/370),
head d2e51e1e336a0af14afbd055e80656a8ac400e98. Il dispatch richiede la SHA
attesa; lo smoke PR dichiara invece la release effettivamente osservata.
[Dossier e controprove](evidence/https-version-20261202/README.md).
Il successore del lettore viene composto sulla head #370 senza modificare
quella PR: integrazione soltanto dopo i gate della candidata completa e la
riconciliazione di ancestry/tree. Stato, PR successore e ricevute correnti
sono collegati da [#367](https://github.com/AndreaMarro/ardesia/issues/367).
Nessun deploy implicito. Un PASS smoke non attesta la distribuzione della
nuova versione; il push pin deve fallire se il dominio serve una SHA diversa.

**Campione Q071 completo:** [proposta e istruzioni di adozione](https://github.com/AndreaMarro/ardesia/blob/ae50e9d1517ba0a79e31dc32ffc94f0e21eb1a1b/officina-di-fisica/docs/evidence/gold-complete-20261202/README.md),
[revisione distinta](https://github.com/AndreaMarro/ardesia/blob/ae50e9d1517ba0a79e31dc32ffc94f0e21eb1a1b/officina-di-fisica/docs/evidence/gold-complete-20261202/independent-review.md). Sono 29 blocchi, nove
formule e due figure, realmente provati nel banco autore a 320/390 px senza
salvare una bozza. Formula breve, derivazione, ipotesi, grafico e confronto
Q costante/Δp costante; formato numerico, ID e famiglia canonici conservati.
Esiste già una v2 a scelta multipla nel ramo scientifico avanzato: riconciliarla
prima dell'adozione, senza inventare una seconda v2 o ereditare i suoi PASS.
Nessuna versione assegnata, approvazione umana o pubblicazione. Il consumer
studente della nuova soluzione è NOT_RUN. I file originali e i tentativi
precedenti sono conservati con manifest, confronto per campo e screenshot.

**Continuità della memoria:** in questa ripresa sono stati recuperati anche
riepiloghi pertinenti delle chat degli ultimi tre giorni; non sono trascrizioni
integrali. Confermano il mandato e la distinzione tra ipotesi e offerta
approvata, senza definire nuovi prezzi, calendario o capienza. La
[mappa di recupero](RECOVERY-MAP-20261202.md#recupero-del-raccordo-documentale-2-dicembre)
e le [provenienze Next/Studio](https://github.com/AndreaMarro/ardesia/blob/f7d8da4ad21161af299565cb665bf387a2802b70/officina-di-fisica/docs/evidence/launch-followthrough-20261202/reuse-provenance/README.md)
restano il punto di partenza del riuso tutor/MCP. Nessun porting o secondo
stato applicativo introdotto. Il ramo documentale conserva prove e ricerca;
la base del prossimo codice deve essere il canone effettivo.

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
| Lettura mobile e ritorno dal banco | [contratto](verifica-prodotto/lettura.md#indice-responsive-nel-consumer-cric--2-dicembre-2026), [dossier](evidence/reader-index-20261202/README.md) | [helper indice](../multidiscipline/static/js/lettore-indice.js), [composizione](../multidiscipline/frontend.py) | [browser](../tests/browser-reader-index.mjs), [ancore](../tests/test_reader_index_composition.py); resize, tastiera, focus, stessa copia e nessun ledger implicito |
| Spiegazione completa Q071 | [proposta](https://github.com/AndreaMarro/ardesia/blob/ae50e9d1517ba0a79e31dc32ffc94f0e21eb1a1b/officina-di-fisica/docs/evidence/gold-complete-20261202/README.md), [confronto canonico/avanzato](https://github.com/AndreaMarro/ardesia/blob/ae50e9d1517ba0a79e31dc32ffc94f0e21eb1a1b/officina-di-fisica/docs/evidence/gold-complete-20261202/comparison/field-comparison.json) | [payload non versionato](https://github.com/AndreaMarro/ardesia/blob/ae50e9d1517ba0a79e31dc32ffc94f0e21eb1a1b/officina-di-fisica/docs/evidence/gold-complete-20261202/candidate-Q071.json), [review](https://github.com/AndreaMarro/ardesia/blob/ae50e9d1517ba0a79e31dc32ffc94f0e21eb1a1b/officina-di-fisica/docs/evidence/gold-complete-20261202/independent-review.md) | [preview autore](https://github.com/AndreaMarro/ardesia/blob/ae50e9d1517ba0a79e31dc32ffc94f0e21eb1a1b/officina-di-fisica/docs/evidence/gold-complete-20261202/preview/report.json); nuova adozione e prova studente ancora da svolgere |
| Versione pubblica verificabile | [procedura](verifica-prodotto/pubblicazione-vercel.md), [dossier](evidence/https-version-20261202/README.md) | [contratto HTTPS](../tests/https-release-contract.mjs), [consumer](../tests/browser-pubblicazione.mjs), [workflow](../../.github/workflows/officina-https.yml) | [controprove](../tests/https-release.test.js); distinguere test, release osservata e SHA attesa |
| Continuità, diario e adattatività | [adaptive-policy](adaptive-policy.md), #343 e #365 | [study.py](../multidiscipline/study.py), [pack.py](../multidiscipline/pack.py), [editions.py](../multidiscipline/editions.py) | [browser-discipline](../tests/browser-discipline.mjs), [contratti](../multidiscipline/contracts/); distinguere Fisica nativa da multidiscipline, non duplicare ledger |
| Riferimento al caso lungo lo studio | [contratto](resource-cases.md), [ricevuta 2 dicembre](evidence/collection-continuity-20261202/README.md) | [risorse-contesto.js](../multidiscipline/static/js/risorse-contesto.js), [composizione pratica](../multidiscipline/frontend.py) | [test route](../tests/resource-context.test.js), [browser risorse](../tests/browser-resources.mjs), [pratica nativa](../tests/browser-resource-native-context.mjs); query, history, bozze, revoca, sessione e ledger |
| Accessi, corsi, acquisto | [ricognizione e dati da confermare](COMMERCIAL-READINESS-20261202.md), [contratto della promessa](commerce-promise.md), [guida autore](guida-autore.md) | [presentazione](../multidiscipline/static/js/commerce-promise.js), [composizione](../multidiscipline/frontend.py), [autorità ordini](../server/application/orders.py), [edizioni](../multidiscipline/editions.py) | [browser-commerce-promise](../tests/browser-commerce-promise.mjs), [test composizione](../tests/test_commerce_composition.py), [dossier](evidence/commerce-promise-20261202/README.md): snapshot, tipi di offerta, isolamento e cambio account; nessun pagamento reale |
| Stato scientifico e integrazione | [#364](https://github.com/AndreaMarro/ardesia/pull/364), [#365](https://github.com/AndreaMarro/ardesia/pull/365), [#366](https://github.com/AndreaMarro/ardesia/pull/366), [#367](https://github.com/AndreaMarro/ardesia/issues/367) | [verifica_convergenza.py](../tools/verifica_convergenza.py), [registro](resource-learning-validation-20261127.json) | [dossier](evidence/resource-learning-5a590742/README.md); CI SHA/tree esatti, approvazione umana distinta |
| Identità e nome CRIC | [identità attuale](identita-visiva.md), [recupero](RECOVERY-MAP-20261202.md) | [compositore](../tools/componi_identita.py), [segno](../static/identita/segno.svg), [stili](../static/style.css) | prove su home, quesito, diagramma, offerte, mobile; contrasto, riconoscibilità, niente naming imposto |
| MCP e provider AI | [radar](RESEARCH-RADAR-20261202.md), [recupero](RECOVERY-MAP-20261202.md), [contratti attuali](discipline-e-convergenza.md) | [contratti](../multidiscipline/contracts/); [MCP Next](https://github.com/AndreaMarro/ardesia-next/blob/main/packages/mcp-core/README.md), [Creator ADR](https://github.com/AndreaMarro/ardesia-next/blob/main/docs/adr/0015-open-creator-studio.md) | test isolati read-only, scope/revoca, modello e permessi; nessun vincolo provider e nessuna integrazione già certificata |

## Registro aperto e proprietà
- P0: perimetro pubblicabile/approvazioni; flussi essenziali, esempio gold, offerta realmente erogabile e live; integrazione coerente del corpus solo con evidenza esatta. La continuità è integrata con #366; i banchi live (#368) e la fedeltà della ricevuta hanno prove proprie. Leggere le relative PR prima di dichiararne CI, integrazione o distribuzione. La correzione commerciale non configura prezzi, calendario e capienza. Il difetto responsive dell’indice è riprodotto e corretto nel nuovo incremento, con gate propri. Resta distinto il ritorno esplicito dalla spiegazione alla run e al contenitore C6: preservare autorità della run e contesto privato, senza inserirli nel link pubblico del caso.
- P1: secondo caso riproducibile, export e integrazione leggera tutor, preferenze, ricerca di mercato e confronto di strumenti.
- R&D: artifact portabile (contratto esistente + Creator), desktop/voce/MCP Apps, alternative locali/cloud, altre discipline. JEV/Timestral non identificati con certezza; ampliare l'inventario.
- Aggiornare decisioni, prove, rischio e link nelle issue/PR e doc esistenti. Annotazioni nel codice devono indicare invarianti e rimandare alla fonte; non trasformare commenti in un backlog duplicato. Per riprendere il nuovo incremento leggere anche [NEXT-SESSION-PROMPT](../../docs/ops/NEXT-SESSION-PROMPT.md) e l'ultima voce del [RUNLOG](../../docs/ops/ARDESIA-RUNLOG.md), distinguendo consegna locale e remoto.

## Prompt breve per nuova chat
«Apri AndreaMarro/ardesia, leggi la issue #367 e il file officina-di-fisica/docs/START-HERE-20261202.md dal ramo documentale docs/cric-launch-radar-20261202 (oppure dal suo successore integrato). Leggi LAUNCH-20261202.md e solo i documenti/codice della mappa pertinenti al tuo task. Riconcilia head e gate, mantieni ZERO-LLM nelle funzioni essenziali e pubblicazione DRAFT distinta. Lavora su un incremento P0 in branch isolato, verifica consumer reale e regressioni, lascia fonti, SHA, esiti, limiti e collegamenti. Non richiedere ricostruzione di tutta la storia dalla chat. Obiettivo: prodotto eccellente il 10 dicembre, non una demo da validare prima del lancio.»
