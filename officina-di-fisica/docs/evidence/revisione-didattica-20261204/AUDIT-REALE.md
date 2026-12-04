# CRIC · audit dell’esperienza realmente servita

**4 dicembre 2026. Esito: la richiesta di revisione radicale è sostenuta da problemi osservabili nell’esperienza corrente. L’audit non costituisce accettazione del prodotto.**

La difficoltà principale è la discontinuità fra scegliere un materiale, capire un passaggio, usare uno strumento e ritrovare il proprio lavoro. CRIC possiede già numerose capacità utili, ma lo studente deve conoscere la loro organizzazione per usarle insieme. Nell’esempio di galleggiamento il calcolo corretto occupa poche righe, mentre la navigazione richiede distinguere lezione, esempio, simulazione, banco, strumento, caso, raccolta e quaderno.

Questa è una revisione esperta delle schermate, svolta assumendo il compito di un nuovo studente. **Non sono stati osservati studenti reali, misurati tempi di apprendimento o raccolti giudizi di usabilità da partecipanti.** I problemi descritti sotto sono osservazioni riproducibili; il loro effetto sull’apprendimento resta una valutazione progettuale da verificare nella preview.

## Ambito e provenienza

- Inventario dal router e dal compositore effettivo del canone `officina-di-fisica@77ce411db3b95afd45cb2a3ebe51588cbdded07c`. Il client effettivo è composto da `multidiscipline/frontend.py`; il solo file statico non rappresenta tutte le superfici servite.
- Audit interattivo sul servizio locale `http://127.0.0.1:4173/`, browser Chrome cloud, desktop. Le immagini hanno larghezza 1348–1363 pixel; le catture complete hanno altezza variabile. Questo dossier non attesta una revisione mobile o cross-browser della base.
- Catture iniziali del coordinatore: **01** e **09–12** sul canone locale; **02–08** sul dominio pubblico `https://officina-di-fisica.vercel.app`. Catture **13–51** del secondo reviewer sul canone locale, nella sessione demo già aperta: ricerca, pagine C2, banchi, casi/raccolte, allenamento, diario, esame C6, fonti, area autore e lettore.
- Percorso delle prove: [`schermi/`](schermi/). I numeri nei riferimenti sono i prefissi dei file JPEG; il [manifest](audit-manifest.json) associa URL, nome file, hash e osservazione. L’[inventario](INVENTARIO-SCHERMATE.md) distingue ogni famiglia e gli stati ancora non provati.
- Nessuna modifica al Core, pubblicazione sul dominio, ordine o comunicazione a destinatari. Il reviewer ha creato soltanto dati sintetici nell’istanza locale: un caso, una raccolta, un collegamento locale e due attività di prova. L’area autore è rimasta protetta.

**Differenza pubblica confermata dal coordinatore:** la cattura 05 di E001 è del dominio pubblico e mostra ancora il collegamento «La quarta potenza», corretto successivamente nel canone. Non è una prova di regressione di `77ce411d`. La versione pubblica documentata è `ac3084e0`, ma la SHA del dominio non è stata riletta con health durante questa sessione: le catture 02–08 attestano lo stato visivo pubblico, non una nuova verifica di quella SHA.

## Riscontri che orientano la revisione

### 1. L’ingresso chiede di scegliere un’organizzazione prima di capire un argomento

La copertina propone «Scegli un percorso» ed «Esplora le risorse», insieme a un ingresso per chi insegna. Il corso Fluidi aggiunge nove tab e tre percorsi iniziali: «Capire e imparare», «Formule inverse e grafici», «Esercizi e recupero». La pagina Materie contiene una sola materia installata ma richiede comunque un passaggio per aprirne i corsi. Più avanti compaiono anche «Preparazione rapida» e «Simulazioni 3D» come ingressi autonomi. **Prove: 01,02,08,21,43,46.**

Non si tratta soltanto di numero di pulsanti. Diverse scelte chiedono allo studente di conoscere già il tipo di attività che gli serve. Nelle pagine visitate manca un unico invito dominante del tipo «Scopri quanta parte del legno resta fuori dall’acqua» che porti direttamente a un compito comprensibile.

