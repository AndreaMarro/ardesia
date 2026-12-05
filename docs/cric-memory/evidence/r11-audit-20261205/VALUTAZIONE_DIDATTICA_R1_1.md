# CRIC R1.1 — Valutazione delle quattro domande didattiche

**Revisione esaminata:** `8bee65dd82c0e6921ccaf4a10f791f04967d4e25`, collegata alla PR #386. Questo giudizio riguarda quella revisione precisa, non eventuali modifiche successive.

**Aggiornamento:** 5 dicembre 2026, dopo la restituzione del controllo del browser e il completamento della prova visiva e interattiva.

**Oggetto:** il percorso sul galleggiamento, nelle strutture A «Racconto continuo» e B «Spiegazione affiancata».

**Esito:** la spiegazione principale è corretta e sostanzialmente completa. A è la base consigliata per proseguire il percorso esemplare. La prova sullo schermo conferma difetti nella sincronizzazione di B, nella promessa del controllo finale e nel colore del feedback alla ripresa. Il quaderno conserva la traccia osservata, con un limite nello stato del confronto delle forze. R1.1 non è ancora il riferimento qualitativo da generalizzare. Non è dimostrato che uno studente impari autonomamente.

## Ambito e limiti della verifica

Ho esaminato il pacchetto `CRIC_R1_1_OFFLINE.zip` fornito nella conversazione, SHA-256 `2e402ef15b7fd8ca6f26122320a5798bccf781e33e549aa60794254443c989ac`. Gli otto asset corrispondono al manifesto; le identità Git della lezione, dello script e degli stili corrispondono anche ai file recuperati dalla revisione indicata. La preparazione offline ha verificato il contenuto e riprodotto il manoscritto in otto sezioni e 27 blocchi matematici. Il server della copia sintetica è stato avviato.

Sono stati letti il testo completo, le formule, le funzioni che compongono le due strutture, i feedback, il salvataggio e la ripresa. Due riletture indipendenti hanno separato correttezza e spiegazione dalla logica dell'interfaccia. I casi numerici sono stati ricontrollati anche con aritmetica esatta.

**La nuova prova visiva è stata completata dopo la restituzione del controllo del browser.** Ho utilizzato la copia offline con dati sintetici, in Chrome desktop, e confrontato A, B, l'esempio originale C2-E007 e il caso riaperto nel Core. Ho percorso ingresso, previsione, forze, calcolo, variazione della densità, risposta, errore, indizi, soluzione, salvataggio e ripresa dopo ricarica. Ho inoltre esaminato ingresso, formule e modulo nella colonna di prova da 320 px CSS: questa prova non emula un telefono, Safari, il tocco o la tastiera mobile.

Le schermate nuove sono distinte dalle ricevute precedenti incluse nello ZIP. Una cattura transitoria è stata esclusa dal fascicolo; le immagini usate sono state aperte e controllate. Una rilettura indipendente ha confermato i quattro rilievi visivi principali. **Nessun partecipante umano è stato osservato:** si tratta di una revisione esperta e di una prova funzionale sintetica, non di una misura dell'apprendimento.

Nessun file del prodotto è stato modificato. È stato predisposto soltanto l'avvio locale della copia fornita; i salvataggi riguardano il database sintetico. Questo documento non costituisce accettazione editoriale, autorizzazione alla generalizzazione o al rilascio.

## Decisione sulle quattro domande

| Domanda | Giudizio sostenibile oggi | Limite |
| --- | --- | --- |
| Comprensibile senza tutor? | Il percorso A offre una spiegazione continua, motivata e molto più estesa dell'esempio originale. | L'autonomia di uno studente nuovo non è stata osservata; restano lessico e ordine degli approfondimenti da rifinire. |
| Passaggi matematici motivati? | Sostanzialmente sì nel filo principale: grandezze, volumi, equilibrio, cancellazione di g, unità e sottrazione sono spiegati. | Gli approfondimenti anticipano alcuni simboli; in B la figura può descrivere un altro caso. |
| Interazioni utili? | Confronto delle forze e variazione di una sola densità sono pertinenti e funzionano nei casi provati. | Il controllo finale riceve un numero e attribuisce un procedimento; la previsione non torna esplicitamente vicino al risultato. |
| Esperienza più naturale e ordinata? | A è visivamente più lineare del lettore originale; la colonna da 320 px conserva i contenuti controllati. | B ha incoerenze confermate; il rientro nel Core resta denso. Non esiste una preferenza misurata degli studenti. |

