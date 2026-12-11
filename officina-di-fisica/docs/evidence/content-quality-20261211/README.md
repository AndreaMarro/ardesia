# Sei spiegazioni e un riepilogo più preciso

**Data del dossier:** 11 dicembre 2026, 00:24 Europe/Rome. **Autore:** Astra, agente `content_audit`. **Stato:** candidata di prodotto in PR draft; integrazione, approvazione umana e pubblicazione non eseguite. Tutti gli orari locali di questo dossier sono Europe/Rome; i timestamp ISO delle ricevute dichiarano il proprio offset.

## Problema e risultato della candidata

Sei quesiti rappresentativi avevano bisogno di passaggi più espliciti, oppure di una precisazione sulle grandezze usate. La candidata conserva le risposte corrette e sviluppa il collegamento fra dati, modello, calcolo, risultato e controllo. Ogni quesito passa dalla versione 1 alla versione 2; identità, famiglia, competenza, difficoltà, indizi, metadati d'esame, tolleranze e materiali collegati sono preservati. Gli altri record dei sei file restano identici come dati JSON.

Il riepilogo del percorso chiamava «risultati stabili» anche tre risposte corrette a quesiti definitori facili. Il renderer ora presenta quel valore tecnico come **«Almeno tre risposte corrette senza aiuti nelle prove recenti»**, accompagnato da: «Il riepilogo riguarda i quesiti già tentati. Prova anche altri tipi di problema e torna sull’argomento a distanza di tempo». Il conteggio è descritto come «Casi considerati nelle prove recenti senza aiuti». L'algoritmo, le soglie, i dati persistiti, l'API e il calendario di richiamo sono invariati.

Questo incremento riguarda **sei dei 605 quesiti** presenti nei file C1–C6. Il controllo strutturale e il rendering delle formule non equivalgono a una revisione scientifica degli altri 599 quesiti, a una validazione delle soglie di adattività o a un'approvazione umana.

## Denominatori distinti · osservazione 11 dicembre 2026, 00:30 Europe/Rome

Il conteggio iniziale riguarda i **sei JSON principali C1–C6: 767 record, di cui 605 quesiti**. Il catalogo corrente completo, costruito con `server.store.catalog_seed()` dalla stessa base e dagli altri file di contenuto, contiene **991 record e 606 quesiti: 513 di studio e 93 di simulazione**. Il quesito aggiuntivo è `C6-AQ01`, in `content/lotto-001.json`, blob di base `7a916f67ef55d1ecb8098519acea7a9e070f4de5`.

La fonte è il conteggio dei file materializzati dalla SHA `b9e34a00a3c29579478288dffd38ece37608d207`, registrato in `verification.json` e confermato dal comando originale `python3 tools/inventario.py` sulla candidata. I sei record modificati non alterano questi totali. «Altri 599» si riferisce ai sei JSON principali; il quesito aggiuntivo è anch'esso fuori dalla revisione scientifica. Il patrimonio storico di **4606 DRAFT** appartiene a un altro perimetro: non è stato nuovamente censito o revisionato da questo incremento. Nessuna deduzione di perdita di dati viene fatta confrontando questi denominatori.

## Base e coordinamento

