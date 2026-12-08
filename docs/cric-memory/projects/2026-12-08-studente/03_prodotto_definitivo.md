# Prodotto definitivo proposto — CRIC

**Specifiche di riferimento v1, 8 dicembre 2026.** Requisiti da verificare nel consumer reale. Fonti pedagogiche in [02](02_evidenze_didattiche.md), scenario completo in [02b](02b_percorso_studente_e_validazione.md), codice già disponibile in [06](06_riuso_architettura.md).

## 1. Persona, problema, risultato

Il pubblico iniziale è lo studente del semestre aperto che deve recuperare abilità circoscritte di fisica: può bloccarsi su proporzioni e algebra, sulla scelta del modello oppure sul trasferimento a un testo diverso. Non presumere che tutti partano da zero o che ogni errore derivi da una lacuna concettuale.

Il prodotto offre **microcorsi con un docente e continuità dello studio fra gli incontri**. La misura di utilità è affrontare un nuovo problema equivalente senza aiuti, anche a distanza. Visite, tempo nell'app e risposte corrette dopo aver letto la soluzione sono informazioni diverse.

## 2. Un ingresso, tre sezioni, cinque viste

| Navigazione stabile | Contenuto | Azione principale |
|---|---|---|
| **Oggi** | Una ripresa consigliata, motivo, durata orientativa, prossimo incontro | Riprendi da qui |
| **Microcorsi** | Catalogo C1–C6 e corsi frequentati; dentro ciascuno lezioni e materiali selezionati | Apri la lezione / guarda il programma |
| **Il mio quaderno** | Tentativi, dubbi e riprese; archivio completo in secondo piano | Riprova / scegli cosa condividere |

Le cinque viste operative sono Oggi, Corso, Lezione, Esercizio e Quaderno. Non diventano cinque menu concorrenti. Materiali, Notebook e sequenza live sono sotto il corso o il passaggio pertinente. Ricerca e impostazioni restano funzioni secondarie.

**Prima visita:** si può vedere una demo pubblica con un problema originale revisionato senza creare un account. Per salvare un percorso personale si usa l'identità già prevista dal prodotto. Lo studente indica il corso o il tema e può iniziare da una breve attività; niente questionario anagrafico lungo. Senza dati, Oggi mostra «Cominciamo da un esempio», non una falsa diagnosi.

**Ritorno:** il caso si riapre nel punto salvato con distinzione fra bozza, risposta inviata e risultato. Se il salvataggio fallisce, l'interfaccia lo dice e permette di riprovare senza perdere la bozza. Un cambio account o una revoca non deve mostrare il quaderno precedente.

## 3. Il ciclo didattico

1. **Primo passo.** Lo studente riconosce grandezze, fenomeno o relazione prima del calcolo. Sono ammessi scelta multipla, completamento e risposta numerica. Una spiegazione libera può essere annotata senza fingere una valutazione automatica affidabile.
2. **Chiarimento.** Se la risposta non torna, una domanda breve separa ipotesi plausibili: non conosco la relazione, non so usarla, ho sbagliato il calcolo, ho interpretato male il testo. Anche «Non so» è valido. L'etichetta del quesito rimane un'ipotesi modificabile.
3. **Recupero.** Una spiegazione essenziale e un esempio svolto mostrano perché ogni passaggio è necessario. Un prerequisito compare nel punto d'uso e torna al problema originale.
4. **Riduzione degli aiuti.** Prima si completa un passaggio mancante, poi si affronta una variante senza soluzione aperta. Chiedere aiuto resta possibile, ma il risultato è registrato come assistito.
5. **Ripresa differita.** Un problema nuovo sulla stessa abilità permette di distinguere memoria della risposta e apprendimento. Il sistema propone una data e lo studente può rinviare.

Non tutti devono attraversare l'intera sequenza: chi dimostra autonomia procede; chi non capisce la spiegazione non viene punito con altri dieci quiz uguali. Il rimando al docente resta disponibile durante il recupero.

