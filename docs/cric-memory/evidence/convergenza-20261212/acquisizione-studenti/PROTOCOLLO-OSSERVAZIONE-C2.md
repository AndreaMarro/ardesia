# Protocollo C2: comprensione, uso e trasferimento vicino

**Versione 1 · 12 dicembre 2026 · Pronto per l'uso, nessuna osservazione raccolta in questa attività.** Preparato da `learning_evidence` mediante ricerca mirata con SciSpace e Consensus. Attività del nodo esistente `WORK-LEARNING-OBSERVATION`, in parallelo al marketing e al consolidamento tecnico.

## Scopo e perimetro

Osservare se uno studente comprende l'offerta, riesce a provare un esercizio, riconosce il ruolo del diario e applica un'idea a un esempio nuovo. Non certifica efficacia CRIC. Un primo giro di 3–5 studenti del pubblico previsto è una scelta operativa per ottenere feedback rapidamente, non una numerosità scientificamente sufficiente. Distinguere studenti già seguiti da nuovi contatti: la risposta di persone già vicine ad Andrea non dimostra domanda generale.

La sessione dura indicativamente 18 minuti sul telefono del partecipante. Concordare l'osservazione e la registrazione delle note nel sistema privato autorizzato, senza riprese o invii automatici impliciti. Le misure didattiche e commerciali restano separate. La mancanza di partecipanti in un connettore non prova assenza di clienti negli altri sistemi.

## Sessione sul telefono

### Minuti 0–3: capire l'offerta senza spiegazione preliminare

Consegna: «Guarda questa pagina come faresti normalmente. Che cosa offre, per chi, quanto costa e quale impegno richiede? Da dove inizieresti?»

Annotare parole usate, primo clic, errore o blocco e aiuto. Chiave dell'offerta: microcorsi online live con Andrea; C1–C5 a 39 €, quattro incontri da 90 minuti; C6 a 55 €, sei incontri da 90 minuti; materiali inclusi. Calendario solo se realmente confermato, altrimenti richiesta informazioni. Non correggere prima di aver registrato la comprensione iniziale.

### Minuti 3–5: item A diagnostico, senza appunti

«Due recipienti aperti contengono acqua ferma. Il punto P è 20 cm sotto la superficie nel primo, Q 40 cm sotto la superficie nel secondo. Densità 1000 kg/m³, g = 10 m/s². Confronta la pressione in eccesso rispetto all'atmosfera nei due punti e spiega la scelta.»

**Chiave riservata all'osservatore:** ΔpP = 2000 Pa = 2 kPa; ΔpQ = 4000 Pa = 4 kPa. Q ha il doppio perché conta la profondità verticale per lo stesso liquido fermo. Registrare la prima risposta, distinguendo errore di calcolo e concettuale. Segnare se l'idea era già padroneggiata: un risultato iniziale al massimo limita la possibilità di osservare miglioramenti.

### Minuti 5–10: prova C2 e feedback specifico

Chiedere di trovare la prova sui fluidi e svolgerla usando i controlli reali disponibili. Osservare prima di suggerire. Fornire poi feedback su ipotesi di liquido fermo, profondità verticale, densità e distinzione pressione relativa/assoluta. Chiedere di spiegare con parole proprie il passaggio che prima mancava.

Usare l'URL verificato della prova e annotare SHA o deployment. Se la correzione Stevino della [PR #444](https://github.com/AndreaMarro/ardesia/pull/444) non è pubblicata, usare una preview corretta verificata oppure la scheda didattica corretta. Distinguere l'osservazione della landing pubblica dalla prova didattica su altro artefatto. Non presentare NotebookLM come collegamento già funzionante senza prova del percorso. Questa scelta non sospende il marketing degli elementi corretti.

### Minuti 10–13: item B nuovo, senza soluzione davanti

«Due recipienti separati e aperti alla stessa atmosfera contengono liquidi fermi. A: acqua, densità 1000 kg/m³, punto a 0,40 m. B: olio, densità 800 kg/m³, punto a 0,50 m. g = 10 m/s². Quale punto ha maggiore pressione in eccesso rispetto all'atmosfera? Spiega prima del calcolo.»

**Chiave:** pressioni uguali, 4 kPa ciascuna, poiché 1000 × 0,40 = 800 × 0,50. La maggiore profondità compensa la minore densità. È trasferimento vicino a un esempio nuovo, non misura di competenza generale né prova causale dell'efficacia.

### Minuti 13–16: comprendere il diario

Dalla demo chiedere: «Quale voce racconta un tentativo già fatto? Quale indica qualcosa da riprendere? Che cosa faresti ora?» Annotare se distingue passato e richiamo futuro e trova il percorso.

In demo registrare comprensione del diario, non «errore personale salvato». Persistenza e riapertura richiedono una prova distinta nel prodotto con account autorizzato. Non simulare un salvataggio reale né usare tentativi sintetici come risultati di studenti.

### Minuti 16–18: prossimo passo e obiezione

«Dopo quello che hai visto, cosa faresti adesso? Che informazione ti manca per decidere?» Annotare obiezione esatta e corso d'interesse. Un clic WhatsApp è apertura del contatto; una richiesta conta quando ricevuta; un'iscrizione o un pagamento solo quando confermati. L'intenzione verbale non è un acquisto.

## Richiamo concordato dopo 48–72 ore

L'intervallo è scelto operativamente, non validato per CRIC né dichiarato ottimale. Concordare la disponibilità senza invii automatici.

**Item C, senza rivedere la soluzione:** «Un recipiente aperto contiene acqua ferma. P è 30 cm sotto la superficie. Si usa un recipiente due volte più largo, mantenendo lo stesso liquido e P alla stessa profondità verticale. La pressione in eccesso cambia? Se invece la profondità diventa 60 cm, che cosa cambia? g = 10 m/s².»