**Decisione da provare:** ingresso per domanda o obiettivo; una sola continuazione didattica principale. Cataloghi e strumenti restano raggiungibili per chi li cerca, ma non diventano prerequisiti della prima lezione. Il percorso pilota deve iniziare dal fenomeno, prima della tassonomia.

### 2. Gli indici aiutano a trovare risorse già note, meno a decidere cosa studiare

L’indice degli esempi presenta 21 titoli distribuiti in tre gruppi. L’indice degli esercizi espone 40 voci del primo gruppo e altri due gruppi da 50 e 10. L’esempio E007 compare come «La parte che emerge»; non è accompagnato da un obiettivo concreto, prerequisiti o un motivo per affrontarlo in quel momento. Il catalogo C2 delle simulazioni presenta 41 attività in 10 lezioni. **Prove: 16,17,21.**

La ricerca «quanto legno resta fuori dall’acqua» non restituisce risultati. Con «galleggiamento» ne restituisce tre: Q038, la simulazione sulle condizioni di galleggiamento e L004. E007 non compare fra quei tre. È un piccolo esperimento di reperibilità, non una misura complessiva della ricerca. **Prove: 13–14.**

**Decisione da provare:** collegare il percorso pilota con il lessico del compito e con una continuazione contestuale. Non trasformare subito questo rilievo in un progetto di ricerca semantica: l’espansione funzionale è sospesa e la priorità è rendere il primo percorso direttamente trovabile.

### 3. E007 dà il risultato corretto senza accompagnare tutti i passaggi necessari

La versione completa di «La parte che emerge» presenta il problema, una figura, due frasi sull’equilibrio, l’equazione delle forze già sostituita e il calcolo finale. I simboli `ρ_f`, `ρ_b`, `g`, `V_i` e `V` compaiono concentrati nella formula. Si passa da `ρ_f g V_i = ρ_b g V` a `(800/1000)450=360 cm³`, senza mostrare separatamente la cancellazione di `g`, la divisione per la densità dell’acqua, il motivo per cui le densità possono essere rapportate senza convertire 450 cm³ in metri cubi, e il significato fisico dell’80%. **Prove: 11,49–50.**

La lezione L004 contiene un’intuizione utile: sostituire mentalmente il corpo con il volume di liquido escluso. Definisce parte dei simboli e dichiara ipotesi e limiti. Tuttavia, anche qui l’uguaglianza `S=P` conduce direttamente al rapporto tra volumi e densità. La figura è unica; i tre collegamenti a laboratori interrompono il filo fra paragrafi e formule. **Prove: 31–32.**

La modalità «Un passaggio alla volta» divide il contenuto in due schermate. Nel primo passaggio sono già presenti figura, spiegazione ed equazione sostituita. Segmentare le stesse righe non crea i passaggi mancanti. La vista «Leggi in breve» mostra subito `450−360=90 cm³`, mentre l’origine del 360 rimane sotto «Modello e passaggi», chiuso. **Prove: 50–51.**

**Decisione da provare:** mantenere la domanda 450 cm³ / 800 kg·m⁻³ / 1000 kg·m⁻³, ma costruire il ragionamento dall’acqua spostata alle forze, dall’equilibrio al rapporto, dal rapporto al volume immerso e infine a quello emerso. Ogni simbolo deve essere introdotto nel momento d’uso. Figure successive devono rendere visibili ciò che conta per il peso e ciò che conta per la spinta. La lettura rapida può diventare una sintesi finale; non deve sostituire la spiegazione.

### 4. Il laboratorio è disponibile, ma non sempre parla dello stato visibile

Nel banco guidato SIM-C2-L004-03 la previsione chiede cosa succede aumentando la densità da 250 a 800 kg/m³. Dopo aver scelto «Aumenta», il testo spiega il confronto 25%→80%, mentre il banco e le letture continuano a mostrare 250 kg/m³ e 25%. Questo non dimostra un errore del modello: indica che il confronto raccontato e lo stato interattivo visibile sono diversi, senza una transizione didattica abbastanza evidente. **Prove: 22–23.**

