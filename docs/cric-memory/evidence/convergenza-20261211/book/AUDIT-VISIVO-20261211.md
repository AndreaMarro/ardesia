# Libro Ardesia–CRIC: audit visivo del campione

**Data dell’osservazione:** 11 dicembre 2026, 00:22 CET (`Europe/Rome`).
**Stato:** campione visivo esaminato; nessun difetto bloccante di impaginazione osservato nelle 16 pagine. Restano aperti la verifica su telefono, l’accessibilità del PDF e il controllo delle altre 217 pagine.

## Versione verificata e perimetro

Il controllo riguarda il PDF effettivo della [PR #405](https://github.com/AndreaMarro/ardesia/pull/405), commit `25965bf8da689883f7a1a4ac28bbf629ae65b52a`, percorso `officina-di-fisica/static/manuale/fisica-per-medicina.pdf`. Il file contiene 233 pagine, misura 2.239.175 byte e ha SHA256 `a22be7e263fd68876513b7741323f7a20e56ceb65f77f39bcb2b20dde424da41`.

Il confronto usa il [PDF archiviato con la PR #401](https://github.com/AndreaMarro/ardesia/blob/b837bcf584b7bc5e54186992ee28956a5791e195/docs/cric-memory/evidence/biblioteca-manuale-20261210/manuale/Fisica_per_Medicina_Semestre_Filtro_2026-27.pdf), commit `b837bcf584b7bc5e54186992ee28956a5791e195`, SHA256 `1be062c0d62385c28614ad9adb174382e68000464d8e210dca5854d266493b22`, 1.422.875 byte, anch’esso di 233 pagine.

Sono state renderizzate e aperte come immagini **16 pagine**: la nuova copertina; le tre anteprime 72–74; dodici pagine interne, due per ciascuna unità C1–C6. Il rendering è stato eseguito con PyMuPDF, matrice 1,7 × 1,7. Le immagini derivano direttamente dai PDF originali; nessuna immagine è stata rigenerata con IA. L’esame ha considerato testo, formule, figure, margini, gerarchia e lingua del campione. Non equivale alla revisione scientifica o editoriale integrale del libro.

## Risultato osservato

La struttura della pagina è coerente: intestazione con unità e codice, titolo, spiegazione, esempio, riquadro di verifica e navigazione finale. I colori distinguono le unità senza sostituire i titoli. Le figure esaminate hanno assi, frecce e unità leggibili alla dimensione del rendering. Non sono stati osservati testo o formule tagliati, sovrapposizioni bloccanti, titoli troncati o figure fuori margine.

Il controllo automatico dei riquadri del testo ha rilevato **zero elementi fuori dal rettangolo della pagina** nel campione. Questo controllo geometrico non individua ogni possibile problema di sovrapposizione; per questo è stato affiancato all’apertura effettiva delle immagini.

Le **15 pagine interne** esaminate coincidono con l’archivio sia come testo estratto sia come pixel a parità di rendering. È quindi dimostrata l’assenza di modifiche all’impaginazione di queste pagine nella versione con copertina nuova. Non viene estesa questa conclusione alle 217 pagine non osservate.

| Pagina PDF e numero stampato | Contenuto | Osservazione visiva |
|---|---|---|
| 1, copertina non numerata | Copertina blu e gialla, chiave e stetoscopio | Titolo, anno e simboli integri. Buona distinzione fra testo e fondo nel rendering. Navigazione separata in basso. |
| 38 | C1.14 — L’inversione al settimo secondo | Grafico velocità–tempo, segni e aree distinti; formule ed esempio leggibili. |
| 39 | C1.15 — La stessa corsa in tre grafici | Gerarchia dei tre casi chiara; equazioni e risposta contenute nei margini. |
| 72 | C2.02 — Stevino e la scelta dello zero | Distinzione fra pressione assoluta e relativa leggibile; formula e riquadro integri. |
| 73 | C2.03 — Due colonne per misurare la pressione | Manometro a U con dislivello, verso e quote riconoscibili; nessun taglio osservato. |
| 74 | C2.04 — Pascal e il costo del guadagno di forza | Rapporti fra forze, aree e spostamenti separati dal testo; riquadro ben contenuto. |
| 87 | C2.15 — La legge di Poiseuille | Potenze, pedici e unità della resistenza idraulica leggibili; pagina più densa ma integra. |
| 88 | C2.16 — Il raggio cambia. Che cosa resta fisso? | Le due condizioni di funzionamento hanno sottotitoli distinti; formula e risposta non si sovrappongono. |
| 114 | C3.11 — Primo principio e verso degli scambi | Convenzione dei segni, esempi e verifica distinguibili; corpo leggermente più piccolo rispetto ad altre pagine. |
| 115 | C3.12 — L’area che misura il lavoro | Integrale e diagramma pressione–volume integri; assi e percorsi separati. |
| 146 | C4.13 — Quante cariche attraversano un filo | Pedici, segni e microampere leggibili. Intestazione verificata anche con ingrandimento: nessuna sovrapposizione. |
| 147 | C4.14 — Cosa mantiene fisso una pila ideale | Titolo e corpo coerenti con la pagina precedente; formule e riquadro integri. |
| 182 | C5.16 — L’energia di un singolo fotone | Formule con frequenza, lunghezza d’onda ed elettronvolt leggibili; nessun simbolo mancante osservato. |
| 183 | C5.17 — Contare i fotoni in un impulso | Le tre relazioni energetiche restano distinte; esponenti e quantità nel testo leggibili. |
| 206 | C6.08 — A chi appartengono i joule? | Schema del pistone con frecce entrante e uscente chiaro; riquadro e formule integri. |
| 207 | C6.09 — Un salto di potenziale | Notazione dei segni e delle differenze di potenziale leggibile; ampio spazio prima della navigazione finale. |

## Italiano e notazione nel campione

Non sono stati individuati refusi evidenti o frasi grammaticalmente scorrette nelle pagine aperte. Gli accenti, gli apostrofi, la virgola decimale e i segni matematici sono leggibili. Le ipotesi e le convenzioni sono esplicite nelle sei unità scelte, ma la loro validazione scientifica appartiene alla revisione dedicata del contenuto. Questo audit non autorizza la dicitura «italiano perfetto in tutte le 233 pagine».

La dimensione del corpo varia secondo la pagina. Nei segmenti di testo lunghi esaminati si passa da circa 11 a 12,6 punti; intestazioni e navigazione sono più piccole. Il risultato rimane visivamente coerente nel campione, ma la riduzione del carattere per contenere le pagine merita un controllo esteso durante l’ultima revisione editoriale.

## Fragilità e priorità

### Priorità alta: lettura dell’anteprima su telefono

Il formato della pagina è di circa 433,7 × 635 punti, pari a 153 × 224 mm. Se la pagina completa viene ridotta a 390 pixel CSS di larghezza, un corpo da 11–12,6 punti diventa circa **10–11,3 pixel CSS**. È una stima geometrica (`dimensione del carattere × larghezza visualizzata / larghezza PDF`), non una misurazione eseguita nel browser.

Il visitatore deve poter ingrandire il testo senza perdere il punto in cui sta leggendo. Per la landing conviene conservare l’anteprima scenografica, affiancandole un accesso evidente al PDF e una spiegazione testuale selezionabile dei contenuti mostrati. L’effettiva comodità del gesto e della lettura va verificata su telefono prima di acquistare traffico. Questo audit non attribuisce un esito positivo ai test mobili ancora non svolti.

### Priorità alta per l’accessibilità: struttura semantica del PDF

Il documento dichiara la lingua `it-IT` e dispone di 232 voci nell’indice del PDF. Il catalogo non presenta una `StructTreeRoot`, cioè la struttura dei tag del documento. La presenza di testo estraibile, lingua e collegamenti è utile, ma non dimostra l’ordine di lettura né l’accessibilità delle formule e delle figure con un lettore di schermo.

Serve una verifica dedicata con tecnologie assistive e una scelta della pipeline di produzione dei tag. Non è stato eseguito un controllo PDF/UA e non viene dichiarata conformità. Non è proposta una correzione LaTeX improvvisata: il cambiamento va compilato e verificato in un incarico separato.

### Priorità media: copertina destinata alla stampa

L’immagine della copertina incorporata nel PDF misura 1024 × 1536 pixel e viene collocata in circa 391,3 × 587 punti: risoluzione effettiva **188,4 pixel per pollice**. È nitida nell’anteprima esaminata. Un giudizio sulla stampa richiede un provino alla dimensione finale; non è stato eseguito. Se serve maggiore definizione, utilizzare un originale a risoluzione superiore o vettoriale, mantenendo l’illustrazione approvata.

### Priorità editoriale: completare il controllo del corpus

Le 217 pagine rimanenti non sono state esaminate visivamente in questo incarico. Il prossimo campione dovrebbe includere indici, pagine più dense, esercizi di simulazione, risposte e tavole con notazione più complessa. Il controllo finale dovrà registrare le pagine effettivamente aperte e i difetti trovati, senza trasformare una verifica campionaria in un’approvazione integrale.

## Verifica dell’estratto destinato alla landing

L’estratto attuale ha SHA256 `fad2978f55bdc5cf5951689511c70929e0046cdd874503a5b9fcefda4874a890`, misura 132.342 byte e contiene soltanto le tre pagine stampate 72, 73 e 74. L’analisi strutturale rileva nove collegamenti attivi: sei puntano a una delle tre pagine presenti e tre alle rispettive fonti College Physics. Non contiene allegati incorporati. Non sono presenti collegamenti interni attivi verso pagine escluse dall’estratto.

I nomi di capitoli, laboratori e indice che rimangono stampati sulle pagine descrivono la navigazione dell’edizione completa; alcuni non sono attivi nell’estratto. Questo limite va reso comprensibile nella presentazione dell’anteprima. Non sono state visitate le tre fonti esterne in questo controllo, né provati i collegamenti in un lettore PDF.

## Consegna e limiti

L’evidenza numerica e gli hash delle immagini sono in `evidence.json`; il controllo è riproducibile con `collect-evidence.py`. Le immagini di verifica e i PDF originali rimangono nel dossier di lavoro interno. **Non pubblicare ulteriori copie del libro completo o le pagine del campione come nuovi contenuti pubblici.** Il rapporto e il manifest possono essere riportati nello State Space con questa data e questo perimetro.

Non è stata prodotta una patch LaTeX: nel campione non è emerso un difetto di impaginazione che giustifichi una modifica minima immediata. Non sono state modificate la PR #405, la versione pubblica o la memoria canonica. Non sono stati eseguiti browser, prova di stampa, lettore di schermo, nuova compilazione LaTeX, verifica di aggiornamento del programma MUR o revisione delle 233 pagine. Nessuna API a pagamento è stata utilizzata per il rendering e il confronto.