## 1. La spiegazione è comprensibile senza tutor?

**Giudizio editoriale: la struttura del ragionamento è buona; l'autonomia di uno studente resta da osservare.**

La lezione individua prima la domanda, distingue volume totale, immerso ed emerso, spiega la densità attraverso masse di volumi uguali, introduce l'acqua esclusa e ricava l'equilibrio prima di calcolare. Esplicita che la spinta sostiene il peso di tutto il blocco, compresa la parte emersa. Questo è un miglioramento sostanziale rispetto al contenuto originale C2-E007, che concentrava la soluzione in una figura, due testi brevi, due formule e una conclusione.

La cavità che resterebbe togliendo il blocco fornisce un'immagine utile del liquido spostato. La distinzione fra «fermarsi in un istante» ed «essere in equilibrio» evita una scorciatoia fisica scorretta. La sezione sugli errori chiarisce tre confusioni pertinenti, senza affermare che un numero sbagliato dimostri da solo quale ragionamento sia stato seguito.

Restano tre termini da spiegare nel punto d'uso:

- **Omogeneo:** fatto dello stesso materiale, con la stessa densità in ogni parte.
- **Modulo di una forza:** la sua intensità, indipendentemente dal verso.
- **Sezione costante:** nel blocco disegnato, fette orizzontali della stessa altezza hanno lo stesso volume.

Non occorrono un nuovo glossario o una pagina di prerequisiti. Bastano brevi chiarimenti nel testo.

Gli approfondimenti sulla pressione e sul corpo trattenuto sott'acqua compaiono prima del calcolo principale, ma utilizzano simboli e unità non ancora spiegati in quel punto. Chi li apre in ordine incontra una difficoltà maggiore prima di ricevere le definizioni. Conviene collocarli dopo la derivazione oppure definire localmente i simboli indispensabili, rendendo chiaro che non servono per risolvere il primo problema.

## 2. Ogni passaggio matematico è sufficientemente motivato?

**Giudizio: sì nella derivazione centrale; la successione degli approfondimenti va rifinita.**

La lezione giustifica perché si usa il volume totale nel peso e il volume immerso nella spinta. Definisce i pedici, esplicita la cancellazione di g come divisione di entrambi i membri per una quantità non nulla e spiega perché ciò non elimina la gravità dal fenomeno. Motiva l'uso dei cm³ nel prodotto con il rapporto fra due densità espresse nella stessa unità. Distingue poi il risultato intermedio dalla risposta richiesta.

Il passaggio dagli otto decimi di 450 a 360 è svolto anche senza calcolatrice: 450 diviso 10 dà 45; otto volte 45 dà 360. Il controllo finale collega percentuale, volume e figura.

| Caso | Volume immerso | Volume emerso | Significato |
| --- | ---: | ---: | --- |
| 450 cm³, blocco 800 kg/m³, acqua 1000 kg/m³ | 360 cm³ | 90 cm³ | 80% immerso, 20% emerso |
| 450 cm³, blocco 900 kg/m³, acqua 1000 kg/m³ | 405 cm³ | 45 cm³ | Più massa a volume uguale; maggiore immersione |
| 500 cm³, blocco 900 kg/m³, acqua 1000 kg/m³ | 450 cm³ | 50 cm³ | Stessa frazione del caso precedente, diverso volume |
| 1000 cm³, blocco 900 kg/m³, acqua 1000 kg/m³ | 900 cm³ | 100 cm³ | Raddoppia il volume emerso, non la percentuale |
| Blocco iniziale nell'olio ipotizzato a 900 kg/m³ | 400 cm³ | 50 cm³ | Stesso peso e stessa spinta; più volume di liquido escluso |

