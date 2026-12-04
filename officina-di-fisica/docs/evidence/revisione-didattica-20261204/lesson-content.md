# Quanto blocco resta fuori dall’acqua?

**Percorso originale di revisione didattica · bozza da valutare nella preview**

R1.1 conserva il percorso R1 di C2-E007 e recupera selettivamente tre ragionamenti dal corpus scientifico avanzato (C2-Q032, C2-Q033 e C2-Q034). Non modifica l’edizione pubblicata, i diritti di accesso o le ricevute. La qualità del percorso resta da giudicare attraverso il prodotto utilizzabile.

## Il problema, senza sottintesi

Un blocco omogeneo occupa **450 cm³** e ha densità **800 kg/m³**. Lo appoggiamo sull’acqua, la cui densità è **1000 kg/m³**, e aspettiamo che si fermi. Il blocco galleggia liberamente: nessuno lo sostiene, lo spinge o lo lega, e non tocca il fondo.

**Quanto volume del blocco rimane fuori dall’acqua?**

Prima di cercare una formula, individua ciò che ti viene chiesto. Non dobbiamo trovare il volume totale: quello è già 450 cm³. Non dobbiamo trovare subito la parte sotto l’acqua: quella sarà un passaggio intermedio. Dobbiamo trovare la **parte emersa**, cioè quella sopra la superficie.

Disegniamo un blocco rettangolare con la superficie dell’acqua orizzontale. La linea dell’acqua separa due parti dello stesso oggetto: **volume immerso** sotto la linea e **volume emerso** sopra. Sommandole dobbiamo sempre ritrovare il volume totale:

\[
V_{\mathrm{immerso}}+V_{\mathrm{emerso}}=V_{\mathrm{totale}}=450\,\mathrm{cm^3}.
\]

Nel disegno useremo un prisma di sezione costante: in questa forma, frazione di altezza immersa e frazione di volume immerso coincidono. Non è così per una forma qualsiasi: per esempio, la punta stretta di un cono contiene meno volume della sua base larga. Il calcolo che faremo riguarda i volumi, indipendentemente dalla forma.

### Una previsione prima del calcolo

Il blocco è meno denso dell’acqua. Secondo te, resterà immersa **meno della metà**, **circa metà** oppure **più della metà** del suo volume? Puoi anche scegliere «Non saprei ancora». La previsione serve a mettere a fuoco l’idea iniziale, non a darti un voto.

## 1. Che cosa ci racconta la densità

La densità confronta quanta massa è contenuta in uno stesso volume. Due oggetti possono occupare lo stesso volume e avere masse diverse: quello con più massa nello stesso spazio è più denso. Il simbolo della densità è la lettera greca **ρ**, che si legge «rho».

Dire che il blocco ha densità 800 kg/m³ significa che un metro cubo di quel materiale avrebbe massa 800 kg. Un metro cubo d’acqua, invece, avrebbe massa 1000 kg. Non stiamo dicendo che il nostro piccolo blocco abbia massa 800 kg: il valore si riferisce a **un metro cubo**, mentre qui il volume è molto più piccolo.

Per confrontarli non serve costruire davvero un metro cubo. Qualunque volume uguale scegliamo, il materiale del blocco contiene gli **otto decimi** della massa contenuta nello stesso volume d’acqua:

\[
\frac{\rho_{\mathrm{blocco}}}{\rho_{\mathrm{acqua}}}
=\frac{800}{1000}=\frac{8}{10}=0{,}80.
\]

Questa osservazione ci prepara al risultato, ma non basta ancora a spiegare *perché* il rapporto determini la parte immersa. Per capirlo dobbiamo vedere che cosa sostiene il blocco.

## 2. Perché il blocco non continua a scendere

La Terra tira il blocco verso il basso. Questa forza è il suo **peso**, che indichiamo con **P**. Il peso riguarda tutto il blocco: anche la parte che rimarrà sopra l’acqua continua ad avere massa.