**Chiave:** larghezza irrilevante alla stessa profondità, 3 kPa; profondità doppia, 6 kPa. Per il confine di validità chiedere: «La stessa conclusione vale automaticamente in un tubo dove il liquido scorre?» No: l'ipotesi idrostatica è assente; velocità, dislivelli e perdite possono contare. Non richiedere Bernoulli o Poiseuille se non sono stati insegnati.

Registrare ore effettive trascorse ed eventuale studio intermedio dichiarato. Mancata risposta significa follow-up mancante, non risposta errata.

## Rubrica: dimensioni distinte per ogni item

| Dimensione | 0 | 1 | 2 |
| --- | --- | --- | --- |
| Modello fisico | Assente o errato | Parziale | Coerente con liquido fermo e profondità |
| Relazione e ragionamento | Errati | Parziali | Corretti e spiegati |
| Calcolo e unità | Errati | Errore isolato | Corretti |

I punteggi e il livello d'aiuto riguardano la **prima risposta a ciascun item prima del successivo feedback**, identificata dai campi `first_*` del registro. La risposta revisionata resta in un campo testuale distinto; non si calcola qui un punteggio post-feedback. Non sommare a un «livello di preparazione». Aiuto separato: **H0** nessuno, **H1** solo navigazione o chiarimento della consegna, **H2** indizio concettuale, **H3** procedura o soluzione mostrata. Registrare prima risposta e risposta dopo feedback senza sovrascrivere. Per UX usare completato senza aiuto, con aiuto, non completato oppure non osservato. Il tempo è frizione osservata, non abilità.

Errori: `E-MODEL` modello, `E-DEPTH` profondità, `E-DENSITY` densità, `E-REFERENCE` riferimento atmosferico, `E-UNIT` unità, `E-ARITH` aritmetica, `E-NAV` navigazione, `E-COPY` risultato ripetuto senza spiegazione. Descrivere anche il caso concreto: la sigla non basta.

Usare il [registro vuoto](osservazioni-vuoto.csv) secondo le [istruzioni](REGISTRI.md). Dati identificativi e risposte rimangono nel sistema privato autorizzato; nel repository si conservano soltanto template vuoti e sintesi aggregate non riconducibili a persone.

## Decisioni operative e limiti

Una risposta fisica sbagliata, un accesso illegittimo o un dato perso si triagiano subito sulla funzione coinvolta. Lo stesso fraintendimento dell'offerta in due osservazioni genera una modifica mirata di testo o gerarchia e una successiva osservazione. È una regola pratica, non una soglia scientifica; il marketing degli elementi corretti prosegue.

Con piccoli numeri riportare n/N e casi mancanti. Non fare A/B test statistico né usare percentuali di efficacia. Un miglioramento fra A e B può dipendere da differente difficoltà, spiegazione del docente e familiarità: nessuna attribuzione causale. Il feedback resta opzionale e non penalizzante. Non confrontare ranking degli studenti.

## Fonti primarie e applicazione limitata

La ricerca è mirata, non sistematica. Nessuna fonte verifica il prodotto CRIC o sostiene promesse commerciali quantitative. Le scelte di 18 minuti, 3–5 partecipanti e 48–72 ore sono operative.

1. **Kang, McDermott e Roediger (2007)**, *Test format and corrective feedback modify the effect of testing on long-term retention*, European Journal of Cognitive Psychology, 19, 528–558. DOI `10.1080/09541440601056620`. Esperimenti su testi e test finale dopo tre giorni: sostiene la considerazione di risposta breve e feedback, non la durata del microcorso o efficacia CRIC. [Record letto tramite Consensus](https://consensus.app/papers/kang-mcdermott-test-format-and-corrective-feedback-modify-the/w:526fc260-16e8-4baa-b217-4c612c87588d/?utm_source=chatgpt).
2. **Butler, Black-Maier, Raley e Marsh (2017)**, *Retrieving and applying knowledge to different examples promotes transfer of learning*, Journal of Experimental Psychology: Applied. DOI `10.1037/xap0000142`. Quattro esperimenti da lezioni di geologia e un esempio nuovo dopo due giorni; motiva la verifica su un esempio diverso. La generalizzazione a CRIC resta un'ipotesi. [Record SciSpace](https://scispace.com/papers/retrieving-and-applying-knowledge-to-different-examples-2kbc46em72?utm_source=chatgpt&utm_medium=tool).
3. **Pan, Hutter, D'Andrea, Unwalla e Rickard (2019)**, *In Search of Transfer Following Cued Recall Practice: The Case of Process-Based Biology Concepts*, Applied Cognitive Psychology, 33, 629–645. DOI `10.1002/acp.3506`. Sei esperimenti: il richiamo può migliorare senza trasferimento; recupero, verifica e valutazione con elaborazione approfondita del feedback danno trasferimento negli esperimenti 5–6. Motiva misurarlo direttamente. [Record SciSpace](https://scispace.com/papers/in-search-of-transfer-following-cued-recall-practice-the-8108vvejzc?utm_source=chatgpt&utm_medium=tool).
4. **Butler (2010)**, *Repeated testing produces superior transfer of learning relative to repeated studying*, Journal of Experimental Psychology: Learning, Memory, and Cognition. DOI `10.1037/a0019902`. Quattro esperimenti con verifica dopo una settimana; nessuna prova specifica su CRIC. [Record SciSpace](https://scispace.com/papers/repeated-testing-produces-superior-transfer-of-learning-1xfnizuzuj?utm_source=chatgpt&utm_medium=tool).
