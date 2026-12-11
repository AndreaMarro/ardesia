# Dossier editoriale: approvazione e gate di adozione

## Esito live acquisito — 2026-12-11T17:13:15+01:00

L’app **#430 è pubblicata** sul deployment `dpl_8GEfgGT3XdBm8opB2FaFb2LY7KPY`, codice del merge esatto `1c590f56c4977ca36c82d6da89afbb5a7c1e362d`. HTTPS e health sono verificati alle **17:09:10.744398 CET**; root ha riletto indipendentemente l’alias alle **17:09:37 CET**. Il contratto v3 coincide con il sorgente. Senza autenticazione non risultano sessione o diritti sui corsi e il diario C2 restituisce HTTP 401. Entrambe le CI post merge sono riuscite: sul merge esatto sono attestati 958 test in 898,829 secondi, 36 controprove e 219 anteprime riusate, senza nuovi render o fallimenti. Le esecuzioni `b168` e `86a4` conservano i propri tempi e ricevute.

**SQL006 e l’adozione reale delle 18 soluzioni approvate e dei sette PDF sono concluse.** L’archivio è ora alla revisione **294**, schema **6**, con **24.440.832 byte**, 991 head e 1.009 versioni. Sono preservate tutte le 991 versioni precedenti, 45 tentativi, 13 PDF e 74 parti PDF; i 13 download correnti risultano pronti. I 18 target sono esattamente le versioni 2 del manifest approvato `da841e…`; nessuna inizializzazione. L’intent di adozione delle **17:10:05.812257 CET** è distinto dalla registrazione successiva al readback, alle **17:10:17.018809 CET**. Il primo tentativo SQL006 annullato, il rollback e la correzione del confronto delle righe restano nella storia. Per la migrazione, il tempo dell’intent non è stato confuso con quello della rilettura. Il confine anonimo è verificato; **non è ancora osservato un percorso autenticato reale da studente**.

## Osservazioni precedenti conservate

## Raccordo osservato — 2026-12-11T16:52:27+01:00

PR #424 chiusa come **assorbita dalla430, non merged**: le due frasi sono integrate nella430 e la storiaH2b rimane invariata.

Audit visivo privato PASS circoscritto a28pagine effettive dei sette PDF più due dettagli ingranditi, senza difetti concreti nella selezione; non tutte le323pagine. Nel dossier sono conservati soltanto metadati di file,hash,pagine e ID target,senza estratti,immagini o PDF.

Scalabilità dell’archivio: una cache Neon fredda legge l’immagine completa; a revisione identica la connessione rilegge metadata senza trasferire tutte le pagine; a revisione nuova applica pagine cambiate con fallback full-image se necessario. Il lavoro locale su copia e confronto resta proporzionale all’immagine. Misurare dimensione e pagine dell’archivio,pagine cambiate,cold/delta/hot,cache e bytePDF prima di progettare una separazione deiPDF. Non è lettura remota dell’interoDB a ogni connessione né misura di capacità hosted.

#430 post merge resta monitorata; stage di produzione esatto1c pronto senza cambioalias. Nessuna migrazione o adozione18+7 ancora eseguita.

## Osservazioni precedenti conservate

## Stato corrente — 2026-12-11T16:18:59+01:00

Approvazione esplicita di tutte le18soluzioni sul manifest da841e conservata. Nessuna adozione reale. Clone18v2 e sette PDF canonici di323pagine PASS; [audit indipendente](approved-pdf-independent-review.json) su85blocchi di prosa/didascalia e111formule legate per impronta. Tredici download correnti HTTP200 sul clone e13PDF storici intatti; non è revisione visiva di tutte le323pagine. La produzione resta rev292/schema5. Nessun payload delle soluzioni, DB o IDLibrary incluso.

## Cronologia conservata

**Aggiornamento acquisito 2026-12-11T15:59:17+01:00, Europe/Rome.**

Ultimo raccordo: la nuova head `f30bee712cd3c67ef72cbb6bc65885141f217030` aggiunge sopra ecf5 soltanto workflow CI dedicato e README; manifest del build identico. Trasporto in corso, nessuna PR ancora. Per il recupero la suite 958 PASS resta valida, ma la release è HOLD: la CI Officina ha trovato un locator browser ambiguo fra due CTA; il reviewer lo riproduce e corregge solo l’harness.

Sette PDF canonici sul clone PASS: 323 pagine, 8.986.742 byte, manifest `6072c393b48325c186d81ad0f62c2bf123aa768b4bacaaa38a28349073dfae4f`; 13 download correnti HTTP200 e 13 PDF precedenti intatti. Operatore atomico 18 edizioni più sette PDF provato sul clone con rollback byte-identico secondo root. Nessuna adozione o scrittura di produzione.

La review mirata di scalabilità trova accesso puntuale e lettura per utente indicizzati; ogni pagina elabora comunque la storia completa e `deferredRuns` cresce senza limite proprio. Nessuna misura di capacità, latenza o concorrenza hosted: questi sono limiti concreti da osservare, non un blocco funzionale dimostrato. La ricevuta della Page Convergenza seq105 è acquisita senza creare un’altra Page.

## Osservazione precedente conservata

## Stato storico — 2026-12-11T15:56:43+01:00

Tutte le18soluzioni sono approvate esplicitamente sul manifest `da841e947ad62483c198dbe3c0aec8dacaebdb3d7bc49a72f0fb875201e98c06`. Ora evento utente non nota; acquisizione nella [ricevuta](human-approval.json). Clone18v2PASS, adozione reale non ancora avvenuta; fotografia produzione18v1.

Il [gatePDF](pdf-consumption-gate.json) richiede rigenerazione privata canonica e verifica consumer, conservando13PDF precedenti: pubblicare nuove edizioni invalida i download correnti. Nessuna produzione eseguita.

I [metadati HTML/ZIP correnti](final-artifact-metadata.json) riguardano il pacchetto finale basato sull’archivio live; il vecchio14contenuto/2formule/2invariati è un confronto storico con i sorgenti del dossier, non le18adozioni live. Nessuna soluzione o IDLibrary incluso qui.

## Fotografia precedente conservata

# Dossier editoriale: metadati e addendum mobile

Registrazione 2026-12-11T15:14:19+01:00, Europe/Rome. Le 18 proposte rimangono private e non adottate: 14 revisioni di contenuto, due ricomposizioni delle formule e due record invariati. Sono quindi 16 i record con `blocks` diversi. Nessuna soluzione, patch integrale o identificativo Library è incluso in questo dossier.

L’addendum mobile delle 15:09 riguarda soltanto la composizione di C1-Q009 e C6-Q053: valori e significato restano invariati secondo il produttore. Le quattro viste a 320/390 px sono riportate PASS dal produttore; la successiva controprova root dell’HTML offline risulta PASS a 320/390/1440 px, 18 quesiti e 111 formule, zero richieste esterne. Gli hash delle fonti private sono conservati nella [ricevuta](receipt.json), senza distribuirne i contenuti. La review precedente con 14 modificati e quattro invariati è storica, anteriore a questo addendum.

La [lettura di produzione](production-editorial-18.json) delle 15:06 conferma tutti i 18 target ancora v1, revisione 292, 991 heads e 991 versioni; non è stata eseguita adozione. I due artefatti HTML/ZIP sono aggiornati: nomi, dimensioni e SHA-256 finali nella [ricevuta dei metadati](final-artifact-metadata.json). Il clone di adozione è in corso in un’area distinta; nessuna adozione reale.