L’acqua esercita sul blocco una forza risultante verso l’alto: è la **spinta di Archimede**, indicata con **S**. L’acqua non deve sostenere soltanto la parte bagnata; la spinta deve sostenere il peso dell’intero oggetto.

Immagina di poter togliere il blocco lasciando per un istante una cavità nell’acqua. La cavità sotto la superficie avrebbe esattamente il volume della parte immersa. Il principio di Archimede dice che la spinta sul blocco è uguale al **peso dell’acqua che riempirebbe quella cavità**. Per questo si parla di «liquido spostato»: è l’acqua esclusa dalla parte immersa, non l’intera acqua del recipiente.

Se immergiamo una porzione maggiore del blocco, escludiamo più acqua. Più acqua esclusa significa più massa d’acqua e quindi più spinta. Il peso del blocco, invece, rimane lo stesso.

Quando il blocco galleggia liberamente e rimane fermo, la sua velocità non cambia: l’accelerazione è nulla. Non basta dire che è fermo in un singolo istante. Per la seconda legge di Newton la somma delle forze verticali deve essere zero. Peso e spinta sono rivolti in versi opposti e devono avere lo stesso modulo:

\[
S=P.
\]

Se la spinta fosse minore del peso, la risultante sarebbe verso il basso e il blocco accelererebbe verso il basso. Se fosse maggiore, accelererebbe verso l’alto. All’equilibrio nessuna delle due prevale. Nel disegno, quindi, le due frecce devono avere uguale lunghezza.

### Confronta tre posizioni del blocco

Ora interpreta i tre disegni: **metà immerso**, **quattro quinti immerso**, **tutto immerso**. Con metà blocco immerso l’acqua esclusa pesa meno dell’intero blocco: la spinta è insufficiente. Con tutto il blocco immerso, l’acqua esclusa pesa più del blocco: la spinta è eccessiva. A quattro quinti i pesi coincidono.

Sono tre confronti statici: nelle posizioni non di equilibrio il blocco dovrebbe essere trattenuto da una forza esterna. Qui confrontiamo soltanto peso e spinta per capire da che parte inizierebbe ad accelerare se lo lasciassimo da fermo. Solo la posizione a quattro quinti è equilibrio libero per questo blocco. Non stiamo descrivendo le oscillazioni che può compiere prima di fermarsi.

<details>
<summary>Da dove viene la spinta verso l’alto?</summary>

La pressione dell’acqua aumenta con la profondità. La pressione atmosferica uniforme agisce anche sulla parte emersa: se la prendiamo come riferimento e trascuriamo la variazione della pressione nell’aria, il suo contributo comune su tutta la superficie chiusa si compensa. Nel prisma verticale che galleggia, la pressione relativa dell’acqua sul fondo produce la spinta verso l’alto; le componenti orizzontali delle pressioni sulle facce laterali si compensano.

Consideriamo ora, solo per capire meglio la legge, **un prisma completamente immerso**. Le due facce orizzontali hanno la stessa area A, quella superiore si trova alla profondità h₁ e quella inferiore a h₂, maggiore di h₁. Le pressioni relative sono:

\[
p_1=\rho_a g h_1.
\]

\[
p_2=\rho_a g h_2.
\]

La forza di pressione è la pressione moltiplicata per l’area: la faccia superiore riceve una forza verso il basso, quella inferiore una verso l’alto. Sottraendo i due moduli, otteniamo la forza risultante verticale:

\[
S=(p_2-p_1)A.
\]

\[
S=\rho_a g(h_2-h_1)A.
\]

La differenza h₂ − h₁ è l’altezza del prisma. Moltiplicandola per A si ottiene il volume immerso Vᵢ. Dunque:

\[
S=\rho_a g V_i.
\]

Se lo stesso prisma scende più in basso senza cambiare volume, entrambe le profondità aumentano della stessa quantità: la loro differenza non cambia. Le pressioni locali aumentano, ma **la spinta resta uguale** nel liquido omogeneo di densità costante. La spinta è il risultato delle pressioni, non una seconda forza da sommare a esse. Per una forma qualsiasi si usa il principio di Archimede sul volume escluso, non il prodotto area per altezza di questo prisma.

