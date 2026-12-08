# Product Design — QA della preview didattica CRIC

**Data:** 4 dicembre 2026. **Ambito:** un percorso sul galleggiamento, nelle alternative funzionanti A e B, confrontato con il lettore canonico. **Accettazione di Andrea:** aperta.

## Findings

### [P2] Stato del cursore e caso della derivazione non sufficientemente distinti

**Posizione:** sezione «Cambia la densità», immagine [64](docs/evidence/revisione-didattica-20261204/schermi-preview/64-affiancata-banco.jpg).

**Evidenza:** il controllo, il disegno e le misure mostrano **850 kg/m³, 85% immerso, 382,5 cm³ immersi e 67,5 cm³ emersi**. Subito dopo, il testo inizia la derivazione del caso **900/1000** senza un titolo che separi i due casi. Non è un errore del modello: i valori mostrati a 850 sono corretti. È un’incoerenza apparente fra stato interattivo e spiegazione, particolarmente rilevante per chi sta imparando a collegare simboli e figura.

**Impatto:** lo studente può interpretare la formula a 900 come descrizione del disegno che in quel momento rappresenta 850.

**Correzione applicata al contenuto:** aggiunti il titolo «Il calcolo del caso a 900 kg/m³» e un paragrafo che fissa esplicitamente il caso della derivazione, indica «Confronta con 900» per allineare il disegno e distingue l’esplorazione di altri valori. Anche «Adesso sono immerse...» è diventato «Nel caso a 900 kg/m³...». Il ragionamento sulla massa confronta esplicitamente 800 e 900.

**Disposizione corrente: chiuso.** La nuova cattura [66](docs/evidence/revisione-didattica-20261204/schermi-preview/66-caso-900-distinto.jpg) è stata aperta insieme a 64 e al riferimento canonico 58. Conserva lo stato a 850, con 382,5/67,5 cm³ e 85/15%, e rende visibili prima della formula il nuovo titolo e il paragrafo che fissa esplicitamente il caso a 900. Non restano P0/P1/P2 individuati nelle immagini esaminate.

## Bersaglio del confronto

Il riferimento visivo è il prodotto effettivo, non un mockup: [58-attuale-confronto.jpg](docs/evidence/revisione-didattica-20261204/schermi-preview/58-attuale-confronto.jpg), lettore di C2-E007 al canone `77ce411d`.

Il bersaglio richiesto dall’utente è una revisione radicale: ridurre navigazione e terminologia iniziali, integrare disegni e strumenti nel ragionamento, rendere espliciti i passaggi. Pertanto la diversa architettura delle proposte è **intenzionale**. Questa QA non pretende corrispondenza pixel per pixel con l’interfaccia che l’utente ha giudicato insoddisfacente.

Le immagini del canone e delle proposte sono state aperte **insieme nello stesso input di confronto**. Sono state poi confrontate insieme anche le coppie prima/dopo 55–57, 62–63 e 64–66. La review non è stata scritta dalla sola memoria o dal solo codice.

### Dimensioni, normalizzazione e stati

Tutti i JPEG esaminati hanno dimensioni effettive **1348 × 926 pixel**. Sono catture del browser cloud; il viewport dichiarato dall’operatore è circa 1348 × 928 CSS px. La densità del dispositivo non è stata rilevata indipendentemente da questo revisore. Non sono stati ridimensionati o ricostruiti gli screenshot per il confronto.

Le prove «320» e «390» sono **colonne CSS all’interno della stessa pagina desktop**, dichiarate come tali nell’interfaccia di prova. Non sono screenshot di un telefono, un’emulazione completa del viewport mobile o una prova Safari. Il bianco esterno alla colonna non è overflow del prodotto.

