# Revisione Ardesia–CRIC

Data (Europe/Rome): 2026-12-11T01:09:24+01:00

Modello: gpt-6.1-sol

Stato: rapporto del modello, revisione indipendente richiesta. Nessuna pubblicazione o approvazione umana.

# Rapporto di revisione fisico-didattica — C1–C6

## Perimetro e metodo

**Letture effettuate integralmente:**
- `review/sol-oracle-1.txt`, caratteri 0–4999: C1, C2 e prima parte di C3.
- `review/sol-oracle-2.txt`, caratteri 0–4645: conclusione di C3 e C4–C6.

Le due porzioni consecutive contengono tutti i sei esempi della sezione `#programma` della **landing**. Ho rifatto i ragionamenti e i calcoli a partire dai dati dei quesiti, senza usare il controllo aritmetico del coordinatore come prova indipendente.

**Esito complessivo del campione:** i sei risultati sono corretti nei rispettivi modelli introduttivi. Non emergono errori fisici o aritmetici da correggere obbligatoriamente. Di seguito distinguo le verifiche dalle integrazioni didattiche facoltative.

Il rapporto non riguarda la lavagna, il libro completo, gli altri materiali dei corsi, il funzionamento dell’interfaccia o l’architettura software. Non costituisce approvazione umana o certificazione scientifica dell’intero corpus.

---

## C1 — Accelerazione media e segno

**Fonte e porzione:** `review/sol-oracle-1.txt`, `#c1`, quesito e quattro passaggi della soluzione.

### Dati, incognita e ipotesi
- Velocità iniziale: \(v_i=+2\ \mathrm{m/s}\).
- Velocità finale: \(v_f=+8\ \mathrm{m/s}\).
- Intervallo: \(\Delta t=3\ \mathrm{s}\).
- Incognita: accelerazione media lungo l’asse e significato del suo segno.

Le velocità devono essere componenti rispetto allo stesso asse, con orientamento e riferimento invariati. Il testo lo esplicita. Non occorre assumere accelerazione costante.

### Risoluzione indipendente
Per definizione:
\[
\bar a=\frac{v_f-v_i}{\Delta t}
=\frac{(+8)-(+2)}{3}
=\boxed{+2\ \mathrm{m/s^2}}.
\]

L’unità è \((\mathrm{m/s})/\mathrm{s}=\mathrm{m/s^2}\). Il segno positivo indica che la variazione della componente di velocità è diretta nel verso positivo dell’asse.

### Plausibilità e controesempio
La variazione netta è \(+6\ \mathrm{m/s}\) in tre secondi: il risultato è coerente.

Non è però lecito dedurre un’accelerazione sempre positiva o costante. Per esempio:
- nel primo secondo, \(a=-1\ \mathrm{m/s^2}\), quindi \(v\) passa da \(2\) a \(1\ \mathrm{m/s}\);
- nei successivi due secondi, \(a=+3{,}5\ \mathrm{m/s^2}\), quindi \(v\) arriva a \(8\ \mathrm{m/s}\).

La media resta \(+2\ \mathrm{m/s^2}\). Inoltre, in generale, accelerazione positiva non significa aumento del modulo della velocità: una velocità che passa da \(-8\) a \(-2\ \mathrm{m/s}\) ha variazione positiva, ma modulo decrescente.

### Verdetto e intervento
**Corretto.** La soluzione distingue già opportunamente accelerazione media e costante.

**Proposta facoltativa, priorità bassa:** prevenire l’equivalenza impropria fra segno positivo e “aumento della rapidità”.

**Testo pronto da aggiungere al passaggio 4:**
> Il segno positivo riguarda il verso della variazione di velocità: non significa, in generale, che il modulo della velocità aumenti in ogni istante.

**Verifica necessaria dopo l’integrazione:** controllare la coerenza con il riferimento fissato al passaggio 1; non occorre cambiare il calcolo.

---

## C2 — Differenza di pressione e quota verticale

**Fonte e porzione:** `review/sol-oracle-1.txt`, `#c2`, quesito e quattro passaggi.

### Dati, incognita e ipotesi
- Densità: \(\rho=1000\ \mathrm{kg/m^3}\).
- Accelerazione gravitazionale: \(g\simeq10\ \mathrm{m/s^2}\).
- Dislivello verticale: \(0{,}20\ \mathrm m\).
- Incognita: \(p_{\text{bassa}}-p_{\text{alta}}\).

Il modello richiede acqua in quiete, densità uniforme, campo gravitazionale sostanzialmente uniforme e un unico liquido connesso. Sono condizioni coerenti con il quesito e dichiarate nella soluzione.