</details>

<details>
<summary>Come si tiene fermo un galleggiante tutto sott’acqua?</summary>

Un altro galleggiante ha massa **0,12 kg** e volume **200 cm³**. È tenuto completamente immerso in acqua senza contatti con pareti o fondo. Usiamo g = 10 m/s². Qui non sta galleggiando liberamente: qualcuno esercita una forza aggiuntiva F verso il basso.

Prima convertiamo il volume: 200 cm³ = 200 × 10⁻⁶ m³ = 0,0002 m³. Tutto il corpo è immerso, quindi questo è anche il volume d’acqua spostato.

\[
S=1000\cdot10\cdot0{,}0002=2\,\mathrm N.
\]

Il peso del corpo, invece, è:

\[
P=0{,}12\cdot10=1{,}2\,\mathrm N.
\]

Scegliamo positivo il verso verso l’alto: S è positiva, mentre P e F sono moduli di forze dirette verso il basso. Se il corpo rimane fermo:

\[
S-P-F=0.
\]

\[
F=S-P=2-1{,}2=0{,}8\,\mathrm N.
\]

Occorre una forza di **0,8 N verso il basso**: è positiva come modulo, non negativa. Senza questa forza la spinta supererebbe il peso e il corpo, lasciato da fermo, inizierebbe ad accelerare verso l’alto. Non bisogna sommare 2 N e 1,2 N, perché le due forze hanno versi opposti.

</details>

## 3. Dal disegno al calcolo, un passaggio alla volta

Ci servono tre volumi distinti. **V** indica tutto il blocco, **Vᵢ** la parte immersa e **Vₑ** la parte emersa. I pedici «i» ed «e» sono etichette: non sono numeri per cui moltiplicare. Scriviamo **ρᵦ** per la densità del blocco e **ρₐ** per la densità dell’acqua.

La densità è massa divisa per volume, perciò la massa si ottiene moltiplicando densità e volume:

\[
\rho=\frac{m}{V}
\quad\Longrightarrow\quad
m=\rho V.
\]

Il peso è la massa moltiplicata per **g**, l’accelerazione di gravità. Per il blocco dobbiamo usare il suo volume **totale**, quindi:

\[
P=m_{\mathrm{blocco}}g=\rho_b Vg.
\]

La spinta, invece, è il peso dell’acqua spostata. Per quell’acqua dobbiamo usare il volume **immerso**:

\[
S=m_{\mathrm{acqua\ spostata}}g=\rho_a V_i g.
\]

Ora traduciamo l’equilibrio **S = P** sostituendo le due espressioni:

\[
\rho_a V_i g=\rho_b Vg.
\]

La stessa **g** moltiplica entrambi i membri. Possiamo dividere entrambi per g, che è diversa da zero:

\[
\rho_a V_i=\rho_b V.
\]

La gravità non è sparita dal fenomeno: semplicemente aumenta allo stesso modo peso e spinta, quindi non cambia la loro uguaglianza. Non occorre inserire 9,81 nel calcolo della frazione immersa.

Per lasciare **Vᵢ** da solo, dividiamo entrambi i membri per la densità dell’acqua:

\[
V_i=\frac{\rho_b}{\rho_a}V.
\]

Sostituiamo finalmente i dati, mantenendo visibili le unità:

\[
V_i=\frac{800\,\mathrm{kg/m^3}}{1000\,\mathrm{kg/m^3}}
\times450\,\mathrm{cm^3}.
\]

Le unità delle due densità sono identiche e si semplificano nel rapporto. Rimane il numero 0,80, che moltiplica un volume. **In questo passaggio possiamo lasciare il volume in cm³**, perché non stiamo usando una singola densità per calcolare una massa: stiamo usando un rapporto tra densità espresse nella stessa unità.

Per calcolare senza calcolatrice, dividiamo 450 in dieci parti uguali: 450 ÷ 10 = 45. Otto decimi sono otto di queste parti: 8 × 45 = 8 × (40 + 5) = 320 + 40 = 360.