Anche il caso del corpo da 0,12 kg e 200 cm³ completamente immerso è corretto: con g = 10 m/s², spinta 2 N, peso 1,2 N, forza esterna necessaria 0,8 N verso il basso.

Le condizioni di validità sono dichiarate: galleggiamento libero, liquido omogeneo, nessun contatto con fondo o pareti nel problema pertinente, confronto statico delle forze. La proporzione fra altezze e volumi è limitata al prisma di sezione costante. Il testo chiarisce anche che una frazione richiesta superiore a uno segnala l'impossibilità del galleggiamento libero in superficie, anziché autorizzare a disegnare più del 100% del corpo immerso.

Il limite didattico principale non è l'assenza di altri passaggi algebrici: è verificare che lo studente sappia scegliere e motivare quelli presenti.

## 3. Le interazioni aiutano o distraggono?

**Giudizio: i due confronti principali sono pertinenti e sono stati utilizzati; il controllo finale promette più di ciò che osserva.**

Il confronto fra metà, quattro quinti e tutto immerso serve a separare il peso invariato dalla spinta che cambia. Le schermate 07 e 08 mostrano spinta rispettivamente minore e maggiore del peso, con la stessa freccia del peso; il testo dichiara che si tratta di confronti statici. Il cursore della densità tiene fissi acqua e volume: a 900 kg/m³ ho osservato 405 cm³ immersi e 45 emersi; a 850 kg/m³, selezionato anche da tastiera, 382,5 e 67,5 cm³. La distinzione fra il valore esplorato e il calcolo fisso a 900 è esplicita. Indizi e soluzione sono facoltativi. Non emerge la necessità di aggiungere altri strumenti.

### Rilievo prioritario: viene verificato il numero, non il ragionamento

La consegna propone di spiegare una frase, ma il modulo presenta soltanto un campo numerico. Il pulsante dice **«Controlla il ragionamento»**. Ho inserito 50 senza scrivere una spiegazione né aprire indizi o soluzione: il feedback **«Hai trovato il 10% di 500 cm³»** attribuisce una procedura che non è stata osservata (schermata 12). Il codice conferma che viene controllata la vicinanza del numero a 50. Non ne segue che una risposta reale sarebbe copiata o indovinata: semplicemente, il sistema non può distinguerlo.

Modifica proposta:

- Pulsante: **«Controlla il risultato»**.
- Risposta esatta: **«50 cm³ è il risultato corretto. Per controllare anche il ragionamento, spiega perché emerge il 10% e perché il restante 90% è immerso.»**
- Invito contestuale: **«Scrivi il perché nel tuo appunto, qui sotto.»** Utilizzare il campo già presente, senza introdurre un correttore automatico del testo.

Una risposta esatta può derivare da comprensione, imitazione, memoria, aiuto o caso. Il messaggio deve dichiarare soltanto ciò che è verificato.

### Le previsioni devono ritornare nel ragionamento

La previsione viene conservata, ma qualunque scelta riceve lo stesso invito a proseguire. Manca un confronto esplicito vicino al risultato.

Richiamo proposto:

> «Avevi previsto … Ora il disegno mostra otto decimi immersi. Quale passaggio conferma la tua idea o ti fa cambiarla?»

Questo richiama l'errore iniziale senza trasformare la previsione in voto e senza aggiungere una nuova schermata.

### L'esercizio finale non dimostra ancora autonomia

Passare da 450 a 500 cm³, mantenendo densità 900/1000, è una buona esercitazione immediata, ma molto vicina all'esempio appena svolto. La scelta multipla sul raddoppio del volume offre già la percentuale nell'opzione corretta. Nessuna delle due prove, da sola, distingue bene comprensione e imitazione.

Il caso del cambio di liquido è già presente e può essere usato prima di mostrare la sua soluzione: «Lo stesso blocco passa in un liquido meno denso, nel quale continua a galleggiare. La spinta cambia? Il volume immerso cambia? Perché?». Non serve aumentare il corpus.

## 4. L'esperienza è più naturale, ordinata e intuitiva?

**Giudizio dopo il confronto sullo schermo: A è la candidata più coerente per il primo accesso; B richiede una correzione della relazione fra testo e figura. Questa è una preferenza progettuale motivata, non il risultato di un test con studenti.**

