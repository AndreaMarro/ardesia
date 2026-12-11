# Ripresa e chiusura del diario: epoch H2b

## Modifica del prodotto

Il diario mostra soltanto ciò che è registrato. Il valore esplicito `false` del supporto permette di descrivere una risposta iniziale senza aiuto registrato. Un valore assente, `null` o diverso da un booleano resta un'informazione non disponibile. La presentazione non attribuisce autonomia o padronanza a partire da un dato mancante.

Le date devono essere numeri interi nell'intervallo rappresentabile. Un marcatore di revisione assente o invalido non viene trasformato in una revisione avvenuta o ancora da svolgere. Il comando per riprovare viene mostrato solo quando il contratto registrato consente quel passaggio. La logica di dominio, le API, le formule e le soglie di apprendimento rimangono quelle del ramo integrato.

La modifica di prodotto di questa PR riguarda `static/js/diario.js`. L'integrazione normale del ramo `officina-di-fisica` è stata completata senza riscrivere la storia della PR #416.

## Identità dell'installazione

Il confronto è stato eseguito su archivi Git reali, con l'implementazione originale di `runtime_fingerprint.py` e le tre dipendenze native che il protocollo include nella misura.

| Installazione | Runtime SHA256 | File misurati |
| --- | --- | --- |
| Base integrata `010fb4a12284b849f28da57fc3ef9e0ea4084539` | `37f764f190399e4e1ce814528a948b1d164cad3d9f378d5850363a5c736e2aad` | 536 |
| Diario H2b, prima di ogni nuova cattura | `2b0a5b1a2693d60846174d8c99eb2f65fa01a7be5aa3ac9bc49248ce4a491462` | 536 |

Dopo il deposito, #421 è stata integrata con merge normale dalla base `e0e6c46727cc6caace40589841fd6cc545215620`. Il solo delta di prodotto è `vercel.json`, esterno ai 536 percorsi del fingerprint. La misura con il produttore originale conferma il manifest H2b completo e la conservazione di tutti i 1.409 blob nativi ispezionati; la ricevuta è `hosting-alignment-e0e6.json`.

Il manifest completo riproduce le misure precedenti della candidata. La differenza fra H37 e H2b è soltanto `static/js/diario.js`. Le nuove prove conservano la SHA del proprio produttore `51814019429f034dde54538a27ac2465396ad586` e l'identità del runtime prima e dopo l'esecuzione.

## Recupero del lavoro lasciato incompleto

La patch di review storica conteneva whitespace che il controllo di igiene rifiutava. I byte originali sono conservati in `review.patch.b64`; il loro SHA256 è `32f4d72957a9f2eb2bf2bbc20ce09c00d189c4b37e0ee393d1df7e2be9943ef7`. La rappresentazione è reversibile. Anche il manifest precedente è conservato integralmente. Il contenuto della patch e le prove precedenti non sono stati riscritti per cambiare un esito.

Il primo nuovo tentativo di workflow non aveva ricevuto i file delle richieste a causa di una directory remota mancante. I due collector hanno rifiutato l'input assente; il produttore di preview non ancora avviato è stato cancellato. La ricevuta e il log esatto sono conservati in `resumption-first-attempt/`. La correzione è in un commit successivo.

L'audit del deposito ha poi rilevato che la regola storica `*.log` lasciava fuori dal Git index quindici log presenti negli ZIP e nelle ricevute. I quindici file originali sono stati reinseriti byte per byte, senza cambiare alcun pin. Il nuovo depositor verifica adesso anche l'insieme completo dei percorsi e l'identità dei blob in Git. Il confronto indipendente degli originali comprende tutti i 1.639 file: digest della mappa `8b657a0fbada7d699512841bc1bbad8de0515f7184f8c1e218f72dff7c6f7f84`.

## Osservazioni nuove del runtime H2b

