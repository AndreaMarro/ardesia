# C2-Q071 — proposta concreta per una spiegazione eccellente

**Stato: proposta editoriale originale, non approvata e non pubblicata nell'app.**
Riferimento: C2-Q071 v1 del seed, «La pompa mantiene la portata». La v1 resta
intatta. Testo e figure sotto sono materiale da valutare per una nuova edizione;
non attestano efficacia didattica o revisione dell'intero corso. La ricognizione
del consumer distingue il quesito da C2-E015/C2-L008, che trattano prima il
diverso vincolo della pressione fissata.

## Quesito di riferimento

Una pompa mantiene costante la portata di un fluido. Lunghezza del tubo e
viscosità non cambiano. Il raggio passa da 3 mm a 2 mm. Assumendo valido il
modello di Poiseuille in entrambe le prove, quanto vale il rapporto tra la
caduta di pressione finale e quella iniziale, Δp₂/Δp₁?

## Risposta rapida

**Servono 81/16 della caduta di pressione iniziale, circa 5,06 volte.**
A portata costante, Δp è inversamente proporzionale alla quarta potenza del
raggio. Quindi

\[
\frac{\Delta p_2}{\Delta p_1}
=\left(\frac{r_1}{r_2}\right)^4
=\left(\frac{3}{2}\right)^4
=\frac{81}{16}.
\]

Il tubo si restringe: per mantenere la stessa portata la pompa deve aumentare
la caduta di pressione. Il risultato, maggiore di uno, ha il verso atteso.

## Capisci perché

**1. Distingui ciò che imponi da ciò che cambia.** La pompa fissa Q. Restano
uguali anche la lunghezza L e la viscosità η. Il raggio diminuisce e la caduta
di pressione necessaria è la grandezza da trovare.

**2. Isola la grandezza richiesta.** La legge del modello è

\[
Q=\frac{\pi r^4}{8\eta L}\,\Delta p
\qquad\Longrightarrow\qquad
\Delta p=\frac{8\eta LQ}{\pi r^4}.
\]

Il fattore \(8\eta LQ/\pi\) è lo stesso nelle due prove. Quando dividi il
valore finale per quello iniziale, quel fattore si semplifica:

\[
\frac{\Delta p_2}{\Delta p_1}
=\frac{8\eta LQ/(\pi r_2^4)}{8\eta LQ/(\pi r_1^4)}
=\frac{r_1^4}{r_2^4}.
\]

**3. Leggi bene l'ordine del rapporto.** Compare \(r_1/r_2\), perché il raggio
è al denominatore della pressione. Usare \(r_2/r_1\) darebbe il reciproco e
prevederebbe una pressione minore nel tubo più stretto, con Q invariata.

**4. Calcola senza calcolatrice.** \((3/2)^2=9/4\); elevando ancora al quadrato
ottieni \(81/16\). Entrambi i raggi sono espressi in millimetri: l'unità si
elimina nel rapporto. Il rapporto delle pressioni è anch'esso senza unità.

**5. Collega il risultato al modello.** La resistenza idraulica
\(R_h=8\eta L/(\pi r^4)\) aumenta di 81/16. Per far passare lo stesso volume
di fluido ogni secondo, serve un aumento dello stesso fattore di Δp. La sola
riduzione dell'area non basta a ricavare questo risultato: la quarta potenza
appartiene al modello di moto viscoso nel tubo.

Il confronto richiede tubo rigido, diritto e orizzontale, sezione circolare
e raggio uniforme lungo ciascun tratto, condizioni stazionarie, flusso
laminare pienamente sviluppato, fluido newtoniano incomprimibile e
aderenza alla parete. Il risultato non si estende automaticamente a una
situazione che esce da queste ipotesi.

## Figure coerenti con il quesito

![Due sezioni alla stessa scala: raggio iniziale 3 mm e finale 2 mm, stessa portata. La caduta di pressione finale è 81/16 di quella iniziale.](q071-sezioni.svg)

Le sezioni rappresentano **due prove separate**, non due tratti consecutivi
dello stesso tubo. I raggi grafici sono 66 e 44 unità SVG, esattamente nel
rapporto 3:2 del quesito. Non riusare qui la figura di E015 che mostra raggi
in rapporto 2:1 e un diverso vincolo sperimentale.

![Grafico del rapporto di pressione contro il rapporto dei raggi, a portata costante. Il punto 2/3 e 81/16 è evidenziato sulla curva inversa di quarta potenza.](q071-pressione.svg)

