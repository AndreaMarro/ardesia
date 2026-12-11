# Recupero 430: verifica sulla head 86a4

## Esito live acquisito — 2026-12-11T17:13:15+01:00

L’app **#430 è pubblicata** sul deployment `dpl_8GEfgGT3XdBm8opB2FaFb2LY7KPY`, codice del merge esatto `1c590f56c4977ca36c82d6da89afbb5a7c1e362d`. HTTPS e health sono verificati alle **17:09:10.744398 CET**; root ha riletto indipendentemente l’alias alle **17:09:37 CET**. Il contratto v3 coincide con il sorgente. Senza autenticazione non risultano sessione o diritti sui corsi e il diario C2 restituisce HTTP 401. Entrambe le CI post merge sono riuscite: sul merge esatto sono attestati 958 test in 898,829 secondi, 36 controprove e 219 anteprime riusate, senza nuovi render o fallimenti. Le esecuzioni `b168` e `86a4` conservano i propri tempi e ricevute.

**SQL006 e l’adozione reale delle 18 soluzioni approvate e dei sette PDF sono concluse.** L’archivio è ora alla revisione **294**, schema **6**, con **24.440.832 byte**, 991 head e 1.009 versioni. Sono preservate tutte le 991 versioni precedenti, 45 tentativi, 13 PDF e 74 parti PDF; i 13 download correnti risultano pronti. I 18 target sono esattamente le versioni 2 del manifest approvato `da841e…`; nessuna inizializzazione. L’intent di adozione delle **17:10:05.812257 CET** è distinto dalla registrazione successiva al readback, alle **17:10:17.018809 CET**. Il primo tentativo SQL006 annullato, il rollback e la correzione del confronto delle righe restano nella storia. Per la migrazione, il tempo dell’intent non è stato confuso con quello della rilettura. Il confine anonimo è verificato; **non è ancora osservato un percorso autenticato reale da studente**.

## Osservazioni precedenti conservate

## Gate post merge e GO — 2026-12-11T17:02:15+01:00

Il recupero **#430 è integrato e ha superato entrambi i workflow post merge**: Officina `48815141543` e corpus `48815141503`. Sul merge esatto `1c590f56c4977ca36c82d6da89afbb5a7c1e362d`, il job nativo `150088706287` attesta **958 test in 898,829 secondi**, 36 controprove riuscite e 219 anteprime riusate, senza nuovi render o fallimenti. Restano distinte l’esecuzione della head `b168`, in 655,070 secondi, e il replay `86a4`, in 782,906 secondi. Il puntatore corrente alla suite riferisce ora la ricevuta del merge esatto.

Root ha registrato il **GO live alle 17:00:35 CET**. Al momento di questa acquisizione, migrazione, promozione degli alias e adozione reale non sono ancora osservate: il GO autorizza la sequenza, non ne certifica l’esecuzione. Quaderni resta nell’ultima fotografia di produzione al codice `bbcac`, schema 5, revisione 292. La #424 è chiusa come assorbita dalla #430, senza merge proprio; la storia H2b resta invariata.

## Osservazioni precedenti conservate

## Raccordo osservato — 2026-12-11T16:52:27+01:00

PR #424 chiusa come **assorbita dalla430, non merged**: le due frasi sono integrate nella430 e la storiaH2b rimane invariata.

Audit visivo privato PASS circoscritto a28pagine effettive dei sette PDF più due dettagli ingranditi, senza difetti concreti nella selezione; non tutte le323pagine. Nel dossier sono conservati soltanto metadati di file,hash,pagine e ID target,senza estratti,immagini o PDF.

Scalabilità dell’archivio: una cache Neon fredda legge l’immagine completa; a revisione identica la connessione rilegge metadata senza trasferire tutte le pagine; a revisione nuova applica pagine cambiate con fallback full-image se necessario. Il lavoro locale su copia e confronto resta proporzionale all’immagine. Misurare dimensione e pagine dell’archivio,pagine cambiate,cold/delta/hot,cache e bytePDF prima di progettare una separazione deiPDF. Non è lettura remota dell’interoDB a ogni connessione né misura di capacità hosted.