Nel momento «Comprendi», la scorciatoia numerica è «250 / 10 =25%». Il rapporto con 1000 e la moltiplicazione per 100 non vengono esplicitati in quel punto. Seguono sei letture, i cursori e un’altra sezione di confronto A/B. Il banco ha un valore concreto, ma lo studente deve ricostruire da solo il collegamento fra formula, percentuale, figura e controlli. **Prova: 24.**

Il laboratorio precedente «La quarta potenza» usa ancora un altro schema: previsione libera, cinque momenti, tavola e indicatori già esposti, incluso Reynolds. L’attività guidata della simulazione e il laboratorio precedente hanno quindi modalità simili ma non identiche. **Prova: 39.**

**Decisione da provare:** una variazione alla volta, nello stesso tratto della spiegazione. Prima prevedere; poi modificare davvero lo stato; infine mettere accanto previsione, misura e motivo del risultato. Le tabelle complete e il confronto avanzato restano disponibili al tutor, senza precedere il primo ragionamento dello studente.

### 5. «Salva nel quaderno» e «Il mio studio» non conducono allo stesso riepilogo

Il caso sintetico è stato salvato dal banco con nome e osservazione, quindi riaperto. Valori 250 kg/m³, 450 cm³ e nota erano conservati. La riapertura ha mostrato «Uso libero · Esplora», non il momento «Comprendi» dal quale era avvenuto il salvataggio: il caso nativo conserva condizioni e nota, non l’intera posizione didattica. **Prove: 25–26.**

In «Il mio studio» il caso non compare. La pagina mostra invece letture, risultati osservati, osservazioni di laboratorio e attività consegnate; la riga «Osservazioni di laboratorio salvate» vale 0 anche dopo quel caso. Il caso è raggiungibile da «Le mie raccolte». Le due cose sono tecnicamente distinguibili, ma la promessa «Salva nel quaderno» rende plausibile aspettarsi di trovarle nel quaderno generale. **Prove: 27,36.**

La raccolta funziona: creazione, aggiunta di un caso, salvataggio e apertura del collegamento locale sono riusciti. La vista condivisa non mostra la nota personale del caso. La vista del proprietario, però, riunisce casi, assegnazione via email, modifica, ordine dei casi e attivazione del collegamento. **Prove: 28–30.**

**Decisione da provare:** una promessa esplicita e verificabile di ripresa nel percorso pilota. Il titolo, l’ultima risposta, l’osservazione e le condizioni del modello devono riapparire nel posto indicato al momento del salvataggio. Si riusa il contratto Core senza inventare un secondo registro. Condivisione e gestione docente rimangono capacità distinte, da presentare quando servono.

### 6. Il riscontro dell’errore è presente, ma il recupero si distribuisce in molte destinazioni

Nell’allenamento adattivo C2 è stata inserita deliberatamente la risposta 3 Pa·s invece di 0,3 Pa·s a un quesito di viscosità. Il riscontro mostra una riga di calcolo e chiarisce che dividere per s⁻¹ equivale a moltiplicare per secondi. Poi propone rilettura, un altro problema, un laboratorio e continuazione dell’attività. Il testo «Identifica quale grandezza è il coefficiente di proporzionalità» non discute il possibile errore di fattore dieci. **Prove: 33–35.**

Il diario conserva la risposta originale e fornisce collegamenti di recupero. Presenta prima «Passaggio algebrico», quindi tre pannelli: «Rivedi la tua risposta», «Passaggi del recupero», «Tentativi e aiuti». I passaggi conducono a prerequisito, spiegazione, simulazione, auto-spiegazione e caso nuovo. Aprendolo dopo C2, il percorso selezionato inizialmente è C6. **Prove: 37–38.**

**Decisione da provare:** nell’esempio pilota tenere vicini errore, motivo e seconda prova. Una risposta numerica non basta a conoscere il ragionamento dello studente: il feedback deve proporre un’interpretazione plausibile e verificabile, senza attribuirgli con certezza una diagnosi. Il problema nuovo deve distinguersi chiaramente dall’esempio appena spiegato.