\[
V_i=0{,}80\times450\,\mathrm{cm^3}
=360\,\mathrm{cm^3}.
\]

Abbiamo trovato la parte **immersa**. La domanda chiede quella **emersa**: dobbiamo ancora togliere la parte immersa dal volume totale.

\[
V_e=V-V_i=450\,\mathrm{cm^3}-360\,\mathrm{cm^3}
=\boxed{90\,\mathrm{cm^3}}.
\]

### Dal risultato al disegno

Nel disegno il blocco è diviso in dieci fasce uguali. Otto fasce sono sotto l’acqua e due sopra. Ogni fascia contiene 450 ÷ 10 = 45 cm³: le due fasce emerse contengono 2 × 45 = **90 cm³**. Il disegno, le percentuali e il calcolo stanno descrivendo lo stesso risultato.

### Un controllo rapido, senza calcolatrice

Il blocco ha l’80% della densità dell’acqua, quindi rimane immerso per l’80% del suo volume. Fuori resta il 100% − 80% = **20%**. Il 20% è un quinto, e un quinto di 450 è 90. Il risultato è positivo, inferiore al volume totale e più piccolo della parte immersa: i tre controlli sono coerenti con il disegno.

<details>
<summary>Voglio verificare anche masse, unità e forze</summary>

Un centimetro è un centesimo di metro. Un centimetro **cubo** è quindi (1/100)³ di metro cubo, cioè 1/1 000 000 m³. Perciò 450 cm³ = 0,000450 m³, mentre 360 cm³ = 0,000360 m³.

La massa del blocco è 800 kg/m³ × 0,000450 m³ = 0,360 kg. La massa dell’acqua spostata è 1000 kg/m³ × 0,000360 m³ = 0,360 kg. Le due masse coincidono. Moltiplicandole entrambe per g = 9,81 m/s² troviamo lo stesso valore delle forze: **P = S = 3,5316 N**, circa **3,53 N**.

Questo controllo chiarisce un errore possibile: nel prodotto m = ρV non puoi moltiplicare direttamente 800 kg/m³ per 450 cm³ e leggere il risultato come kg. Devi prima rendere compatibili le unità. Nella formula con il rapporto fra densità, invece, le due unità kg/m³ si erano già semplificate.

</details>

## 4. Cambia una cosa sola: la densità del blocco

Manteniamo il volume a **450 cm³** e l’acqua a **1000 kg/m³**. Consideriamo adesso un blocco della stessa forma e delle stesse dimensioni, ma di un materiale più denso: **900 kg/m³**.

Prima di muovere il controllo, prova a prevedere che cosa succederà: il blocco emergerà di più, emergerà di meno oppure resterà uguale?

### Il calcolo del caso a 900 kg/m³

Nei passaggi qui sotto fissiamo la densità del blocco a **900 kg/m³**. Scegli **Confronta con 900** per ritrovare questo caso anche nel disegno. Puoi continuare a esplorare altri valori con il cursore: le misure accanto al controllo seguono la tua scelta, mentre il calcolo seguente riguarda il caso a 900 kg/m³.

Passando da 800 a 900 kg/m³, a volume uguale il blocco contiene più massa. Ha quindi un peso maggiore rispetto al caso iniziale. Per equilibrarlo serve una spinta maggiore: deve essere esclusa più acqua, perciò una parte maggiore del blocco deve trovarsi sotto la superficie.

\[
\frac{V_i}{V}=\frac{900}{1000}=0{,}90.
\]

\[
V_i=0{,}90\times450=405\,\mathrm{cm^3},
\qquad
V_e=450-405=45\,\mathrm{cm^3}.
\]

Nel caso a 900 kg/m³ sono immerse nove fasce su dieci; ne emerge una sola. **Il volume emerso si è dimezzato: da 90 a 45 cm³.** Il volume totale non è cambiato. Nel confronto abbiamo cambiato soltanto la densità, non abbiamo schiacciato il blocco.