### Risoluzione indipendente
Scelto \(z\) positivo verso l’alto, l’equilibrio idrostatico dà:
\[
\frac{dp}{dz}=-\rho g.
\]
Poiché \(z_{\text{bassa}}-z_{\text{alta}}=-0{,}20\ \mathrm m\):
\[
p_{\text{bassa}}-p_{\text{alta}}
=-\rho g(-0{,}20)
=\boxed{2000\ \mathrm{Pa}=2\ \mathrm{kPa}}.
\]

Equivalentemente, scegliendo la profondità positiva verso il basso, si ottiene direttamente \(\Delta p=\rho g\Delta h\).

Unità:
\[
\frac{\mathrm{kg}}{\mathrm{m^3}}
\frac{\mathrm m}{\mathrm{s^2}}\mathrm m
=\frac{\mathrm N}{\mathrm{m^2}}=\mathrm{Pa}.
\]

### Plausibilità e controesempio
La pressione cresce scendendo. Non serve conoscere la pressione alla superficie: è un contributo comune che si elimina nella differenza.

**Controesempio a una generalizzazione scorretta:** due sonde distanti 20 cm orizzontalmente, ma alla stessa quota, misurerebbero la stessa pressione nel modello descritto. Conta il dislivello verticale, non la distanza totale fra le sonde.

### Verdetto e intervento
**Corretto, compresi segno e uso delle quote verticali.** Il testo distingue già la distanza verticale.

**Proposta facoltativa, priorità bassa:** aggiungere un confronto esplicito.

**Testo pronto:**
> Se le due sonde fossero alla stessa quota, la differenza di pressione sarebbe nulla anche se fossero lontane orizzontalmente.

**Verifica necessaria:** mantenere esplicita la condizione di liquido connesso e in quiete, essenziale per il confronto.

---

## C3 — Miscelazione e isolamento termico

**Fonti e porzioni:** `review/sol-oracle-1.txt`, `#c3`, quesito e soluzione fino alla frase finale interrotta; `review/sol-oracle-2.txt`, apertura, che completa il controllo dei calori scambiati.

### Dati, incognita e ipotesi
- \(m_f=0{,}200\ \mathrm{kg}\), \(T_f^{\,\text{iniziale}}=20\,^\circ\mathrm C\).
- \(m_c=0{,}100\ \mathrm{kg}\), \(T_c^{\,\text{iniziale}}=80\,^\circ\mathrm C\).
- Incognita: temperatura comune finale \(T\).

Occorrono equilibrio termico finale, assenza di scambi termici con l’esterno, capacità termica trascurabile del recipiente, stesso calore specifico costante e assenza di cambiamenti di stato. Nel modello si trascurano anche apporti di lavoro, per esempio da agitazione intensa. Le ipotesi termiche determinanti sono già presenti nel testo.

### Risoluzione indipendente
Il calore assorbito dall’acqua fredda è positivo; quello dell’acqua calda è negativo:
\[
Q_f+Q_c=0.
\]
Quindi:
\[
0{,}200c(T-20)+0{,}100c(T-80)=0.
\]
Eliminando il fattore comune:
\[
2(T-20)+(T-80)=0,
\qquad 3T=120,
\]
\[
\boxed{T=40\,^\circ\mathrm C=313{,}15\ \mathrm K}.
\]

Ogni termine del bilancio ha dimensione di energia:
\[
\mathrm{kg}\,\frac{\mathrm J}{\mathrm{kg\,K}}\,\mathrm K=\mathrm J.
\]
Le differenze di temperatura hanno lo stesso valore numerico in kelvin e gradi Celsius.

### Plausibilità e controesempio
La temperatura finale è interna all’intervallo iniziale ed è più vicina a \(20\,^\circ\mathrm C\), perché la massa fredda è doppia:
\[
Q_f=+0{,}200c\cdot20,\qquad
Q_c=-0{,}100c\cdot40.
\]
I moduli coincidono.

La media aritmetica \(50\,^\circ\mathrm C\) non conserva l’energia per queste masse.

**Controesempio fuori dalle ipotesi:** se il recipiente, inizialmente a \(20\,^\circ\mathrm C\), avesse capacità termica \(C_R>0\), il bilancio diventerebbe
\[
0{,}200c(T-20)+0{,}100c(T-80)+C_R(T-20)=0,
\]
e la temperatura finale sarebbe inferiore a \(40\,^\circ\mathrm C\).

### Verdetto e intervento
**Corretto.** Isolamento termico e assorbimento del recipiente sono trattati correttamente e come condizioni distinte.

**Proposta facoltativa, priorità bassa:** esplicitare la condizione finale di equilibrio e il lavoro trascurabile.

