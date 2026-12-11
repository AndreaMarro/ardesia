# Estetica e design dell'esperienza

**Nota di aggiornamento 2026-12-11T01:10:22+01:00:** la scelta allora pendente è stata risolta il 9 dicembre con «Quaderno essenziale». [Decisione e fonte](../../evidence/quaderno-essenziale-20261209/README.md), [raccordo attuale](../../evidence/convergenza-20261211/ui-ux/README.md). Il testo storico sotto resta conservato.

**Direzione proposta, non ancora selezionata da Andrea.** Le immagini sono concept generativi, non schermate dell'app e non prove di accuratezza scientifica o accessibilità. [Anteprime e limiti](visuals/README.md).

## Identità raccomandata

Conservare **Cric | Andrea Marro** nell'esperienza studente. Ardesia rimane la rete di strumenti e continuità didattica: non chiedere allo studente di scegliere fra due prodotti per iniziare lo stesso esercizio. Questo è un assetto di comunicazione proposto, non una rinomina dei repository o una migrazione.

La direzione raccomandata è un **quaderno scientifico sobrio**: fondo chiaro, inchiostro scuro, titoli leggibili, figure precise, pochi accenti. Una pagina deve comunicare ordine prima di comunicare tecnologia. Il tratto riconoscibile è la spiegazione, accompagnata da una figura che cambia soltanto quando il problema lo richiede.

Il patrimonio visivo Ardesia suggerisce ardesia, cobalto, ocra e viridiano; il frontale CRIC osservato usa crema e inchiostro. La proposta mantiene questa continuità senza importare tutta la complessità delle vecchie superfici.

## Tre alternative effettivamente prodotte

| Opzione | Che cosa privilegia | Limite da risolvere |
|---|---|---|
| **1. Quaderno essenziale** | Spazio, testo continuo, un passo per volta, identità editoriale | Il concept contiene una sola opzione radio già selezionata: nel prodotto usare risposta vera o azione senza falsa scelta |
| **2. Banco del problema** | Figura e lavoro affiancati; riconoscere, impostare, controllare | Su mobile diventa una colonna; la struttura non deve ridurre ogni spiegazione a un modulo |
| **3. Ripresa quotidiana** | Ritorno rapido da telefono, motivo della ripresa e aiuto umano vicino | L'immagine del bicchiere richiama la rifrazione, non la legge di Poiseuille: va sostituita con figura pertinente |

Raccomandazione: identità dell'opzione 1, workspace dell'opzione 2 nelle attività che ne hanno bisogno, semplicità dell'opzione 3 per Oggi su telefono. La scelta non significa mescolare tre palette o tre navigazioni. La navigazione canonica rimane **Oggi · Microcorsi · Il mio quaderno**.

Le frecce e le proporzioni nei concept di galleggiamento non sono certificate. Le figure di produzione saranno SVG o disegni controllati con ipotesi e grandezze corrette. Anche il marchio generato va sostituito dall'asset originale, non ridisegnato involontariamente da un modello.

## Sistema visivo proposto

| Elemento | Regola |
|---|---|
| Fondo | Carta chiara uniforme; niente texture che riduce la leggibilità |
| Testo | Inchiostro scuro; corpo di base circa 18 px desktop e 16–18 px mobile, da provare |
| Titoli | Serif editoriale misurata; font esistente riusabile o famiglia con licenza verificata |
| UI e formule | Sans leggibile per controlli; rendering matematico con testo alternativo sensato |
| Azione principale | Un accento cobalto; una sola azione dominante per sezione |
| Feedback | Testo e icona oltre al colore; errore locale, istruzione per correggere, stato di salvataggio distinto |
| Spaziatura | Ritmo coerente, larghezza del testo contenuta, margini sufficienti per formule e annotazioni |
| Contenitori | Poche cornici, righe e gerarchia tipografica; evitare una griglia di card equivalenti |
| Movimento | Solo per comunicare cambio di stato o relazione; rispettare preferenza di movimento ridotto |
| Figure | Funzionali al problema; didascalia, unità e assunzioni esplicite |

