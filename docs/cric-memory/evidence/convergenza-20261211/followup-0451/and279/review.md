# AND-279 — Revisione indipendente dei quattro addenda

**Data:** 11 dicembre 2026, Europe/Rome. **Revisore:** Astra / notebook_sources. **Ambito:** lettura scientifica, ipotesi, unità, italiano e copertura bibliografica; controcalcoli locali indipendenti. Nessuna esecuzione di NotebookLM.

## Esito

**Non sono emersi errori nei quattro risultati, nei segni o nelle unità.** L’addendum fornisce sostegno bibliografico utile alle quattro spiegazioni che la precedente review aveva classificato come sostenute solo parzialmente dai formulari interni. Rimangono separati il giudizio sul testo e la verifica delle fonti effettivamente presenti nei sei notebook: quest’ultima non è stata eseguita.

I tre originali ricevuti coincidono con le impronte comunicate dal coordinatore. Sono conservati separatamente e non sono riprodotti in questa consegna pubblicabile. Lo script di autocontrollo dell’autore è stato letto, senza eseguirlo né sovrascriverne la ricevuta. I controcalcoli del revisore usano un programma distinto con SymPy 1.14.0 e aritmetica esatta.

## Verifica dei quattro contributi

| Contributo | Esito scientifico e controllo indipendente | Copertura e limite |
| --- | --- | --- |
| NB-C2-03 — Poiseuille | Coerente. Dal bilancio assiale viscoso, con regolarità all’asse e aderenza alla parete, si ricava il profilo; l’integrale sulla sezione restituisce la portata dichiarata. Raddoppiando il raggio, a parametri invariati, il rapporto delle portate è 16 e quello delle resistenze 1/16. Le dimensioni sono rispettivamente m³/s e Pa·s/m³. È corretta la cautela sulla permanenza del regime. | [S1] sostiene la resistenza e il flusso laminare incomprimibile; [S2] esplicita tubo circolare rettilineo, regime sviluppato, stazionarietà e profilo parabolico. Le ipotesi del modello classico dichiarate nel testo non vanno presentate come citazioni letterali di S2. |
| NB-C3-01 — Energia, calore e lavoro | Coerente. I due bilanci indipendenti restituiscono entrambi un incremento di 120 J; la conversione fra lavoro compiuto e ricevuto conserva il risultato. Il confronto degli stati finali include lo stesso volume e lo stesso gas, evitando di identificare arbitrariamente uno stato dal solo valore di U. | [S3] distingue trasferimenti e funzione di stato e sostiene la convenzione scelta. L’esempio dell’agitatore è una costruzione didattica, correttamente distinta da un esperimento osservato. |
| NB-C3-03 — Compressione adiabatica | Coerente con sistema chiuso, composizione fissa, energia macroscopica trascurabile e capacità termica positiva. Dal bilancio si ottengono 200 J; risolvendo la relazione calorica si ottengono 5 K, con sostituzione inversa corretta. Il ragionamento non richiede reversibilità. | [S3] sostiene il bilancio; [S4] distingue adiabatica e isoterma nel contesto indicato; [S5] sostiene la dipendenza dell’energia interna dal solo T per il gas ideale. L’integrale generale segue dalla definizione della capacità termica, non dalla sola formula monoatomica. |
| NB-C4-01 — Forza di Coulomb | Coerente per l’interazione elettrostatica dichiarata. Un controcalcolo vettoriale separato, con congiungente non parallela agli assi, conferma moduli 8 N e 2 N, rapporto 1/4, attrazione e forze reciproche opposte. È corretta la distinzione tra carattere attrattivo e verso rispetto a un asse fisso. | [S6] sostiene modulo, attrazione fra segni opposti, direzione e terzo principio. L’estensione al mezzo dielettrico resta una precisazione del modello, non un risultato direttamente documentato dal passo citato. Vedere la nota seguente. |

## Precisazioni prima del riuso editoriale

**Nessuna correzione è necessaria nei quattro risultati.** Sono utili due piccoli interventi, conservati anche in un promemoria distinto e riservato:

1. **Perimetro di C4, addendum riga 68.** La risposta richiesta non ha bisogno dell’estensione al mezzo dielettrico. Per maggiore chiarezza si può limitare l’esempio al vuoto; se si conserva l’estensione, esplicitare il mezzo lineare e l’assenza di effetti di interfacce o altri corpi. La sola omogeneità locale non descrive queste condizioni al contorno. È una precisazione del modello, non un errore nel fattore 1/4.
2. **Localizzatore S6, addendum riga 94.** Il richiamo all’esempio elettrone/protone e al riepilogo è pertinente, ma per direzione e azione-reazione conviene indicare anche il paragrafo “Coulomb’s Law” e la didascalia della figura 2. Nella lettura corrente sono alle righe 326–340; il carattere attrattivo compare anche alla riga 357.

**Italiano:** non sono emersi errori grammaticali o terminologici che cambino il significato. Notazioni, convenzioni e approfondimenti facoltativi sono esplicitati. Non è stato svolto un collaudo tipografico della resa nel libro o nel notebook.

## Fonti consultate direttamente

Sono pagine degli editori o delle istituzioni che pubblicano i materiali didattici; non recensioni o risultati attribuiti a motori di risposta. Le date delle edizioni web non sono state accertate. Consultazione, importazione e redistribuzione restano operazioni distinte.

- **[S1]** [OpenStax, College Physics 2e, §12.4](https://openstax.org/books/college-physics-2e/pages/12-4-viscosity-and-laminar-flow-poiseuilles-law): sottosezione sul flusso nei tubi; per il controllo algebrico sono sufficienti le equazioni 12.43 e 12.44. La derivazione del revisore è indipendente.
- **[S2]** [NPTEL, Lecture 26, Hagen Poiseuille Flow](https://archive.nptel.ac.in/content/storage2/courses/112104118/lecture-26/26-3_hag_poiseuille.htm): testo introduttivo, condizioni al contorno, carattere parabolico del profilo. Due immagini delle equazioni richieste al lettore web non sono risultate recuperabili; non si attribuisce loro una lettura visuale né si deduce un errore del sito.
- **[S3]** [Douglas College Physics 1207, §5.13](https://pressbooks.bccampus.ca/introductorygeneralphysics2phys1207/chapter/15-1-the-first-law-of-thermodynamics/): “Heat Q and Work W”, “Internal Energy U”, convenzioni e indipendenza dal percorso.
- **[S4]** [Douglas College Physics 1207, §5.14](https://pressbooks.bccampus.ca/introductorygeneralphysics2phys1207/chapter/15-2-the-first-law-of-thermodynamics-and-some-simple-processes/): testo presso figura 8; il raffreddamento descritto dalla fonte riguarda l’espansione illustrata, non ogni adiabatica.
- **[S5]** [Introduction to Engineering Thermodynamics, §4.1.2–4.1.3](https://pressbooks.bccampus.ca/thermo1/chapter/4-1-internal-energy/): definizione della capacità termica specifica e dipendenza u(T); l’addendum distingue correttamente quantità specifiche e molari.
- **[S6]** [Douglas College Physics 1207, §2.7](https://pressbooks.bccampus.ca/introductorygeneralphysics2phys1207/chapter/18-3-coulombs-law/): legge, figura 2, esempio elettrone/protone e riepilogo.

## Confini della ricevuta

I sette file precedentemente acquisiti del kit AND-279 coincidono ancora con le impronte elencate nella ricevuta dell’autore: questo è un confronto delle copie locali, non una nuova acquisizione dei sette file sul Mac. I tre nuovi originali sono stati acquisiti direttamente e verificati.

**Risposte NotebookLM: NOT_RUN. Secondo lettore: NOT_VERIFIED. Inventario delle fonti importate: NOT_VERIFIED.** La revisione non modifica queste condizioni, non autorizza importazioni e non attesta licenze o permessi. Nessun contenuto è stato caricato nei notebook; nessun modello, provider, runtime o permesso è stato modificato. La valutazione è indipendente dall’autore del contributo, ma resta una revisione assistita da IA, non una revisione umana o un esperimento didattico.