Base riletta prima delle modifiche: [`officina-di-fisica` a `b9e34a00a3c29579478288dffd38ece37608d207`](https://github.com/AndreaMarro/ardesia/tree/b9e34a00a3c29579478288dffd38ece37608d207/officina-di-fisica), albero `4a29ad3ccb1d0dab3dd3b5e6bb258a40cfb4534b`.

Branch della candidata: `fix/cric-spiegazioni-adattivita-20261211`. [Handoff precedente alle scritture, issue #367](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7603781067). Il raccordo operativo resta AND-273, con AND-276 per i contenuti e AND-277 per il percorso. La #405 e AND-219 restano al loro titolare per il libro e la raccolta del corpus; questa candidata non modifica quel branch. L'overlay della #406 e la memoria canonica restano agli altri titolari.

Sono stati letti AGENTS di radice e prodotto, protocollo di memoria, START-HERE e commenti aggiornati della #367. Le prove locali usano una materializzazione mirata dei file esatti della base; non un checkout completo. Per questo `bin/state/project_state.py`, l'intero import del database e la suite globale non sono dichiarati eseguiti. La riconciliazione della memoria canonica resta al coordinatore.

## Cosa cambia nei sei quesiti

| Quesito | Miglioramento | Risposta e controcontrollo |
|---|---|---|
| C1-Q009 | Rapporti di conversione uguali a uno; cancellazione delle unità; distinzione fra velocità e valore numerico. | 1,25 m/s × 3600/1000 = 4,5 km/h; conversione inversa. |
| C2-Q051 | Italiano della consegna; velocità uniforme in ciascuna sezione; continuità, Bernoulli, quota, densità positiva e limiti del condotto ideale. | Nel restringimento aumenta la velocità e diminuisce la pressione statica; portata costante. Un controcalcolo con area dimezzata verifica il segno. |
| C3-Q051 | Precisazione della pressione **esterna**; notazione coerente; unità esplicita nella sottrazione dei volumi. I passaggi già articolati sono conservati. | W = 120 kPa × 0,5 L = 60 J; ΔU = 35 J − 60 J = −25 J; Q = ΔU + W. |
| C4-Q051 | Tensione applicata all'intero circuito; proprietà del parallelo; inversione del reciproco; riduzione della serie e distinzione delle tensioni. | Rp = 20 Ω, Req = 30 Ω, I = 0,30 A; 6 V sui rami, 0,20 A + 0,10 A. |
| C5-Q051 | Distinzione fra onde elettromagnetiche e meccaniche; spiegazione dei tre distrattori; intensità distinta dalla necessità di un mezzo. | L'impulso luminoso può propagarsi nel vuoto. |
| C6-Q053 | Immagine reale sullo schermo; altezze in valore assoluto; segno dell'ingrandimento; distanze p e q; legge della lente e verifica geometrica. | p + q = 64 cm, p = q = 32 cm, f = 16 cm; oggetto e immagine a 2f. |

La revisione indipendente del testo e dei conti è descritta in [independent-review.md](independent-review.md). La leggibilità è stata giudicata sul testo; non è attestata una prova con studenti.

## Fonti e impronte

Le fonti immediate sono i sei record del catalogo nella base indicata, le relative consegne, risposte e risorse; i passaggi sono stati esplicitati e ricontrollati. Questa modifica non dichiara di aver importato nuove fonti da NotebookLM o di aver revisionato integralmente il manuale.

| File sorgente | Blob Git della base |
|---|---|
| `content/C1.json` | `15da80a2f3a45e8b997f5b37aff97a04515f4cfe` |
| `content/C2.json` | `e9221db5dabf744a20d457fb9ee13249ec999565` |
| `content/C3.json` | `22d6b819c0329d35f5d42699e98287acee378432` |
| `content/C4.json` | `37a74b46479fc9d6d596ff7a9aa497dea1304efe` |
| `content/C5.json` | `b08c67dfc1758ae9eebf8167b341bdde1a9721ad` |
| `content/C6.json` | `b5b44c1c2619f0a09e13d8e24d9203621778c5ba` |
| `static/js/percorso.js` | `9d055b72ce4eac62309c3f8513f266476157a9cd` |

[verification.json](verification.json) contiene blob Git e SHA-256 dei sei file risultanti, campi modificati, data e controesempio reale del percorso. Il renderer candidato ha SHA-256 `6969628344010a9c6da3714e1fcfdf19f1b4323982216dabe4f04c280a7676e7` e blob Git `187ac5129230c91a0f6b580b499519dec8acc984`. Le prove sono vincolate ai contenuti di quei file; un cambio successivo richiede una nuova lettura. I vecchi campi `review` già presenti in C3/C4 sono conservati come metadati storici e non valgono come nuova approvazione di questa candidata.

Per il manuale e le fonti bibliografiche rimane il [dossier canonico archiviato in main il 10 dicembre](https://github.com/AndreaMarro/ardesia/tree/45a781a20b51fde3dad9990b24815975cbe2ce18/docs/cric-memory/evidence/biblioteca-manuale-20261210). La presente PR non trasferisce alcun esito di quel dossier ai nuovi record.

## Prove osservate

Prima esecuzione locale: 11 dicembre 2026, 00:23 Europe/Rome. Il comando del campione è stato eseguito alle 00:22; le ricevute riportano l'istante esatto.

| Prova | Esito | Portata |
|---|---|---|
| `verify-samples.py` | PASS | Sei record attraverso il validator autore reale; confronto semantico con blob della base; risposte corrette, esempi di risultati errati e controcalcoli; controesempio del percorso con il vero `assessment.trace`. |
| `python3 -m unittest discover -s tests -p test_error_diary.py -v` | 4/4 PASS | Distinzione fra aiuto, tentativo autonomo, nuovo caso e richiamo. Il test delle famiglie verifica una proprietà strutturale, non la loro diversità concettuale. |
| `node --test tests/lettura.test.js` | 3/3 PASS | Ordine e completezza dei blocchi; 117 esempi e 8 lezioni a più figure; gestione dei quesiti svolti. |
| `node tools/check-formulas.cjs` | 894 formule, 0 errori | Parsing e rendering KaTeX sintatticamente valido dei file di contenuto materializzati; non correttezza scientifica di tutte le formule. |
| `node --check static/js/percorso.js` | PASS | Sintassi del renderer. |
| Chromium / prova visiva del componente | BLOCKED_ENVIRONMENT | Il pacchetto Playwright è presente, ma il browser non è installato. `/usr/bin/chromium` è un wrapper che termina perché manca `/usr/lib/chromium/chromium`. Nessuno screenshot o PASS browser dichiarato. |
| App completa, account reale, HTTPS, approvazione umana | NOT_RUN | Da verificare nella filiera esistente prima dell'eventuale distribuzione. |

Due prime esecuzioni del controllo mirato hanno segnalato una fixture incompleta: `catalog.json` non contiene direttamente il campo `kind` e mancavano due SVG invariati nella materializzazione. La fixture ora usa il tipo corso previsto da `catalog_seed()` e gli SVG reali della stessa base. Nessuna correzione di prodotto è stata introdotta per aggirare quei risultati.

### Ripetizione in un checkout completo

Da `officina-di-fisica`, con il commit base disponibile nella storia:

```bash
python3 docs/evidence/content-quality-20261211/verify-samples.py
python3 -m unittest discover -s tests -p test_error_diary.py -v
node --test tests/lettura.test.js
node tools/check-formulas.cjs
node --check static/js/percorso.js
```

Il controllo del campione usa `git show` sulla base esatta. L'opzione `--base-dir` è riservata alla riproduzione con file materializzati: ogni file viene ricontrollato contro il suo blob Git noto. La normalizzazione tollera soltanto un eventuale newline finale aggiunto dalla materializzazione, e soltanto quando la sua rimozione ripristina quel blob.

## Limite dell'adattività riprodotto

I quesiti C4-Q003, C4-Q007 e C4-Q009 appartengono a C4-L01, hanno difficoltà 1 e richiedono risposte definitorie. Tre risposte corrette senza aiuti fanno produrre al codice corrente `state = "risultati stabili"`, `good = 3`, `families = 3`, richiamo dopo sette giorni. La lezione include anche la legge di Coulomb: quelle tre risposte non dimostrano che lo studente sappia eseguirne i calcoli.

La candidata limita la formulazione mostrata all'evidenza disponibile. Non introduce una nuova tassonomia di famiglie, un modello statistico di competenza, una soglia validata o una prova di mantenimento nel tempo. Questi richiedono dati e una revisione progettuale distinta.

## Adozione e accettazione

I sei ID non compaiono nel registro `migrations/edizioni-iniziali.json` della base, blob `f478296177f165e50a0265d6ea2ff3f008fe7e39`. `store.initialize()` non aggiorna in modo generale i record già presenti: la modifica del catalogo nel repository **non garantisce l'aggiornamento delle installazioni esistenti**. L'adozione deve passare attraverso la filiera autore/pubblicazione e il controllo della versione di partenza già previsti. Questa PR non aggiunge una migrazione né altera quel comportamento.

Prima di un'eventuale integrazione: revisione del diff completo, riconciliazione con il collector #405 e con l'edizione effettiva, CI della head esatta, gate scientifico/editoriale esistente senza sostituzione delle vecchie ricevute con nuovi hash, e controllo del consumer. Per la prova browser circoscritta già preparata localmente vanno osservati almeno: testo nuovo nel controesempio C4, testo invariato senza evidenze, tasto «Prova un problema» con stessi corso/competenza/modalità, layout a 320 e 1440 px, formule e figure dei sei quesiti dopo la risposta, navigazione per passaggi e ritorno al percorso.

Una PR draft costituisce una candidata esaminabile. Non attesta distribuzione, adozione nel database, esecuzione sui dispositivi degli studenti o efficacia didattica.

## Inventari derivati · aggiornamento 11 dicembre 2026, 00:30 Europe/Rome

Il primo collaudo GitHub della head `790be4d7f155b2bb017d8b1216115b403bac5d3a` ha eseguito con esito positivo il validator dell'intera banca (**991 record**) e il controllo delle **894 formule**, poi si è fermato perché i tre inventari generati differivano dai file versionati. Il [log del job](https://github.com/AndreaMarro/ardesia/actions/runs/48672274253/job/149601157684) conserva sia gli esiti sia il diff. Il primo PR contract ha inoltre rifiutato il campo owner, che richiede un login GitHub: corretto soltanto il metadata della PR, il nuovo [controllo](https://github.com/AndreaMarro/ardesia/actions/runs/48672459003/job/149601799190) è SUCCESS sulla stessa head.

Su incarico del coordinatore, sono stati rigenerati i tre derivati con il comando originale `python3 tools/inventario.py`, senza modificare il generatore (blob `4a4fcdde5e10e0c4bd9cec5bf600757e7b8bdac3`) o i criteri di verifica. Input: catalogo e codice della base, con i sei JSON candidati già verificati. Output osservato: **991 record, 105 obiettivi, 38 punti MUR, 0 riferimenti assenti**. La ricevuta `derived-verification.json` riporta input, hash e confronto dei risultati.

Il diff di `inventario-record.csv` riguarda esattamente sei righe: versioni, consegne dove precisate, numero di blocchi/formule, provenienza editoriale e impronte. `inventario-copertura.csv` cambia una sola riga, aggiornando la consegna di C6-Q053. `inventario.md` aggiunge i sei ID all'elenco **«Riferimenti da ricontrollare»**. Il criterio scientifico è quindi conservato: le nuove versioni richiedono controllo, non ereditano automaticamente una certificazione.

La #405 è stata riletta alla head `25965bf8da689883f7a1a4ac28bbf629ae65b52a`: i suoi quattro file modificati non includono i tre inventari né i sei JSON di questa candidata. Non è stato osservato un conflitto fra i diff; non è stato eseguito un merge. Se il collector cambia quei file in seguito, la versione combinata dovrà essere nuovamente rigenerata e verificata.

## Produttori editoriali e CI · aggiornamento 11 dicembre 2026, 00:39 Europe/Rome

Il successivo collaudo della head `1b6605f1943c51ad48df45b008d3605a62610506` ha superato validator, formule e controllo dei tre inventari, poi ha individuato una vera incoerenza: il produttore C1 riproponeva la vecchia spiegazione di C1-Q009. Il [log del job](https://github.com/AndreaMarro/ardesia/actions/runs/48673215613/job/149604574111) conserva l'assert fallito. L'assert di uguaglianza fra sorgente e scheda distribuita è rimasto invariato.

Sono stati aggiornati i quattro punti editoriali effettivi: C1-Q009 in `tools/c12_meccanica.py`, C2-Q051 in `tools/c12_fluidi.py`, C3-Q051 in `tools/c34_qtermo.py`, C4-Q051 in `tools/c34_qelettro.py`. I testi sono scritti nelle chiamate di costruzione originali e la versione passa a 2. Nessun produttore legge il JSON distribuito per sovrascrivere a posteriori il risultato. Il generatore C2 ha inoltre ripristinato il formato decimale originale della tolleranza `0.00002`, che la prima serializzazione della candidata aveva scritto `2e-05`: il valore e il criterio di correzione sono identici.

La ricevuta [producer-verification.json](producer-verification.json) documenta il confronto in due directory temporanee fra produttori della base e della candidata. Su **520 record generati C1–C4**, cambiano soltanto i quattro record indicati; ciascuno coincide esattamente con il corrispondente JSON candidato. Per C1 e C2 anche l'intero file serializzato coincide con l'output dell'assemblatore. C3 coincide ora su tutti i record. C4 conserva una divergenza preesistente nei blocchi di **C4-Q055**, presente già confrontando produttore e JSON della base: quel quesito estraneo alla modifica resta identico, e non si dichiara riproducibilità integrale di C4. Il sorgente C3 aveva già una spiegazione diversa dal JSON di C3-Q051; l'allineamento del record interessato elimina quella divergenza.

C5 e C6 sono letti direttamente dai loro JSON dal controllo originale `tools/c56_audit.py`; questa candidata non introduce un secondo generatore per essi. Il confronto con i sei file della base è stato ripetuto e conferma che gli altri record, le risposte, le opzioni e le tolleranze sono invariati.

| Comando o prova | Esito osservato alle 00:38 Europe/Rome | Portata |
|---|---|---|
| `python3 tools/c12_audit.py` | PASS; 103 chiavi numeriche, 60 risultati in 40 esempi | Confronto completo fra produttori e JSON C1/C2, anche nella serializzazione; audit originale senza modifiche. |
| `python3 tools/c34_audit.py` | PASS; 94 risposte numeriche, 35 esempi quantitativi e 5 qualitativi | Ricalcoli e controlli originali. I due SVG delle curve p–V usati dal controllo hanno gli stessi blob Git della base. |
| Confronto dei produttori prima/dopo | PASS sui quattro record interessati e sulla conservazione degli altri 516 record generati | La divergenza preesistente C4-Q055 è esplicitata nella ricevuta; non viene nascosta da un'eccezione nel generatore. |
| `verify-samples.py` | PASS ripetuto | Le nuove impronte, incluso il formato canonico C2, sono in `verification.json`. |
| `python3 tools/inventario.py` | PASS ripetuto; 991 record, 105 obiettivi, 38 punti MUR, 0 riferimenti assenti | Tutti e tre gli output hanno esattamente gli stessi blob della precedente rigenerazione. |

Il controllo GitHub sulla nuova head va letto dopo il commit: gli esiti delle head precedenti restano storici. Nessun esito di ricalcolo automatico equivale a revisione scientifica completa dei 606 quesiti, ad approvazione umana o a distribuzione.

## PDF effettivi e collaudo di consegna · aggiornamento 11 dicembre 2026, 00:54 Europe/Rome

Il collaudo della head `3b1095e451dc1beeca84255eac264f60668e7ed2` ha superato integrità, inventari e audit C1–C6, oltre a 339 test Node e a un secondo gruppo di 2 test Node. Nei 132 test Python ha trovato un errore concreto: il PDF C1 confezionato aveva ancora l'impronta della vecchia spiegazione. Una prova era saltata. Il [log originale](https://github.com/AndreaMarro/ardesia/actions/runs/48674537768/job/149608991241) conserva l'assert in `test_all_thirteen_packaged_books_return_release_bytes`; i passi browser successivi non erano stati eseguiti. La soluzione è rigenerare i documenti effettivi, non cambiare soltanto gli stamp o l'assert.

Il coordinatore ha autorizzato una copia isolata sul Mac. È stato estratto `git archive` del commit base esatto, aggiunti soltanto i sei JSON candidati verificati per SHA-256 e creato un database temporaneo con `ASTRA_DATA` dedicato e `ASTRA_HOSTED=0`. Il catalogo pubblicato della fixture contiene 991 record. Il generatore originale `server/printing.py`, blob `c64d0471ddd946e86d9da1467735b428a601b0f8`, è rimasto invariato. La chiamata eseguita per ciascuna coppia è `printing.generate(rows, course, book, output_directory)`, con `rows = store.published(db)` dopo `store.initialize()` nella fixture nuova; al massimo due render simultanei.

Il confronto delle 13 impronte richiedeva esattamente **C1–C5 esercizi e C6 simulazioni**. C6-Q053 ha `exam: 2`: per questo cambia il fascicolo delle simulazioni, mentre C6 esercizi resta identico. Sono stati generati i sei PDF reali con Chrome 158.0.8127.108 e profili temporanei privi di account. I sei stamp provengono dal generatore originale. Gli altri sette PDF e i rispettivi stamp risultano identici alla base; il checkout sorgente è rimasto invariato. Nessuna modifica a Paperclip, memoria canonica, applicazione servita o server delle anteprime.

La ricevuta [pdf-generation-verification.json](pdf-generation-verification.json) registra tutti e 13 gli stamp prima/dopo, gli input, i sei hash SHA-256 e blob Git dei PDF, le date effettive del render e il controllo del trasferimento. I PDF generati sono stati collocati solo nella copia isolata per eseguire il test originale seguente:

```bash
python3 -m unittest tests.test_hosted_pdf_delivery.HostedPdfDelivery.test_all_thirteen_packaged_books_return_release_bytes -v
```

**PASS, 1 test**, con confronto tramite l'handler HTTP reale di tutti i 13 fascicoli e dei byte dell'edizione. La fixture apre e chiude il proprio server HTTP locale; il render non avvia l'applicazione. Test e assert rimangono invariati.

L'ispezione visiva riguarda le sei spiegazioni aggiornate: C1 pagina 21/56; C2 pagine 35–36/52; C3 35–36/51; C4 42–43/61; C5 33/46; C6 29–30/42. Formule, figure e passaggi fra pagine sono leggibili; non sono stati osservati tagli o sovrapposizioni in queste pagine. Il segno di uguaglianza della formula lunga C4 è stato verificato anche a ingrandimento maggiore. Non è un audit visivo di tutte le pagine né una prova del consumer web. La precedente indisponibilità del browser nel runtime locale resta una ricevuta storica; questa prova PDF usa il runtime Mac disponibile.

Questi derivati completano il percorso sorgente → scheda → inventari → PDF per i sei record. I controlli della nuova head devono ancora concludersi; restano distinti gli esiti automatici, la revisione scientifica/editoriale, la prova del consumer e l'adozione nelle installazioni esistenti. Non si amplia il campione scientifico oltre i sei quesiti.

## Consumer e attesa del test browser · aggiornamento 11 dicembre 2026, 01:00 Europe/Rome

La head `94dac340cedd177448dc77b1ff023fdf729b3ba5` ha superato in CI anche il gruppo completo «Studio, ordini, pubblicazione e lotti», compreso il controllo dei PDF che prima falliva. Il successivo [passo browser](https://github.com/AndreaMarro/ardesia/actions/runs/48676892684/job/149617205777) ha rilevato un'attesa testuale rimasta alla dicitura precedente: `tests/browser-architecture.mjs` cercava ancora «Famiglie di problemi tentate senza aiuto». Il nuovo testo autorizzato è «Casi considerati nelle prove recenti senza aiuti».

La correzione al test è limitata a quel solo letterale del selettore. Restano identici `assert.ok`, `isVisible()`, apertura da tastiera, profili browser e tutti gli altri controlli di contratto, accessibilità, resa e interazione. Non viene eliminata alcuna verifica e non vengono aggiornati screenshot di riferimento. Blob del test precedente: `5d3fc660817b20fac2557fdcb106c5aa88e6b544`; blob corretto: `3c23ff81bd15cba722569a51f46d8bb0839376fe`.

Separatamente è stato completato sul Mac un controllo circoscritto del consumer, con `percorso.js`, `ui.js` e CSS reali della candidata e risposte API esplicitamente simulate. La ricevuta del 11 dicembre 2026, 00:56:53 Europe/Rome è in [browser-component-verification.json](browser-component-verification.json); [320 px](browser-component-320.png) e [1440 px](browser-component-1440.png) mostrano il componente nei due viewport. La pagina della fixture isola il componente; non rappresenta l'intera composizione dell'app.

**PASS a 320 × 900 e 1440 × 900:** apertura del pannello da tastiera, nuovo testo sullo stato tecnico `risultati stabili`, perimetro delle evidenze recenti, stato senza evidenze invariato, stesso payload `course/skill/mode` del tasto, ID di richiesta e destinazione prevista, link alla lezione nel secondo stato, assenza di errori JavaScript, richieste fallite e overflow orizzontale. I due screenshot sono stati ispezionati: il testo si dispone su più righe ed è leggibile. Il select nativo abbrevia un titolo lungo a 320 px; il titolo completo rimane nell'opzione del controllo.

Questa prova risolve la precedente indisponibilità locale del browser per il consumer usando il runtime Mac disponibile. Rimane una fixture con API simulate: non attesta account reale, API di produzione, persistenza, HTTPS o efficacia delle soglie. Il test browser originale completo è stato avviato sulla copia isolata con il solo selettore aggiornato; l'esito finale e quello della nuova CI saranno registrati nel thread della PR senza trasferire esiti fra head diverse.


## Formule C4 a 320 px e prove effettive · 2026-12-11T01:55:48.268402+01:00

Il test browser generale `node tests/browser-architecture.mjs`, eseguito sulla copia isolata con il solo letterale aggiornato, è terminato con exit 0. La ricevuta [original-browser-verification.json](original-browser-verification.json) lega l'esito ai byte della candidata `1dedaa` usati dalla fixture, distingue il commit base dall'overlay e registra 31 audit nel primo gruppo senza violazioni segnalate. Non si trasferisce questo esito a contenuti diversi o a un account di produzione.

La successiva CI della stessa head ha superato i dodici job della matrice dei laboratori e i gruppi precedenti del collaudo, ma `tests/browser-edizione-c4.mjs` ha trovato due formule di C4-Q051 più larghe dello spazio disponibile a **320 px** ([job originale](https://github.com/AndreaMarro/ardesia/actions/runs/48679545503/job/149626450107)). Si corregge la resa effettiva: le due catene di uguaglianze ora usano righe `aligned`, con tutti i termini, segni e valori preservati. La verifica rimuove soltanto ambiente, allineamenti e ritorni a capo e ottiene esattamente le formule precedenti. Nessuna riduzione della dimensione del carattere, modifica al CSS, ai test o alle risposte.

La modifica è presente sia nel JSON sia nella chiamata originale di `tools/c34_qelettro.py`. Due esecuzioni isolate dell'assemblatore originale confrontano 260 record C3/C4: cambia soltanto C4-Q051, soltanto nei blocchi, e l'oggetto generato coincide con la scheda distribuita. Gli altri 259 sono identici; la divergenza preesistente C4-Q055 rimane esplicita. Il generatore dei tre inventari modifica soltanto `sha256_record` della riga C4-Q051; gli altri due output restano identici alla head precedente.

**Controlli completati sulla correzione:** audit C3/C4 originale (94 risposte numeriche, 35 esempi quantitativi e cinque qualitativi); validazione dei sei campioni; 894 formule senza errori; test browser C4 originale, senza modifiche, su Chromium 1440/320 e WebKit 1440/390. Il ciclo a 320 px controlla tutte le 25 domande C4 già alla versione 2, compresa Q051. L'esito riguarda i controlli previsti: le verifiche di contrasto indicate come incomplete da axe non vengono presentate come riuscite.

Il generatore originale rileva una sola impronta da aggiornare fra i 13 fascicoli: C4 esercizi. Il PDF ora ha **62 pagine**, SHA-256 `51fd0d232dad2435d868bb029b0a56f2a7f10ad75d4e8aafdd885220df46e2dd`, stamp `99ff257eaac4535e78074cda`. L'aumento di una pagina deriva dall'altezza delle formule a righe. Le pagine [42](C4-mobile-pdf-page42.png) e [43](C4-mobile-pdf-page43.png) sono state aperte e controllate: passaggi, figura e controllo indipendente delle correnti restano leggibili, senza tagli o sovrapposizioni osservati. Gli altri dodici fascicoli non sono stati rigenerati.

Il test HTTP originale dei tredici fascicoli è **PASS** con Python 3.13 già disponibile. Il primo avvio aveva selezionato per errore Python Apple 3.9 e si era fermato prima dell'esecuzione per import del modulo; ricevuta, errore e successivo comando corretto sono mantenuti distinti in [mobile-math-verification.json](mobile-math-verification.json). Il test non è stato modificato.

### Gate corpus separato

La head `1dedaa` ha anche un [gate corpus fallito](https://github.com/AndreaMarro/ardesia/actions/runs/48679545969/job/149626451366): 940 test eseguiti, 29 fallimenti e 23 errori. Le revisioni storiche vincolate all'intero `C6.json` e al runtime rifiutano i byte cambiati. Questo comportamento impedisce di attribuire prove precedenti alla nuova candidata. Non sono stati sostituiti ciecamente i pin e non è stata modificata la soglia d'accettazione. La rigenerazione delle prove con i produttori originali costituisce il passo successivo; il PASS locale C4 non chiude questo gate. La PR resta draft, senza merge o pubblicazione.
