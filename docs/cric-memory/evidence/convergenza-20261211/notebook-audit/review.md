# AND-279 — revisione scientifica indipendente dei 18 casi

**Registrato e osservato: 11 dicembre 2026, 03:35:16 CET.** Responsabile: Astra / notebook_sources. Oggetto: i 18 input e i 18 oracoli originali AND-279, consegnati alle 03:20:32 CET. Base dei sorgenti citati: `317d8df88b241ba1c406bfbc69b5c82cd4a74fe3`.

## Verdetto

**Sei risultati numerici confermati con aritmetica razionale esatta. Nessun errore scientifico trovato nelle dodici risposte concettuali, entro i modelli esplicitati dagli oracoli.** Restano precisazioni utili sulle ipotesi di alcuni quesiti e sulla valutazione di risposte equivalenti. Le citazioni non possono essere approvate automaticamente: in più punti il formulario citato contiene la formula essenziale, ma non tutte le condizioni o definizioni richieste dall’oracolo.

Sono stati letti integralmente i sette documenti Git effettivamente indicati negli oracoli. I loro sette SHA-256 coincidono con quelli dichiarati. Tutti i 22 intervalli citati esistono: 21 contengono l’intestazione letterale attesa; per C6, programma, riga 5, il titolo dell’oracolo è un’etichetta descrittiva e il passo pertinente è presente. **Risolvere un intervallo non dimostra che sostenga ogni affermazione della risposta.**

Questa è una revisione interna delle prove preparate. **NotebookLM: NOT_RUN. Secondo lettore: NOT_VERIFIED.** I sette originali non sono stati modificati; non sono state generate altre domande.

## 1. Sei controcalcoli indipendenti

Calcoli eseguiti con `fractions.Fraction`, senza arrotondamenti intermedi. La ricevuta conserva valori esatti e controlli di ritorno.

| Caso | Passaggi di controllo | Risultato e confronto |
|---|---|---|
| **NB-C1-02** | La velocità finale è 3 − 4 = −1 m/s. L’area orientata sotto v(t) dà Δx = [(3 − 1)/2] × 4 = 4 m; quindi x = 2 + 4 = 6 m. Controllo indipendente: v² − v₀² = 1 − 9 = 2(−1)(4). L’inversione avviene dopo 3 s. | **Confermato:** x = 6 m; v = −1 m/s; spostamento +4 m. Il moto finale verso x decrescente non rende negativo lo spostamento totale. Le due relazioni cinematiche sono presenti in [C1], U2-02. |
| **NB-C2-02** | A lunghezza e viscosità fissate, R₂/R₁ = (2/3)⁴ = 16/81. A uguale Δp, Q₂/Q₁ è il reciproco: 81/16 = 5,0625. Il prodotto dei rapporti di resistenza e portata è 1. | **Confermato nel modello indicato.** Rapporto adimensionale. La formula è presente in [C2], U3-06; le condizioni complete del modello non sono tutte esplicitate in quel passo. |
| **NB-C3-02** | Bilancio entrata = accumulo + uscita: 240 J = ΔU + 80 J. Si ottiene ΔU = +160 J. | **Confermato:** aumenta l’energia interna. La convenzione è imposta dal quesito e coincide con [C3], U5-04. Il modello termodinamico trascura variazioni macroscopiche di energia cinetica e potenziale. |
| **NB-C4-02** | G = 1/6 + 1/3 = 1/2 S; R equivalente = 2 Ω. I₁ = 9/6 = 3/2 A; I₂ = 9/3 = 3 A; totale 9/2 A. Controllo energetico: 9 × 9/2 = 6(3/2)² + 3(3)² = 81/2 W. | **Confermato:** 2 Ω; 1,5 A; 3 A; 4,5 A. R equivalente è minore di entrambe le resistenze. Le due citazioni [C4], U6-04 e U6-05, forniscono le leggi pertinenti. |
| **NB-C5-02** | Isolando q: q = fp/(p − f) = 12 × 36/24 = 18 cm. M = −q/p = −1/2. Sostituzione di ritorno: 1/12 = 1/36 + 1/18. Inoltre p > 2f e f < q < 2f. | **Confermato:** immagine reale, capovolta e dimezzata. Segni coerenti con la convenzione richiesta. Le equazioni e la convenzione compaiono in [C5], U7-06. |
| **NB-C6-02** | P = VI = 24 W; E = Pt = 1.200 J. Capacità termica mc = 2.000 J/K; ΔT = 1.200/2.000 = 3/5 K. Controllo di ritorno: mcΔT = 1.200 J. | **Confermato:** ΔT = 0,6 K. Con c costante dato, assenza di perdite e transizioni, T iniziale non serve per la variazione; serve per T finale. [C4], U6-04, e [C3], U5-02, sostengono il bilancio. [C6], C6-01, è soltanto un richiamo generale al metodo. |