[Workflow delle catture](https://github.com/AndreaMarro/ardesia/actions/runs/48713463112).

| Protocollo | Casi reali osservati | Esito del produttore |
| --- | ---: | --- |
| Banchi meccanica e fluidi 035 | 10 | Completato |
| Banchi campi e ottica 036 | 22 | Completato |
| Cinematica 039 | 66 | Completato |
| Moto accelerato 040 | 52 | Completato |
| Forze e lavoro 048 | 68 | Completato |
| Energia e quantità di moto 049 | 104 | Completato |
| Orologio dell'urto 049 | 24 | Completato |
| Revisioni delle esperienze | 58 | Completato |
| Pressione e idrostatica 047 | 228 | Completato |
| Layout raggruppato | 352 | Completato |
| Visibilità della normale | 128 | Completato |

I nove protocolli principali hanno prodotto 632 casi; le due matrici di layout ne aggiungono 480. Il layout raggruppato ha controllato 1.245 stati geometrici e 176 proiezioni native. La matrice della normale comprende 32 configurazioni native e 64 glifi di forza. Il produttore originale `release_physics` ha inoltre verificato 20 gruppi, 129 attività e 2.004 stati di controllo.

Le quindici trasformazioni dei protocolli sono state invertite e confrontate byte per byte con le sorgenti originali: cambiano il target di runtime esplicito e la fixture sintetica di accesso dichiarata. Matrici, timeout, asserzioni e oracoli restano quelli originali. Il packaging di helper e adapter conserva gli originali in base64 e verifica che la sola differenza dei file eseguibili sia un LF finale.

## Oracoli, epoche e test

I dieci moduli nuovi sono separati dai moduli H37 e dai moduli storici. `epoch-module-diff.json` elenca le coppie di file, gli hash e le funzioni interessate. I corpi delle funzioni di fisica e dei comparatori numerici restano identici nell'albero sintattico; cambiano i riferimenti alle nuove osservazioni e la provenienza del report.

Per 047, il verificatore numerico originale viene eseguito sui dati installati e confronta 140 stati. Nel sorgente del census geometrico viene sostituito soltanto il letterale del metadato di epoch da f7 a H2b. Il Git blob originale del census è `95453f279168333a4593efb3316670a1913cfb93`; il controllo delle proiezioni conserva il sorgente originale `f7132f2df5d56c4b5dedb586e5eb02870b1165b4`. Le nuove uscite del census e delle 94 proiezioni vengono prodotte realmente.

Il vecchio test `CurrentEpoch20261211` esegue le stesse asserzioni sulla vera installazione H37 ricostruita da `010fb4a`. L'adattatore congela il registry, il ledger e i nove report corrispondenti, verifica tutti i 536 file e ripristina lo scope alla fine della classe. I test della release attuale e la nuova classe `DiaryEpoch20261211` continuano a leggere H2b.

Le nuove controprove rifiutano un runtime diverso, report mancanti o alterati e sorgenti numeriche modificate. I report vengono ricalcolati e confrontati integralmente con i dati salvati; gli ID devono corrispondere esattamente agli ID registrati. Le sei chiusure esistenti vengono rinnovate soltanto dopo un report positivo del singolo ID, conservando il precedente ledger H37 e tutti i campi della withdrawal originale.

## Limiti della review visiva

Sono state lette realmente dieci immagini H2b: sei da un revisore separato e quattro dal writer. Le ricevute indicano file, hash, ambito e limiti. Restano visibili quattro limiti circoscritti: la parola «intervallo» spezzata a 320 px; il bordo di focus che tocca la prima riga della legenda; il testo di L008-01 vicino al primo estremo del percorso; le etichette molto piccole nel diagramma a tre pannelli di L002-04. Questi limiti sono conservati nel dossier.

Le osservazioni browser, gli esiti dei comparatori e le approvazioni hanno campi separati. La review statica dei dieci screenshot mantiene `scientificApproval=false`, `humanApproval=NOT_RUN` e `publicationAction=NONE`. Non attribuisce un nuovo controllo umano a tutto il corpus, alle animazioni o alle inquadrature non mostrate.

## Stato delle verifiche finali

Il [preflight nativo 48716182493](https://github.com/AndreaMarro/ardesia/actions/runs/48716182493), sulla SHA `12fa0ac7bd712c1facbf9effd2d5916bb29cd201`, ha eseguito 92 test con esito positivo. Comprende i sei test storici H37 e i sei nuovi test H2b. Ha inoltre generato nove report scientifici positivi, sei chiusure sugli ID esatti e 219 integrazioni disposable; nella prova combinata restano 991 versioni pubblicate, con hash invariati e nessuna nuova pubblicazione. Il completamento esteso era escluso esplicitamente da quella richiesta e risulta `SKIPPED`.

La preview privata H2b del produttore `51814019429f034dde54538a27ac2465396ad586` contiene 219 report e 219 marker terminali, per 9.987 casi e 1.270 PNG. Il run completo delle catture è terminato con `success`. L'ispezione indipendente verifica ogni report, il marker corrispondente e l'uguaglianza di tutti i 536 file runtime prima e dopo l'esecuzione. Il completamento successivo ha fatto accettare questi input ai validatori nativi e al runner globale sul nuovo registry: 219 riusi, zero nuovi rendering e zero fallimenti.

Il [collaudo Officina 48717494820](https://github.com/AndreaMarro/ardesia/actions/runs/48717494820) è positivo sulla candidata `f47a75a80f52707ee6a19e73b2e73d0d2e425522`, merge di test `1b4896da1e6941dd81c0e56ebcc0b7cdcbae4276`. Tutti i 13 job risultano `success`: collaudo generale e dodici combinazioni C1–C6 con Chromium/WebKit. Il diario ha cinque configurazioni, 15 scansioni axe senza violazioni e 19 screenshot; quattro immagini sono state lette realmente nella nuova review statica. I dodici casi ripetuti dalla fixture desktop non vengono sommati ai 26 casi della suite storica come evidenza indipendente. La ricevuta distingue i 532 file comuni del pacchetto confrontati con H2b dai quattro file del protocollo non distribuiti.

Il nuovo applicatore del deposito è esterno all'artefatto e, prima di qualsiasi scrittura, richiede la SHA del produttore, i digest dello ZIP e dell'ispezione, un insieme esplicito di soli dati editoriali e il confronto degli archivi H37 con Git. La review distinta ha trovato e fatto correggere tre difetti: riferimento del ledger non verificato prima della normalizzazione, possibili collisioni dei nomi di log annidati e antenati symlink non rifiutati. Dieci controprove mirate hanno verificato i nuovi rifiuti e i casi positivi. Lo strumento precedente non è stato applicato; i suoi byte sono conservati e verificati contro l'hash registrato dal revisore. Questa correzione del deposito è separata dai byte del producer nativo.

Il [completamento nativo 48717483014](https://github.com/AndreaMarro/ardesia/actions/runs/48717483014) è terminato con `success` sulla SHA `f47a75a80f52707ee6a19e73b2e73d0d2e425522`.

| Verifica nativa | Risultato osservato |
| --- | --- |
| Suite corpus completa | 952 test PASS, 633,22 secondi |
| Controprove del riuso browser | 36 PASS, zero fallimenti |
| Runner globale delle preview | 219 riusate, zero render, zero fallimenti |
| Checkpoint fresco e incrementale | Byte identici; 4.606 quesiti, 385 attività, 3.312 draft revisionati, 246 attività revisionate |
| CLI dei lotti | 206 lotti di quesiti, 9.936 casi browser, nessuna nuova pubblicazione |
| Integrazione e coesistenza | 219 pacchetti; 991 versioni pubblicate e hash invariati |
| Pacchetto riproducibile e boundary | PASS; zero sorgenti DRAFT e zero figure DRAFT nel pacchetto |

I 206 lotti del CLI sono distinti dai 219 pacchetti del runner globale, che comprendono anche i pacchetti di revisione delle attività. I 9.987 casi della preview non vengono sostituiti dai 9.936 casi del solo CLI dei quesiti.

L'artefatto nativo contiene 1.409 file generati, per 70.115.253 byte, oltre alle due ricevute e ai dieci log. Ogni file è stato verificato contro il manifest; il confronto del deposito include 451 file storici H37, tutti byte identici a `010fb4a`. Nel manifest reale il riferimento del ledger è esatto e i dieci log hanno nomi piatti distinti. I target del worktree e tutti gli antenati sono stati verificati privi di symlink prima delle scritture.

Le ricevute `epoch-native-completion-inspection.json` ed `epoch-native-deposit.json` separano il risultato del producer, i dati selezionati e la verifica dei blob effettivi nell'index. I log nativi sono conservati in forma base64 reversibile. Il pacchetto di quella run appartiene alla candidata locale con dati generati: i gate ordinari dell'albero Git depositato e la successiva integrazione sono controlli separati, rintracciabili sulla SHA esatta nei [check della PR #416](https://github.com/AndreaMarro/ardesia/pull/416/checks). Nessun esito della run f47a75a80 viene attribuito automaticamente a una SHA successiva.

## Consegna separata sul copy del dominio

La nuova osservazione del diario rende visibile una differenza da non confondere con il perimetro di #416. Le etichette della storia ora descrivono aiuti registrati, date valide e informazioni ignote. La raccomandazione del dominio, invariata da `010fb4a`, contiene ancora «Hai già risposto da solo su una famiglia diversa» quando `transferAt` è presente e il richiamo non è ancora dovuto. Il ramo del prerequisito con errori ripetuti usa ancora «errori autonomi».

Il controesempio è esplicito e ipotetico: una persona potrebbe ricevere un aiuto esterno e poi rispondere correttamente a una famiglia diversa senza aprire gli aiuti dell'applicazione. Il registro conserva `aided=false` e un `transferAt`, ma non conosce quel contesto esterno. Il fatto osservato consente di dire «senza aiuti registrati», senza attribuire autonomia. Analogamente, più errori senza aiuti registrati non dimostrano autonomia nei tentativi.

È stata preparata una consegna separata con due modifiche di copy e i relativi test di contratto, da trattare dopo la chiusura di #416. Nella prova isolata, i tre contratti originali passano sulla base; le due nuove attese di copy falliscono sulla base e passano con il delta. Le regole decisionali restano identiche. Non è stato adottato nel runtime H2b qui osservato. **L'adattività complessiva non è dichiarata approvata.** Le ricevute restano distinte da approvazione umana e pubblicazione.
