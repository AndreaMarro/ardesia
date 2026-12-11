# Revisione Ardesia–CRIC

Data (Europe/Rome): 2026-12-11T03:52:30+01:00

Modello: gpt-6-luna

Stato: rapporto del modello, revisione indipendente richiesta. Nessuna pubblicazione o approvazione umana.

# Rapporto di controverifica circoscritta

**Fonti lette:** `review/pages-72-73.txt` (pagine stampate 72–73) e `review/page-74.txt` (pagina stampata 74). Le conclusioni riguardano esclusivamente gli esempi riportati in queste porzioni. Le fonti esterne nominate nel PDF non sono state lette.

## CRIC-EX72-REVIEW — Vasca

**Esito: coerente.**

A mezzo metro di profondità, con acqua di densità \(1000\ \mathrm{kg/m^3}\) e \(g\simeq10\ \mathrm{m/s^2}\):

\[
\Delta p_{\text{idrostatica}}=\rho gh
=1000\cdot10\cdot0{,}5
=5000\ \mathrm{Pa}=5\ \mathrm{kPa}.
\]

Inizialmente la pressione assoluta è \(100+5=105\ \mathrm{kPa}\). Se la chiusura aumenta di \(8\ \mathrm{kPa}\) la pressione sopra l’acqua, la pressione alla superficie diventa \(108\ \mathrm{kPa}\) assoluti. A mezzo metro, la pressione assoluta è quindi \(108+5=113\ \mathrm{kPa}\). Rispetto all’aria esterna, rimasta a \(100\ \mathrm{kPa}\), la pressione relativa letta dal sensore è:

\[
113-100=\boxed{13\ \mathrm{kPa}}.
\]

Il segno è positivo: la pressione nel liquido supera quella dell’aria esterna.

**Punto nel PDF:** p. 72, «Ai 5 kPa idrostatici si aggiungono gli 8 kPa imposti. La lettura relativa sale a 13 kPa.»

**Limite e proposta editoriale:** il calcolo è coerente con il riferimento all’aria esterna invariata e con l’aumento di \(8\ \mathrm{kPa}\) della pressione sopra l’acqua. Per rendere esplicito il passaggio tra pressione relativa e assoluta, si potrebbe aggiungere: «La superficie passa da 100 a 108 kPa assoluti; a mezzo metro si hanno 113 kPa assoluti, cioè 13 kPa relativi all’aria esterna».

## CRIC-EX73-REVIEW — Manometro a U

**Esito: coerente, con un’ipotesi esplicita utile.**

La superficie dal lato del gas è più alta di \(15\ \mathrm{mm}\): il gas preme meno dell’aria. Dunque il segno della pressione relativa, riferita all’atmosfera, è negativo:

\[
p_{\text{rel}}=p_{\text{gas}}-p_{\text{atm}}
=-\rho_{\text{Hg}}gh.
\]

Il PDF esprime correttamente il risultato come \(-15\ \mathrm{mmHg}\). Usando la conversione riportata, \(1\ \mathrm{mmHg}\simeq133\ \mathrm{Pa}\):

\[
-15\cdot133=-1995\ \mathrm{Pa}\simeq\boxed{-2{,}0\ \mathrm{kPa}}.
\]

Qui \(15\ \mathrm{mm}\) è il **dislivello verticale finale fra le due superfici**, non lo spostamento di un solo ramo. Il testo chiarisce il punto con l’esempio precedente: se i due livelli si muovono di \(10\ \mathrm{cm}\) in versi opposti, il dislivello da usare è \(20\ \mathrm{cm}\).

**Punto nel PDF:** p. 73, «Il gas preme meno dell’aria. Vale −15 mmHg, circa −2 kPa perché 1 mmHg ≃ 133 Pa.»

**Limite e proposta editoriale:** la conversione e il segno sono comprensibili; il chiarimento sul dislivello finale è già presente nella stessa pagina. La frase «La pressione assoluta resta positiva» presuppone una pressione atmosferica ordinaria, superiore a circa \(2\ \mathrm{kPa}\). Si potrebbe esplicitare: «A pressione atmosferica ordinaria, la pressione assoluta del gas resta positiva: \(p_{\text{gas}}=p_{\text{atm}}-2\ \mathrm{kPa}\) circa».

## CRIC-EX74-REVIEW — Pistoni

**Esito: coerente nel modello ideale descritto.**

A parità di forma dei pistoni, il rapporto fra le aree è il quadrato del rapporto fra i diametri. Se il diametro grande è triplo di quello piccolo:

\[
\frac{A_{\text{grande}}}{A_{\text{piccola}}}=3^2=9.
\]

Con \(40\ \mathrm{N}\) sul pistone piccolo, il rapporto ideale dà \(F_{\text{grande}}=9\cdot40=360\ \mathrm{N}\). Per la conservazione del volume, la corsa in uscita è un nono di quella in ingresso:

\[
s_{\text{uscita}}=\frac{18\ \mathrm{mm}}9=\boxed{2\ \mathrm{mm}}.
\]

Se si dimezza solo il diametro piccolo, la sua area diventa un quarto; a diametro grande e forza applicata invariati, il rapporto delle aree passa da \(9\) a \(36\). Di conseguenza, la forza in uscita quadruplica, da \(360\ \mathrm{N}\) a \(1440\ \mathrm{N}\). A pari corsa d’ingresso di \(18\ \mathrm{mm}\), la corsa d’uscita diventa un quarto di \(2\ \mathrm{mm}\), cioè \(\boxed{0{,}5\ \mathrm{mm}}\).

Il lavoro ideale si conserva: inizialmente \(40\cdot0{,}018=0{,}72\ \mathrm{J}\) in ingresso e \(360\cdot0{,}002=0{,}72\ \mathrm{J}\) in uscita; dopo il dimezzamento, \(1440\cdot0{,}0005=0{,}72\ \mathrm{J}\). Il guadagno di forza è accompagnato da una corsa d’uscita minore.

**Punto nel PDF:** p. 74, «Bastano 40 N per equilibrare 360 N. Una corsa d’ingresso di 18 mm solleva la piattaforma di appena 2 mm»; nella prova, «L’area piccola scende a un quarto».

**Limite e proposta editoriale:** non emerge un errore nei rapporti. Il risultato vale per le forze aggiuntive nel modello dichiarato: liquido incomprimibile, pistoni idealizzati, attrito e peso dei pistoni trascurati e differenze di quota trascurabili per il bilancio del lavoro. «Equilibrare 360 N» descrive un equilibrio, non garantisce da solo il sollevamento di un carico con accelerazione. Si potrebbe precisare che le forze indicate sono quelle del modello ideale e che, in condizioni reali, attriti e pesi incidono sulla forza necessaria.

**Chiusura:** questi tre controlli circoscritti non certificano il libro né la sua efficacia didattica.

## Ricevuta delle letture effettive

- review/pages-72-73.txt — SHA256 `b1fd52fb1807c4e5f197f29476ac8feda41b9c36461079d62d16d0016d34d3be`; offset 0, caratteri 3584.
- review/page-74.txt — SHA256 `d29a9e40d4333ad04c48854e2471bd9f9956c746fef31ee790cf5535efba09a4`; offset 0, caratteri 2010.