| Immagine | Stato effettivamente visibile | Uso nella QA |
| --- | --- | --- |
| [58](docs/evidence/revisione-didattica-20261204/schermi-preview/58-attuale-confronto.jpg) | Lettore canonico; inizio di C2-E007, indice del modulo, azioni degli strumenti e figura precedente | Fonte del confronto |
| [65](docs/evidence/revisione-didattica-20261204/schermi-preview/65-racconto-consegna.jpg) | A, ingresso del percorso e inizio del problema | Gerarchia, navigazione, tipografia e figura qualitativa |
| [57](docs/evidence/revisione-didattica-20261204/schermi-preview/57-affiancata-corretta.jpg) | B, sezione del calcolo, caso a 800 kg/m³ | Relazione testo–formula–figura e stato della colonna laterale |
| [53](docs/evidence/revisione-didattica-20261204/schermi-preview/53-revisione-forze-meta.jpg) | A, metà del corpo immerso, confronto statico delle forze | Frecce, significato fisico e vicinanza al testo |
| [54](docs/evidence/revisione-didattica-20261204/schermi-preview/54-revisione-900.jpg) | A, densità 900 kg/m³ | Geometria 90/10, valori 405/45 e controllo contestuale |
| [59](docs/evidence/revisione-didattica-20261204/schermi-preview/59-larghezza-390.jpg) | Ingresso A, colonna CSS da 390 px | Ritorni a capo e accesso all’azione iniziale |
| [60](docs/evidence/revisione-didattica-20261204/schermi-preview/60-formule-390.jpg) | Controllo mentale e approfondimento unità aperto, colonna 390 | Corpo del testo, numeri e apertura dell’approfondimento |
| [61](docs/evidence/revisione-didattica-20261204/schermi-preview/61-banco-320.jpg) | Banco a 900 kg/m³, colonna CSS da 320 px | Etichette, slider, pulsanti e valori in spazio stretto |
| [63](docs/evidence/revisione-didattica-20261204/schermi-preview/63-quaderno-stretto-corretto.jpg) | Dialogo del quaderno con tracce sintetiche, colonna 320 | Contenimento del dialogo e azioni di ripresa |
| [64](docs/evidence/revisione-didattica-20261204/schermi-preview/64-affiancata-banco.jpg) | B, cursore a 850 kg/m³ con focus da tastiera | Stato interattivo, focus visibile e P2 sopra descritto |
| [66](docs/evidence/revisione-didattica-20261204/schermi-preview/66-caso-900-distinto.jpg) | B, stesso caso interattivo a 850, con nuovo titolo e paragrafo del calcolo a 900 | Chiusura del P2 dopo ricattura |

Gli stati non sono tutti identici: 58 e 65 confrontano i rispettivi ingressi, mentre 57 esamina un tratto successivo. Non si ricavano da queste immagini tempi per iniziare, numero totale di azioni o una percentuale di miglioramento dell’usabilità.

## Confronto delle superfici obbligatorie

### Font e tipografia

La nuova proposta conserva la distinzione leggibile fra titoli e comandi senza grazie e prosa con grazie. Il logo e la firma del docente hanno continuità con il canone. La CSS dichiara gli asset locali Work Sans e Baskervville; dalle immagini non risultano caratteri mancanti o una sostituzione visiva incoerente. L’identificazione precisa del font caricato non viene dedotta dai soli pixel.

In 57 la gerarchia distingue titolo, spiegazione, simboli in grassetto e formule. Le uguaglianze sono distribuite in righe e i pedici rimangono riconoscibili. In 59 il titolo va a capo dentro la colonna, senza tagliare parole o coprire il pulsante. In 60 le unità e i controlli numerici sono leggibili nel contesto della prosa. In 61 le etichette più piccole sono secondarie rispetto ai valori e ai comandi; questo non dimostra comunque la leggibilità su uno schermo fisico piccolo.

### Spazi, impaginazione e ritmo

Nel canone, indice del modulo, marcatori di risorsa e azioni per gli strumenti precedono il ragionamento. In A, l’ingresso presenta un obiettivo, un disegno qualitativo e «Cominciamo»; il percorso è una colonna continua. In B, l’indice riguarda i passaggi dello stesso problema e la rappresentazione resta accanto al testo. Sono due organizzazioni intenzionalmente diverse, non due temi cromatici dello stesso lettore.

In 53 l’esperimento delle forze compare dopo i paragrafi che introducono P e S: il problema segnalato nella review statica, che lo collocava dopo tutta la spiegazione, è stato corretto. In 61 i pulsanti passano su righe diverse senza collisioni e la coppia di volumi rimane dentro la colonna. In 63 il dialogo si restringe correttamente e mantiene visibili «Chiudi» e «Riprendi da qui»; lo scorrimento verticale è esplicito.

### Colori e token visivi