A presenta una sequenza continua: domanda, densità, equilibrio, calcolo, variazione, errori, prova, appunto. Cinque approfondimenti sono chiusi inizialmente. Nel testo HTML delle sezioni, escludendo le formule codificate negli attributi, sono presenti circa 1685 parole nel percorso essenziale e 894 negli approfondimenti. Questa separazione conserva il dettaglio senza imporlo tutto alla prima lettura; non misura il tempo necessario né prova l'apprendimento.

### B anticipa ciò che il testo deve ancora ricavare

`updateCompanion()` seleziona il disegno in base all'intera sezione. All'inizio di «equilibrio» seleziona già le forze; all'inizio di «calcolo» seleziona già risultato e misure 80/20, 360/90. La correzione R1.1 che ritarda la figura nel testo continuo non viene quindi applicata allo stesso modo al pannello laterale. Gli stili nascondono in B le figure inserite nel flusso e, sui desktop, quelle interne agli esperimenti.

Il comportamento è stato confermato sullo schermo. All'inizio delle forze il pannello indica già quattro quinti e l'equilibrio (03); all'inizio della derivazione compaiono già 80/20%, 360/90 cm³ mentre il testo sta definendo le grandezze (04). In A, all'inizio della derivazione, il pannello non c'è e la figura del risultato compare dopo il calcolo (09 e testo completo). L'anticipo è un fatto osservato; il suo effetto sull'apprendimento non è stato misurato.

La correzione deve mantenere il disegno vicino al passaggio pertinente: sincronizzarlo con un passaggio significativo, oppure lasciare la figura nel testo e mostrare il pannello soltanto quando il risultato è già stato costruito. Non è necessario creare un sistema di navigazione a schermate.

### B accompagna l'approfondimento con la figura di un caso diverso

Il pannello non segue l'apertura degli approfondimenti. Nella schermata 05 il testo tratta un corpo da 0,12 kg e 200 cm³ **tutto immerso**, con **spinta 2 N**, **peso 1,2 N** e forza aggiuntiva verso il basso. Accanto resta un blocco parzialmente emerso, con la scritta **«Spinta uguale al peso»** e il riferimento ai quattro quinti. I calcoli del testo sono corretti; la figura contemporanea rappresenta un altro caso e un'altra relazione fra le forze. È il rilievo più serio per la coerenza didattica di B. Il pannello va reso pertinente, esplicitamente separato oppure temporaneamente assente. Gli altri approfondimenti restano da ricontrollare dopo la correzione: non sono dichiarati tutti visivamente riprodotti.

Sotto 720 px, B nasconde pannello e indice e ripristina le figure nel testo: le due alternative strutturali si confrontano quindi soprattutto sugli schermi larghi. Non va presentato come un confronto già convalidato fra due esperienze mobili diverse.

### Il rientro nel prodotto completo conserva i dati ma ripropone la complessità

Il caso aperto nel Core contiene la nota, la previsione iniziale e i tre tentativi 50 → 450 → 50, con l'indicazione degli aiuti e della soluzione. La densità è 850 kg/m³ e il volume 450 cm³; le misure sono 382,5 cm³ immersi e 67,5 emersi. Questo è un riscontro positivo dell'interoperabilità della traccia osservata (18).

La stessa schermata presenta però un lungo paragrafo di riepilogo, più comandi, una tavola, un pannello guida, parametri e confronti. Il percorso A è più ordinato, ma non ha ancora semplificato tutte le superfici della piattaforma. Questo limite non richiede una riscrittura del Core: richiede, nella fase successiva all'accettazione del percorso, una presentazione coerente del rientro e della traccia.

## Ripresa: difetti confermati e verifiche ancora aperte