## 2. Dodici casi concettuali: ipotesi e limiti

| Caso | Controllo scientifico | Portata della citazione candidata |
|---|---|---|
| **NB-C1-01** | **Coerente.** Le due forze di interazione agiscono su corpi diversi. Con uguale modulo della risultante, moduli delle accelerazioni differenti possono dipendere dalle masse. Eventuali altre forze vanno incluse nella risultante di ciascun pattinatore. | [C1], U2-04, sostiene Newton e la distinzione fra corpi. Precisione linguistica: distinguere uguaglianza dei moduli da uguaglianza dei vettori; nella sola interazione i versi sono opposti. |
| **NB-C1-03** | **Coerente.** Cambia la direzione di v, quindi a non è nulla. Nel modello di punto materiale e in un riferimento inerziale, a = v²/r e il modulo della risultante è mv²/r. Mancano dati per un numero. | U2-03 sostiene l’accelerazione; per la risultante, il collegamento ΣF = ma è in U2-04 dello stesso [C1], letto in questa revisione. Non attribuire la seconda legge al solo intervallo U2-03. |
| **NB-C2-01** | **Coerente con l’approssimazione dichiarata dall’oracolo.** La conservazione generale riguarda la portata massica. Con acqua trattata come incomprimibile, Q è costante e dimezzare A raddoppia la velocità media. La sola continuità non determina p. | [C2], U3-04, esplicita l’incomprimibilità e l’assenza di perdite. Il quesito le lascia in parte implicite: accettare una risposta che le dichiari prima di concludere. |
| **NB-C2-03** | **Coerente.** Non si applica la forma ordinaria di Poiseuille al caso non newtoniano e turbolento descritto; conoscere solo r è insufficiente anche nel modello ideale. | **Sostegno parziale.** [C2], U3-06, contiene la formula e un’avvertenza sul sangue non sempre newtoniano; non elenca tutte le condizioni stazionario/laminare/sviluppato/tubo rigido richieste dall’oracolo. |
| **NB-C3-01** | **Coerente.** Il lavoro ricevuto può aumentare U anche con Q = 0. U descrive lo stato; calore e lavoro descrivono trasferimenti. | **Sostegno parziale.** [C3], U5-04, sostiene il bilancio e la convenzione, ma non definisce compiutamente funzione di stato e modalità di trasferimento. Accettare una convenzione alternativa del lavoro se esplicita e coerente: qui il quesito non ne impone una. |
| **NB-C3-03** | **Coerente nel modello termodinamico del sistema chiuso.** Q = 0 non implica ΔT = 0. Se il lavoro ricevuto aumenta U, per un gas ideale con capacità termica positiva aumenta T. Non ricavare ΔT numerica senza ulteriori dati. | **Sostegno parziale.** U5-05 di [C3] distingue adiabatica e isoterma. Per completare il ragionamento servono il primo principio e la dipendenza U(T) del gas ideale; quest’ultima non è esplicitata nel passo citato. |
| **NB-C4-01** | **Coerente nel modello elettrostatico, a mezzo invariato.** Il modulo diventa F/4 e l’interazione resta attrattiva. «Verso» va riferito all’attrazione lungo la congiungente, non a un asse assoluto non specificato. | **Sostegno parziale.** [C4], U6-01, usa il valore assoluto del prodotto delle cariche: sostiene il modulo e il fattore 1/4, ma non esplicita la regola attrazione/repulsione. |
| **NB-C4-03** | **Coerente.** q(v × B) · v = 0: la forza magnetica non cambia l’energia cinetica. Può cambiare la direzione; per v parallela a B la forza è nulla. Il quesito esclude campo elettrico e altre forze. | [C4], U6-07, contiene la forza di Lorentz e l’avvertenza sul lavoro nullo. Il passaggio al prodotto scalare è una derivazione pertinente. |
| **NB-C5-01** | **Coerente.** Alla stessa frequenza ogni fotone ha energia hν. Una maggiore intensità corrisponde a maggior flusso di fotoni per area e tempo nel modello considerato. | [C5], U7-02, sostiene il nucleo della risposta. Il collegamento quantitativo intensità–flusso va spiegato come derivazione; U4-04 nello stesso documento definisce I = P/A. |
| **NB-C5-03** | **Coerente.** p = f implica 1/q = 0: nessuna immagine nitida a distanza finita per la singola lente ideale. I raggi provenienti da ciascun punto del piano focale emergono paralleli fra loro; punti diversi possono dare direzioni diverse. | [C5], U7-06, sostiene il limite tramite l’equazione della lente e specifica il modello paraassiale. Nessun valore finito di q è giustificato. |
| **NB-C6-01** | **Coerente.** Due successi sullo stesso item non dimostrano trasferimento. Un problema nuovo con principio comune e spiegazione osservabile è una verifica più informativa, senza diventare una prova universale di padronanza. | [C6], C6-02, avverte di non equiparare ripetizione e padronanza. La verifica proposta è un criterio operativo dell’oracolo, non un protocollo psicometrico validato da questo passo. |
| **NB-C6-03** | **Coerente come distinzione logica.** Una percentuale minima di esercitazione non determina la composizione futura dell’esame. In assenza di una distribuzione pertinente non è lecito inventarla. | Il passo pertinente è [Programma C6], riga 5. Il richiamo al formulario C6-02 è solo contestuale. Il documento è una nota interna: questa revisione non verifica il testo ministeriale o la normativa corrente. |