Il grafico mostra \(y=x^{-4}\), dove \(x=r_2/r_1\) e
\(y=\Delta p_2/\Delta p_1\). Il punto del quesito è \((2/3;81/16)\).
Il punto \((1;1)\) è il controllo: se il raggio non cambia, non cambia la
caduta richiesta. Qui la curva è decrescente. La curva \(Q/Q_0=(r/r_0)^4\)
del confronto a pressione costante descrive un'altra domanda.

## Errori da spiegare, senza attribuirli automaticamente allo studente

| Risultato o ragionamento | Raccordo utile |
|---|---|
| 16/81 | Controllare quale rapporto è richiesto e quale variabile la pompa mantiene fissa; non diagnosticare il processo mentale dal solo numero. |
| 9/4 | Il quadrato descrive il rapporto inverso delle aree; nel modello di Poiseuille la resistenza dipende dalla quarta potenza. |
| 3/2 | La dipendenza della pressione dal raggio non è lineare in queste condizioni. |
| Q diminuisce | Sarebbe da discutere nel diverso confronto a Δp fissata; il testo qui impone Q costante. |

Non trasformare il quesito numerico in una scelta multipla per aggiungere
questi aiuti. Il feedback deve usare il formato del consumer reale e restare
distinto dal primo tentativo autonomo. La sola lettura della spiegazione non
assegna padronanza.

## Raccordo operativo al banco esistente

Proposta da implementare separatamente: un invito esplicito **«Verifica con
portata fissata»** riapre LAB3D-04 attraverso il contratto di caso esistente,
con origine Q071 riconoscibile. Non deve sostituire silenziosamente un caso
già preparato dal tutor. Conservare risposta/bozza e ritorno al quesito;
aprire o esplorare il banco non crea un tentativo autonomo.

Scenario sintetico concreto, nei limiti del selettore già presente: Q = 1
mL/s, L = 20 cm, η = 4 mPa·s, densità = 1000 kg/m³; r passa da 3 a 2 mm.
Il calcolo analitico produce Δp ≈ 25,1504 Pa e 127,3240 Pa, rapporto 81/16;
Re ≈ 53,05 e 79,58. Sono dati per un confronto futuro col modello nativo,
**non una nuova esecuzione del banco**, né valori fisiologici.

La consultazione ha mostrato che il link generico attuale apre invece la
previsione a pressione fissata. Se si conserva quel percorso, esplicitare
prima il cambio di vincolo; non presentarlo come esecuzione diretta di Q071.

## Consolidamento e cambio di vincolo

- **Consolidamento:** stessa Q, L e η; raggio dimezzato. Il rapporto delle
  pressioni è 16. Cambiare soltanto i numeri non dimostra trasferimento.
- **Cambio di vincolo:** stessi raggi 3→2 mm, ma ora Δp è fissata. Chiedere il
  rapporto delle portate: \(Q_2/Q_1=(2/3)^4=16/81\). Far dichiarare prima la
  grandezza controllata; nessuna attribuzione automatica di competenza.

## Provenienza, controlli e applicazione

[generate.py](generate.py) genera figure originali e [dati della curva](q071-pressione.csv);
[calculation.json](calculation.json) registra rapporti esatti, punti, scale,
scenario e limiti. I testi ordinari più piccoli nelle SVG sono ora 20 unità su
360 di larghezza: a 284 CSS px diventano circa 15,78 CSS px. È un calcolo
di progetto; la prova nel consumer e la soglia locale di 14 CSS px sono
documentate separatamente, senza attestazione normativa.

La prima [anteprima nel lettore reale](../gold-reader-preview/baseline/README.md)
ha mostrato che il grafico originario scendeva a 13,099 CSS px a 320 px,
con immagine di circa 262 px: l’ipotesi di una larghezza di 284 px non bastava.
La revisione modifica soltanto i font da 18/19 a 20 unità SVG, senza cambiare
testi, coordinate, curva, CSV, calcolo fisico o figura delle sezioni.
La [ricevuta della revisione](../gold-reader-preview/corrected/README.md)
riporta l’esito sullo stesso percorso autore → upload → anteprima, con dati
effimeri; non attribuire questa prova a una nuova edizione pubblicata.
La review matematica iniziale resta riferita alla proposta precedente alla
revisione tipografica; il delta dei sorgenti e la verifica nel lettore hanno
un proprio ambito di evidenza.
Dimensione reale, contrasto, tastiera, alternative testuali e ritorno vanno
verificati nel consumer destinatario.

Per adottare la proposta: identificare l'edizione pubblicabile, sottoporre
testo e figure al flusso editoriale esistente, applicare una nuova edizione,
verificare il raccordo senza regressioni e ottenere l'autorizzazione di
pubblicazione pertinente. Nessun campo di approvazione, versione live, schema
di caso, autorità di stato o sorgente del prodotto è cambiato in questa nota.
