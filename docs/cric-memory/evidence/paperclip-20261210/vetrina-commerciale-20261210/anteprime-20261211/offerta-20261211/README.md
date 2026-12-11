# Offerta e prove pubbliche · 11 dicembre 2026

Preparazione e verifica: **11 dicembre 2026, 01:24 CET (Europe/Rome)**. Owner operativo: `landing_implementation`; coordinamento canonico: Andrea Marro e il coordinatore della sessione. Questo dossier è un incremento separato dalla #406, già integrata con merge normale `cd0aa7d35beed94da00faeed447c9e1981e6a2d4`. Alla preparazione di questo documento la nuova candidata è **locale, non ancora pubblicata**.

## Offerta leggibile e destinazioni specifiche

La prima schermata espone «Microcorsi online in diretta · da 39 € · materiali inclusi» e distingue C1–C5 da C6. Ogni scheda mostra argomento, durata e costo: **39 € per ciascuno dei corsi C1–C5, quattro incontri da 90 minuti, sei ore; 55 € per C6, sei incontri da 90 minuti, nove ore**. Sono le condizioni esplicitamente confermate dall’utente nella sessione dell’11 dicembre, non una deduzione dai vecchi materiali. Le date delle prossime lezioni non sono definite: il pulsante chiede le prossime date e non inventa un calendario o una scadenza.

I sei pulsanti delle prove aprono sei pagine distinte: `/prove/c1/` fino a `/prove/c6/`. Ciascuna contiene la domanda, un invito a provare e la spiegazione integrale in un elemento HTML `details`. La richiesta di date apre un collegamento WhatsApp con corso, costo, incontri e ore già indicati. Nessun messaggio è stato inviato durante le prove.

La pagina `/materiali/` distingue libro, esercizi, notebook e diario. Per il notebook chiarisce che qui sono aperte le fonti del libro, mentre il notebook completo non è navigabile nell’anteprima. Non si trasformano le voci del catalogo bibliografico in un conteggio di documenti effettivamente importati in NotebookLM. L’accesso da un secondo account non è dichiarato verificato.

La pagina `/diario/` presenta quattro tentativi inventati, datati 2, 4, 6 e 9 dicembre 2026. La ripresa avviene tre giorni dopo il tentativo precedente. La dicitura «senza suggerimenti» riguarda gli aiuti registrati nella piattaforma. La nota vicina alla sequenza chiarisce che ripetere lo stesso problema non dimostra il trasferimento ad altri problemi o la preparazione complessiva. Nel bilancio della portata si specifica un liquido incomprimibile, in regime stazionario, in un raccordo senza fughe: non si confondono fughe di fluido e perdite di carico.

Gli altri collegamenti della landing restano pertinenti al loro testo: libro → tre pagine originali; diario → dimostrazione locale; materiali → campioni; docente e recensioni → sezione attribuita alle lezioni di Andrea. I vecchi collegamenti all’app completa degli studenti sono rimossi dal percorso pubblico di questa candidata.

## Libro e fonti

Il libro conserva copertina, immagini delle pagine e PDF originali. Il PDF pubblico è solo l’estratto di tre pagine numerate 72–74; SHA-256 `fad2978f55bdc5cf5951689511c70929e0046cdd874503a5b9fcefda4874a890`. Il manuale completo di 233 pagine non è aggiunto al rilascio. Il numero di pagine è un fatto verificato nella versione del manuale, non una misura dell’efficacia didattica.

La nuova legenda distingue due destinazioni per ciascuna pagina: pagina originale nell’estratto PDF e capitolo pubblico in inglese di College Physics ospitato da BCcampus. Le etichette delle fonti sono «Pressione e profondità», «Pressione relativa, assoluta e manometri» e «Pascal e il rapporto fra forze e aree». La revisione indipendente di `content_audit` ha letto le tre destinazioni pubbliche; non ha cliccato i collegamenti in un lettore PDF. I rimandi a parti del percorso non comprese nell’estratto sono spiegati senza inventare destinazioni pubbliche.

Le sei domande e le rispettive spiegazioni sono quelle della vetrina `08227b5b959fa33e3adceae7f7d6e151e0d5991f`, non i sei item del prodotto modificati nella #407. Il controllo statico confronta i testi con la sorgente precedente, senza alterarne calcoli o ipotesi. La revisione scientifica riguarda solo questi sei campioni; non tutti i quesiti, il libro intero o i notebook.

## Identità, interazioni e struttura del codice

L’incremento conserva la direzione **Quaderno essenziale**: fondo carta, inchiostro scuro, blu, caratteri Baskervville e Work Sans, immagini autentiche, spazi e gerarchie leggibili. La matrice dei riferimenti UI/UX rimane nel dossier canonico di convergenza del coordinatore; il radar precedente è `officina-di-fisica/docs/RESEARCH-RADAR-20261202.md`. I riferimenti motivano le scelte, non costituiscono un benchmark attuale di tutti i prodotti citati.

Il JavaScript dello sfogliatore resta identico alla versione con focus corretto, SHA-256 `676e1da56b2e42b52effed6888e38c3f65f201889f0f3730a78c50232796ca0c`. Il nuovo `offerta.js` ha una sola responsabilità: una comparsa sobria delle sezioni durante lo scorrimento. Il contenuto è visibile per impostazione predefinita. Il controller si attiva solo se supportato, rispetta la preferenza di movimento ridotto anche se cambia durante la visita e rivela il contenuto quando riceve focus. Nessun account, analisi del traffico, libreria client o richiesta a servizi esterni è aggiunto.

