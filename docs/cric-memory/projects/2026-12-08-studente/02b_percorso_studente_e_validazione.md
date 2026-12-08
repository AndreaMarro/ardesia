# 02b — Percorso dello studente e verifica dell'utilità

**Progetto CRIC / Ardesia · 8 dicembre 2026 · Proposta operativa**

## L'esperienza in una frase

«Capisco quale passaggio mi manca, lo imparo con una guida e verifico di saperlo rifare da solo.»

La promessa riguarda un processo osservabile. Non contiene una garanzia di ammissione o di voto. Le basi scientifiche e i loro limiti sono in [02 — Evidenze didattiche](02_evidenze_didattiche.md).

## La prima visita

La pagina mostra subito Andrea, il problema affrontato dal microcorso, il formato reale e un esempio di spiegazione. Una prova gratuita breve offre un risultato utile anche senza iscrizione: un passaggio da recuperare e un esempio corretto. La registrazione serve per salvare il percorso, non per leggere la prima spiegazione.

I sei percorsi restano confrontabili per argomento, prerequisiti, date, durata, prezzo e risultato concretamente allenato. «Tutto da zero» non è una descrizione abbastanza precisa: uno studente può saper fare i conti ma non scegliere la legge, oppure il contrario.

## Un caso concreto: fluidi

Questo è uno scenario progettuale originale; non rappresenta un esito osservato.

1. **Problema.** Nel modello di Poiseuille, con le altre grandezze rilevanti costanti e flusso laminare nel tubo ideale descritto, il raggio si dimezza: come cambia la portata?
2. **Prima risposta.** Lo studente sceglie «si dimezza». Il sistema registra risposta e aiuti, senza concludere subito «non sai le potenze».
3. **Chiarimento.** Mostra la dipendenza dalla quarta potenza e chiede quanto vale `(1/2)^4`. Se la risposta è corretta, è plausibile che il problema fosse nella scelta del modello; se è errata, va esplorato anche il calcolo. Resta un'ipotesi modificabile.
4. **Spiegazione.** Un rapporto tra le due portate rende visibili le quantità che restano costanti e quelle che cambiano. Il testo chiarisce il significato prima del conto: `Q₂/Q₁ = (r₂/r₁)^4 = 1/16`.
5. **Completamento.** Una variante guidata chiede di completare un solo passaggio; non viene valutata come autonomia.
6. **Nuovo problema.** Lo studente affronta una variante senza mostrare prima la legge. Può chiedere un aiuto, che viene registrato separatamente dal risultato.
7. **Ripresa.** Dopo un intervallo concordato, arriva una domanda nuova sul medesimo principio, oppure una discriminazione fra modelli. Il diario mostra l'evidenza raccolta, non una falsa percentuale di padronanza.

Nessuna analogia medica deve trasformare questo modello in una descrizione completa della circolazione reale. Le condizioni di validità fanno parte della spiegazione.

## Le schermate necessarie allo studente

| Schermata | Domanda a cui risponde | Contenuto essenziale |
|---|---|---|
| Oggi | «Da dove comincio?» | Una proposta breve, durata stimata, possibilità di accorciarla, prossima lezione e aiuto umano. |
| Lezione | «Che cosa abbiamo fatto?» | Sequenza dei passaggi, esempi, risorse pertinenti e ripresa personale. |
| Esercizio | «Come lo affronto?» | Enunciato leggibile, spazio di lavoro, invio risposta e aiuti graduati. |
| Diario | «Che cosa sto recuperando?» | Passaggio, ultima prova, aiuti usati, prossimo controllo; filtri solo se necessari. |
| Corso e materiali | «Dove approfondisco?» | Fonti curate, NotebookLM, schede e registrazioni disponibili, con ritorno chiaro al percorso. |

L'accesso ad altri strumenti non deve obbligare a ricostruire ogni volta contesto e cronologia. Il semplice link a NotebookLM può essere utile; non va presentato come integrazione dei tentativi se quei dati non arrivano davvero.

## La lezione live

- Una domanda iniziale riprende la lezione precedente.
- Tre finestre successive arrivano dopo spiegazione ed esercizio, aperte da Andrea.
- Durante la spiegazione non partono pop-up o notifiche automatiche.
- Chi sbaglia riceve un riscontro essenziale; il recupero personale esteso si apre quando non ostacola la lezione.
- Il docente vede un riepilogo di gruppo; una richiesta individuale arriva solo quando lo studente sceglie di condividerla.
- Dopo la lezione rimane una sequenza consultabile con i collegamenti ai materiali effettivamente usati. Questa funzione ha senso anche senza regia AI.

## Adattività iniziale: semplice ma reale