Mentre cambi la densità, osserva insieme la posizione del blocco, la frazione immersa e i due volumi. Ogni posizione mostra il nuovo equilibrio. Puoi così seguire la catena: **più massa nello stesso volume → più peso → più acqua da spostare → meno blocco fuori dall’acqua**.

<details>
<summary>Stesso blocco, liquido meno denso: emerge di più o di meno?</summary>

Prima di leggere il conto, prova a rispondere a parole. Riprendiamo il blocco iniziale da **450 cm³ e 800 kg/m³**. Lo mettiamo prima nell’acqua da 1000 kg/m³, poi in un olio che supponiamo abbia densità **900 kg/m³**. In entrambi i casi galleggia liberamente; entrambe le densità dei liquidi superano quella del blocco. Questa è una prova scritta: il cursore sopra continua a riguardare solo il blocco nell’acqua.

Il blocco non cambia: massa e peso sono identici nelle due prove. Per sostenerlo dobbiamo spostare la stessa massa di liquido. Un liquido meno denso contiene meno massa per ogni centimetro cubo, perciò deve essere spostato un volume maggiore.

Indichiamo con ρₗ la densità del liquido in cui galleggia. Dall’equilibrio S = P, cancellando g:

\[
\rho_l V_i=m.
\]

\[
V_i=\frac{m}{\rho_l}.
\]

Equivalentemente Vᵢ = (ρᵦ/ρₗ)V. Nell’acqua avevamo trovato 360 cm³ immersi. Nell’olio il rapporto vale 800/900 = 8/9: un nono di 450 è 50, otto noni sono 400.

\[
V_i=\frac{8}{9}\cdot450=400\,\mathrm{cm^3}.
\]

\[
V_e=450-400=50\,\mathrm{cm^3}.
\]

Il volume immerso aumenta da 360 a 400 cm³, il volume emerso diminuisce da 90 a 50 cm³. **Il blocco è più immerso nell’olio.** Le spinte sono uguali nei due equilibri perché il peso è uguale; non lo sono i volumi spostati, perché cambia la densità del liquido. Non confondere questo caso con il blocco da 900 kg/m³ in acqua: qui è il liquido ad avere densità 900 kg/m³.

</details>

<details>
<summary>E se la densità diventasse uguale o superiore a quella dell’acqua?</summary>

Se le densità sono uguali, il volume immerso richiesto è pari all’intero volume: non resta una parte emersa. Trascurando aria e altre forze, quando il corpo è completamente immerso peso e spinta coincidono a qualunque profondità in acqua omogenea. Non esiste una sola quota di equilibrio da indicare nel disegno.

Se la densità del blocco supera quella dell’acqua, la formula richiederebbe un volume immerso maggiore del blocco stesso. Questo risultato segnala che **il galleggiamento libero in superficie è impossibile con queste ipotesi**. Anche completamente immerso, il blocco riceve una spinta inferiore al peso e tende a scendere. La formula non autorizza a disegnare il 120% di un oggetto sott’acqua.

</details>

## 5. Riconosci tre errori che sembrano plausibili

**«La risposta è 360 cm³».** Quel numero è corretto per la parte immersa, ma la domanda chiede la parte emersa. Prima di correggere il calcolo, sottolinea l’ultima parola della domanda e completa Vₑ = V − Vᵢ. Un numero sbagliato da solo non dimostra quale ragionamento tu abbia seguito; questo è un controllo utile da fare.

**«Dato che è più leggero dell’acqua, ne emerge l’80%».** Il rapporto 800/1000 fornisce la frazione *immersa*. Puoi ritrovare il significato senza ricordare una regola: il blocco ha l’80% della massa che avrebbe l’acqua dello stesso volume, quindi per sostenerlo basta spostare l’80% di quel volume d’acqua. La parte emersa è il complemento al totale, cioè il 20%.

**«S = ρᵦgVᵢ».** La densità nella spinta è quella dell’acqua, perché stiamo calcolando il peso del *liquido spostato*. La densità del blocco serve invece per il peso del blocco. Scrivere accanto a ogni simbolo «di che cosa?» aiuta a separare le due masse.

