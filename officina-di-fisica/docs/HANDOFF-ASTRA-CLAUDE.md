# Handoff per gli agenti di CRIC e microcorsi

Andrea chiede un prodotto pronto per il giorno del primo appello di Fisica, **10 dicembre 2026**. Lo studente deve poter provare gratuitamente il metodo, esercitarsi, capire un errore e riprendere il lavoro. Il microcorso aggiunge gli incontri e l’intervento del docente. Il tutor deve poter attingere alle stesse risorse, cambiare spiegazione e continuare alla lavagna. Il mandato integrale consegnato il 3 dicembre conserva tutte le 30 sezioni e i 37 risultati attesi. [Mandato originale](MANDATO-CRIC-20261203.md) · [Calendario ufficiale MUR](https://www.mur.gov.it/it/news/lunedi-13072026/medicina-al-le-iscrizioni-al-semestre-aperto)

## Da dove riprendere

1. **Leggi il mandato integrale.** START HERE è l’ingresso da condividere. Questa consegna collega le richieste alle prove e ai punti di lavoro. [START HERE](START-HERE-20261202.md) · [Risultati attesi dal titolare](MANDATO-CRIC-20261203.md#29-risultati-attesi)
2. **Ricostruisci lo stato corrente.** Il codice riparte da `officina-di-fisica`. La memoria vive su `docs/cric-launch-radar-20261202`. Prima di scrivere confronta le ref remote, le PR aperte, gli ultimi commenti della #367 e la versione servita. I permalink del codice qui sotto identificano la release verificata. [Ramo di prodotto](https://github.com/AndreaMarro/ardesia/tree/officina-di-fisica/officina-di-fisica) · [PR aperte](https://github.com/AndreaMarro/ardesia/pulls?q=is%3Apr+is%3Aopen) · [Issue #367](https://github.com/AndreaMarro/ardesia/issues/367) · [Health pubblico](https://officina-di-fisica.vercel.app/api/health)
3. **Prendi un incarico circoscritto.** Il coordinatore mantiene priorità, revisione e integrazione. Se Sol è disponibile gli assegna un solo intervento alla volta, indicando file e prova di accettazione. A fine incremento registra SHA, ambiente, esito, limite osservato e prossimo passo in NEXT, RUNLOG e #367. [Priorità correnti](../../docs/ops/NEXT-SESSION-PROMPT.md) · [Registro delle sessioni](../../docs/ops/ARDESIA-RUNLOG.md)

La consegna del 3 dicembre è registrata nella #367. Le due PR di prodotto collegano ciascuna il comportamento integrato alla sua prova sul dominio pubblico. [Consegna nella #367](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7375795338) · [Ritorno allo studio e ordine nella #372](https://github.com/AndreaMarro/ardesia/pull/372#issuecomment-7375762596) · [Dispense e formule nella #373](https://github.com/AndreaMarro/ardesia/pull/373#issuecomment-7375770365)

## Stato del prodotto e decisioni

| Argomento | Stato verificato il 3 dicembre | Fonte |
|---|---|---|
| Dominio e CI | Il sito serve `ac3084e0` in modalità verifica. I cinque profili HTTPS sono passati sulla SHA distribuita. Prodotto e corpus sono passati sul push. Il vecchio controllo rosso aveva trovato `5d1dc8dc` prima del deploy. | [Rilascio pubblico](evidence/launch-20261203/pubblico/README.md) · [Cinque browser](https://github.com/AndreaMarro/ardesia/actions/runs/47080065985) · [Prodotto](https://github.com/AndreaMarro/ardesia/actions/runs/47017038143) · [Corpus](https://github.com/AndreaMarro/ardesia/actions/runs/47017038208) |
| Esperienza verificata | Nel quaderno C6 il giro quesito → spiegazione → banco → quesito mantiene attività, indice, edizione e risposta. Su C2-Q056 torna al secondo passaggio. I 13 fascicoli del quaderno coincidono con gli originali e la dispensa C6 ha otto pagine. | [Ritorno C6](evidence/launch-20261203/pubblico/c6-ordinario.json) · [Secondo passaggio](evidence/launch-20261203/pubblico/c6-svolgimento.json) · [Accessi e PDF](evidence/launch-20261203/pubblico/accessi-e-fascicoli.json) |
| Vendita | **Incassi sospesi.** Le 18 varianti a 1 € sono di verifica. La proposta per Andrea è la sola C2 combinata, sei posti a 39 €, quattro incontri di 90 minuti il 15, 17 e 22 dicembre e il 5 gennaio, ore 18.00–19.30 di Roma. Calendario, disponibilità, gestione post-accredito e attivazione commerciale richiedono la sua decisione. | [Scheda e condizioni](evidence/launch-20261203/decisione-10-dicembre.md) · [Prova su ordine confermato](evidence/launch-20261203/ordine-confermato.json) · [Programma dei quattro incontri](evidence/launch-20261203/guida-tutor-c2.md) |
| Qualità editoriale | C2-Q071 v1 numerica è utilizzabile. La proposta numerica ampliata e quella a scelta multipla hanno una storia distinta. La scelta e la pubblicazione spettano al processo editoriale. La verifica del corpus e i percorsi sintetici misurano il comportamento tecnico e didattico osservabile. Gli esiti sugli studenti attendono il primo gruppo. | [Confronto fra le edizioni](evidence/gold-complete-20261202/comparison/field-comparison.json) · [Prova da studente](evidence/gold-student-consumer-20261202/README.md) · [Controllo della base di importazione](evidence/launch-20261203/decisione-10-dicembre.md#decisione-editoriale-separata-su-c2-q071) |

Il limite originario alla sola demo Fisica e i cinque errori HTTPS del push descrivono lo stato precedente alla delibera del 3 dicembre. Il via libera riguarda `ac3084e0` in verifica. La vendita della coorte e una nuova edizione di Q071 hanno decisioni proprie. [Consegna di rilascio nella #367](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7374579365) · [Confronto fra i due deployment](evidence/launch-20261203/pubblico/distribuzione.json)

## Primo incarico e condizioni per procedere

| Priorità e responsabile | Primo passo | Risultato da lasciare |
|---|---|---|
| P0 commerciale · Andrea e coordinatore | Portare a decisione la scheda C2. Il quaderno conserva la ricevuta e un ordine già accreditato restituisce 409 al comando di annullamento. Concordare recapito presidiato, risposta conservabile, capienza e trattamento di rinvii e annullamenti. | Prima dell’eventuale apertura, provare con dati sintetici la richiesta successiva all’accredito, la ricezione del tutor, la copia per il partecipante e il diritto mostrato nel lettore. Registrare la decisione di Andrea nella #367. [Scheda](evidence/launch-20261203/decisione-10-dicembre.md) · [Baseline già eseguita](evidence/launch-20261203/ordine-confermato.json) |
| P0 didattico · intervento proposto per Sol mentre la vendita è sospesa | Prendere il primo incontro della guida, da C2-E001 a C2-E007. Provare nella stessa lezione simulata il campione gratuito, il materiale con diritto e il problema di uscita cambiando la densità del blocco. I calcoli della guida sono già stati verificati. | Documentare dove lo studente trova il materiale dopo la lezione, se il percorso rende visibile e correggibile lo scambio fra volume immerso ed emerso e come il tutor può cambiare esempio. Nella variante a 900 kg/m³ il volume emerso atteso è 45 cm³. Registrare azioni, versione e ostacoli sul caso sintetico. [Guida e problema di uscita](evidence/launch-20261203/guida-tutor-c2.md) · [Calcoli già verificati](evidence/launch-20261203/canone/attivita-coorte.json) |
| P1 editoriale · revisore e Andrea | Se si sceglie di migliorare Q071, confrontare le due varianti con la v1 nel banco autore. | Motivazione scientifica e didattica, confronto della versione di base, prova nel lettore. L’importazione della bozza e la sua eventuale pubblicazione sono atti distinti. [Pacchetto con baseVersion](evidence/launch-20261203/C2-Q071-per-revisione.astra.json) |
| Dopo l’eventuale apertura · tutor | Raccogliere sul primo gruppo presenze, esito dell’esercizio di uscita e richieste di assistenza. | Un riepilogo aggregato con denominatori, edizione e limiti. Nessun pilot con persone è prerequisito della data di lancio. [Misure del piano](LAUNCH-20261202.md) |

## Dal mandato a ciò che è disponibile

I numeri rinviano ai 37 risultati elencati nella sezione 29 del mandato. La colonna operativa indica il livello raggiunto e dove continuare. [Elenco originale](MANDATO-CRIC-20261203.md#29-risultati-attesi)

| Risultati | Stato e domanda aperta | Documento o prova |
|---|---|---|
| 1, 29, 30, 37 · valutazione, piano e accettazione | Il dossier registra ambiente e commit. La verifica pubblica chiude il rilascio tecnico. Restano la delibera commerciale e i risultati del primo gruppo. | [Piano a ritroso](LAUNCH-20261202.md) · [Accettazione di prodotto](PRODUCT-TARGET-AND-ACCEPTANCE.md) · [Dossier](evidence/launch-20261203/README.md) |
| 2, 3, 8 · contenitori, navigazione e profondità | Lettura progressiva, ricerca e ritorno al contesto sono osservabili nel consumer. Le alternative di organizzazione si confrontano sullo stesso compito con azioni, tempo e perdita di contesto. | [Confronto delle piattaforme](evidence/launch-followthrough-20261202/platform-benchmark/README.md) · [Prova dal secondo passaggio](evidence/launch-20261203/pubblico/c6-svolgimento.json) |
| 4, 5, 12, 13 · offerta, promessa e motivazioni d’acquisto | Il confronto italiano ha informato la distinzione tra campione, incontri e materiali inclusi. Sono documentate offerte e ipotesi di valore. Domanda, conversione e sostenibilità operativa vanno misurate. | [Fonti italiane e limiti](evidence/reader-followthrough-20261202/italian-offer-benchmark-20261202.md) · [Decisione commerciale](evidence/launch-20261203/decisione-10-dicembre.md) |
| 6, 7 · spiegazioni eccellenti | Rubrica e campione Q071 collegano ragionamento, unità, formule, figure e varianti. Dei 100 quesiti C2 osservati, 35 hanno un solo blocco di svolgimento e 36 ne hanno due. La profondità va controllata esercizio per esercizio. | [Audit](evidence/launch-followthrough-20261202/gold-audit/audit.md) · [Esempio completo e alternative](evidence/gold-complete-20261202/README.md) · [Edizioni C2](evidence/launch-20261203/canone/edizioni.json) |
| 9, 22 · adattatività e ricerca scientifica | Il diario nativo e la policy delle discipline installate sono stati provati su storie sintetiche. Restano da approfondire popolazioni, metodi ed effetti degli studi pertinenti a STEM, accessibilità e apprendimento nel gruppo. | [Criteri di adattività](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/docs/adaptive-policy.md) · [Ricevute sui due percorsi](evidence/launch-20261203/README.md#evidenze-di-adattività) · [Ricerca pedagogica iniziale](RESEARCH-RADAR-20261202.md#evidenze-pedagogiche-iniziali) |
| 10, 11 · identità visiva e significato dei nomi | Esistono tavole, palette e direzioni di design. Le ipotesi sul significato di CRIC e sui nomi degli strumenti attendono una scelta. | [Linguaggio grafico](identita-visiva.md) · [Alternative in discussione, PR #340](https://github.com/AndreaMarro/ardesia/pull/340) · [Ricerca sui nomi](RECOVERY-MAP-20261202.md#identità) |
| 14, 15 · e-learning internazionale e strumenti tutor | Il confronto ha casi documentati e una coda ancora da coprire. Valutare nelle lezioni reali i passaggi tra lavagna, formula, simulazione e risorsa recuperabile. | [Benchmark](evidence/launch-followthrough-20261202/platform-benchmark/README.md) · [Radar e lacune](RESEARCH-RADAR-20261202.md) |
| 16, 17, 18, 19 · lezione live, artefatti e ambienti professionali | Due prove locali hanno salvato un caso CRIC sulla lavagna Studio e riaperto i parametri. MathLive/KaTeX ha una prova isolata. Il confronto con artefatti AI, ambiente nativo e altri scenari di lezione resta da eseguire. | [Riuso reale in Studio](evidence/launch-20261203/studio-cric-case.md) · [Esperimento formule](evidence/tutor-mathlive-spike-20261202/README.md) · [Inventario e alternative](RECOVERY-MAP-20261202.md) |
| 20, 21, 25 · provider, tecnologie e architettura AI | Le schede di ricerca sono datate. Prima di scegliere uno strumento rifare la misura su un compito CRIC, specificando modello, qualità, costo, latenza e comportamento in assenza del provider. Le funzioni essenziali restano ZERO-LLM. | [Radar AI e protocollo](RESEARCH-RADAR-20261202.md) · [Capacità esistenti](evidence/launch-followthrough-20261202/current-interop/README.md) |
| 23, 24, 34 · patrimonio e relazioni tra progetti | Studio, Ardesia Next e Kirchhoff hanno fonti e perimetri distinti. Per JEV e Timestral il nome da solo non identifica con certezza un repository. Verificare provenienza, accesso e licenza prima di riusare codice. | [Inventario interprogetto](RECOVERY-MAP-20261202.md) · [Provenienza e dipendenze](evidence/launch-followthrough-20261202/reuse-provenance/README.md) · [Ricerca sui nomi irrisolti](evidence/reader-followthrough-20261202/unresolved-names-check-20261202.md) |
| 26, 27 · MCP Core, estensione e manutenzione | Un client SDK locale su stdio ha collegato lo snapshot C2 al lettore autorizzato. Materie aggiuntive, host terzi e capacità sotto carico richiedono le rispettive prove. Riutilizzare i contratti di accesso, edizione e stato. | [Raccordo MCP verificato](evidence/launch-20261203/mcp-c2/README.md) · [Architettura e ADR](architettura/README.md) · [Confini delle discipline](discipline-e-convergenza.md) |
| 28 · registro opportunità | Il radar conserva le idee rinviate, la fonte, le prove esistenti e la condizione per riaprirle. | [Registro nel radar](RESEARCH-RADAR-20261202.md#registro-delle-opportunità) |
| 31, 32, 33, 35, 36 · memoria e passaggio di consegne | README e istruzioni agenti, #367 e PR conducono allo START HERE. La mappa seguente porta da un comportamento al codice e alla sua prova. | [Ingresso](START-HERE-20261202.md) · [Coordinamento #367](https://github.com/AndreaMarro/ardesia/issues/367) · [PR degli ingressi #374](https://github.com/AndreaMarro/ardesia/pull/374) |

## Codice, vincoli e prove

| Se lavori su | Invariante | Codice e verifica sul commit distribuito |
|---|---|---|
| Ritorno spiegazione → run | Il lettore rilegge la run autorizzata, conserva corso, indice, edizione e risposta. Il solo ritorno genera zero nuove attività. | [Gestione del rientro](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/multidiscipline/static/js/recupero-rientro.js) · [Test browser](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/tests/browser-recovery-return.mjs) · [PR #372](https://github.com/AndreaMarro/ardesia/pull/372) |
| Offerta, ordine e accessi | Il Core controlla il diritto e verifica le condizioni mostrate nella sessione. Il saldo e la pubblicazione editoriale hanno le proprie autorità. | [Ordini](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/server/application/orders.py) · [Composizione HTTP](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/multidiscipline/web.py) · [Percorso di acquisto in verifica](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/tests/browser-commerce-promise.mjs) |
| Fascicoli e formule | Prima viene verificato il diritto. I byte consegnati devono corrispondere all’originale dell’edizione richiesta. Una formula lunga deve restare raggiungibile da tastiera. | [Servizio di download](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/multidiscipline/web.py) · [Prova dei PDF](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/tests/test_hosted_pdf_delivery.py) · [Prova da tastiera](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/tests/browser-math-keyboard.mjs) · [PR #373](https://github.com/AndreaMarro/ardesia/pull/373) |
| Diario, prerequisiti e ripasso | Evidenze esplicite, stesso quaderno, revoca e idempotenza. I suggerimenti lasciano allo studente una scelta. | [Diario Fisica](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/server/application/error_diary.py) · [Policy delle discipline](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/multidiscipline/study.py) · [Test del diario](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/tests/test_error_diary.py) · [Test policy](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/tests/test_discipline_study.py) |
| Biblioteca tutor, lavagna e MCP | Usare ID e versioni condivisi. Il tutor può richiamare e variare il caso. Le note private e i diritti restano nel loro contesto. | [Casi e permessi](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/multidiscipline/resource_cases.py) · [Adapter MCP editoriale](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/officina-di-fisica/server/adapters/editorial_mcp.py) · [MCP del monorepo](https://github.com/AndreaMarro/ardesia/blob/ac3084e015fea78e346527952bf7ecad6b064c0a/services/study-mcp/README.md) · [Raccordo verificato](evidence/launch-20261203/mcp-c2/README.md) |

## Materiali disponibili su GitHub

- Applicazione installabile per il commit rilasciato. L’archivio della release corrisponde alla build GitHub e alla ricostruzione indipendente. [Scarica il pacchetto ZIP](https://github.com/AndreaMarro/ardesia/releases/download/cric-verifica-20261203-ac3084e0/CRIC-Fisica-20261203.zip) · [Ricevuta e SHA-256](evidence/launch-20261203/zip-canonico.json)
- Cinque archivi originali del workflow pubblico con i rispettivi JSON e venti schermate complessive. [Scarica le prove HTTPS](https://github.com/AndreaMarro/ardesia/releases/download/cric-verifica-20261203-ac3084e0/Prove-HTTPS-47080065985.zip) · [Digest per browser](evidence/launch-20261203/pubblico/cinque-profili.json)
- Guida tutor dei quattro incontri e proposta editoriale numerica utilizzabile nel banco autore. [Guida PDF](evidence/launch-20261203/guida-tutor-c2-stampa.pdf) · [Guida navigabile](evidence/launch-20261203/guida-tutor-c2.md) · [Bozza Q071](evidence/launch-20261203/C2-Q071-per-revisione.astra.json)
- Procedura per riassegnare il deployment precedente e verificare una copia isolata dell’archivio. Il titolare custodisce il backup privato della produzione. [Procedura per gli operatori](evidence/launch-20261203/pubblico/README.md#procedura-per-il-ripristino) · [Prova di recupero](evidence/launch-20261203/pubblico/ripristino.json) · [Release su GitHub](https://github.com/AndreaMarro/ardesia/releases/tag/cric-verifica-20261203-ac3084e0)

Dal checkout documentale, `python3 officina-di-fisica/docs/evidence/launch-20261203/verifica-handoff.py` verifica il mandato, la corrispondenza dei 37 risultati e i riferimenti locali degli ingressi sulla HEAD letta. Le impronte dei download pubblici sono disponibili nella ricevuta. [Script](evidence/launch-20261203/verifica-handoff.py) · [Ricevuta di consegna](evidence/launch-20261203/consegna-github.json)

## Prompt per una nuova chat

> Continua CRIC e microcorsi in AndreaMarro/ardesia. Parti dallo [START HERE](https://github.com/AndreaMarro/ardesia/blob/docs/cric-launch-radar-20261202/officina-di-fisica/docs/START-HERE-20261202.md), leggi per intero il mandato allegato nel repository, poi l’handoff, NEXT e gli ultimi commenti della #367. Verifica ramo, lavoro concorrente, CI e versione online. Il codice parte da `officina-di-fisica`, la memoria è sul ramo documentale. Prendi un incarico con un risultato osservabile, prova il percorso nell’app e collega l’esito su GitHub. Gli incassi restano sospesi.

## Consegne precedenti

<details>
<summary>Apri gli handoff del 2 dicembre e del primo rilascio del 3 dicembre</summary>

## Handoff del 3 dicembre 2026

Il dominio pubblico e il ramo di prodotto `officina-di-fisica` coincidono su `ac3084e0`. La promozione in modalità verifica è completata. Tutti e cinque i profili HTTPS sono passati, la dispensa C6 ha otto pagine e il quaderno ha conservato le risposte durante il cambio di versione. Il punto di recupero è `5d1dc8dc`. Gli incassi restano sospesi. Le decisioni aperte riguardano la coorte C2 e l’eventuale edizione successiva di Q071. [Verbale pubblico](evidence/launch-20261203/pubblico/README.md) · [Decisioni del 10 dicembre](evidence/launch-20261203/decisione-10-dicembre.md) · [NEXT](../../docs/ops/NEXT-SESSION-PROMPT.md) · [Issue #367](https://github.com/AndreaMarro/ardesia/issues/367)

## Handoff precedente del 2 dicembre 2026

Prima della memoria storica sotto, leggere [START HERE](START-HERE-20261202.md), [raccordo corrente](evidence/reader-followthrough-20261202/README.md), [NEXT](../../docs/ops/NEXT-SESSION-PROMPT.md) e [#367](https://github.com/AndreaMarro/ardesia/issues/367). Il canone remoto è b8ec983453eb553846fbc5d5fe46679c554faf8e, tree 8780e3540e7571e1d0b87fc2446312fab47dba9f: #371 MERGED ordinariamente, #370 MERGED indirettamente. I [gate pre-merge](evidence/reader-followthrough-20261202/pr371-ci-terminal-20261202.json) sono terminali; anche prodotto e corpus push della nuova SHA sono terminali SUCCESS: la [rilettura indipendente](evidence/reader-followthrough-20261202/canonical-b8ec983-root-terminal-20261202.json) registra 19 check, 14 SUCCESS e cinque FAILURE HTTPS, senza pendenti. [HTTPS è terminale FAILURE](evidence/reader-followthrough-20261202/canonical-b8ec983-https-terminal-20261202.json): cinque profili leggono health a 5d1dc8d invece della SHA attesa; nessun percorso demo eseguito. [Ricevuta dettagliata dei tre workflow](evidence/reader-followthrough-20261202/canonical-b8ec983-ci-terminal-20261202.json).

Il lettore responsive è integrato; il prossimo intervento distinto è il [ritorno a run/C6](evidence/reader-followthrough-20261202/recovery-return-plan-20261202.md). Q071 ha ora una [prova completa nel consumer studente](evidence/gold-student-consumer-20261202/README.md) e [review](evidence/gold-student-consumer-20261202/independent-review.md), con promozione soltanto nella fixture temporanea. La candidata avanzata omonima va riconciliata prima dell'adozione editoriale.

Il [confronto italiano](evidence/reader-followthrough-20261202/italian-offer-benchmark-20261202.md) sostiene tre proposte per rendere verificabile la promessa; non approva prezzi o condizioni. Il [primo esperimento tutor MathLive/KaTeX](evidence/tutor-mathlive-spike-20261202/README.md) ha prove locali e [review](evidence/tutor-mathlive-spike-20261202/independent-review.md), senza integrazione canvas, persistenza o rilascio. La [mappa del consumer tutor già presente](evidence/reader-followthrough-20261202/tutor-consumer-boundary-20261202.md) identifica `apps/studio` nel canone: la sua lavagna e il percorso MathComposer→Room esistono già, separati dal package CRIC e dal donor storico. Rileggerli prima di progettare il collegamento; questa ricognizione è statica, non una nuova prova del prodotto. [Riepiloghi di chat e nomi irrisolti](evidence/reader-followthrough-20261202/unresolved-names-check-20261202.md) distinguono recupero riuscito, limiti e ipotesi.

Questo ramo contiene la documentazione aggiornata ma un runtime storico: partire dal canone effettivo per il codice. Le sezioni seguenti mantengono le proprie date, SHA e verifiche; il vecchio gate scientifico non certifica la nuova proposta Q071 o il nuovo prototipo tutor. Conservare ZERO-LLM essenziale, un solo Core e le autorità esistenti, libertà operativa del tutor e distinzione tra verifica e pubblicazione.

<!-- CRIC-READER-HANDOFF-CURRENT-END -->

---
# Cric — handoff di prodotto per Astra, Claude o un altro agente

> **Aggiornamento operativo 2 dicembre 2026:** prima di riprendere, leggere [START HERE](START-HERE-20261202.md) e [lancio](LAUNCH-20261202.md). La candidata ha gate scientifico SUCCESS secondo #366/#367; il pilot con persone non è prerequisito del lancio del 10 dicembre. Approvazione editoriale e gate umani restano distinti. Le informazioni storiche sotto rimangono riferite al 27 novembre. Radar e inventario sono collegati nell'indice.

Data: **27 novembre 2026**, fuso di riferimento Europe/Rome.

Questo è il punto d’ingresso per continuare il lavoro senza dipendere dalla chat o da un provider. La consegna è nella [PR pubblica in bozza #366](https://github.com/AndreaMarro/ardesia/pull/366), branch `feat/cric-resource-learning-20261127`. Il codice e le prove sono l’autorità sul comportamento effettivo. I risultati scientifici rimangono nei rispettivi registri; questo documento non li sostituisce.

## Lettura iniziale e destinazione

1. Questo documento: decisioni, struttura e istruzioni di ripresa.
2. [Traguardo di prodotto e criteri di accettazione](PRODUCT-TARGET-AND-ACCEPTANCE.md): come portare il progetto alla visione richiesta, con priorità e prove osservabili.
3. [Registro della consegna](resource-learning-validation-20261127.json): revisioni esatte, prove riuscite, prove negative e limiti.
4. [PR #366](https://github.com/AndreaMarro/ardesia/pull/366): head remota e stato aggiornato dei controlli. I risultati appartengono alla revisione indicata, non automaticamente alla head successiva.

## Esito finale del collaudo di prodotto e ramo del dossier

La candidata verificata è **`feat/cric-resource-learning-20261127@5a590742485335e191dca2ecfbf53381224491bf`**, nella PR #366. Il [run di prodotto 46045340845](https://github.com/AndreaMarro/ardesia/actions/runs/46045340845) ha superato il job principale e le dodici simulazioni Chromium/WebKit: 285 test JavaScript, due contratti e TypeScript, 102 test Python, browser principale/editor, percorsi delle discipline e delle risorse, altre regressioni browser, pacchetto e fascicoli. La prova risorse registra otto controlli e cinque audit automatici senza violazioni rilevate; i risultati incompleti degli audit restano da verificare manualmente.

Il dossier conclusivo vive nel branch **`handoff/cric-resource-learning-20261127`**, discendente dalla candidata. Aggiunge esclusivamente documentazione ed estratti delle prove; codice applicativo e test sono identici alla head verificata. Questa separazione mantiene ferma la PR mentre il [gate scientifico esteso 46045340795](https://github.com/AndreaMarro/ardesia/actions/runs/46045340795) continua. Il suo stato era `in_progress` al momento della registrazione; leggerne il risultato attuale prima di proporre integrazione o rilascio.

[Report, screenshot originali e revisione visiva](evidence/resource-learning-5a590742/README.md) documentano anche i limiti: percorso mobile ancora lungo, etichette piccole nella tavola, disposizione dell’istante da rifinire, contatore guidato nell’uso libero e continuità da completare oltre il caso. Il superamento del collaudo funzionale non chiude questi obiettivi di design o la verifica con persone.

Per ripartire con questo dossier già presente usare il branch di handoff; confrontarlo prima con la head corrente della PR e con le altre sessioni. Se la candidata è avanzata, riconciliare quei cambiamenti in un nuovo branch. Non trattare uno snapshot del 27 novembre come autorità su una revisione successiva.

## 1. Mandato del proprietario

Andrea chiede di portare avanti concretamente Cric, conservando la visione e prevenendo regressioni. Chiede anche di documentare tutto perché Astra o Claude possano proseguire. Il repository è pubblico, la cartella di lavoro esclusiva è `officina-di-fisica/`, il branch canonico è `officina-di-fisica`.

**Il docente deve poter attingere alle risorse, senza dover condurre o amministrare il corso dentro Cric.** Deve poter aprire uno strumento mentre spiega, variare le condizioni, richiamare un caso preparato e dare allo studente un collegamento utile per continuare a studiare. Il microcorso non è soltanto una pagina commerciale o un contenitore di file: collega obiettivo, spiegazione, esempio, strumento, pratica e recupero.

Per lo studente l’interfaccia deve chiarire dove si trova, che cosa sta facendo e quale passo può seguire. Le raccomandazioni devono dipendere da dati effettivamente registrati. Una lettura, un’esplorazione o una risposta già assistita non diventano automaticamente una competenza dimostrata.

Preservare identità grafica, monolite modulare, account, ordini, accessi, edizioni, quaderni e ledger esistenti. Il prodotto continua a funzionare senza un LLM. Usare i provider come strumenti di sviluppo, senza rendere il funzionamento dello studio dipendente da essi.

## 2. Situazione verificata all’ingresso

| Riferimento | SHA osservata | Ruolo |
| --- | --- | --- |
| `officina-di-fisica` | `7c29ccc18ad3b42ceecfca509ef57f786bd2c496` | Canone remoto, comprende merge PR #364 |
| `feat/cric-learning-platform`, PR #365 DRAFT | `71a4a31bed9357cdc6a8291b6291a58593e70a73` | Estensione multidisciplinare, quaderno, contratti e supporto Analisi |
| `review/cric-converged-runtime` | `4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa` | Successore scientifico da verificare separatamente |
| `design/officina-tre-direzioni-1`, PR #340 DRAFT | `abb25af1a5c48a7ebd9b3ad9e0b22fcb3332f5ad` | Proposta grafica concorrente, non integrata qui |

La ricognizione non vede eventuali modifiche non pubblicate nei worktree delle altre sessioni. Ricontrollare quindi ownership e nuove head prima del prossimo incremento.

Il branch di questa consegna è **`feat/cric-resource-learning-20261127`**. È nato in un worktree separato dal canone e compone la PR #365 con un merge normale, base comune `831b73fa71076b2e9b363006ffd94a350f22fe90`. Le 38 path della PR multidisciplinare non si sovrapponevano alle modifiche canoniche o scientifiche osservate. Il merge locale iniziale è `615e81d7`; non usarlo come sinonimo della head remota finale. Per la candidata effettiva leggere Git, la PR e il registro di verifica di questa consegna.

La pubblicazione è avvenuta con le API Git del connettore perché il clone locale non aveva credenziali di scrittura CLI. Ogni tree pubblicato è stato confrontato con il tree locale e deve essere identico; i commit possono avere SHA differenti per metadati e parent remoti. Il merge pubblico iniziale è `6b97800eed735a71a1c98a08ff42c848cb5a3712`, con parent canonico `7c29ccc` e PR #365 `71a4a31`. Il checkpoint pubblico `d10582d58386c6c64caf244660343002dede1527` contiene esattamente il tree `edaa75c6e223f66c0755b8728260df5ddb34a71d` della prova locale di coesistenza. In un clone nuovo usare le SHA pubbliche, non pretendere che i commit locali menzionati nelle ricevute siano raggiungibili dal remoto.

**Il ramo scientifico #4e9 non è stato fuso indiscriminatamente.** Contiene lavoro e prove ancora in revisione. Una composizione temporanea verifica compatibilità e riapertura dei dati senza muovere quel ramo, riscrivere checkpoint o attribuire retroattivamente validità scientifica ai nuovi flussi.

## 3. Incremento implementato

### Orientamento e riuso delle risorse

La copertina composta propone due azioni principali: percorso/ripresa dello studio e risorse. La navigazione principale espone **Il mio studio, Percorsi, Risorse**. I percorsi di Fisica, la preparazione all’esame e le simulazioni rimangono raggiungibili. La palette, la tipografia e le illustrazioni esistenti sono riutilizzate.

La pagina Risorse permette di cercare i banchi e aprirli in uso libero. Il docente può usare immediatamente i comandi senza rispondere alla previsione iniziale. L’attività guidata resta un percorso distinto e raggiungibile. La concentrazione dell’uso libero mantiene nello stesso spazio scena, spiegazione e parametri. I controlli dei parametri hanno etichette esplicite. Il consumer attribuisce un ruolo esplicito ai gruppi SVG etichettati dopo ogni ridisegno: il primo audit browser aveva rilevato una semantica ARIA non valida nella tavola del capillare. La correzione resta nel modulo composto; la sorgente scientifica nativa richiede coordinamento separato con il suo revisore.

Il primo contratto completo di caso riproducibile riguarda **LAB3D-04, Poiseuille**. Salva sette parametri, istante e vista standard, con identità e versione della risorsa e impronta del modello. La riapertura valida gli stessi dati. Un modello o un’edizione incompatibile producono una spiegazione; non si sostituiscono silenziosamente i valori con quelli iniziali.

Il collegamento pubblico al caso contiene solo condizioni del modello. Il salvataggio personale conserva titolo e nota nel quaderno. Una raccolta ordina fino a 24 casi e aggiunge un obiettivo o istruzioni per un microcorso. Può nascere vuota e privata. Il docente attiva esplicitamente un collegamento condiviso e può revocarlo; una riattivazione genera un nuovo token. La raccolta condivisa mostra istruzioni e titoli dei casi, non le note personali dei singoli casi. I permessi della risorsa vengono ricontrollati per ogni visitatore.

Da ogni caso della raccolta lo studente può riaprire il modello, raggiungere la lezione collegata e proseguire nel percorso. L’esplorazione non scrive tentativi né attribuisce padronanza. Il caso conserva il contesto per tornare alla raccolta.

### Studio adattivo

Sono corretti i vicoli ciechi quando finiscono i quesiti nuovi. Il quaderno propone recupero o ripasso della spiegazione e dichiara quando mancano ulteriori prove autonome. Il recupero può risalire ai prerequisiti. La selezione del programma universitario ora interroga una policy server realmente limitata al programma e ai suoi prerequisiti accessibili.

Il trasferimento richiede una famiglia classificata effettivamente nuova rispetto alle esposizioni registrate e una precedente risposta autonoma in un’altra famiglia. Indizi o errori su una variante della stessa famiglia impediscono di presentarla come nuova. I vecchi eventi sono immutati; i flag storici non sufficientemente documentati sono separati come `legacyTransfer`.

Una ricevuta dell’edizione corrente si riapre dal server anche su un secondo dispositivo, senza dipendere dal `sessionStorage` e senza creare un nuovo tentativo. Dopo la correzione compare un prossimo passo con motivazione. La scelta del programma non è ancora una preferenza persistente fra dispositivi.

Dettagli: [contratto dei casi e delle raccolte](resource-cases.md), [policy adattiva](adaptive-policy.md), [architettura multidisciplinare preesistente](discipline-e-convergenza.md).

## 4. Mappa del codice

| Modulo | Responsabilità |
| --- | --- |
| `multidiscipline/frontend.py` | Entry point composto, navigazione, whitelist degli asset pubblici |
| `multidiscipline/resource_frontend.py` | Compone il banco per l’uso libero con hook controllati, senza copiare i modelli fisici |
| `multidiscipline/static/js/risorse.js` | Catalogo, uso libero, salvataggio, raccolte e condivisione |
| `multidiscipline/static/js/risorse-stato.js` | Collegamenti che contengono solo lo stato del caso |
| `multidiscipline/static/risorse.css` | Disposizione e adattamento alle dimensioni dello schermo |
| `multidiscipline/resource_cases.py` | Validazione, persistenza, idempotenza, revisioni e permessi dei casi |
| `multidiscipline/study.py` | Evidenze, ricevute, prerequisiti e decisione del prossimo passo |
| `multidiscipline/pack.py` | Validazione del grafo e dei programmi, metadati delle famiglie |
| `multidiscipline/editions.py` | Importazione e indici additivi nello stesso database |
| `multidiscipline/web.py` | Dispatcher HTTP comune e guard per schede con sessione cambiata |
| `multidiscipline/contracts/` | JSON Schema e OpenAPI dei nuovi contratti |
| `tests/browser-resources.mjs` | Percorso risorsa/caso/raccolta e verifiche del browser |
| `tests/browser-discipline.mjs` | Studio, correzione, riapertura e programmi |
| `tests/test_resource_cases.py` | Persistenza, autorizzazioni, revoca, compatibilità e concorrenza |
| `tests/test_resource_composition.py` | Hook, import condivisi, asset e confronto con runtime scientifici esatti |
| `tools/verifica_convergenza.py` | Composizione temporanea e verifica della conservazione dei dati |

Gli asset scientifici in `static/`, i modelli, il corpus, le edizioni pubblicate e i checkpoint rimangono byte-identici rispetto alla base di questa consegna. Il nuovo asset composto costituisce comunque **un nuovo comportamento da collaudare**: conservare i byte originali non certifica automaticamente l’uso libero o la nuova navigazione.

I punti d’innesto falliscono se un’ancora non compare esattamente una volta. Non convertirli in sostituzioni permissive per far passare una nuova revisione. Se cambia il runtime scientifico, verificare gli hook e ripetere le prove del consumer composto.

Questa composizione isola il lavoro durante la revisione parallela, ma resta accoppiata alla forma esatta dei sorgenti nativi. È un vincolo di manutenzione dichiarato. Quando la proprietà dei file e la revisione permetteranno un intervento coordinato, valutare punti di estensione espliciti nel modulo canonico, preservando gli stessi contratti, le prove dei consumer e il modello condiviso. La rimozione degli hook non giustifica una riscrittura indiscriminata o la riattribuzione di vecchie prove a un runtime nuovo.

## 5. Avvio riproducibile e dati di prova

Da un clone del repository, controllare prima `git status`, worktree e PR. Aggiornare le ref e creare un proprio branch, senza riusare o cancellare il worktree di un’altra sessione:

```sh
git fetch origin officina-di-fisica feat/cric-resource-learning-20261127 handoff/cric-resource-learning-20261127 feat/cric-learning-platform review/cric-converged-runtime
git worktree add -b feat/cric-next ../cric-next origin/handoff/cric-resource-learning-20261127
cd ../cric-next/officina-di-fisica
```

Scegliere nomi liberi se quel branch o percorso esistono. La PR #365 è già un parent della consegna: non riapplicarne alla cieca i file. I comandi seguenti si eseguono dentro `officina-di-fisica/`:

```sh
npm ci
export ASTRA_DATA="$(mktemp -d -t cric-handoff.XXXXXX)"
export ASTRA_HOSTED=0
python3 app.py install-discipline examples/discipline/catalog.json
python3 app.py serve --port 0 --open
```

Per un collaudo isolato impostare `ASTRA_DATA` a una **nuova directory temporanea dedicata** prima dei comandi. Non puntarlo al database personale o alla produzione. Il catalogo dimostrativo è geometria pubblica, utile a provare l’architettura; non è il corpus privato di Analisi 1. Il pacchetto Suria e i nuovi materiali privati non fanno parte di questa consegna.

Aprire `/` per il client composto. `/index.html` conserva l’ingresso storico. Un server Python già avviato va riavviato dopo modifiche ai moduli Python: gli asset composti usano una cache di processo. Per modifiche JavaScript ricaricare la pagina.

### Percorso manuale minimo

1. Dalla copertina aprire Risorse e il banco di Poiseuille. Modificare il raggio con la tastiera, scegliere una vista e un istante. Non deve essere necessaria una previsione.
2. Aprire Concentrazione: controlli, scena e spiegazione restano disponibili. Escape richiude e restituisce il focus al pulsante.
3. Generare il collegamento e aprirlo in un altro contesto. Confrontare parametri, vista, istante e letture. Aprire una versione incompatibile deve produrre un errore esplicito.
4. In un account di prova salvare il caso, ricaricare e riaprirlo. Creare una raccolta, aggiungere e ordinare casi, salvare. Controllare titolo e istruzioni.
5. Attivare il collegamento e aprirlo come visitatore: le note personali dei casi non devono comparire. Dal caso provare «Torna alla raccolta» e, dalla raccolta, aprire la lezione collegata. Dopo l’ingresso nella lezione il ritorno usa ancora la cronologia del browser: il riferimento al caso non è conservato da ogni schermata di lettura e pratica. Revocare il collegamento e verificare che il vecchio indirizzo non apra più la raccolta.
6. Su una disciplina di prova esaurire i quesiti con errori, poi riaprire il quaderno: deve esserci un passo di recupero dichiarato. Ripetere risposte già viste non aumenta le evidenze autonome.
7. Riprendere una correzione da un secondo contesto con gli stessi cookie e senza storage del dispositivo. Non deve essere creato un nuovo tentativo.

## 6. Comandi di verifica

Per riprodurre il collaudo usare **Node 22 e Python 3.11 o successivo**. Il lettore storico può avere requisiti inferiori, ma il packaging usa `hashlib.file_digest`, disponibile da Python 3.11. `npm ci` installa le librerie del lockfile, non i motori browser. I controlli PDF richiedono anche gli strumenti Poppler (`pdfinfo`, `pdftotext`, `pdffonts`, `pdftoppm`, `pdftohtml`; pacchetto `poppler-utils` nell’ambiente Linux della CI).

Preparare Chromium e WebKit con la CLI della versione Playwright installata. Su Linux la seguente forma installa anche le dipendenze di sistema; l’ambiente deve consentire tale installazione:

```sh
npx playwright install --with-deps chromium webkit
export ASTRA_CHROME="$(node --input-type=module -e "import {chromium} from 'playwright'; console.log(chromium.executablePath())")"
```

`ASTRA_CHROME` indica così il Chromium appena installato anche ai runner che, in sua assenza, cercherebbero un Chrome di sistema. WebKit resta necessario per gli scenari delle discipline e dell’architettura. In un ambiente che fornisce già Chrome si può indicare il suo percorso esplicito, conservando la versione nel report. Un download bloccato non equivale a un collaudo applicativo.

```sh
python3 -m unittest tests.test_resource_cases tests.test_resource_composition tests.test_discipline_study tests.test_discipline_exports tests.test_rational_steps -v
npm test
npm run test:contracts
node tests/browser-resources.mjs
node tests/browser-discipline.mjs
node tests/browser-architecture.mjs
python3 -m unittest discover -s tests -p 'test_*.py'
```

I runner browser usano Playwright e richiedono i relativi motori installati. Un errore di installazione o di avvio del motore non è un test applicativo superato. I report del runner sono separati dai test Python e dai contratti HTTP.

Per la compatibilità esatta, dopo aver creato un commit della candidata:

```sh
CRIC_COMPOSITION_REFS='7c29ccc18ad3b42ceecfca509ef57f786bd2c496,4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa' python3 -m unittest tests.test_resource_composition -v
python3 tools/verifica_convergenza.py --base 7c29ccc18ad3b42ceecfca509ef57f786bd2c496 --platform HEAD --scientific 4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa
python3 tools/package_release.py var/cric-candidate.zip --verify
```

Il tool di convergenza ora estrae soltanto i blob Core dichiarati, controllando path e tipi. Un archivio indiscriminato del ramo scientifico in un clone parziale aveva richiesto il recupero di artefatti estranei al test. La lista dei file e la sua impronta vengono registrate; le verifiche sui dati non sono state eliminate.

## 7. Regole di compatibilità e rilascio

- Le tabelle dei casi e delle raccolte sono additive nello stesso database. Non esiste un secondo account o ledger. Nessun contatore di competenza viene scritto dall’esplorazione.
- Le scritture usano il trasporto, il controllo di origine e la sessione esistenti. La UI cattura lo scope della sessione; una scheda obsoleta non deve attribuire una scrittura all’account appena subentrato.
- Un collegamento condiviso non è un titolo di accesso a contenuti riservati. Un caso relativo a materiale ritirato o non accessibile resta conservato ma non consegna il contenuto al visitatore.
- Import e rollback dell’app non devono cancellare quaderni, tentativi, ordini o dati additivi. Il vecchio lettore può ignorare le nuove tabelle. Non eliminare tabelle per simulare un downgrade.
- Merge di codice, preview, approvazione scientifica ed esposizione di contenuti nell’app sono passaggi distinti. Questa sessione produce una PR separata in bozza. Non è autorizzato usare il suo esito come approvazione della banca DRAFT.
- Non aggiornare firme o ricevute scientifiche per ottenere il verde. Un nuovo comportamento richiede prove nuove sul proprio consumer.

## 8. Limiti effettivi e prossimo lavoro

L’uso libero è disponibile per i banchi del catalogo. Il contratto completo di caso, con salvataggio e riapertura verificabile, è limitato a Poiseuille. Le viste sono quelle standard; l’orientamento libero della camera non viene serializzato. Non sono archiviate tutte le vecchie versioni del motore. Le raccolte contengono casi, non un editor generale di lezioni, classi o videoconferenze.

La lista personale mostra gli ultimi 200 casi e le ultime 100 raccolte con conteggi totali. La paginazione non è ancora implementata. Gli account di prova sono dati sintetici. Nessuna prova condotta da agenti equivale a un test di usabilità con studenti o docenti, né a una misura di efficacia didattica. La policy ha regole reali e controprove riproducibili; il beneficio sulle persone richiede un pilot dedicato.

### Ordine consigliato per la sessione successiva

1. **Chiudere la verifica della candidata precisa.** Primo passo: leggere head, PR e ricevute, eseguire soltanto i gate mancanti o invalidati. Dipendenza: runtime browser disponibile e head scientifica riconciliata. Accettazione: report con SHA, percorso completo, negativi conservati, nessuna regressione rispetto alla base.
2. **Portare il medesimo contratto su un secondo strumento e su Analisi.** Primo passo: scegliere un oggetto con modello e parametri già verificati. Dipendenza: classificazione delle versioni e degli accessi. Accettazione: riapertura esatta, errore incompatibile esplicito, stessi test e stessa autorità dati, senza fork del player.
3. **Completare lo studio quotidiano con preferenze persistenti.** Primo passo: riusare le impostazioni account per programma e obiettivo, preservando l’override esplicito. Accettazione: due dispositivi propongono un percorso coerente e spiegabile; nessun requisito di diagnosi o etichetta personale.
4. **Verificare il percorso con persone.** Primo passo: far cercare uno strumento e riprendere un caso a un docente e a uno studente, usando dati di prova. Accettazione: osservazioni e problemi riproducibili, raccolti separatamente dai test automatici; correggere i blocchi prima di aggiungere funzioni.
5. **Scalare le raccolte e la manutenzione degli asset.** Primo passo: paginazione per cursore e gestione esplicita dei casi obsoleti. Accettazione: gli elementi vecchi restano raggiungibili, niente perdita silenziosa, tempo misurato su quaderni e raccolte ampi.

## 9. Prompt breve da dare all’agente successivo

Il [prompt di quella consegna](https://github.com/AndreaMarro/ardesia/blob/a971a8558065f641e96314e62d9bce0621f81f4d/officina-di-fisica/docs/HANDOFF-ASTRA-CLAUDE.md#9-prompt-breve-da-dare-allagente-successivo) è conservato nello snapshot precedente.

</details>

Per avviare il lavoro oggi, usare il [prompt corrente](#prompt-per-una-nuova-chat).