## 4. Diario automatico, linguaggio non giudicante

La scheda personale conserva il tentativo e propone il prossimo passo, senza chiedere una relazione scritta obbligatoria dopo ogni errore. Campi visibili: argomento, problema, passaggio da chiarire, aiuti usati, risorsa pertinente, prossima ripresa. Data, versione e provenienza sono recuperabili.

Stati distinti: **Da chiarire · Riuscito con un aiuto · Riuscito da solo · Riuscito di nuovo a distanza**. Sono etichette descrittive, non certificazioni definitive di padronanza. `reviewedAt` e `delayedAt` del codice attuale hanno condizioni diverse e non vanno appiattiti.

Per un errore proveniente da altre piattaforme, la scheda mostra «Segnalato da te» oppure «Importato da…». Non inventa risposta, aiuti, difficoltà o punteggio se il fornitore non li restituisce. Per il recupero usa materiale originale pertinente, senza duplicare una banca proprietaria.

## 5. Adattività: algoritmo iniziale e sviluppo avanzato

La prima versione estende le regole già presenti. Un grafo di abilità esplicito collega pochi prerequisiti realmente utili, non un modello psicologico della persona. Ogni suggerimento mostra un motivo comprensibile e può essere cambiato.

| Evidenza disponibile | Prossima azione proposta |
|---|---|
| Primo errore, causa ambigua | Un chiarimento breve; nessuna diagnosi definitiva |
| Prerequisito dichiarato o confermato da più segnali | Recupero breve, esempio e ritorno al problema |
| Corretta con indizio o soluzione consultata | Nuova variante con meno aiuti |
| Corretta autonoma su variante | Ripresa differita, evitando esposizione anticipata alla soluzione |
| Corretta autonoma differita su nuova famiglia | Ridurre la frequenza e alternare ad altri principi |
| Errori ripetuti nonostante recupero | Cambiare rappresentazione e offrire aiuto umano |
| Dato importato incompleto | Non aggiornare una stima forte; chiedere solo il dato necessario |

Un quesito contestato o con correzione dubbia viene segnalato per revisione e sospeso dalle inferenze sullo studente: prima si verifica il contenuto. Per i dati validi, la coda ordina: blocco scelto dallo studente, recupero necessario per la lezione imminente, riprese scadute, varietà di abilità. A parità sceglie il problema meno esposto che rientra nel tempo disponibile. Mostra una proposta principale e, al massimo, due alternative. Se il tempo non basta, salva il punto senza accumulare colpa o arretrati infiniti.

Gli intervalli iniziali, ad esempio tre giorni dove già previsto dal codice, sono **euristiche configurabili**. Non sono il calendario ottimale dimostrato per ogni studente. Anche i primi pesi e criteri di ordinamento restano espliciti e verificabili.

**Adattività avanzata, priorità alta:** migliorare la stima delle abilità e la selezione delle varianti usando eventi affidabili di più contesti. Il primo esperimento confronta regole semplici e una proposta più sofisticata a materiali e tempo comparabili. Si adotta un modello probabilistico solo se calibrazione, qualità dei dati e vantaggio osservato giustificano la complessità. Un LLM non decide da solo che uno studente «sa» un argomento.

## 6. Il microcorso mentre Andrea insegna

Andrea apre quattro finestre: una domanda sul precedente incontro all'inizio e tre dopo gli esercizi. L'interfaccia non genera interruzioni durante il parlato. Tempi e possibilità di saltare si adattano alla classe; quattro è la scelta didattica concordata, non un numero scientificamente ottimale.

Sul dispositivo dello studente compare la domanda, poi un feedback chiaro. Il tentativo entra nello stesso quaderno usato a casa. Un recupero lungo viene proposto per dopo l'incontro o aperto da Andrea: non allontana automaticamente lo studente dalla spiegazione corrente. La pagina della lezione conserva la **sequenza degli snodi**: problema iniziale, spiegazione, esempio, dubbio utile, esercizio, collegamento di ripresa. Non serve registrare ogni parola per avere continuità.