#430 post merge resta monitorata; stage di produzione esatto1c pronto senza cambioalias. Nessuna migrazione o adozione18+7 ancora eseguita.

## Osservazioni precedenti conservate

## Integrazione osservata — 2026-12-11T16:37:39+01:00

Recupero #430 **integrato alle 16:34:45 CET**, merge `1c590f56c4977ca36c82d6da89afbb5a7c1e362d`, albero `6647709af017446f4be046cb61f35886dc8be262` identico alla head b168. Tutte le sette esecuzioni PR, sei workflow distinti con due esecuzioni contract, sono SUCCESS. Nuova attestazione nativa sulla testa b168: 958 test in 655,070 secondi, 36 controprove e 219 anteprime riusate, zero fallimenti. Il precedente replay 958 su86a4 resta storico distinto. Post merge Officina48815141543 e corpus48815141503 ancora in corso. Package cfd9a riprodotto due volte, runtimefd7a/538input invariato. Nessuna produzione, migrazione o adozione ancora: Quaderni resta bbcac/schema5/revisione292.

## Osservazioni precedenti conservate

## Stato corrente — 2026-12-11T16:18:59+01:00

La head remota attuale è b168cdba0670be3435900d2635703e81b3ff2bd9: correzione di due soli test, cinque profili browser,15scansioniaxe e24fixture PASS. [Review harness](browser-diario-harness-review.json) e [pacchetto finale](release-b168-receipt.json): SHA cfd9a607dd444bceb9830835b491380b22828cecd2ab9c2f3ac501063a20ee1d,57.961.081byte, riprodotto due volte. Runtimefd7a e538input identici;958PASS sono il precedente replay86a4, non una nuova suite b168. CI nuova in corso, nessuna produzione. Il [probe sintetico](scalability-probe/observations.json) mostra crescita della storia e deferredRuns, senza misura di capacità hosted.

## Cronologia conservata

**Aggiornamento acquisito 2026-12-11T15:59:17+01:00, Europe/Rome.**

Ultimo raccordo: la nuova head `f30bee712cd3c67ef72cbb6bc65885141f217030` aggiunge sopra ecf5 soltanto workflow CI dedicato e README; manifest del build identico. Trasporto in corso, nessuna PR ancora. Per il recupero la suite 958 PASS resta valida, ma la release è HOLD: la CI Officina ha trovato un locator browser ambiguo fra due CTA; il reviewer lo riproduce e corregge solo l’harness.

Sette PDF canonici sul clone PASS: 323 pagine, 8.986.742 byte, manifest `6072c393b48325c186d81ad0f62c2bf123aa768b4bacaaa38a28349073dfae4f`; 13 download correnti HTTP200 e 13 PDF precedenti intatti. Operatore atomico 18 edizioni più sette PDF provato sul clone con rollback byte-identico secondo root. Nessuna adozione o scrittura di produzione.

La review mirata di scalabilità trova accesso puntuale e lettura per utente indicizzati; ogni pagina elabora comunque la storia completa e `deferredRuns` cresce senza limite proprio. Nessuna misura di capacità, latenza o concorrenza hosted: questi sono limiti concreti da osservare, non un blocco funzionale dimostrato. La ricevuta della Page Convergenza seq105 è acquisita senza creare un’altra Page.

## Osservazione precedente conservata

Registrazione 2026-12-11T15:57:18+01:00, Europe/Rome. La [ricevuta suite e pacchetto](86a4-package-and-suite.json) identifica la head `86a4a798a5bdc8d04d4c5bc2269a6669a523e0bf`: 958 test PASS in 782,906 secondi, package SHA-256 `f4be56575b251eac0d4b6862685ba501e8ae43484662fdade7f50cdff0098950`. La [correzione delle ricevute](epoch-closure-fix-receipt.json) conserva l’esecuzione precedente con 957 PASS e un errore, senza riscrivere il fallimento originale.

Preview della head 86a4 PASS; CI remota ancora in corso nell’ultimo riscontro root. La PR resta DRAFT. Nessuna pubblicazione è dedotta: Quaderni di produzione resta al commit bbcac, schema 5, revisione 292. Il pacchetto e le prove locali non equivalgono a una nuova osservazione del dominio o dell’archivio.