1. **Colore del feedback alla ripresa: confermato.** Ho salvato 50, inserito 450 senza salvarlo, riaperto la traccia corretta e confermato la sostituzione. Il testo dice «Ultimo tentativo conservato: 50 cm³, corretto» dentro il riquadro rosa con bordo rosso (14–15). `resume()` ripristina il testo ma non la classe `.error`. Va derivato anche lo stato visivo dal tentativo ricaricato. Il dato corretto è presente: non è una perdita del tentativo.
2. **Posizione nel confronto delle forze: non conservata.** Dopo la ricarica, la scelta «Tutto immerso» torna a quattro quinti. `forceFraction` non viene salvato o ripristinato; il suo cambiamento non segnala modifiche da conservare. È uno stato transitorio dell'esplorazione, distinto dai parametri del caso nel Core. Occorre decidere se conservarlo oppure restringere la promessa di ripresa ai dati effettivamente conservati. Non dichiarare «tutto lo stato è ripristinato».
3. **Annuncio delle variazioni delle forze: ancora da verificare.** Il codice aggiorna descrizione e canvas, ma non una regione di annuncio dedicata all'esito. Serve una prova con tecnologia assistiva; non è una dichiarazione di non conformità già provata.
4. **Ingresso nella copia di prova: osservato, comprensibilità non misurata.** Prima dell'apertura del quaderno sintetico «Cominciamo» porta al secondo passaggio di accesso; poi si apre il percorso. La necessità di due azioni è visibile, ma non è stata osservata una persona che si blocca. Qualunque semplificazione deve conservare il controllo dei diritti.

Sono presenti basi utili da preservare: etichette dei campi, focus visibile, MathML, descrizioni delle figure, avviso prima di sostituire modifiche non salvate, salvataggio esplicito e dati conservati tramite il Core. Ho verificato la conferma prima della sostituzione e la riapertura di nota, densità, volume, previsioni, ultima risposta, aiuti e confronto finale dopo ricarica. Ho letto l'intera sequenza dei tentativi nel caso nativo. Questi riscontri non certificano da soli ogni condizione di interoperabilità, la validità dei diritti in tutti gli scenari o l'accessibilità complessiva.

## Intervento raccomandato, circoscritto alla stessa lezione

1. **Correggere la discordanza di B.** Aprendo il corpo tutto immerso, nessun pannello deve affermare S = P per quel corpo. Durante la derivazione, numeri e figura devono comparire nel momento pertinente. Se si mantiene solo A come candidata, dichiarare B sospesa e non corretta.
2. **Allineare controllo numerico, messaggio e spiegazione.** Usare «Controlla il risultato» e un invito a motivarlo nell'appunto esistente. Nessuna attribuzione automatica del procedimento e nessun nuovo correttore opaco.
3. **Correggere la ripresa visiva.** Ripetere la sequenza 50 salvato → 450 non salvato → riapertura di 50: testo e stile devono concordare. Esplicitare o colmare il limite del confronto delle forze.
4. **Rifinire la lezione A.** Definire il lessico nel punto d'uso, riordinare gli approfondimenti e richiamare la previsione vicino alla conclusione. Usare il cambio di liquido già presente per chiedere una spiegazione prima di mostrarla.
5. **Consegnare la stessa lezione corretta in preview.** Ripetere solo i percorsi modificati, il salvataggio e la ripresa pertinenti; mostrare ad Andrea il risultato utilizzabile e le prove. La verifica con persone rimane separata dai test automatici.

Non aggiungere capitoli, strumenti o nuove famiglie di esercizi per chiudere questi rilievi. Mantenere Core, contenuti canonici, diritti, ricevute e interoperabilità.

## Prova didattica breve da effettuare, non ancora eseguita

La lettura editoriale non sostituisce una persona che prova a capire. Una prima osservazione può usare cinque compiti, senza spiegazioni del tutor durante il tentativo:

| Compito | Che cosa osservare | Che cosa non basta |
| --- | --- | --- |
| Trovare la domanda e iniziare | Lo studente capisce che si cerca la parte emersa e sa dove cominciare | Cliccare il pulsante indicato dal tutor |
| Spiegare 360 e 90 | Distingue risultato intermedio e risposta; motiva la sottrazione | Ripetere i due numeri |
| Prevedere l'effetto di una densità maggiore | Collega massa, peso, acqua spostata e immersione | Muovere il cursore senza spiegare la relazione |
| Passare a un liquido meno denso, restando a galla | Riconosce spinta uguale al medesimo peso e volume spostato maggiore | Applicare una formula senza identificare quale densità cambia |
| Salvare e ritrovare il proprio appunto | Riapre il lavoro e riconosce errore, correzione e parametri | Ritrovare una schermata qualsiasi del quaderno |