Il pannello di Andrea mostra risposte aggregate, argomenti problematici e denominatori. Con poche risposte può mostrare soltanto «3 risposte su 7 arrivate»; espone una distribuzione quando il gruppo e la combinazione dei dati lo consentono. Evita classifiche, nomi, filtri che isolano una persona e pannelli individuali ordinari. Nessuna soglia arbitraria viene presentata come garanzia di anonimato. La separazione del ruolo docente non equivale ad affermare che nessun amministratore tecnico possa accedere ai dati: accessi tecnici e responsabilità vanno definiti e limitati.

«Chiedi ad Andrea» permette allo studente di scegliere il passaggio e vedere cosa sta condividendo prima dell'invio. Il contatto deve seguire un canale realmente disponibile e orari dichiarati. Non crea messaggi automatici o assistenza illimitata.

## 7. Sei corsi e sei ambienti di fonti

Il catalogo conserva C1 strumenti matematici/meccanica, C2 fluidi, C3 termodinamica, C4 elettricità/magnetismo, C5 onde/ottica/radiazioni, C6 ripasso. Ogni pagina esplicita abilità in ingresso, risultati circoscritti, programma, incontri, docente, materiali, supporto e prezzo confermato. Nessuna promessa di recuperare tutta la fisica da zero in poche ore.

Ogni pacchetto Notebook contiene un indice leggibile, fonti selezionate e versionate, spiegazioni revisionate, esempi, glossario e domande guida. Il notebook serve ad approfondire. La prova di apprendimento tracciata torna nel quiz CRIC finché non è dimostrato un canale affidabile per i risultati nativi. La scelta precisa del ruolo commerciale di C6 resta da confermare.

## 8. Requisiti trasversali e accettazione

| Area | Criterio osservabile |
|---|---|
| Contenuto | Obiettivo, prerequisiti, grandezze/unità, ipotesi fisiche, passaggi motivati, soluzione e variante controllati da un revisore identificato |
| Figure | Stesso caso del testo, proporzioni/frecce giustificate, didascalia e alternativa testuale; niente figura generativa usata come prova |
| Accessibilità | Tastiera, focus, contrasto, testo ridimensionabile, formule leggibili, layout stretto e stato non espresso solo dal colore |
| Continuità | Salvataggio, reload, back, sessione scaduta, errore di rete e revoca provati sullo stesso candidato |
| Dati | Un tentativo scritto una volta, fonte/versione, aiuti distinti, ruoli applicati anche dall'API |
| Privacy | Finalità e base giuridica esplicitate, minimo dato necessario, conservazione definita, esportazione/cancellazione; condivisione individuale volontaria |
| Notifiche | Opt-in, orario scelto, riepilogo sobrio, rinvio/disattivazione; permessi e recapito provati sul browser effettivo |
| Utilità | Compito nuovo immediato e differito; registrare aiuti, tempo, abbandoni e livello iniziale |

Per le notifiche l'MVP può iniziare dalla coda dentro l'app: push desktop e collegamenti ad altre app sono incrementi da collaudare, senza promettere consegna universale. Il prodotto studente resta utilizzabile quando il Mac del docente è spento.

I requisiti privacy seguono i principi di finalità, minimizzazione e protezione del [GDPR](https://eur-lex.europa.eu/legal-content/IT/TXT/?uri=CELEX%3A32016R0679), in particolare artt. 5, 6, 13, 25 e 32. L'autorizzazione dello studente non attribuisce diritti sui contenuti di un editore.

La regia automatica, una nuova app macOS e un modello personale non sono dipendenze di questo ciclo. Il prodotto non è dichiarato pronto finché i comportamenti pertinenti non sono realmente raggiungibili e verificati.
