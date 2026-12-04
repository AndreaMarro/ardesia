# La lezione di galleggiamento e la consegna al secondo lettore

In C2-E007 v1 il blocco da 450 cm³ e 800 kg/m³ lascia emergere 90 cm³. Dopo una domanda sull’esempio successivo C2-E008 v1, il tutor può aprire il banco dalla pagina del materiale, portare la densità a 900 kg/m³ e mostrare 45 cm³ emersi nella tavola 2D. Il destinatario apre le stesse condizioni dal proprio quaderno e può confrontarle con il caso precedente. L’esempio resta all’edizione v1. Il banco di catalogo `SIM-C2-L004-03` è all’edizione pubblicata v2. [Dossier F5](../README.md) · [Intervento prodotto #384](https://github.com/AndreaMarro/ardesia/pull/384) · [Verbale distinto](../review/README.md)

## Lo stesso compito prima e dopo

Sulla base `4f17d7b8b173e6649a93566d7e59a41a2d77c040`, il link di E007 e l’istruzione «Nel banco usa 450 cm³ e 900 kg/m³ in acqua. Spiega quale parte emerge» accompagnano la spiegazione. Il tutor passa a E008, raggiunge il catalogo della lezione, apre Galleggiamento, risponde alla previsione e porta la densità a 900 kg/m³. Il banco mostra 90% immerso. Il tutor salva la sua osservazione nel quaderno. Il secondo account con diritto apre il link ricevuto e ritrova il banco a 250 kg/m³. Deve impostare il valore 900 di nuovo. Il tutor ha dovuto riportare nel messaggio **due dati**, 450 e 900. Su questa base mancano il controllo del volume e le due letture in cm³, anche quando il destinatario ha ricostruito la densità. L’osservazione resta nel quaderno del tutor. Il messaggio e il passaggio tra account sono sintetici. [Azioni e letture della base](prima/lezione-prima.json) · [Banco del tutor](prima/chromium-tutor-letture.png) · [Apertura dello studente](prima/webkit-destinatario-iniziale.png)

Nella nuova lezione il tutor cambia davvero il valore con due pressioni sulla freccia del controllo, da 800 a 850 e poi a 900. Il banco calcola i due volumi dalla frazione immersa dello stesso modello storico. «Salva questo caso» acquisisce condizioni, tempo e vista attivi. Il tutor aggiunge i due casi in ordine e assegna la revisione 2 della raccolta con un’istruzione. Il destinatario apre «Le mie raccolte», l’istruzione e il caso. Anche dopo un ricaricamento e un passaggio alla lezione associata ritrova l’istruzione e la vista da cui era partito. Le due sessioni non inseriscono alcun numero per questa consegna. L’esplorazione conserva il proprio significato formativo. [Prova su head](head/lezione.json) · [Vista di partenza](head/chromium-tutor-800-vista.png) · [Tavola scelta](head/chromium-tutor-900-tavola.png)

| Gesto osservato | Base | Head #384 |
| --- | --- | --- |
| Dopo la ricerca di E008, entrare nel banco | Seleziona l’esempio → catalogo delle simulazioni → banco, 3 attivazioni. Segue la previsione del guidato. | Seleziona l’esempio → «Apri il banco di galleggiamento», 2 attivazioni. |
| Dopo aver cercato 800 nei casi salvati | Il link del materiale riapre il banco guidato a 250 kg/m³. | 1 attivazione del risultato per riaprire 800 kg/m³. |
| Il destinatario entra nel caso a 900 | Deve ricostruire la densità. Il volume rimane nel testo del messaggio. | Dall’elenco, 2 attivazioni aprono l’istruzione e il primo caso. Nessun parametro ricopiato. |
| Seconda rappresentazione e ritorno | Il tutor legge 90% nella tavola. Il ritorno dell’attività va al catalogo della lezione. | Il tutor torna a E008. «Torna al caso» riapre 900 nella tavola. Il destinatario può tornare alla propria raccolta da entrambi i casi. |

## Valori e gesti misurati sulla head

Il checkout pulito `9e3715dcfe9e55b28a376f22b530fc336c56905f` ha tree `91645bd7f6ec2edde1ed0f725b9e816d166d02cf`. Per ogni motore il tutor usa 1024 × 790 CSS px e lo studente 320 × 790. La larghezza del documento dello studente resta 320 px. Le quattro aperture iniziali e le quattro riaperture dopo reload concordano sui valori e sulla rappresentazione. I due account per motore hanno diritto C2 e archivi sintetici. Il riferimento a una consegna privata riapre sempre dal Core. [Azioni, condizioni e ricevute](head/lezione.json)

| Volume, densità del blocco in acqua a 1000 kg/m³ | Volume immerso | Volume emerso | Vista salvata | Riapertura dello studente |
| --- | ---: | ---: | --- | --- |
| 450 cm³, 900 kg/m³ | 405 cm³ | 45 cm³ | Tavola 2D | [Chromium](head/chromium-studente-900.png) · [WebKit](head/webkit-studente-900.png) |
| 450 cm³, 800 kg/m³ | 360 cm³ | 90 cm³ | Obliqua | [Chromium](head/chromium-studente-800.png) · [WebKit](head/webkit-studente-800.png) |

| Prova automatica | Chromium 148.0.7778.96 | WebKit 26.4 |
| --- | ---: | ---: |
| Base, azioni registrate e ultimo gesto | 27, 10,912 s | 27, 4,887 s |
| Head, ricerca E008 inviata → attivazione del banco | 637 ms | 211 ms |
| Head, ricerca fra i casi completata → attivazione del risultato a 800 | 35 ms | 37 ms |
| Head, scenario esteso compresi stampa, screenshot, revoche e dispositivi limitati | 55 gesti registrati, 31,058 s | 55 gesti registrati, 11,363 s |

Ogni cella temporale proviene da **una** esecuzione per motore, su macOS arm64, con movimento ridotto. Gli intervalli brevi arrivano fino all’attivazione del controllo. La disponibilità dei dati è stata verificata subito dopo. La durata completa comprende attese del Core e catture di prova. Il protocollo esteso comprende azioni assenti nella base. Nella prima esecuzione Chromium la soglia strumentale di 9,5 s è scaduta all’apertura del banco. La lettura diagnostica immediatamente successiva ha trovato il pulsante e i valori corretti. Il replay completato usa il timeout ordinario di 30 s. Il docente e lo studente sono due ruoli scelti per riprodurre la consegna fra account. Per F5 non erano disponibili una persona consenziente, una seduta in aula, uno stilo o una lavagna fisica. Il denominatore umano è zero. Primo tentativo, aiuto, perdita della risposta e motivazione restano da misurare con persone. I browser girano su un solo Mac. [Cronologia base](prima/lezione-prima.json) · [Cronologia head](head/lezione.json) · [Attesa del browser](prestampa/attesa-browser.json)

### Il volume variabile e l’apertura storica

Con WebGL reso indisponibile nel browser, l’ingresso storico da `/index.html` porta alla stessa risorsa composta. Il lettore apre il caso dell’esempio a 800/450. Cambiando davvero entrambi i controlli si leggono 450 cm³ immersi e 50 emersi a 900 kg/m³ su 500 cm³. Il collegamento riapre questi numeri e la tavola dopo reload. Al limite di 1000 kg/m³ e 50 cm³ il blocco è in equilibrio con 50 cm³ immersi e 0 emersi. Nella via guidata originaria la prima previsione parte a 250 kg/m³ su 450 cm³, con 112,5 e 337,5 cm³. Il confronto storico a 800 ritrova 360 e 90. Tutte le operazioni riescono sia in Chromium sia in WebKit. Il blocco disegnato ha scala normalizzata e serve a osservare la frazione immersa. I volumi assoluti si leggono in cm³ nella tabella. A 320 px il riquadro largo 294 contiene una tavola larga 446. La singola Freccia destra sposta la tavola in Chromium. In WebKit sul Mac di prova il riquadro con focus rimane a 0 e lo scorrimento orizzontale con la rotella lo porta a 120 px. [Controlli e ingressi](head/controlli.json) · [Senza WebGL a 320](head/chromium-tavola-senza-webgl.png)

### Durata della consegna e riservatezza

Per entrambi i motori il Core ha realmente accettato il primo POST prima che il trasporto ne scartasse la risposta. Il tutor ricarica, reinserisce destinatario e istruzione e invia di nuovo. La chiave del comando rimane la stessa e il Core restituisce la stessa ricevuta, una visibile al tutor e una voce nella posta ricevuta. Alla conferma esplicita il comando viene ritirato. Con un nuovo intento dopo il riscontro il tutor può assegnare consapevolmente la stessa istruzione di nuovo. In due ulteriori condizioni per ciascun motore si disabilita la scrittura in sessionStorage o il digest Web Crypto. Dopo la risposta scartata e un reload, l’istruzione identica fa rileggere la ricevuta attiva al Core. Il form mantiene una sola consegna in tutti e quattro i casi. Il comando esplicito «Assegna una nuova copia» genera due riferimenti distinti in 4/4. Il client conserva nella bozza della sessione l’identificativo del comando e l’impronta del contenuto. Entro questa prova email, istruzione e appunti non compaiono nel deposito locale dei comandi. [Ricevute e nuovo intento](head/lezione.json) · [Controprova indipendente](../review/README.md)

Il destinatario riceve istruzione, revisione, titolo editoriale della risorsa e condizioni versionate del modello. Il titolo privato del caso, l’annotazione, il nome della raccolta e il promemoria interno restano al tutor. Il Core rifiuta l’apertura del riferimento al mittente stesso come estraneo con 404, dopo la revoca del corso con 403 e dopo la revoca nominativa con 404. Le tre verifiche sono state ripetute nei due motori. La revoca chiude il futuro accesso alla consegna web. Le copie di PDF già esportate sono documenti autonomi. [Istruzione dello studente](head/webkit-istruzione-900.png) · [Contratto e verifiche separate](../review/README.md)

## La dispensa nei due lettori

Il browser Chromium stampa il solo esempio integrale E007 v1 oppure la scheda delle condizioni correnti, nella vista esatta del destinatario autorizzato. La scheda A4 indica edizione e identificativo della risorsa, stato del modello, vista usata, istruzione, valori in tabella e spazio Appunti. Sul web si possono variare i controlli, cambiare rappresentazione e tornare alla raccolta. Un A4 mantiene i valori del momento della stampa e permette di confrontare le quantità e annotarle a margine. [Originale E007](head/E007-v1-originale.pdf) · [Scheda a 800](head/Caso-800-originale.pdf) · [Scheda a 900](head/Caso-900-originale.pdf)

Tre originali e tre copie annotate si aprono con PDFKit 1449.0.1.3 su macOS 26.0.1 e Poppler GLib 26.04.0. Per ciascun foglio i due lettori ritrovano cinque quantità prima e dopo, le coordinate di una nota di testo e di un tratto d’inchiostro, e una singola pagina A4 da 594,96 × 841,92 pt. L’estrazione verifica anche l’unità della densità mediante una selezione PDFKit. L’esempio integrale conserva la grafia delle sue formule. Sulle schede sono selezionabili anche le due unità dei volumi. Una prima cattura automatica effettuata appena comparso il titolo del lettore ometteva alcune cifre delle formule nel PDF di E007. Per riprodurre la lettura del foglio completo lo script aspetta l’ultima formula effettivamente composta e il carattere KaTeX_Main incorporabile. La massima differenza di posizione fra lettori è inferiore a 0,000046 pt. L’hash di ciascun originale è identico prima e dopo l’annotazione della copia. L’istruzione del tutor compare soltanto nelle due schede assegnate. Le prove usano annotazioni sintetiche. Restano da osservare una penna fisica, una stampa su carta e l’uso in aula. [Cattura di prestampa](prestampa/README.md) · [Verifica nei due lettori](head/carte.json) · [E007 annotato](head/E007-v1-annotato.pdf) · [800 annotato](head/Caso-800-annotato.pdf) · [900 annotato](head/Caso-900-annotato.pdf) · [Confronto indipendente della carta personale del tutor e della consegna](../review/head/carta.json)

## Riapertura sulla SHA integrata

La PR #384 ha integrato `77ce411db3b95afd45cb2a3ebe51588cbdded07c`. I genitori sono la base `4f17d7b8b173e6649a93566d7e59a41a2d77c040` e la head `9e3715dcfe9e55b28a376f22b530fc336c56905f`. Il replay ha eseguito il checkout pulito del merge con tree `91645bd7f6ec2edde1ed0f725b9e816d166d02cf`. Su Chromium e WebKit i riferimenti di edizione e modello, i valori dei due casi dopo reload, le rappresentazioni e gli esiti di accesso concordano con la head. La ricevuta del primo invio rimane unica dopo la perdita dell’ACK e il ricaricamento. Le quattro combinazioni di motore e limitazione del dispositivo mantengono una ricevuta, poi due soltanto dopo la nuova assegnazione esplicita. Le ricopiature native restano zero. [Confronto fra i due commit](merge/confronto-head.json) · [Lezione e ricevute sul merge](merge/lezione.json) · [Controlli e apertura storica](merge/controlli.json)

| Merge, un’esecuzione per motore | Chromium 148.0.7778.96 | WebKit 26.4 |
| --- | ---: | ---: |
| Ricerca di E008 → banco, 2 attivazioni | 522 ms | 510 ms |
| Ricerca nei casi → caso a 800, 1 attivazione | 65 ms | 121 ms |
| Sequenza estesa con fotografie, carte e condizioni del dispositivo | 55 gesti registrati, 44,711 s | 55 gesti registrati, 21,347 s |

I tre nuovi originali e le tre copie annotate prodotti sul merge hanno nuovamente superato le verifiche di selezione del testo, preservazione dell’originale e posizione di nota e tratto nei due lettori. Lo scarto fra PDFKit e Poppler rimane inferiore a 0,000046 pt. [Ricevute delle carte](merge/carte.json) · [Caso 900 originale](merge/Caso-900-originale.pdf) · [Caso 900 annotato](merge/Caso-900-annotato.pdf) · [Confronto indipendente della carta personale e della consegna](../review/merge/carta.json)

## Riproduzione

Occorrono checkout puliti della base e della revisione da provare, Python 3, Node, le dipendenze del package e i browser Playwright Chromium e WebKit. Per la verifica A4 occorrono macOS con PDFKit e Swift e Poppler con il binding GLib. Il percorso dell’eseguibile di Chrome di sistema può essere passato in `ASTRA_CHROME`. Ogni script browser crea il suo archivio temporaneo separato. Per le due sessioni nominate imposta un diritto sintetico C2 e ne controlla anche la revoca. Tutte le operazioni avvengono sul server locale. [Base](baseline.mjs) · [Lezione estesa](prova-lezione.mjs) · [Controlli](controlli.mjs) · [Verifica Poppler](carte.py) · [Verifica PDFKit](annota-caso.swift)

```sh
node baseline.mjs "$BASE_PACKAGE" "$RESULTS/prima" "$PLAYWRIGHT_PACKAGE"
node prova-lezione.mjs "$RESULTS/head" "$CRIC_PACKAGE" "$PLAYWRIGHT_PACKAGE"
node controlli.mjs "$CRIC_PACKAGE" "$RESULTS/head" "$PLAYWRIGHT_PACKAGE"
python3 carte.py "$RESULTS/head"
```

Il gate standard del prodotto si avvia dalla directory `officina-di-fisica` con `node tests/browser-buoyancy-lesson.mjs`. Il percorso di prova esteso aggiunge le immagini delle viste, i riferimenti versionati ricevuti dal Core e il nuovo invio esplicito dopo l’ACK normale. La regressione standard comprende già le due limitazioni del dispositivo. Il campo `sha` nei verbali identifica il checkout realmente eseguito. Per confrontare le uscite dei due checkout, usare la [verifica di integrazione](merge/confronta-integrazione.py) con le due cartelle di risultati. [Gate di prodotto](https://github.com/AndreaMarro/ardesia/blob/9e3715dcfe9e55b28a376f22b530fc336c56905f/officina-di-fisica/tests/browser-buoyancy-lesson.mjs)
