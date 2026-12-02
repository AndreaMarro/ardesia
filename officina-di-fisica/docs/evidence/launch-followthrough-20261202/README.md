# CRIC — integrazione, campione di qualità e prossimo lavoro

**Consegna di raccordo del 2 dicembre 2026.** Il codice si sviluppa nel ramo
`officina-di-fisica`; questo dossier documentale conserva osservazioni e
proposte successive senza muovere le candidate già sottoposte alla CI.
Leggere la [mappa canonica](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/docs/START-HERE-20261202.md)
e il [coordinamento #367](https://github.com/AndreaMarro/ardesia/issues/367).

## Stato dell'integrazione

Rilevazione delle 13:20 Europe/Rome; ricontrollare prima di intervenire.

| Incremento | Stato osservato e prova |
|---|---|
| Continuità caso → studio → pratica → ritorno, #366 | Integrata con merge ordinario `dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e`; prodotto e corpus post-merge SUCCESS. [Ricevuta terminale](ci/pr366-post-merge-terminal.json): 14 check SUCCESS e 5 FAILURE del controllo HTTPS, nessun pendente. Il sito osservato serviva ancora `5d1dc8d…`; il gate della versione non è stato aggirato. |
| Banchi live su mobile, #368 | [PR #368](https://github.com/AndreaMarro/ardesia/pull/368), head `4153d7a7f080d4bbe9f3d74205a5ee208006a0be`, tree `2dd7619122a8540052cb358ef44bfca9f807af71`. Dossier locale e review pubblicati; CI remota ancora in corso alla rilevazione. |
| Checkout e ricevuta fedeli all'offerta, #369 | [PR #369](https://github.com/AndreaMarro/ardesia/pull/369), head `baefdfd46e10d04e9a1d5b15006659140b038643`, tree `fc7400d470f627c650d76eb1bfd7a9bc25f14171`, dipendente da #368. Dossier locale e review pubblicati; CI della nuova head distinta e ancora in corso. |

I dossier delle due correzioni sono nelle rispettive candidate:
[banchi live](https://github.com/AndreaMarro/ardesia/blob/4153d7a7f080d4bbe9f3d74205a5ee208006a0be/officina-di-fisica/docs/evidence/live-bench-usability-20261202/README.md)
e [promessa commerciale](https://github.com/AndreaMarro/ardesia/blob/baefdfd46e10d04e9a1d5b15006659140b038643/officina-di-fisica/docs/evidence/commerce-promise-20261202/README.md).
Le loro prove hanno SHA, ambiente e limiti propri. Le correzioni non approvano
DRAFT, prezzi, calendario o distribuzione.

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

## Cinque passi per l'agente successivo

| Priorità | Primo passo, dipendenza e accettazione |
|---|---|
| Integrazione esatta | Leggere #368/#369 e #367; rispettare la dipendenza e le head, verificare merge tree e gate, integrare ordinariamente quando pronti e osservare la base integrata. Se già merged, usare il nuovo canone e non ripetere il lavoro. |
| Promessa erogabile | Completare la [scheda commerciale](https://github.com/AndreaMarro/ardesia/blob/baefdfd46e10d04e9a1d5b15006659140b038643/officina-di-fisica/docs/COMMERCIAL-READINESS-20261202.md) con ID/edizioni autorizzate, tipo, prezzo, tutor, date, posti e condizioni. Accettazione: offerta, ordine, ricevuta e accesso coincidono sulla destinazione autorizzata; nessun pagamento reale di prova. |
| Campione eccellente | Esaminare Q071/E015/L008 e la proposta qui allegata. Preparare una nuova edizione e il raccordo al caso Q costante senza cambiare v1, default nativo o caso del tutor. Accettazione: stesso vincolo, spiegazione breve/completa coerente, figure leggibili e ritorno senza perdita del lavoro; approvazione/pubblicazione separate. |
| Distribuzione e contenitori | Preparare il pacchetto della SHA scelta secondo la [procedura esistente](https://github.com/AndreaMarro/ardesia/blob/baefdfd46e10d04e9a1d5b15006659140b038643/officina-di-fisica/docs/verifica-prodotto/pubblicazione-vercel.md); collaudo HTTPS solo dopo distribuzione autorizzata della stessa SHA. Nel prossimo incremento UI misurare indice del lettore, spiegazione e ritorno al corso, con baseline. |
| Riuso tutor/MCP | Scegliere un solo esperimento isolato fra Next penna/PDF, Studio LaTeX/SVG e adapter di caso. Verificare licenza, errori, riapertura, permessi e rete assente. Unico modello/accessi/ledger, ZERO-LLM nelle funzioni essenziali, nessun nuovo contenitore obbligatorio per insegnare. |

## Integrità e attribuzione

La consultazione del campione è stata eseguita sul checkout locale
`69e7ff78904728af4b4d2360f4390a215e8dc1b9`, il cui tree
`fc7400d470f627c650d76eb1bfd7a9bc25f14171` è identico alla candidata pubblica
`baefdfd46e10d04e9a1d5b15006659140b038643`. Questo confronto non trasforma
una visita locale in un collaudo HTTPS o una CI su un'altra SHA.

Il [manifest](manifest.json) registra gli artefatti, le copie e le eventuali
normalizzazioni terminali. Gli originali con LF finale in eccesso sono
conservati byte-identici nell'[archivio raw](raw-before-eof-normalization.zip).
Nessun file applicativo, edizione, approvazione o distribuzione è modificato
da questa consegna documentale.

I manifest interni delle ricognizioni conservano la provenienza e le impronte
degli originali del reviewer. Per le copie pubblicate dopo normalizzazione
EOF usare il manifest esterno; gli originali corrispondenti restano nello ZIP.
La normalizzazione non modifica payload JSON, testo sostanziale o risultati.
