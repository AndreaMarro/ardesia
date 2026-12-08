# Revisione scientifica ed editoriale del percorso sul galleggiamento

**Data:** 4 dicembre 2026. **Ambito:** nuovo manoscritto, HTML compilato, rappresentazioni quantitative e interazioni della preview. **Esito:** ragionamento e valori controllati; giudizio didattico finale ancora aperto alla prova concreta di Andrea.

La prima parte di questa revisione è stata svolta sul codice e sul contenuto. Il successivo controllo delle schermate effettive è registrato nell’addendum in fondo e in [design-qa.md](../../../design-qa.md). Questo revisore non ha ripetuto le azioni nel browser; il confronto delle immagini non sostituisce una verifica con tecnologie assistive o la valutazione di uno studente. Il superamento dei controlli numerici non dimostra che la spiegazione sia convincente o sufficientemente fruibile.

## Fonti e oggetti confrontati

- Esempio C2-E007 e lezione C2-L004 in [C2.json al commit 77ce411d](https://github.com/AndreaMarro/ardesia/blob/77ce411db3b95afd45cb2a3ebe51588cbdded07c/officina-di-fisica/content/C2.json).
- Figura preesistente [C2-spinta.svg allo stesso commit](https://github.com/AndreaMarro/ardesia/blob/77ce411db3b95afd45cb2a3ebe51588cbdded07c/officina-di-fisica/static/figures/C2-spinta.svg).
- Nuovo [manoscritto](lesson-content.md), [sorgente strutturato](lesson-content.json) e [controllo numerico indipendente](lesson-scientific-check.json).
- Consumer [app.js](../../../preview/revisione/app.js), [adattatore Core](../../../preview/revisione/core-adapter.js), [contenuto compilato](../../../preview/revisione/lesson.json) e [builder](../../../tools/build_review_lesson.py).

Le nuove spiegazioni restano una proposta editoriale separata dalle edizioni pubblicate. I file precedenti non sono stati sovrascritti.

## Il problema del contenuto precedente

L’esempio pubblicato ha cinque blocchi: una figura, una frase di impostazione, una formula che collega direttamente equilibrio e sostituzione numerica, la sottrazione finale e una frase qualitativa sulla variazione della densità. Il risultato è corretto, ma alcuni collegamenti necessari a un principiante rimangono impliciti:

- che cosa significa una densità in kg/m³ e perché non è la massa del piccolo blocco;
- perché la spinta dipende dal volume immerso mentre il peso dipende dall’intero volume;
- perché l’equilibrio consente di scrivere S = P;
- come si ottiene il rapporto tra densità e perché g si semplifica;
- perché il rapporto fra densità consente di mantenere il volume in cm³;
- perché 360 cm³ è un risultato intermedio e non la risposta alla domanda;
- come riconoscere e trasferire il ragionamento quando cambia un dato.

La riscrittura affronta questi collegamenti in prosa e attraverso passaggi matematici espliciti. La maggiore lunghezza non è, da sola, un criterio di qualità: deve rendere visibili questi passaggi e consentire allo studente di riprenderli senza perdersi.

### Un controesempio grafico verificabile

Nella figura preesistente, il blocco va da y = 72 a y = 166; la linea dell’acqua è a y = 106. L’altezza immersa è dunque 60 su 94, cioè **63,83%**. L’esempio numerico richiede invece **80%**. La figura non dichiara di essere fuori scala.

Questa discrepanza rende evidente perché una formula corretta e una CI verde non bastino: il lettore riceve due descrizioni discordanti dello stesso fenomeno. Nella nuova rappresentazione, il prisma ha sezione costante e la geometria deve seguire esattamente il rapporto 80/20 o 90/10.

## Verifica delle ipotesi e del ragionamento

Il caso assume un corpo omogeneo e rigido, acqua omogenea in quiete, assenza di vincoli, di contatto con il fondo e di altre forze applicate. Si trascurano spinta dell’aria e tensione superficiale. La relazione fra le frazioni di altezza e volume viene usata soltanto per il prisma di sezione costante del disegno.

Le due espressioni sono coerenti con le rispettive masse:

\[
P=\rho_b Vg,\qquad S=\rho_a V_i g.
\]

All’equilibrio, S = P porta a Vᵢ = (ρᵦ/ρₐ)V. Il rapporto è adimensionale quando le due densità hanno la stessa unità; è quindi corretto moltiplicarlo direttamente per un volume in cm³. Quando si calcolano separatamente masse e forze, il manoscritto converte invece i cm³ in m³.

La derivazione non attribuisce a g un valore nullo: spiega che il medesimo fattore si semplifica nei due membri. Il controllo finale conserva la distinzione tra volume immerso ed emerso e offre un calcolo mentale equivalente, senza sostituire il ragionamento con una regola mnemonica.

## Quattro casi verificati indipendentemente

I seguenti valori sono stati controllati mediante aritmetica razionale, separatamente dalla visualizzazione.

| Caso | Densità blocco | Volume totale | Immerso | Emerso | Peso con g = 9,81 m/s² |
| --- | ---: | ---: | ---: | ---: | ---: |
| Esempio iniziale | 800 kg/m³ | 450 cm³ | 360 cm³ | 90 cm³ | 3,5316 N |
| Variazione della densità | 900 kg/m³ | 450 cm³ | 405 cm³ | 45 cm³ | 3,97305 N |
| Problema autonomo | 900 kg/m³ | 500 cm³ | 450 cm³ | 50 cm³ | 4,4145 N |
| Raddoppio del volume | 900 kg/m³ | 1000 cm³ | 900 cm³ | 100 cm³ | 8,829 N |

In ogni caso la somma dei volumi immerso ed emerso restituisce il totale. La massa dell’acqua spostata coincide con quella del blocco. Nella variazione da 800 a 900 kg/m³ il volume totale rimane costante: cambia il materiale, non si comprime il corpo.

### Le tre posizioni imposte

Per il blocco iniziale, con metà, quattro quinti e tutto il volume immerso, la spinta vale rispettivamente 2,20725 N, 3,5316 N e 4,4145 N. Il peso rimane 3,5316 N. I rapporti S/P sono quindi **0,625; 1; 1,25**: sono i rapporti usati per le lunghezze delle frecce nel consumer.

Questi confronti non sono una simulazione del movimento. Le posizioni diverse da quella all’80% richiederebbero di trattenere il blocco. Il testo chiarisce che si confrontano peso e spinta per capire l’accelerazione iniziale se il blocco fosse lasciato da fermo. Le oscillazioni successive non sono modellate.

### Limiti del modello

Il controllo principale usa densità da 600 a 950 kg/m³. Il testo approfondisce separatamente i casi limite: a densità uguale a quella dell’acqua, un corpo completamente immerso ha equilibrio neutro a qualunque profondità nel liquido omogeneo; oltre tale densità non è possibile il galleggiamento libero in superficie con le ipotesi dichiarate. Non si deve disegnare una frazione immersa superiore al 100%.

## Correzioni editoriali già applicate al sorgente

L’introduzione iniziale non anticipa più l’80% prima della previsione. La variazione è divisa in scenario iniziale e spiegazione, per inserire la previsione prima del risultato. Il compilatore esclude dal corpo del problema autonomo suggerimenti e soluzione: il consumer li apre soltanto su richiesta. Il testo distingue massa e peso, e non descrive un confronto statico come animazione del moto.

La sezione finale usa l’identificatore `quaderno`, coerente con consumer e adattatore. È stata rimossa la vecchia indicazione di memoria locale della preview: il salvataggio effettivo usa il Core della copia di prova, separata dalla produzione. L’appunto non è una ricevuta di lettura né un aggiornamento della competenza.

Il builder non richiede librerie esterne, fa escaping dell’HTML estraneo, conserva `<details>` e `<summary>` semantici e prepara le formule per KaTeX. Le formule più lunghe sono distribuite in righe: la resa effettiva deve comunque essere verificata alla larghezza del telefono.

## Rilievi consegnati al responsabile del consumer

Questa tabella registra i problemi emersi nella prima lettura del codice. La chiusura richiede la verifica della revisione effettiva e del browser; non è implicita nella presenza di questa nota.

| Rilievo | Conseguenza per lo studente | Correzione richiesta |
| --- | --- | --- |
| A densità alte, il rettangolo del corpo poteva finire sotto il bordo dell’area d’acqua del canvas. | La parte dichiarata sommersa appariva fuori dall’acqua e poteva sovrapporsi alla didascalia. | Dimensionare l’altezza del corpo rispetto allo spazio disponibile sotto la superficie, includendo il caso completamente immerso. |
| Le frecce S e P erano disegnate su verticali diverse. | Il diagramma può suggerire una coppia che ruota il blocco. | Usare la stessa verticale centrale oppure dichiarare esplicitamente che lo scostamento è soltanto grafico. |
| L’ultimo confronto diventava visibile dopo qualunque tentativo, anche sbagliato. | Un’opzione rivelava il 10% prima della soluzione, mentre il tentativo successivo poteva risultare privo di aiuti. | Mostrare il confronto dopo soluzione corretta o consultata; conservare la distinzione tra aiuti e tentativi. |
| Le tre risposte all’ultimo confronto restituivano lo stesso testo. | Una scelta errata poteva sembrare accettata. | Dichiarare se la scelta è coerente, poi fornire la spiegazione; conservare anche questa scelta nella traccia. |
| Nella lettura continua il disegno delle forze seguiva tutta la spiegazione. | Su telefono il riferimento visivo era distante dai primi paragrafi su peso e spinta. | Avvicinare il disegno all’introduzione delle due forze, mantenendo il testo completo. |

## Accessibilità e limiti della verifica

Dal codice risultano etichette testuali dei canvas, didascalie, valori numerici fuori dal disegno, controlli con nomi accessibili e gestione della preferenza di movimento ridotto. La previsione iniziale non viene trattata come voto e una lettura non viene dichiarata padronanza. Sono scelte coerenti con la proposta.

Questo controllo non prova che le etichette siano sufficienti con un lettore di schermo, che ogni formula sia leggibile su telefono o che ogni controllo sia usabile da tastiera. Il fallback alla sorgente LaTeX in assenza di KaTeX non equivale a una spiegazione matematica accessibile: è un limite da rendere visibile se si verifica. Non è stata condotta una prova con utenti reali o con tecnologie assistive.

La domanda di accettazione resta concreta: **Andrea riesce a seguire e usare questa spiegazione, senza dover interpretare l’architettura della piattaforma e senza colmare da solo passaggi essenziali?** Finché questa prova non è positiva, la revisione didattica non è conclusa.

## Addendum: disposizione dei rilievi dopo le immagini effettive

Sono state aperte e confrontate le immagini della stessa esecuzione del 4 dicembre, includendo il canone [58](schermi-preview/58-attuale-confronto.jpg), A [65](schermi-preview/65-racconto-consegna.jpg), B [57](schermi-preview/57-affiancata-corretta.jpg), il banco [54](schermi-preview/54-revisione-900.jpg), le colonne CSS strette [61](schermi-preview/61-banco-320.jpg) e [63](schermi-preview/63-quaderno-stretto-corretto.jpg), e la revisione finale del passaggio interattivo [66](schermi-preview/66-caso-900-distinto.jpg). Fonte e implementazione, e le coppie prima/dopo, sono state presentate insieme nello stesso input di confronto.

| Rilievo iniziale | Disposizione documentata |
| --- | --- |
| Corpo che poteva oltrepassare il bordo dell’acqua | L’altezza del corpo è vincolata allo spazio utile nel canvas. Le immagini 54 e 61 mostrano a 900 kg/m³ un corpo correttamente contenuto nell’acqua; anche la posizione completamente immersa visibile nella precedente 55 resta entro l’area. |
| Frecce su verticali diverse | [53](schermi-preview/53-revisione-forze-meta.jpg) mostra P e S sulla stessa verticale. Nel caso a metà immersione, S è più corta di P, coerentemente con S/P = 0,625. |
| Confronto finale rivelato dopo qualunque tentativo | Il codice corrente mostra quel confronto soltanto dopo risposta corretta o soluzione consultata; la ripresa applica lo stesso criterio. Il root ha eseguito il percorso errato → indizio → risposta corretta. Non è una prova ripetuta indipendentemente da questo revisore nel browser. |
| Feedback identico e mancata conservazione dell’ultima scelta | Il consumer distingue la scelta corretta dalle altre; `volumeAnswer` entra nella traccia passata all’adattatore e viene ripristinata. Il root riferisce la prova di risposta errata e corretta. Il controllo qui combina codice e resoconto del collaudo, non un’osservazione indipendente del click. |
| Disegno delle forze troppo distante dall’introduzione | 53 mostra il confronto immediatamente dopo i due paragrafi che introducono peso e spinta, prima dell’ulteriore derivazione. Chiuso sulla schermata effettiva. |

### Nuovo rilievo P2 emerso dalla QA visiva e corretto

La schermata [64](schermi-preview/64-affiancata-banco.jpg) mostrava correttamente il caso interattivo **850 kg/m³ → 85% immerso → 382,5 cm³ immersi e 67,5 cm³ emersi**, ma il testo successivo passava al calcolo statico a 900 senza segnare chiaramente il cambio di caso. I calcoli erano corretti separatamente; il collegamento didattico era ambiguo.

Il manoscritto e il contenuto compilato ora introducono «Il calcolo del caso a 900 kg/m³», fissano esplicitamente la densità della derivazione e indicano il pulsante che permette di visualizzarla. La ricattura [66](schermi-preview/66-caso-900-distinto.jpg), confrontata con 64 e con il canone, mantiene i valori a 850 nel banco e mostra la distinzione prima della formula a 900. **Il P2 è chiuso dopo tale ricattura.**

La [QA](../../../design-qa.md) conclude `passed` soltanto per i controlli tecnici e visivi documentati. Le immagini sono catture Chrome di 1348 × 926 pixel; le larghezze 320/390 sono colonne CSS di prova, non dispositivi mobili o Safari. Il Core della copia di prova usa dati sintetici. Nessuna di queste verifiche sostituisce l’accettazione didattica di Andrea o estende il giudizio al resto del catalogo.