**Testo pronto da aggiungere alle ipotesi:**
> Cerchiamo la temperatura comune raggiunta all’equilibrio; trascuriamo anche l’energia fornita dall’eventuale agitazione.

**Verifica necessaria:** mantenere il bilancio limitato alle due masse d’acqua solo finché restano valide queste ipotesi.

---

## C4 — Resistori in parallelo

**Fonte e porzione:** `review/sol-oracle-2.txt`, `#c4`, quesito e quattro passaggi.

### Dati, incognite e ipotesi
- \(R_1=6\ \Omega\), \(R_2=3\ \Omega\).
- Sorgente ideale: \(V=12\ \mathrm V\).
- Incognite: correnti nei due rami.

Il parallelo implica collegamento agli stessi due nodi. Si assumono collegamenti ideali e comportamento ohmico; la sorgente mantiene 12 V nonostante la corrente erogata.

### Risoluzione indipendente
La tensione è comune, non la corrente:
\[
I_1=\frac{12\ \mathrm V}{6\ \Omega}=\boxed{2\ \mathrm A},
\qquad
I_2=\frac{12\ \mathrm V}{3\ \Omega}=\boxed{4\ \mathrm A}.
\]
Sono i moduli delle correnti convenzionali, dirette dal nodo a potenziale maggiore a quello a potenziale minore nei resistori.

Per conservazione della carica:
\[
I_{\text{tot}}=I_1+I_2=6\ \mathrm A.
\]
Controllo dell’equivalente:
\[
\frac1{R_{\text{eq}}}=\frac16+\frac13=\frac12\ \Omega^{-1},
\qquad R_{\text{eq}}=2\ \Omega.
\]

### Plausibilità e controesempio
A tensione uguale, il ramo con resistenza dimezzata conduce corrente doppia. L’equivalente è minore di ciascuna resistenza.

Anche il bilancio delle potenze torna:
\[
P_1=24\ \mathrm W,\quad P_2=48\ \mathrm W,\quad
P_{\text{sorgente}}=12\cdot6=72\ \mathrm W.
\]

**Controesempio a una topologia diversa:** in serie la corrente sarebbe comune e pari a \(12/(6+3)=4/3\ \mathrm A\). Non si possono applicare 12 V a ciascun resistore indipendentemente dai collegamenti.

### Verdetto e intervento
**Corretto, inclusa l’identificazione del parallelo attraverso i nodi.**

**Proposta facoltativa, priorità bassa:** precisare il verso convenzionale.

**Testo pronto:**
> I valori calcolati sono i moduli delle correnti; in ciascun resistore la corrente convenzionale va dal nodo a potenziale maggiore a quello a potenziale minore.

**Verifica necessaria:** se si aggiunge uno schema, controllare che entrambi i resistori siano realmente collegati agli stessi due nodi e che le frecce siano coerenti.

---

## C5 — Modo fondamentale della corda

**Fonte e porzione:** `review/sol-oracle-2.txt`, `#c5`, quesito e quattro passaggi.

### Dati, incognita e ipotesi
- Lunghezza: \(L=1{,}5\ \mathrm m\).
- Velocità di propagazione: \(v=6\ \mathrm{m/s}\).
- Entrambi gli estremi fissi.
- Incognita: frequenza fondamentale.

Si usa il modello di corda tesa ideale, con velocità uniforme e piccole oscillazioni trasversali. La velocità è già fornita: non occorre conoscere separatamente tensione e densità lineare.

### Risoluzione indipendente
Gli estremi fissi impongono due nodi. Per un modo stazionario:
\[
L=n\frac{\lambda_n}{2},\qquad n=1,2,\ldots
\]
Il fondamentale corrisponde a \(n=1\):
\[
\lambda_1=2L=3\ \mathrm m,
\qquad
f_1=\frac v{\lambda_1}
=\frac{6}{3}
=\boxed{2\ \mathrm{Hz}}.
\]

Unità: \((\mathrm{m/s})/\mathrm m=\mathrm{s^{-1}}\).

### Plausibilità e controesempio
Il periodo è \(0{,}5\ \mathrm s\). La forma fondamentale presenta due nodi agli estremi e un ventre centrale, come indicato nella soluzione.

**Controesempio cambiando i vincoli:** nel modello ideale con un estremo fisso e uno libero, il fondamentale avrebbe \(L=\lambda/4\), quindi \(f_1=v/(4L)=1\ \mathrm{Hz}\). Il fattore 2 dipende dunque dai vincoli.

### Verdetto e intervento
**Corretto.** I vincoli della corda sono usati esplicitamente e senza confondere frequenza e velocità.