Viola, inchiostro scuro e fondo chiaro mantengono continuità con il canone. Il colore dell’acqua e quello della parte emersa distinguono le porzioni del blocco, ma i valori sono ripetuti in etichette e testo: il significato non dipende soltanto dal colore. Il focus viola del cursore è visibile in 64; gli stati selezionati dei pulsanti hanno un fondo scuro o evidenziato.

Non si certifica il contrasto WCAG sulla base dei JPEG. Non emergono, nelle immagini esaminate, testo chiaro su fondo chiaro o informazioni cruciali riconoscibili soltanto dal colore.

### Immagini, asset e rappresentazioni scientifiche

Il marchio proviene dall’asset originale. Non risultano immagini mancanti, placeholder, emoji usate come icone o illustrazioni decorative sostitutive.

I canvas sono **diagrammi scientifici quantitativi richiesti dal compito**, alimentati dal modello nativo; non tentativi di imitare un’illustrazione o una fotografia con forme CSS. In 57 la rappresentazione indica 80/20; in 54 e 61 indica 90/10; in 64 indica 85/15. Le cifre concordano con i quattro casi verificati e con il caso intermedio 850 → 382,5/67,5. Il corpo rimane entro l’area d’acqua. In 53 le due forze sono collineari e la freccia S è più corta di P nel caso a metà immersione.

L’immagine iniziale di A è dichiaratamente qualitativa e non anticipa la risposta numerica. Il passaggio alla figura quantitativa deve restare riconoscibile. La maggiore nitidezza dei diagrammi rispetto al vecchio schema non è, da sola, una prova di comprensione.

### Copy e contenuto

Le nuove schermate nominano il problema e i passaggi con parole dello studente; gli identificatori di contenuto e il vocabolario della piattaforma non occupano l’ingresso. La prosa distingue peso dell’intero corpo, spinta e volume spostato, e spiega i simboli prima di usarli nei calcoli.

Il P2 sui casi 850/900 è emerso proprio perché questi collegamenti devono restare coerenti durante l’interazione. Il contenuto è stato corretto e la nuova cattura 66 ne conferma la distinzione prima della derivazione. Le diciture di preview e copia di prova sono contestuali alla valutazione e al salvataggio, senza presentare la bozza come edizione pubblicata.

In 56 erano visibili «1 indizi» e un riepilogo genericamente chiamato «Il nuovo problema». Il root ha corretto il singolare e precisato «Il problema da 500 cm³». Questi due P3 sono correzioni di copy; la loro nuova resa non è ancora compresa nelle catture esaminate.

## Confronti focalizzati

Sono stati confrontati, nelle immagini aperte insieme, il diagramma del canone in 58 e quelli quantitativi in 53/54/57, la colonna del calcolo in 55/57, il dialogo del quaderno in 62/63 e il passaggio dal banco al calcolo in 64/66. I dettagli sono leggibili alla risoluzione nativa dei file: non è stato necessario ricostruire o ingrandire artificialmente un ritaglio.

La full view è stata usata per gerarchia e densità della pagina; i confronti focalizzati hanno riguardato testi delle formule, frazioni disegnate, etichette, focus del cursore e azioni del dialogo. Non si attribuiscono differenze a un diverso rapporto di pixel o alla cornice del browser.

## Cronologia delle iterazioni

| Priorità | Evidenza precedente | Correzione | Evidenza successiva | Disposizione |
| --- | --- | --- | --- | --- |
| P1 | 55: testo già al calcolo, indice e pannello ancora su «Le due forze» | Allineamento della sezione osservata e del pannello al tratto effettivamente letto | 57: titolo, indice e pannello «Il calcolo», valori 360/90 | Chiuso visivamente |
| P1 | Comparazione nativa bloccata dalla CSP nell’iframe, osservata dal root | Apertura del lettore originale in scheda, conservando la CSP | 58: lettore canonico effettivo aperto | Chiuso dal root; la cattura conferma il lettore accessibile |
| P2 | 62: dialogo largo oltre la colonna di prova da 320 px | Dimensione del dialogo vincolata alla colonna della fixture | 63: dialogo contenuto, chiusura e ripresa visibili | Chiuso visivamente; resta una prova di colonna CSS |
| P2 | 64: banco a 850 e derivazione a 900 non distinta | Titolo e frase di separazione del caso statico, riferimento al pulsante a 900 | 66: stato a 850 conservato, calcolo a 900 esplicitamente separato prima della formula | Chiuso visivamente |

