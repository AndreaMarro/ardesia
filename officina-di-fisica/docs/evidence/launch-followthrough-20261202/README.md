# CRIC — integrazione, campione di qualità e prossimo lavoro

**Consegna di raccordo del 2 dicembre 2026.** Il codice si sviluppa nel ramo
`officina-di-fisica`; questo dossier documentale conserva osservazioni e
proposte successive senza muovere le candidate già sottoposte alla CI.
Leggere la [mappa canonica](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/docs/START-HERE-20261202.md)
e il [coordinamento #367](https://github.com/AndreaMarro/ardesia/issues/367).

## Stato dell'integrazione

**#368 e #369 integrate il 2 dicembre alle 13:53 Europe/Rome.** Il canone effettivo è `3c31fe930efe7ab6cc62a15d8894df9735bdc234`, tree `fc7400d470f627c650d76eb1bfd7a9bc25f14171`. Le ricevute pre-merge restano congelate. **CI push terminale sulla nuova SHA: 14 check SUCCESS, zero pendenti/failure**, nei due workflow effettivamente avviati. [Ricevuta finale post-merge](ci/pr369-post-merge-final.json), rilevata alle 14:37 Europe/Rome.

| Incremento | Stato osservato e prova |
|---|---|
| Continuità caso → studio → pratica → ritorno, #366 | Integrata con merge ordinario `dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e`; prodotto e corpus post-merge SUCCESS. [Ricevuta terminale](ci/pr366-post-merge-terminal.json): 14 check SUCCESS e 5 FAILURE del controllo HTTPS, nessun pendente. Il sito osservato serviva ancora `5d1dc8d…`; il gate della versione non è stato aggirato. |
| Banchi live su mobile, #368 | [PR #368](https://github.com/AndreaMarro/ardesia/pull/368), head `4153d7a7f080d4bbe9f3d74205a5ee208006a0be`, tree `2dd7619122a8540052cb358ef44bfca9f807af71`. [Ricevuta terminale prima dell’integrazione](ci/pr368-before-integration.json): 24 check correnti SUCCESS, un CodeRabbit SKIPPED, nessun pendente o failure corrente. Il fallimento metadata iniziale è conservato nello storico. GitHub ha registrato il merge indiretto dopo #369 alle 13:53:27; nessuna chiusura manuale. |
| Checkout e ricevuta fedeli all'offerta, #369 | [PR #369](https://github.com/AndreaMarro/ardesia/pull/369), head `baefdfd46e10d04e9a1d5b15006659140b038643`, tree `fc7400d470f627c650d76eb1bfd7a9bc25f14171`, dipendente da #368. [Ricevuta terminale pre-merge](ci/pr369-before-integration.json): 24 check correnti SUCCESS, un CodeRabbit SKIPPED, sei workflow correnti SUCCESS. Merge ordinario `3c31fe9…` alle 13:53:25, con la head #368 già inclusa. [Riconciliazione e prova di ancestry](ci/pr369-integration.json). |

I dossier delle due correzioni sono nelle rispettive candidate:
[banchi live](https://github.com/AndreaMarro/ardesia/blob/4153d7a7f080d4bbe9f3d74205a5ee208006a0be/officina-di-fisica/docs/evidence/live-bench-usability-20261202/README.md)
e [promessa commerciale](https://github.com/AndreaMarro/ardesia/blob/baefdfd46e10d04e9a1d5b15006659140b038643/officina-di-fisica/docs/evidence/commerce-promise-20261202/README.md).
Le loro prove hanno SHA, ambiente e limiti propri. Le correzioni non approvano
DRAFT, prezzi, calendario o distribuzione.

## Decisione di integrazione del 2 dicembre, 13:34 Europe/Rome

La [review indipendente del grafo](integration-plan-368-369.md) conferma
`dc54 → 4153 → baef`: la candidata #369 contiene entrambe le correzioni.
Il suo collaudo ha eseguito entrambe le suite, con 26/26 controlli usability
e 11/11 commerciali PASS. La sequenza aggiornata attende **tutti i gate
correnti di entrambe le PR**, inclusi i due corpus e il nuovo pr-contract,
poi integra ordinariamente la candidata completa #369 sulla base rimasta
invariata. Questa decisione sostituisce l'indicazione precedente di due merge
separati; il body della PR e la [issue #367](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7345544885)
la registrano esplicitamente. Non sono state spostate le head o indeboliti gate.

Dopo il merge effettivo verificare SHA, tree, ancestry, CI push e disposition
reale di #368. Non presumere l'autochiusura e non chiudere una PR sulla sola
ancestry di un ramo ancora non integrato. La lettura delle protection ha
restituito 403: è un limite del connettore, non prova dell'assenza di policy.
L'operazione prevista resta un merge ordinario, senza bypass.

**Esito:** la sequenza è stata eseguita dopo i gate terminali di entrambe. Il [riscontro del coordinatore](ci/pr369-integration.json) prova tree e ancestry sul canone effettivo; [#367](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7346079496) registra l’integrazione. Non ripetere i due incrementi o la loro integrazione. I workflow push sulla nuova SHA sono ora terminali: prodotto e corpus SUCCESS. La ricevuta finale legge nuovamente nei log 26/26 usability e 11/11 commerce PASS, 219/219 anteprime senza errori, 991 pubblicati invariati, humanApproval NOT_RUN e newlyPublished 0. Nessun sorgente o figura DRAFT nel pacchetto; il digest dell’artifact è quello del provider/log, non un hash di download indipendente.

**Copertura HTTPS:** sulla nuova SHA il workflow non è partito (**NOT_RUN**). La prima ricevuta confronta i 56 file del diff con i cinque filtri del workflow: i consumer multidisciplinari modificati non vi rientrano. Questo non è un PASS pubblico; il precedente FAIL HTTPS #366 resta storico. Dopo distribuzione autorizzata della SHA scelta servirà un controllo HTTPS esplicito, non la supposizione che il push lo abbia eseguito. Il semplice `workflow_dispatch` attuale non imposta `OFFICINA_COMMIT_ATTESO`: la prova deve registrare la SHA attesa ed eseguire il consumer con quel vincolo, oltre a leggere la SHA esposta da `/api/health`. Workflow e script sono stati riletti; nessun dispatch effettuato.

## Il campione di qualità ora ha un'identità e una proposta esaminabile

La [ricognizione editoriale e del consumer](gold-audit/audit.md) individua
**C2-Q071 v1** e lo collega a **C2-E015/C2-L008 v1**. Una sola consultazione
locale ha rilevato tre miglioramenti concreti:

1. Q071 mantiene Q costante; il suo link generico apre la previsione del banco
   a Δp costante. Il cambio di problema va spiegato o va aperto il caso
   pertinente, preservando lavoro, vincolo e ritorno.
2. La soluzione di Q071 contiene una formula e una frase. Può conservare
   questa rapidità e offrire una derivazione completa facoltativa.
3. La figura di E015 è coerente con il suo diverso confronto, ma a 390 px
   le sue etichette diventano 10,61 CSS px. La qualità va misurata nel lettore,
   non dedotta dall'assenza di overflow.

Non sono difetti algebrici attribuiti all'intero corpus, né nuovi gate globali
inventati durante la sessione. Il registro conserva ID, versioni, payload,
impronte, catture e limite della consultazione. Nessun tentativo o lettura
registrata: i quattro conteggi didattici osservati sono rimasti a zero.

La [proposta editoriale originale per Q071](gold-proposal/README.md) contiene
risposta rapida, derivazione con fattori cancellati, errori da discutere,
consolidamento e cambio di vincolo. Due figure nuove rappresentano proprio
i raggi 3→2 mm e la curva inversa di quarta potenza, senza riusare la figura
del diverso problema a pressione fissata. Sono disponibili sorgente,
dati e calcoli riproducibili.

La [review indipendente](gold-proposal/review.md) ha confrontato algebra,
geometria, CSV/SVG, PNG e il calcolo della funzione pura del modello nativo.
La precisazione su tubo rigido, orizzontale e raggio uniforme è stata adottata.
La successiva [anteprima reale delle due figure](gold-reader-preview/baseline/README.md)
ha trovato il grafico a 13,099 CSS px a 320 px: la stima standalone non
bastava. È stata preparata una revisione solo tipografica, con
[review indipendente del delta e del PNG](gold-proposal/typography-review.md).
La [controprova nello stesso pannello autore](gold-reader-preview/corrected/README.md)
misura 14,555 CSS px a 320 e 18,218 a 390, senza overflow o clipping osservati.
Dati, geometria e calcoli sono invariati; baseline e prime catture conservate.

La prova usa il normale upload e il pulsante Anteprima su SQLite effimero;
non salva nuove versioni, non applica l’intero testo nuovo e non è una prova
della futura pagina studente pubblicata. Q071 live=1/draft=null e tutte le
impronte di edizioni e runtime restano invariate. Il criterio di 14 CSS px
è locale, non una certificazione di accessibilità. Le [istruzioni di lettura e replay](gold-reader-preview/README.md) distinguono script congelati, input delle due revisioni e nuova directory di lavoro, così le prove restano riprendibili senza sovrascriverle.
**Proposta non approvata, non adottata come nuova edizione e non pubblicata
nell'app.** Il riscontro matematico e la review non sono osservazione
pedagogica con studenti o autorizzazione editoriale.

## Ricerca trasformata in criteri per il prodotto

Il [confronto Lessonspace, Maven e UWorld](platform-benchmark/README.md) usa
cinque fonti ufficiali, lette anche dal coordinatore. Collega tre comportamenti
documentati ai consumer CRIC già disponibili: preparare/ritrovare/condividere
un caso tutor; provare un campione e tornare all'offerta; spiegare il motivo
dei distrattori. Il renderer multidisciplinare contiene già feedback della
scelta e confronto delle alternative: non serve duplicarlo.

Sono confronti documentali e criteri proposti, non test su account delle
piattaforme, misure di conversione o prove di efficacia. Non trasferire al
prodotto la promessa di una stanza sincronizzata o di un LMS a coorti.
Le ricerche su AI e riuso rimangono nel
[radar della candidata](https://github.com/AndreaMarro/ardesia/blob/baefdfd46e10d04e9a1d5b15006659140b038643/officina-di-fisica/docs/RESEARCH-RADAR-20261202.md)
e nella [mappa di recupero](https://github.com/AndreaMarro/ardesia/blob/baefdfd46e10d04e9a1d5b15006659140b038643/officina-di-fisica/docs/RECOVERY-MAP-20261202.md).
Il confronto con il vecchio ingresso è in [entry-comparison.json](entry-comparison.json):
ricerche preservate, Studio/Lavagna riallineati, snapshot CI storico mantenuto.
JEV/Timestral restano da identificare con una fonte certa; le chat storiche
non sono state rese disponibili dal connettore nella ricognizione precedente.

## MCP e provider: partire dalle capacità effettive

La [ricognizione architetturale](current-interop/README.md) legge 18 file
della candidata esatta: adattatore MCP stdio editoriale, ricerca/lettura e
validazione di selezioni, trasporti Ollama/Chat Completions invocati dalla CLI.
La sorgente è il seed o una biblioteca esportata; non una delega live della
sessione studente, e lo snapshot non riceve automaticamente revoche future.
Il ritorno all'autorità HTTP ricontrolla la versione prima della nuova bozza.

La mappa distingue questa base riusabile dai tool per casi tutor, da MCP Apps
visuali, da trasporto remoto HTTP/OAuth e dagli adattatori specifici
Responses/Anthropic/Gemini. Queste ultime capacità non risultano implementate
nei moduli esaminati. I test sono stati letti, non rieseguiti nella ricognizione;
nessuna chiamata a provider. L'unico esperimento proposto usa search/read su
biblioteca C2 autorizzata, senza nuova dipendenza per il lancio.

## Riuso tutor: provenienza e dipendenze chiuse prima dell’esperimento

La [ricognizione mirata Next/Studio](reuse-provenance/README.md) collega
46 file a commit e blob precisi: geometria della penna, decoder PDF, asset
same-origin e shell offline, compositore MathLive e conversione SVG.
L’offline PDF richiede anche supporti, cache e originale: il solo decoder
non trasferisce questa capacità a CRIC. Gli avvisi dei componenti terzi sono
stati letti separatamente; l’assenza di una licenza del repository di Andrea
non è trattata come revoca della sua autorizzazione al proprio codice.

In Studio il lock non fissa i byte dei font unpkg o del renderer MathJax
caricati dai CDN. Il coordinatore ha riletto i due componenti principali,
il decoder PDF Next e le due build degli asset/offline. Le dipendenze da rete
e il mancato reset del loader sono rilievi sul codice, non prove browser.

Il primo esperimento proposto resta unico e isolato: MathLive con versione
ed asset locali fissati restituisce LaTeX al KaTeX già presente in CRIC.
Il controllo client esistente non è sempre attivo né un’autorità scientifica.
La prova dovrà conservare il LaTeX anche se font, renderer o inserimento
falliscono; export SVG separato se richiesto dal consumer. Nessun porting,
nuova dipendenza di lancio o compatibilità offline è dichiarata eseguita.

## Cinque passi per l'agente successivo

| Priorità | Primo passo, dipendenza e accettazione |
|---|---|
| Base e ownership | Partire da `3c31fe9…`, leggere la [ricevuta terminale](ci/pr369-post-merge-final.json) e riconciliare avanzamenti/ownership prima del nuovo incremento. Alla rilevazione finale resta aperta soltanto #340 DRAFT; il ramo scientifico avanzato resta a `4e9a37e…`. #368/#369 sono integrate e i 14 check push avviati sono SUCCESS: non reintegrare né ripetere le prove senza un cambiamento o un rischio concreto. |
| Promessa erogabile | Completare la [scheda commerciale](https://github.com/AndreaMarro/ardesia/blob/baefdfd46e10d04e9a1d5b15006659140b038643/officina-di-fisica/docs/COMMERCIAL-READINESS-20261202.md) con ID/edizioni autorizzate, tipo, prezzo, tutor, date, posti e condizioni. Accettazione: offerta, ordine, ricevuta e accesso coincidono sulla destinazione autorizzata; nessun pagamento reale di prova. |
| Campione eccellente | Esaminare Q071/E015/L008 e la proposta qui allegata. Preparare una nuova edizione e il raccordo al caso Q costante senza cambiare v1, default nativo o caso del tutor. Accettazione: stesso vincolo, spiegazione breve/completa coerente, figure leggibili e ritorno senza perdita del lavoro; approvazione/pubblicazione separate. |
| Distribuzione e contenitori | Preparare il pacchetto della SHA scelta secondo la [procedura esistente](https://github.com/AndreaMarro/ardesia/blob/baefdfd46e10d04e9a1d5b15006659140b038643/officina-di-fisica/docs/verifica-prodotto/pubblicazione-vercel.md); collaudo HTTPS solo dopo distribuzione autorizzata della stessa SHA. Nel prossimo incremento UI misurare indice del lettore, spiegazione e ritorno al corso, con baseline. |
| Riuso tutor/MCP | Leggere prima [provenienza e limiti dei donor](reuse-provenance/README.md) e scegliere un solo esperimento isolato fra il compositore LaTeX, Next penna/PDF e adapter di caso. Verificare licenza, errori, riapertura, permessi e rete assente. Unico modello/accessi/ledger, ZERO-LLM nelle funzioni essenziali, nessun nuovo contenitore obbligatorio per insegnare. |

## Integrità e attribuzione

La consultazione del campione è stata eseguita sul checkout locale
`69e7ff78904728af4b4d2360f4390a215e8dc1b9`, il cui tree
`fc7400d470f627c650d76eb1bfd7a9bc25f14171` è identico alla candidata pubblica
`baefdfd46e10d04e9a1d5b15006659140b038643`. Questo confronto non trasforma
una visita locale in un collaudo HTTPS o una CI su un'altra SHA.

Il [manifest](manifest.json) registra gli artefatti, le copie e le eventuali
normalizzazioni terminali. Gli originali con LF finale in eccesso sono
conservati byte-identici nell'[archivio raw](raw-before-eof-normalization.zip).
La [review documentaria](documentation-review-1353.md) riguarda il precedente manifest `e1d1c56…`, con #368 terminale e #369 ancora in corso; le ricevute #369 e l’esito di integrazione sono aggiunte successive. Nessun file applicativo, edizione, approvazione o distribuzione è modificato da questa consegna documentale.

I manifest interni delle ricognizioni conservano la provenienza e le impronte
degli originali del reviewer. Per le copie pubblicate dopo normalizzazione
EOF usare il manifest esterno; gli originali corrispondenti restano nello ZIP.
La normalizzazione non modifica payload JSON, testo sostanziale o risultati.