## 6. Ora usa il ragionamento senza seguire l’esempio

Un altro blocco omogeneo ha volume **500 cm³** e densità **900 kg/m³**. Galleggia liberamente nella stessa acqua, di densità **1000 kg/m³**.

**Quanto volume rimane emerso?** Inserisci il numero in cm³ e, se vuoi, spiega in una frase perché la parte emersa è più piccola di quella immersa.

Puoi chiedere un suggerimento o aprire la soluzione; nessuna delle due azioni ti impedisce di continuare. La traccia conservata distingue una risposta autonoma da una risposta dopo un aiuto.

**Suggerimento 1:** dal rapporto tra le densità ricava quale frazione del volume si trova sott’acqua. Poi ricorda quale parte chiede la domanda.

**Suggerimento 2:** 900/1000 = 0,90. È immerso il 90%, quindi emerge il 10%. Quanto vale un decimo di 500 cm³?

**Soluzione, disponibile su richiesta:** Vᵢ = (900/1000) × 500 = 450 cm³. Vₑ = 500 − 450 = **50 cm³**. Il rapporto tra i volumi è rimasto 90%/10%, ma il blocco è più grande: per questo i volumi non sono gli stessi del caso precedente.

### E se raddoppiassimo le dimensioni in volume?

Raddoppia il volume del blocco da 500 a **1000 cm³**, mantenendo la densità a 900 kg/m³. Che cosa cambia: la percentuale emersa, il volume emerso oppure entrambi?

La **percentuale emersa resta il 10%**, perché il rapporto fra densità non cambia. Il **volume emerso raddoppia a 100 cm³**, perché il 10% si applica ora a un volume doppio. Distinguere una proporzione da una quantità è il ragionamento da trasferire al problema successivo.

## Che cosa ritroverai quando torni

Fermati un momento sul passaggio che ti è stato più utile. Puoi annotare la distinzione tra volume immerso ed emerso, il confronto tra i due materiali o il dubbio che rimane. Non serve copiare tutta la spiegazione: una frase scritta con parole tue può aiutarti a ritrovare il ragionamento.

Una frase possibile è: **«La spinta sostiene tutto il peso del blocco, ma dipende soltanto dal volume d’acqua spostato. Il rapporto fra densità dà la parte immersa; per trovare quella emersa devo sottrarre dal totale».**

Quando riprendi, prova a spiegare prima a parole perché un blocco più denso rimane più immerso. Poi ricostruisci il calcolo senza guardarlo. Se un passaggio manca, torna proprio a quel punto della spiegazione: avere letto una soluzione e saperla ricostruire sono due esperienze diverse.

---

## Specifica editoriale e scientifica per chi implementa

### Impostazione della pagina

Il testo essenziale è un’unica spiegazione percorribile verticalmente, con un titolo, un problema e sezioni riconoscibili. Non spezzare ogni paragrafo in una scheda e non nascondere la derivazione indispensabile dietro «Mostra tutto». L’eventuale vista a passaggi deve usare gli stessi contenuti, conservare contesto, permettere il ritorno immediato e poter essere confrontata con la lettura continua.

Il percorso rapido può mostrare una sintesi derivata dagli stessi blocchi: equilibrio → rapporto fra densità → parte immersa → complemento. La risposta rapida non sostituisce la spiegazione per chi la cerca.

### Rappresentazioni progressive

1. **Domanda:** blocco e linea dell’acqua, etichette «totale», «immerso», «emerso»; nessun diagramma ornamentale. Il disegno iniziale può essere dichiarato qualitativo finché non viene rivelato il rapporto.
2. **Forze:** aggiungere peso verso il basso e spinta verso l’alto. Per posizioni imposte le lunghezze seguono i moduli effettivi. Per la sola figura di equilibrio le lunghezze sono uguali.
3. **Acqua spostata:** evidenziare esclusivamente il volume sotto la linea. La massa del blocco usa invece l’intero rettangolo.
4. **Soluzione:** dieci fasce uguali, otto immerse e due emerse; 360 cm³ e 90 cm³. La geometria deve essere quantitativa e conforme al calcolo.
5. **Variazione:** stesso rettangolo, nove fasce immerse e una emersa; 405 cm³ e 45 cm³. Mai ridimensionare l’oggetto mentre si cambia la sola densità.