I valori sono criteri di progetto da verificare su browser e dispositivi reali, non un audit già superato. Contrasto, zoom, focus e target tattili vanno misurati nella UI implementata, non dedotti da un'immagine.

## Struttura delle superfici

**Oggi.** Titolo breve, una proposta principale, ragione leggibile («L'altra volta hai usato un indizio sulle proporzioni»), tempo orientativo e link per cambiare attività. Sotto: prossimo incontro e una ripresa alternativa. Nessun cruscotto con percentuali di preparazione inventate.

**Lezione.** Racconto continuo al centro, figura nel punto pertinente, passaggi della sequenza raggiungibili. Definizioni vicine al primo uso. Un approfondimento si apre conservando il punto e offre un ritorno evidente. La completezza non deve dipendere dal trovare una tab nascosta.

**Esercizio.** Testo, dati, figura e risposta; aiuti progressivi volontari. Dopo l'invio: cosa è stato controllato, quale passaggio rivedere, cosa fare adesso. Il bottone dice «Controlla il risultato» se il sistema controlla un numero; non promette di aver capito il ragionamento.

**Quaderno.** La prima vista è la prossima ripresa, poi la storia. Filtri limitati a tema e stato, nessun albero profondo. La scheda non si chiama «Hai una lacuna grave»: descrive il passaggio osservato e consente di correggere l'ipotesi.

**Microcorsi.** Sei schede comparabili con destinatario, abilità concreta, calendario, durata e prezzo effettivi. La scheda dettagliata contiene campione di spiegazione e modalità di supporto. C6 va chiarito prima di pubblicare un'offerta acquistabile.

## Landing e dimostrazione di valore

Prima schermata proposta: **«Quando la fisica ti blocca, capiamo da quale passaggio ripartire.»** Sottotitolo: microcorsi con Andrea, esercizi spiegati e riprese mirate. Volto reale del docente e un esempio del metodo hanno più valore di una composizione astratta di strumenti AI.

Sequenza della pagina: promessa circoscritta → demo di un problema → funzionamento fra le lezioni → sei percorsi → Andrea e modalità di aiuto → calendario/prezzi reali → domande frequenti → azione. CTA della demo «Prova un primo passo»; CTA commerciale coerente con lo stato effettivo, ad esempio «Vedi le prossime date». Nessuna disponibilità o scarsità inventata.

La demo deve durare pochi minuti e mostrare un passaggio utile anche a chi non compra. Non diagnostica l'intera preparazione, non richiede un account prima del primo valore e non obbliga a lasciare il numero di telefono per leggere la soluzione.

## Stati da progettare prima del codice

Zero tentativi; prima attività; corretto con aiuti; corretto autonomo; risposta errata; salvataggio in corso/fallito; sessione scaduta; accesso revocato; notebook non disponibile; integrazione non collegata; importazione incompleta; nessuna ripresa dovuta; notifiche negate. Una pagina di errore tecnica non deve sostituire tutto il percorso senza una spiegazione e un'uscita utile.

## Passaggio alla realizzazione

La skill Product Design richiede una scelta della direzione visiva prima di implementare la UI. Le tre opzioni sono state rese concrete qui; la scelta di Andrea resta pendente. Questo vincolo **non blocca** ricerca, documentazione, verifica del diario esistente o configurazione di Paperclip.

Il [FigJam del ciclo didattico](https://www.figma.com/board/6xHXmAcii57xeLuPZTcLqP) è una mappa editabile delle decisioni, non un prototipo cliccabile di schermate. Il primo prototipo funzionale dovrà mostrare il ciclo completo in desktop e mobile con dati sintetici e contenuti revisionati. Evitare di produrre un'altra galleria che non arriva mai al salvataggio e alla ripresa.