La preparazione delle dipendenze, le CI e il riavvio del server non sono conteggiati come iterazioni di design.

## Interazioni e console

Il root ha eseguito nel browser A e B, confronti di forze al 50/80/100%, densità 800/900 e passaggio a 850 da tastiera, risposta errata 450 → indizio → 50, risposta finale errata e corretta, salvataggio e ripresa dopo reload, annullamento della sovrascrittura di testo modificato, logout in un’altra scheda con rimozione dei dati dal DOM, nuovo quaderno demo vuoto e apertura del lettore originale. Il Core della copia di prova è reale e usa identità sintetiche separate dalla produzione.

Il root riferisce **zero errori della console applicativa**, distinguendo i messaggi dell’estensione. Questo revisore non ha ripetuto le azioni o interrogato la console: ha verificato le immagini della stessa esecuzione e il codice pertinente. La cattura 64 conferma il focus del cursore; 56 e 63 mostrano la consegna e la ripresa, ma uno screenshot da solo non prova persistenza o isolamento.

## Open questions e limiti

- Non ci sono prove su dispositivo mobile fisico, Safari, ingrandimento del testo al 200% o lettore di schermo. Le colonne 320/390 non sostituiscono queste prove.
- Non è stata verificata indipendentemente la densità fisica dello screenshot o ogni possibile stato di errore di rete.
- La nuova lezione non certifica la qualità editoriale degli altri esempi o la fruibilità di tutto il catalogo.
- La struttura B ripete alcuni numeri nel controllo e nel pannello: è un compromesso della proposta da confrontare con A, non un requisito accettato implicitamente.
- La leggibilità tecnica e l’assenza di clipping non dimostrano che lo studente comprenda, ricordi o preferisca questa esperienza. La valutazione diretta di Andrea rimane necessaria.

## Implementation checklist

1. **Eseguito:** ricattura di B a 850 kg/m³ con il nuovo titolo e paragrafo del caso a 900.
2. **Eseguito:** confronto della cattura 66 con 64 e con il riferimento; P2 chiuso.
3. **Prossima accettazione:** consegnare la preview da usare e raccogliere il giudizio diretto di Andrea, prima di generalizzare al catalogo.

## Follow-up polish

Il messaggio transitorio di ripresa in 57 copre per pochi secondi una parte dell’ultima formula visibile. Non nasconde un comando persistente e si estingue; una collocazione meno sovrapposta al testo sarebbe una rifinitura utile. La priorità rimane permettere ad Andrea di valutare il percorso, senza una nuova espansione funzionale.

**final result: passed**

Non restano P0/P1/P2 individuati nelle immagini e nei confronti sopra elencati. Il passaggio riguarda esclusivamente la QA tecnica e visiva della preview esaminata. Non certifica l’accessibilità completa, la fruibilità dell’intero prodotto o l’accettazione didattica: quest’ultima resta aperta ad Andrea sul percorso effettivamente utilizzabile.

### Nota sulla separazione applicativa

Dopo la prima pubblicazione in bozza, il controllo dell’impronta canonica ha rilevato l’inclusione della preview nel bundle statico. I suoi otto file sono stati spostati in `preview/revisione`, serviti soltanto dal launcher locale, conservando i byte e gli URL visti dal browser. Le immagini 52–67 restano le osservazioni della prima esecuzione sui medesimi file; la ricevuta browser distingue la verifica di consegna dopo la separazione. Questo intervento sul confezionamento non cambia la spiegazione, la struttura A/B o il significato della QA visiva.

Il root ha ripetuto accesso demo, previsione, variazione 800→900, risposta errata 450→indizio→50, confronto finale, salvataggio e ripresa nel nuovo avvio. Le catture [68](docs/evidence/revisione-didattica-20261204/schermi-preview/68-preview-separata-salvataggio.jpg) e [69](docs/evidence/revisione-didattica-20261204/schermi-preview/69-preview-separata-ripresa.jpg) documentano la proposta. La [70](docs/evidence/revisione-didattica-20261204/schermi-preview/70-preview-caso-core-nativo.jpg) mostra la stessa nota e i due tentativi nel caso originale del Core. Nessun errore della console applicativa osservato nel nuovo avvio. Queste prove confermano la consegna locale e non cambiano l’accettazione didattica, tuttora pendente.