Per un prisma di altezza grafica H e frazione immersa f, la linea dell’acqua interseca il prisma a distanza (1 − f)H dall’estremità superiore. I due volumi mostrati devono avere somma esattamente V. Non usare il 63,8% del disegno storico per spiegare l’80%.

### Parametri e controlli indipendenti

| Caso | Densità blocco | Volume totale | Frazione immersa | Volume immerso | Volume emerso | Massa blocco | Peso con g = 9,81 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Esempio | 800 kg/m³ | 450 cm³ | 80% | 360 cm³ | 90 cm³ | 0,360 kg | 3,5316 N |
| Variazione | 900 kg/m³ | 450 cm³ | 90% | 405 cm³ | 45 cm³ | 0,405 kg | 3,97305 N |
| Trasferimento | 900 kg/m³ | 500 cm³ | 90% | 450 cm³ | 50 cm³ | 0,450 kg | 4,4145 N |
| Raddoppio volume | 900 kg/m³ | 1000 cm³ | 90% | 900 cm³ | 100 cm³ | 0,900 kg | 8,829 N |

Nel confronto di posizioni per il blocco iniziale, a f = 0,50 la spinta è 2,20725 N; a f = 0,80 è 3,5316 N; a f = 1 è 4,4145 N. Il peso rimane 3,5316 N. Se si riusa il modello Core che espone solo l’equilibrio, non fingere che la risposta di equilibrio rappresenti una simulazione del transitorio: le tre posizioni sono un diagramma statico costruito esplicitamente con S = ρₐgVᵢ.

### Ipotesi visibili

Corpo omogeneo e rigido; acqua omogenea in quiete; galleggiamento libero; nessun contatto, vincolo o forza esterna aggiuntiva; aria e tensione superficiale trascurate. Per le proporzioni grafiche in altezza: prisma di sezione costante. Nei controlli principali cambiare una sola variabile alla volta.

### Ricevute e limiti della preview

Registrare in modo distinto: previsione non valutata, lettura, tentativo autonomo, tentativo dopo suggerimento, apertura della soluzione e nota dello studente. Usare l’autorità Core per le ricevute reali. Questa implementazione conserva la traccia nel Core della copia di prova, separata dalla produzione, quando lo studente richiede il salvataggio. La traccia è un appunto con caso e tentativi, non una ricevuta di lettura o una conferma di competenza. Non introdurre una seconda persistenza nel browser. Non introdurre profili reali o dati di studenti nella preview.

### Confronto con il contenuto attuale

Fonte corrente letta: `77ce411db3b95afd45cb2a3ebe51588cbdded07c`, `officina-di-fisica/content/C2.json`, risorse C2-L004 e C2-E007. E007 pubblicato contiene cinque blocchi: una figura, una frase di impostazione, una formula che salta dall’equilibrio alla sostituzione numerica, la sottrazione finale e una frase di variazione qualitativa. La nuova bozza aggiunge i collegamenti mancanti fra testo, significato fisico, simboli, operazioni, unità, rappresentazione e trasferimento; non è una mera espansione del numero di parole.

Figura corrente letta: `officina-di-fisica/static/figures/C2-spinta.svg`, stesso commit. Il rettangolo del blocco va da y = 72 a y = 166, la superficie a y = 106: la frazione immersa disegnata è 60/94 = 63,8298%, non 80%. Il nuovo disegno deve correggere questa incoerenza nella preview senza sovrascrivere una versione editoriale non approvata.

### Criterio di giudizio umano

Andrea deve poter leggere e manipolare il percorso, dire dove perde il filo e confrontare le alternative. I controlli numerici e l’integrità tecnica sono necessari; non provano che il percorso sia chiaro, interessante o sufficientemente semplice. La bozza resta aperta fino a tale valutazione.
