# Controprova indipendente del lettore

Sul lettore autentico di C1-E018, il primo pannello C6 montato passava da tre blocchi a sette alla consegna del POST di C1. Scegliendo «Avanti» prima della consegna, il passaggio 2 spariva e il focus finiva sul corpo della pagina. Nel lettore corretto «Mostra tutto» resta a sette blocchi dal primo frame. Con una scelta successiva in C6 restano visibili i soli blocchi 3 e 4 del passaggio 2, anche dopo ricarica. Il focus rimane su «Avanti» durante la conferma. Gli indici dei blocchi iniziano da zero. [Prima della modifica](prima/ricevuta.json) · [Esito sul prodotto](merge/ricevuta.json) · [Dossier F4](../README.md) · [Verdetto riferito nella PR #381](https://github.com/AndreaMarro/ardesia/pull/381#issuecomment-7391293347) · [Coordinamento #367](https://github.com/AndreaMarro/ardesia/issues/367)

Il revisore tecnico ha usato un checkout distinto e ha scritto i replay a partire dagli elementi visibili, dalle risposte HTTP e dal comportamento richiesto. Ogni avvio apre un archivio SQLite sintetico e ogni caso ha una propria identità. Il rifiuto della scrittura è un errore 500 prodotto dal Core dopo un vero tentativo di transazione. La scadenza modifica l'orologio di validità della sessione sintetica. La revoca rimuove un diritto dal medesimo archivio. Il cambio di corso attraversa il collegamento canonico allo stesso materiale nel documento già aperto. I comandi di ritmo e il passaggio successivo si azionano sul lettore. Per ogni POST trattenuto il replay confronta stato HTTP, lunghezza e SHA-256 del corpo prima e dopo la consegna al browser.

## Il primo rendering e la conferma

La base [`63fe9b69`](https://github.com/AndreaMarro/ardesia/commit/63fe9b69b9684defb8cb6aa7ffeaa810a8856233) registra 32 controlli negativi su 92. La seconda e la quarta colonna contano i blocchi nel primo frame effettivamente campionato, nel primo pannello completo e alla fine della riconciliazione. Le colonne in millisecondi misurano il primo pannello completo C6 e il rilascio al browser rispetto alla risposta genuina del Core. Le catture e le barriere del laboratorio entrano nei tempi. Perciò ogni durata appartiene alla sola esecuzione riportata. [Traccia della base](prima/ricevuta.json) · [Traccia della verifica](merge/ricevuta.json)

| Motore | Prima, blocchi | Prima, ms | Dopo, blocchi | Dopo, ms |
|---|---:|---:|---:|---:|
| Chromium | 7 / 3 / 7 | 288 / 430 | 7 / 7 / 7 | 466 / 618 |
| WebKit | 3 / 3 / 7 | 196 / 330 | 7 / 7 / 7 | 246 / 445 |

Il secondo ordine trattiene anche l'invio al Core. Al primo frame C6 il GET del revisore legge ancora `steps`, mentre lo studente ha scelto `continuous` e vede sette blocchi. Poi il Core salva `continuous`, il revisore lo rilegge e restituisce al browser la stessa risposta. Il percorso simmetrico parte da C6, apre C1 a passaggi e sceglie il secondo. Il test campiona le mutazioni e i frame, i blocchi visibili, il focus, gli annunci, la preferenza riletta e ogni POST. Nei nove scenari per browser i contatori di letture segnate, tentativi e attività avviate rimangono a zero. [Runner del ritmo](ritmo.mjs)

Il 500 riporta al ritmo confermato, mantiene il focus su un comando visibile e annuncia il rifiuto anche con «Testo e ascolto» chiuso. Alla scadenza il Core risponde 401 e il materiale protetto lascia la pagina. La conferma tardiva del primo quaderno non trasferisce il suo ritmo al secondo. La revoca C6 viene verificata prima dell'apertura e dopo il montaggio dello stesso materiale. [Ricevute e stati della tastiera](merge/ricevuta.json)

| Confronto di C1-E018 in C6 | Prima | Dopo |
|---|---|---|
| Primo pannello con la conferma trattenuta | [Tre blocchi](prima/chromium-continua-c6-prima.png) | [Sette blocchi](merge/chromium-continua-c6-prima.png) |
| Scelta deliberata del passaggio 2 | [Prima del rilascio](prima/webkit-scelta-in-c6-scelta-p2.png) | [Prima del rilascio](merge/webkit-scelta-in-c6-scelta-p2.png) |
| Stesso passaggio dopo la conferma precedente | [Il testo torna intero](prima/webkit-scelta-in-c6-dopo-risposta.png) | [Il secondo passaggio resta aperto](merge/webkit-scelta-in-c6-dopo-risposta.png) |

## Edizione, revoca e risultato nel primo schermo

Il primo collegamento versionato della candidata `bab4bf03` conservava l'URL `breve-v2` di E007 e mostrava subito lo svolgimento v1. Ora E007 v1 richiesto come v2 e C1-L006 v2 richiesto come v1 presentano l'edizione richiesta e quella disponibile. Per vedere i blocchi lo studente deve aprire esplicitamente l'integrale autorizzato nel corso di partenza. La scrittura di una lettura C1-L006 v1 contro la v2 corrente riceve 409 e il quaderno resta vuoto. L'invio successivo della v2 riceve 200 e registra una sola riga. [Caso negativo iniziale](prima-correzione-versione.json) · [Confronti di edizione](merge/gesti.json)

Su `866074e3` la revoca del solo C5 ricaricava anche un quesito C2 ancora autorizzato. Il revisore ha digitato `12.5` in C2-Q036 mentre aspettava la risposta di C1, senza inviarlo. In entrambi i motori la run C2 continuava a rispondere 200 e il campo si svuotava. La correzione rivaluta il compito aperto. Con C5 revocato il medesimo campo e il focus sopravvivono, con C2 revocato la run risponde 403 e sparisce il quesito. I quattro casi contano zero tentativi. [Quattro incroci prima della correzione](prima-correzione-revoca.json) · [Quattro incroci dopo](merge/corso-distinto.json) · [Replay del campo digitato](corso-distinto.mjs)

Nel compito E003 v1, la prima aggiunta di «Leggi in breve» spingeva il risultato del lettore integrale sotto il bordo inferiore. Il revisore ha aperto il titolo storico dal quaderno di uno studente con il solo diritto C3, a 1280 × 820 e scorrimento iniziale zero. L’intero testo «0,499 L» era visibile nell’originale e richiedeva una Pagina giù sulla candidata precedente (y 823/824). Dopo lo spostamento del collegamento accanto ai metadati, il valore inizia a y 793/793 e rientra per intero senza scorrere in Chromium e WebKit. Il collegamento alla v1 breve si attiva ancora con Invio. [Base](prima/risultato-desktop.json) · [Candidata con la riga in più](prima-correzione-desktop.json) · [Verifica](merge/risultato-desktop.json) · [Replay](risultato-desktop.mjs)

## Compito, grafico e foglio

Nel quaderno il revisore ha scelto E003 dal corso C3 ed E007 da C6. «In breve» conserva i blocchi 1 e 3 della rispettiva edizione v1. «Modello e passaggi» riapre con Invio tutti i quattro blocchi di E003 e i cinque di E007. Il focus rimane sul riepilogo. Dopo le due letture segnate lo stesso quaderno contiene due righe v1, zero attività e zero competenze. Tre fascicoli C6 distinti hanno restituito ciascuno 31 quesiti privi dei campi di soluzione e correzione prima della consegna. Per un quesito visualizzato per fascicolo sono stati confrontati gli alt esposti con le figure della consegna e il Core ha rifiutato entrambi i comandi di aiuto con 400. [Percorsi, ricevute ed estrazioni](merge/gesti.json) · [Ulteriori percorsi e anteprime autore](../percorsi/README.md)

Nella prima figura C1-Q027 v2 del quesito ancora aperto tutte le sette etichette passano da 8,65 a 14,76 CSS px a 320, sia all'ingresso sia dopo il ridimensionamento 320 → 1024 → 320. Il revisore misura il testo nel documento SVG autorizzato alla dimensione effettiva dell'immagine e conta le righe con pixel grigi inferiori a 128 nel raster originale del quesito. Sulla nuova immagine ne conta da 11 a 14 in Chromium e da 11 a 14 in WebKit. Nessuna intersezione fra i sette riquadri di testo e nessuna etichetta tagliata. L'alternativa dichiarata al lettore coincide con la consegna del Core. [Ritaglio prima](prima/chromium-Q027-1-320.png) · [Ritaglio dopo](merge/chromium-Q027-1-320.png) · [Ritorno a 320](merge/chromium-Q027-3-320.png) · [Confronto Product Design](../disegno/README.md)

Il revisore ha anche rieseguito il protocollo di tastiera di Product Design su un archivio separato. A 320 × 780, il ritorno esplicito alla pista e il rientro dalla tabella lasciano visibili tutti i 160 px del disegno. Il Campo conserva la risposta `+2` e l’istante. In E007, a testo 200%, Invio sul richiamo riporta il focus e tutti i 115 px della figura nel framebuffer sia in C2 sia nel dettaglio breve di C6. [Misura del revisore](merge/tastiera-pista.json) · [Protocollo di tastiera](../disegno/ritorno-figura.mjs)

I due PDF Chromium misurano 594,96 × 841,92 pt. L'estrazione con Poppler ritrova il testo del modello e «Appunti», C3-E003 con 711 caratteri e C2-E007 con 751 caratteri. [Foglio E007](merge/C2-E007-dettaglio.pdf) · [Foglio E003](merge/C3-E003-dettaglio.pdf) · [Replay dei gesti](gesti.mjs)

## Giudizio sulle revisioni

La head della PR [`578c1753`](https://github.com/AndreaMarro/ardesia/commit/578c175358c0808d739aa28dfc6fce9f76699d91) ha superato 18 scenari CRIC e 6 sulla pagina Fisica, con 92 e 38 asserzioni di esito. Su quattro incroci tra motore e diritto revocato, il Core ha accettato il ritorno C2 dove il diritto era ancora presente e ha respinto quello privo di diritto. [CRIC](head/ricevuta.json) · [Ingresso Fisica](head/fisica/ricevuta.json) · [Risposta in lavorazione](head/corso-distinto.json) · [Percorsi, grafico e A4](head/gesti.json)

La SHA integrata [`4f17d7b8`](https://github.com/AndreaMarro/ardesia/commit/4f17d7b8b173e6649a93566d7e59a41a2d77c040) ha superato 18 scenari CRIC e 6 sulla pagina Fisica, con 92 e 38 asserzioni di esito. Su quattro incroci tra motore e diritto revocato, il Core ha accettato il ritorno C2 dove il diritto era ancora presente e ha respinto quello privo di diritto. [CRIC](merge/ricevuta.json) · [Ingresso Fisica](merge/fisica/ricevuta.json) · [Risposta in lavorazione](merge/corso-distinto.json) · [Percorsi, grafico e A4](merge/gesti.json)

Nelle sessioni osservate sono intervenuti due motori di browser e nessuna persona consenziente, con denominatore umano pari a zero. I replay verificano i gesti possibili e l'esito del software. Comprensione del nome, motivazione, primo tentativo autonomo ed efficacia del primo aiuto richiedono un partecipante identificato nel protocollo di consenso. Il registro del prodotto conserva il gate editoriale per ciascuna proposta. [Dossier F4](../README.md)

## Riproduzione

Sul checkout prodotto indicato, installare le dipendenze del package e i browser Playwright bloccati dal lockfile. Servono Node con `Promise.withResolvers`, Python 3 e Poppler per `pdfinfo` e `pdftotext`. I quattro copioni accettano il percorso assoluto del package e una nuova cartella di uscita. `PACKAGE_PLAYWRIGHT` consente di riusare i moduli della medesima versione. L'indice Fisica si attiva con `F4_DOCUMENTO=/index.html`. Il terzo argomento `gate` fa fallire il processo per ogni divergenza prevista dalla prova. Per registrare i valori sul canone iniziale si usa `baseline` con il ritmo e i gesti, `osserva` con il campo digitato e il risultato desktop.

```sh
node ritmo.mjs "$PACKAGE_CRIC" "$RICEVUTE/ritmo" gate
F4_DOCUMENTO=/index.html F4_SCENARI=continua,scelta-in-c6,passaggi-da-c6 node ritmo.mjs "$PACKAGE_CRIC" "$RICEVUTE/fisica" gate
node gesti.mjs "$PACKAGE_CRIC" "$RICEVUTE/gesti" gate
node corso-distinto.mjs "$PACKAGE_CRIC" "$RICEVUTE/diritti" gate
node risultato-desktop.mjs "$PACKAGE_CRIC" "$RICEVUTE/desktop" gate
```