Registrare esitazioni, richieste d'aiuto, spiegazioni effettive e punti di abbandono. Non sintetizzare il risultato in un punteggio di «qualità complessiva» e non trasformare una prova esplorativa in una misura statistica di apprendimento.

## Registro della prova visiva

Le schermate appartengono alla stessa copia R1.1, con soli dati sintetici. L'ordine segue il confronto e i gesti effettuati; 06 è esclusa perché acquisita durante un cambio di disposizione. Nessuna immagine è un mockup.

| Schermate | Passaggio | Osservazione |
| --- | --- | --- |
| 01–02 | Ingresso A, domanda | Sequenza leggibile; previsione prima del calcolo. |
| 03–04 | B, forze e inizio del calcolo | Quattro quinti e risultato numerico anticipati. |
| 05 | B, approfondimento | Testo su corpo completamente immerso affiancato a figura del caso principale. |
| 07–08 | A, confronto forze | Peso invariato, spinta minore o maggiore; confronto dichiarato statico. |
| 09 | A, inizio del calcolo | Definizioni e derivazione senza pannello del risultato. |
| 10–11 | Densità 900 e 850 | Figura, frazioni e volumi coerenti; uso da tastiera osservato a 850. |
| 12 | 50 come primo tentativo | Numero accettato; procedimento attribuito senza raccoglierlo. |
| 13–15 | Salvataggio, errore, riapertura | Dato corretto ripreso; colore dell'errore precedente rimasto. |
| 16 | Indizi e soluzione | Aiuti progressivi, con distinzione del tentativo assistito. |
| 17–18 | Ricarica e Core | Tracce ritrovate; sequenza 50 → 450 → 50 leggibile nel caso nativo. |
| 19–21 | Colonna 320 px CSS | Ingresso, formula e risposta leggibili nei punti osservati; nessuna emulazione mobile. |
| 22–23 | C2-E007 originale | Molti accessi laterali; derivazione concentrata in due formule. |

## Disposizione

**R1.1 contiene un miglioramento editoriale concreto. La spiegazione centrale e la struttura A meritano di essere conservate. La revisione didattica resta aperta, con correzioni circoscritte prima della generalizzazione.**

Il giudizio sulla correttezza del testo è positivo; quello sulla comprensione autonoma non è ancora disponibile. A è una preferenza progettuale motivata e supportata dal confronto sullo schermo, non la vincitrice di un test con studenti. La prova visiva autorizzata è conclusa; i difetti individuati non sono ancora corretti nel pacchetto valutato. L'accettazione finale del prodotto rimane di Andrea.

## Fonti esaminate

- [PR #386 di riferimento](https://github.com/AndreaMarro/ardesia/pull/386).
- [Testo, formule, consegne e feedback di R1.1](https://github.com/AndreaMarro/ardesia/blob/8bee65dd82c0e6921ccaf4a10f791f04967d4e25/officina-di-fisica/preview/revisione/lesson.json).
- [Composizione delle strutture e logica delle interazioni](https://github.com/AndreaMarro/ardesia/blob/8bee65dd82c0e6921ccaf4a10f791f04967d4e25/officina-di-fisica/preview/revisione/app.js).
- [Stili e comportamento delle due strutture alle diverse larghezze](https://github.com/AndreaMarro/ardesia/blob/8bee65dd82c0e6921ccaf4a10f791f04967d4e25/officina-di-fisica/preview/revisione/styles.css).
- [Adapter del quaderno e del modello nativo](https://github.com/AndreaMarro/ardesia/blob/8bee65dd82c0e6921ccaf4a10f791f04967d4e25/officina-di-fisica/preview/revisione/core-adapter.js).
- Pacchetto offline e ricevute forniti dall'utente; C2-E007 letto in `content/C2.json` del Core incluso.