I quattro video parlati, i sottotitoli e i controlli audio non sono inclusi. Le dimostrazioni utilizzano testo leggibile e schermate originali; non sono generate nuove immagini scientifiche o voci. Il pacchetto contiene **27 file**, di cui nove pagine HTML. Il manifest completo è in [manifest.json](manifest.json).

Il generatore condivide header, footer, offerta e schede, e separa interazione del libro, comparsa delle sezioni e contenuto degli esempi. `courses.json` registra dati e provenienza dei sei corsi. Questo riduce i punti da modificare quando cambia un’offerta; non dimostra scalabilità quantitativa, prestazioni sotto carico o conformità generale ai principi SOLID.

Il dominio canonico è `https://cric.studio`. Il coordinatore ha verificato HTTPS e corrispondenza dei byte della precedente versione pubblica alle 01:07:43 CET; la relativa ricevuta è nel dossier canonico `convergenza-20261211/domain-cric-studio.json`. Il cambio di dominio non costituisce una prova di pubblicazione di questo incremento.

## Prove riproducibili

Il [rapporto statico](static-report.json) verifica nove pagine, 201 riferimenti locali, frammenti, risorse, unicità degli ID, sei testi scientifici invariati, sei offerte e messaggi contestuali, manifest e perimetro dei PDF. Esito: **PASS, zero errori**. Le destinazioni esterne non sono incluse nel controllo automatico locale.

Il [rapporto browser finale](browser/report.json), terminato alle **01:25:50 CET**, registra **45/45 controlli PASS** sulla candidata del manifest `e206aea92e313d810e71cd8d6b9e9840b7a68411b3830c51209546c95c5625b5`. Usa Chromium nuovo e senza profilo utente. Verifica quattro viewport (1440×1000, 768×1024, 390×844, 320×720), prezzi e incontri nella prima schermata, schede, pagine di prova, apertura delle soluzioni, diario, materiali, assenza di overflow, movimento ridotto iniziale e modificato, assenza di JavaScript, PDF e richieste esterne.

Il primo [rapporto browser](browser/first-run/report.json) resta conservato con **43 controlli superati su 44**. L’unico errore è nella chiamata prematura a `image.decode()` della terza pagina del libro su desktop.

La [verifica mirata del libro](browser/book-recheck.json) attende che ciascuna immagine risulti caricata prima di decodificarla: tutte le pagine 72–74, le frecce e il focus al limite passano; le tre immagini sono 738×1080 e le richieste restituiscono 200. I byte dell’applicazione sono identici fra primo controllo e verifica mirata. Non si riscrive il primo rapporto come se fosse stato interamente verde.

Il primo screenshot mobile del libro ha colto la copertina durante la transizione e non è accettato come vista finale. La [verifica mobile mirata](browser/book-recheck-390.json) attende anche la fine della transizione e conserva una nuova schermata. Il controllo dei nomi accessibili trova lo spazio fra le parti separate da `br` in tutti i dieci titoli principali: non è stato necessario modificare alla cieca il testo estratto.

La review indipendente di `science_quality` ha segnalato un caso limite del nuovo controller: un focus programmatico con `preventScroll` rivelava il contenitore più vicino, ma poteva lasciare trasparente un contenitore antenato. La [contraprova](browser/reveal-focus-baseline.json) lo riproduce; non lo presenta come un guasto visivo osservato durante la normale tabulazione. Il controller ora rivela tutti gli antenati pertinenti. La regressione è inclusa nei 45 controlli finali. Rispetto alla prima candidata cambia soltanto `assets/offerta.js`, ora SHA-256 `440ca6637f47bb08ab9c1e15c0390b7b22720869452a40fb9d4ca505fb363579`; i contenuti, gli stili e gli altri 26 file sono identici.

Sono state osservate direttamente le schermate di tutti e quattro i viewport, le sei schede, un esempio desktop e uno a 320 px, materiali, sequenza del diario e libro aperto. La [ricevuta visiva](browser/visual-review.json) distingue le immagini osservate da quelle non accettate come stato finale. Le prove non certificano WCAG, lettori di schermo, Safari/Firefox, telefoni fisici, apprendimento, conversione commerciale o browser sull’origine pubblica di questo incremento.

### Ricostruire la consegna verificata

Dal dossier:

```bash
python3 build.py /percorso/nuovo-output
```

Il builder rifiuta destinazioni esistenti, controlla il perimetro e tutte le impronte, e copia soltanto i 27 file in `site/`. La radice risultante è la sola directory distribuibile; rapporti, screenshot e manifest non vanno pubblicati come sito.

Per rigenerare editorialmente a partire dalla versione precedente:

```bash
python3 ../fruibilita-20261211/build.py /percorso/base39
python3 create_candidate.py /percorso/base39 /percorso/nuovo-bundle
python3 verify_static.py /percorso/base39
```

`create_candidate.py` confronta l’intera base con [source-manifest.json](source-manifest.json), genera un bundle nuovo e conserva i testi dei sei esempi. Sono stati provati separatamente assemblaggio e rigenerazione: entrambi producono le stesse 27 impronte della candidata. Gli orari nei metadati della rigenerazione cambiano; i file del sito no.

I runner del browser documentano il runtime realmente usato sul Mac autorizzato: Node 24, Playwright 1.60, Chromium 148. Il server isolato serve questa candidata su `http://127.0.0.1:3184/`; non usa profili o cookie dell’utente. Il coordinatore possiede memoria, dominio e autorizzazione al rilascio. Nessuna modifica alla #405, al manuale integrale o alle protezioni globali è parte di questo incremento.