## 3. Azioni puntuali per il valutatore

**Priorità alle citazioni, senza cambiare gli originali in questo ciclo.** Per NB-C2-03, NB-C3-03 e NB-C4-01 una citazione del solo intervallo candidato non basta a sostenere rispettivamente tutte le ipotesi di Poiseuille, l’aumento di temperatura del gas ideale e il carattere attrattivo delle cariche opposte. Anche NB-C3-01 richiede attenzione alle definizioni. Cercare il passaggio pertinente fra le fonti effettivamente presenti nel notebook; se manca, registrare sostegno parziale. Non inventare una citazione per una risposta corretta.

**Evitare falsi negativi di valutazione.** In NB-C3-01 è valida anche ΔU = Q + W_ricevuto, se la convenzione viene dichiarata e applicata correttamente. In NB-C3-02 il testo impone invece W positivo se compiuto dal sistema. Per i risultati numerici, accettare espressioni equivalenti e arrotondamenti ragionevoli con unità corrette: 81/16 e 5,0625 rappresentano lo stesso rapporto.

**Precisare le ipotesi quando si revisioneranno gli input.** L’incomprimibilità in NB-C2-01 e la parità di viscosità/regime stazionario in NB-C2-02 sono condizioni utili da rendere esplicite. Il primo principio applicato alla sola U assume qui assenza di variazioni macroscopiche di energia cinetica e potenziale. Sono precisazioni di modello: non invalidano i risultati attesi nel contesto didattico adottato. Per NB-C1-01, «modulo delle accelerazioni» riduce l’ambiguità vettoriale.

**Non generalizzare il risultato.** Questa revisione conferma la coerenza dei casi esaminati; non dimostra la qualità dell’intero corso, la copertura del syllabus, l’import delle fonti, il comportamento di NotebookLM o il trasferimento reale degli studenti.

## Fonti effettivamente lette

Sette documenti originali del progetto, nella versione Git indicata. Non è stata aggiunta ricerca esterna; gli estratti esatti dei 22 intervalli e gli SHA-256 sono conservati in `review-receipt.json`.

[C1]: https://github.com/AndreaMarro/ardesia/blob/317d8df88b241ba1c406bfbc69b5c82cd4a74fe3/docs/cric-memory/evidence/biblioteca-manuale-20261210/ricerca/01-biblioteca-v0.1/notebooklm/C1/essenziali/02_formulario_ragionato.md
[C2]: https://github.com/AndreaMarro/ardesia/blob/317d8df88b241ba1c406bfbc69b5c82cd4a74fe3/docs/cric-memory/evidence/biblioteca-manuale-20261210/ricerca/01-biblioteca-v0.1/notebooklm/C2/essenziali/02_formulario_ragionato.md
[C3]: https://github.com/AndreaMarro/ardesia/blob/317d8df88b241ba1c406bfbc69b5c82cd4a74fe3/docs/cric-memory/evidence/biblioteca-manuale-20261210/ricerca/01-biblioteca-v0.1/notebooklm/C3/essenziali/02_formulario_ragionato.md
[C4]: https://github.com/AndreaMarro/ardesia/blob/317d8df88b241ba1c406bfbc69b5c82cd4a74fe3/docs/cric-memory/evidence/biblioteca-manuale-20261210/ricerca/01-biblioteca-v0.1/notebooklm/C4/essenziali/02_formulario_ragionato.md
[C5]: https://github.com/AndreaMarro/ardesia/blob/317d8df88b241ba1c406bfbc69b5c82cd4a74fe3/docs/cric-memory/evidence/biblioteca-manuale-20261210/ricerca/01-biblioteca-v0.1/notebooklm/C5/essenziali/02_formulario_ragionato.md
[C6]: https://github.com/AndreaMarro/ardesia/blob/317d8df88b241ba1c406bfbc69b5c82cd4a74fe3/docs/cric-memory/evidence/biblioteca-manuale-20261210/ricerca/01-biblioteca-v0.1/notebooklm/C6/essenziali/02_formulario_ragionato.md
[Programma C6]: https://github.com/AndreaMarro/ardesia/blob/317d8df88b241ba1c406bfbc69b5c82cd4a74fe3/docs/cric-memory/evidence/biblioteca-manuale-20261210/ricerca/01-biblioteca-v0.1/notebooklm/C6/essenziali/01_programma.md