| Evidenza osservata | Prossima azione candidata | Cosa non concludere |
|---|---|---|
| Risposta sbagliata, causa poco chiara | Domanda breve di chiarimento o richiesta di mostrare un passaggio | Una categoria permanente di errore |
| Prerequisito incerto | Spiegazione mirata + esercizio guidato sul prerequisito | Necessità di ricominciare l'intera materia |
| Corretto con aiuto | Variante con un aiuto in meno | Competenza acquisita |
| Corretto senza aiuti subito dopo | Nuova verifica differita | Stabilità nel tempo |
| Corretto su variante differita | Ridurre la frequenza e inserire una scelta fra modelli | Padronanza universale dell'argomento |
| Errore ripetuto | Cambiare rappresentazione/spiegazione; rendere semplice chiedere aiuto | Insistere indefinitamente sullo stesso schema |

La proposta resta comprensibile: «Ti ripropongo questa idea perché l'ultima volta è servito un suggerimento». Lo studente può scegliere un altro argomento. Una regola deterministica ben documentata è una prima forma di adattività; un modello più complesso deve dimostrare un miglioramento misurabile.

## Dati minimi utili

Per il tentativo: identificativo e versione del quesito, abilità coinvolta, risposta, correttezza, livello di aiuto, condizione autonoma/assistita, data, eventuale tempo affidabile e origine. Il tempo in una scheda lasciata aperta non è tempo di lavoro certo.

Per un'importazione esterna: piattaforma dichiarata, riferimento consentito, risultato disponibile, conferma dello studente e livello di affidabilità. Un riassunto manuale non va confuso con un tentativo verificato dal fornitore.

Il testo libero e gli elaborati non sono necessari in ogni esercizio: acquisirli quando migliorano il supporto e rendere esplicito chi può consultarli.

## Verifica prima di vendere una promessa di efficacia

### Passaggio 1 — Controllo dei materiali

Verificare indipendentemente correttezza, condizioni, unità, risposte ammesse e adeguatezza al livello. Ogni esercizio deve avere una soluzione capace di spiegare i passaggi. Le varianti generate richiedono controllo, anche quando derivano da un modello approvato. Le ambiguità segnalate devono poter sospendere l'item.

### Passaggio 2 — Prova di comprensibilità

Con un piccolo gruppo volontario, osservare se gli studenti riescono a scegliere il percorso, iniziare, capire un feedback, trovare la prossima azione e chiedere aiuto senza istruzioni esterne. Cinque–otto partecipanti possono trovare problemi importanti dell'interfaccia; non dimostrano efficacia educativa o domanda di mercato.

### Passaggio 3 — Pilota didattico

Usare una coorte reale di microcorso. Raccogliere una breve prova iniziale, una prova immediata e una prova differita con problemi equivalenti mai mostrati, separando gli aiuti. Riportare numerosità, abbandoni, tempo impiegato e differenze di livello iniziale. Confronti pre/post descrivono il progresso ma non isolano la causa: entrano in gioco lezione, esercizio, studio esterno e selezione dei partecipanti.

### Passaggio 4 — Confronto della funzione

Quando il volume lo permette, confrontare una funzione alla volta, per esempio ripresa personalizzata contro ripresa fissa a parità di materiali e tempo. Definire prima risultato principale e analisi. Servono un disegno adeguato e una dimensione campionaria basata sull'effetto che si vuole rilevare; non scegliere un numero arbitrario e chiamarlo validazione.

## Misure da usare e da evitare

| Area | Misura utile | Perché non basta da sola |
|---|---|---|
| Apprendimento | Risoluzione autonoma differita di problemi nuovi equivalenti | Serve controllare difficoltà, aiuti e selezione degli studenti. |
| Diagnosi | Quanto spesso l'ipotesi d'errore viene confermata o corretta dal lavoro successivo | L'etichetta non è la competenza; non premiare classificazioni facili ma inutili. |
| Utilità | Percentuale di sessioni in cui lo studente trova e completa una prossima azione pertinente | Completare non garantisce apprendimento. |
| Chiarezza | Errori di navigazione e necessità di spiegazioni dell'interfaccia | Il gradimento estetico da solo non prova comprensibilità. |
| Sostenibilità | Tempo di Andrea per preparazione, revisione e assistenza per coorte | Va incluso il lavoro fuori dalle ore live. |
| Commercio | Contatti qualificati, iscrizioni effettive, rimborsi e margine dopo il lavoro reale | Click, tempo sul sito e download gratuiti non sono vendite. |

Evitare indicatori come «83% pronto», minuti di app come unico obiettivo, streak punitive, percentuali di successo prive di denominatore e promesse derivate da studi su altri prodotti.

## Priorità che questa analisi sostiene

**Indispensabili per il valore:** spiegazioni e problemi validi, progressione verso l'autonomia, continuità con la lezione, feedback utile, ripresa sostenibile e possibilità di chiedere aiuto.

**Prioritarie per Andrea ma da validare operativamente:** sei ambienti NotebookLM, integrazioni esterne e adattività più avanzata. Devono restare nel progetto, con una prova concreta del beneficio e del trasferimento dei dati. Non sono automaticamente prerequisiti per testare una prima esperienza completa.

**Opzionale dopo la prova del nucleo:** regia AI in tempo reale. La sequenza visiva di una lezione può già essere progettata e sperimentata con composizione manuale assistita, senza promettere autonomia del regista.