### 7. Le parole tecniche interne compaiono prima che aiutino a decidere

Il quaderno parla di «famiglie autonome», «evidenze recenti», «prima evidenza» e risposte «assistite». Il laboratorio chiarisce ripetutamente che l’esplorazione non registra una competenza. Queste distinzioni proteggono la correttezza del sistema, ma occupano parte della lettura principale. **Prove: 22–24,30,36.**

Nel C6, dopo aver registrato una risposta, compare «È disponibile una correzione», con il bottone «Salva correzione»: significa che lo studente può cambiare una volta la propria risposta, mentre «correzione» può anche essere interpretata come soluzione disponibile. La soluzione è rimasta nascosta fino alla consegna, poi è apparsa correttamente. **Prove: 40–42.**

**Decisione da provare:** parole che descrivano l’azione e il contenuto: «Puoi cambiare questa risposta una volta», «La tua previsione», «Quello che hai osservato», «Riprendi da qui». Le distinzioni tecniche restano verificabili in dettaglio, senza diventare la prima spiegazione del lavoro dello studente.

## Capacità utili da conservare

Non tutto richiede sostituzione. L004 offre un’intuizione fisica e dichiara alcune ipotesi. La pagina metodo dispone di definizioni delle grandezze e grafici progressivi. Il caso nativo conserva nota e condizioni, la raccolta condivisa separa la nota personale e l’esame trattiene le soluzioni fino alla consegna. L’attività consegnata è riapribile dal quaderno e l’errore resta nel diario. La pagina PDF è essenziale e presenta due link chiari. **Prove: 15,20,25–26,30,32,35–38,41–42.**

Il lavoro di revisione deve ricomporre queste capacità intorno al compito didattico, preservando identità, diritti, versioni, ricevute e interoperabilità. La riduzione dei contenitori non richiede ridurre il patrimonio del prodotto.

## Limiti effettivi dell’audit

Le 34 famiglie sono censite nell’inventario, ma **non tutte le loro varianti sono state percorse**. Non dichiarare «tutte le schermate approvate» sulla base di 51 immagini.

- Area autore: raggiunto il gate che richiede il collegamento personale della redazione. Nessuna credenziale cercata o inserita; editor, amministrazione ed edizioni interni non osservati. Prova 45.
- Assegnazioni: vista vuota delle consegne ricevute, form e raccolta condivisa ispezionati. Nessun destinatario e nessuna consegna inviata; non valutata la ricevuta lato studente.
- Autenticazione reale, recupero credenziali, vendita/ordini, revoca e incompatibilità dei casi: non eseguiti. Il demo era già attivo.
- PDF: vista dei collegamenti ispezionata; file scaricati, stampa e impaginazione non riletti in questo audit.
- Audio: il browser dichiara assenza di voce italiana locale. Pannello e trascrizione disponibili nell’UI; qualità vocale non valutata. Prova 49.
- Nessuna altra materia appare installata nel catalogo; non è stata creata per coprire artificialmente una route. Prova 46.
- Nessuna prova mobile, offline, scadenza sessione, resume fra dispositivi o matrice dei browser sulla base. I test precedenti conservano soltanto il loro perimetro documentato.
- Nessuna verifica esterna della vigenza delle regole d’esame: la pagina Fonti è stata esaminata come interfaccia, senza assumere le sue dichiarazioni come nuova ricerca normativa. Prova 44.

## Che cosa deve dimostrare la preview

Il confronto deve usare lo stesso problema e lo stesso risultato atteso, con almeno due strutture funzionanti. La prima ipotesi può essere una lettura continua con strumenti dentro il testo; la seconda una sequenza guidata che ricostruisce figura e ragionamento, mantenendo visibile il contesto. Entrambe devono arrivare a una prova nuova e alla ripresa reale del lavoro.

Il criterio è sapere in ogni momento che cosa sto cercando, perché faccio questo passaggio, che cosa posso cambiare e dove ritroverò ciò che ho fatto. La preview può essere consegnata come proposta verificata tecnicamente; la revisione resta aperta fino alla valutazione diretta di Andrea sulla versione utilizzabile.