**Proposta facoltativa, priorità bassa:** rendere più esplicito il modello.

**Testo pronto:**
> Consideriamo piccole oscillazioni trasversali di una corda tesa, con velocità di propagazione uniforme.

**Verifica necessaria:** eventuali figure devono mostrare nodi a entrambi gli estremi e un solo ventre nel fondamentale.

---

## C6 — Sollevamento e potenza media

**Fonte e porzione:** `review/sol-oracle-2.txt`, `#c6`, quesito e quattro passaggi.

### Dati, incognita e ipotesi
- Massa: \(m=2\ \mathrm{kg}\).
- Innalzamento verticale: \(\Delta z=3\ \mathrm m\).
- Durata: \(\Delta t=3\ \mathrm s\).
- \(g\simeq10\ \mathrm{m/s^2}\).
- Variazione di energia cinetica trascurabile.
- Incognita: potenza media utile contro la gravità, non potenza elettrica assorbita.

I 3 m vanno intesi come aumento di quota dell’acqua, equivalentemente del suo centro di massa per la massa complessivamente considerata, non come lunghezza del tubo.

### Risoluzione indipendente
Con quota positiva verso l’alto:
\[
\Delta U_g=mg\Delta z
=2\cdot10\cdot3
=\boxed{60\ \mathrm J}.
\]
Il lavoro della gravità è negativo:
\[
W_g=-60\ \mathrm J.
\]
L’energia utile fornita per aumentare l’energia potenziale è invece positiva. La potenza media corrispondente è:
\[
\bar P_{\text{utile}}=\frac{\Delta U_g}{\Delta t}
=\frac{60}{3}
=\boxed{20\ \mathrm W}.
\]

Unità:
\[
\mathrm{kg}\,\mathrm{m/s^2}\,\mathrm m=\mathrm J,
\qquad \mathrm J/\mathrm s=\mathrm W.
\]

### Plausibilità e controesempio
Il peso è circa 20 N e la velocità verticale media è \(1\ \mathrm{m/s}\): il prodotto dà nuovamente 20 W.

Il risultato non implica potenza istantanea costante: trasferire 60 J soltanto durante un secondo dei tre darebbe ancora 20 W medi sull’intero intervallo.

**Controesempio all’identificazione con l’assorbimento:** con rendimento complessivo \(\eta=0{,}50\), definito sullo stesso intervallo,
\[
\bar P_{\text{assorbita}}
=\frac{\bar P_{\text{utile}}}{\eta}
=40\ \mathrm W.
\]
Il rendimento non è dato, quindi l’assorbimento non è determinabile.

### Verdetto e intervento
**Corretto.** Il testo distingue già potenza utile e assorbita; non confonde la media con un valore istantaneo.

**Proposta facoltativa, priorità bassa:** chiarire la quota e rendere esplicita la distinzione media/istantanea.

**Testo pronto:**
> I 3 m sono l’aumento di quota verticale dell’acqua. I 20 W sono una media sui 3 s: la potenza istantanea può variare.

**Verifica necessaria:** mantenere questa interpretazione dell’altezza in eventuali figure e non presentare 20 W come assorbimento del motore.

---

## Sintesi operativa

| Esempio | Risultato verificato | Verdetto |
|---|---:|---|
| C1 | \(+2\ \mathrm{m/s^2}\) | Corretto; segno riferito all’asse, non costanza dell’accelerazione |
| C2 | \(+2\ \mathrm{kPa}\) scendendo | Corretto; conta il dislivello verticale |
| C3 | \(40\,^\circ\mathrm C\) | Corretto nelle ipotesi termiche dichiarate |
| C4 | \(2\ \mathrm A\) e \(4\ \mathrm A\) | Corretto; stessa tensione sui rami |
| C5 | \(2\ \mathrm{Hz}\) | Corretto per due estremi fissi |
| C6 | \(20\ \mathrm W\) utili medi | Corretto; assorbimento non determinabile senza rendimento |

**Interventi obbligatori rilevati: nessuno.** Le aggiunte proposte sono precisazioni didattiche a bassa priorità, non rimedi a risultati errati. La conclusione vale esclusivamente per i sei esempi letti nelle due porzioni indicate.

## Ricevuta delle letture effettive

- review/sol-oracle-1.txt — SHA256 `938353c656e02b6d97009f13fafbe435686c393d32870c47eee522b6f2630dc4`; offset 0, caratteri 5000.
- review/sol-oracle-2.txt — SHA256 `ee56330a7767285a4ee28e669abd73f67507b465fca58bb96e3df49f039f4771`; offset 0, caratteri 4646.
