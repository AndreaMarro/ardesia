# CRIC — standard visivo scelto

**Data:** 9 dicembre 2026
**Decisione:** concept 1, **Quaderno essenziale**.
**Mandato:** «CRIC ha tre concept visivi. Scegli lo standard prima di sviluppare la UI.»
**Stato:** scelta progettuale assunta su delega dell'utente; applicazione alla UI e validazione con utenti da eseguire.

## 1. Decisione vincolante per il prossimo intervento UI

CRIC adotta **Quaderno essenziale** come unico sistema visivo e di lettura. Il concept determina identità, tipografia, colori, gerarchie, spaziatura e componenti. Il banco affiancato e la pagina di ripresa sono disposizioni interne dello stesso sistema.

| Concept esaminato | Decisione | Ambito |
|---|---|---|
| 1. Quaderno essenziale | Standard principale | Tutte le superfici studente; spiegazioni complete, identità editoriale, navigazione e componenti comuni |
| 2. Banco del problema | Layout facoltativo | Esercizi nei quali il confronto simultaneo fra figura e lavoro aiuta a capire il passaggio |
| 3. Ripresa quotidiana | Organizzazione della pagina Oggi | Riprendere un'attività, capire il motivo della proposta e poter scegliere altro |

Il concept 2 non introduce una seconda palette o una testata scura autonoma. Il concept 3 non introduce un diverso colore per l'azione principale. Non si aggiunge un selettore di tre temi o di tre prodotti.

**Formula della decisione:** Quaderno essenziale è il sistema; il banco affiancato è un layout; la ripresa quotidiana è una funzione di Oggi.

## 2. Motivazione e compromessi

La specifica originaria identifica nella spiegazione completa e nella figura pertinente il carattere distintivo di CRIC. Il concept 1 dà loro una gerarchia visiva chiara e una superficie coerente con uno studio prolungato. Offre inoltre un riferimento applicabile a lezioni, esercizi e quaderno, senza rendere identica la struttura di ogni attività.

Il concept 2 è utile quando occorre tenere insieme rappresentazione e ragionamento: un circuito e le equazioni, un corpo e le forze, un grafico e la lettura delle sue variazioni. Come schema universale rischierebbe di trasformare ogni spiegazione in un modulo di campi e sezioni richiudibili.

Il concept 3 affronta bene il ritorno da telefono. La sua utilità riguarda soprattutto l'ordine delle priorità: cosa riprendere, perché, con quale aiuto. Non basta da solo a definire l'ambiente di lettura e risoluzione.

La principale correzione del concept 1 riguarda la densità: il titolo molto grande e gli ampi spazi del mockup vanno ridotti nelle schermate di lavoro. La domanda, la figura necessaria e il comando utile devono ricevere spazio adeguato. Le dimensioni del mockup non sono misure da copiare automaticamente.

Questa motivazione è una valutazione progettuale. Non costituisce una prova sperimentale di maggiore apprendimento.

## 3. Identità e regole visive

| Elemento | Standard scelto |
|---|---|
| Firma | **Cric \| Andrea Marro**, usando l'asset originale del marchio |
| Fondo | Carta chiara calda, uniforme e priva di texture ornamentali |
| Testo | Inchiostro scuro; grigi secondari soltanto se leggibili |
| Accento principale | Cobalto per azioni principali, collegamenti e selezione |
| Altri colori | Uso semantico coerente per feedback e figure; significato sempre espresso anche a parole |
| Titoli | Serif editoriale misurata; niente titoli da copertina ripetuti in ogni passaggio |
| Corpo e controlli | Sans leggibile; base iniziale 18 px desktop e 16–18 px mobile, da verificare nella UI |
| Formule | Rendering matematico accessibile, allineamenti chiari e spazio sufficiente; evitare formule raster come unica rappresentazione |
| Lettura | Larghezza del testo contenuta; obiettivo iniziale circa 60–75 caratteri per riga, adattato a formule e contenuto |
| Contenitori | Gerarchia tipografica, spazi e separatori; riquadri solo quando raggruppano informazioni che hanno una funzione comune |
| Azioni | Una sola azione dominante per sezione; indizio, approfondimento e cambio attività chiaramente secondari |
| Movimento | Solo per spiegare una relazione o un cambio di stato; rispettare la preferenza di movimento ridotto |

Le misure sono obiettivi iniziali di progetto, non risultati di un collaudo. Font esistenti, licenze e token dell'app vanno verificati prima di introdurre dipendenze o famiglie nuove.

## 4. Navigazione e superfici

La navigazione canonica è **Oggi · Microcorsi · Il mio quaderno**. I tre ingressi devono conservare nomi e significato su desktop, tablet e telefono.

### Oggi

La prima area utile contiene una proposta principale, un motivo fondato su una traccia reale e il comando per iniziare o riprendere. Esempio di microtesto, da mostrare soltanto se l'evento esiste: «L'ultima volta hai chiesto un indizio sulle proporzioni. Proviamo una variante».

La pagina offre anche la possibilità di cambiare attività. Il prossimo incontro e le alternative vengono dopo la proposta principale. Nessuna grande fotografia ornamentale deve allontanare inutilmente il comando di ripresa.

Quando non ci sono tentativi o riprese dovute, si descrive quello stato e si offre una prima attività. Non si inventano difficoltà, percentuali di preparazione o raccomandazioni personalizzate.

### Lezione

Lo standard didattico è il **racconto continuo**: spiegazione leggibile dall'inizio alla fine, sezioni raggiungibili, definizioni al primo uso e figure nel punto pertinente.

La progressività si applica agli aiuti volontari. La spiegazione completa non viene spezzata in passaggi obbligatori da sbloccare uno per volta. Gli approfondimenti conservano il punto di lettura e rendono evidente il ritorno.

### Esercizio

Testo, dati, figura e risposta formano un compito comprensibile. Indizio, esempio svolto e soluzione completa sono azioni distinte, con nomi che anticipano ciò che verrà mostrato.

Il feedback descrive ciò che è stato davvero controllato. Se il controllo riguarda un valore numerico, il comando si chiama «Controlla il risultato». Non si afferma di aver verificato il ragionamento libero quando il sistema non lo fa.

Un esito corretto con aiuti e uno autonomo restano distinguibili. Il salvataggio è uno stato diverso dalla correttezza.

### Banco affiancato

Si usa quando figura e passaggio devono restare confrontabili. Una figura può rimanere accanto al lavoro se non comprime il testo e non ostacola zoom o navigazione.

Su mobile l'ordine è semantico: contesto e dati, figura pertinente, domanda o passaggio, risposta e aiuti. Evitare due pannelli con scorrimenti concorrenti. Una figura si può richiamare senza perdere la posizione.

### Il mio quaderno

La vista iniziale rende utile la storia: ripresa proposta, passaggio osservato, eventuale aiuto usato, data e possibilità di riaprire. La cronologia segue; i filtri rimangono pochi e comprensibili.

Un'ipotesi sul motivo dell'errore resta correggibile. Un evento dichiarato dallo studente e un tentativo controllato direttamente da CRIC mantengono origine e stato distinti.

### Microcorsi e uso del tutor

I sei corsi hanno schede confrontabili. Calendario, prezzo e supporto vengono mostrati in base alle decisioni effettive.

Il tutor deve poter aprire direttamente una spiegazione, un esercizio, una figura o un laboratorio. La sequenza proposta allo studente non deve bloccare la selezione libera delle risorse in lezione.

## 5. Correzioni obbligatorie rispetto ai concept

1. **Concept 1: falsa scelta.** La singola radio già selezionata non va implementata. Se la frase è una consegna, diventa testo; se è una domanda, servono risposte reali e nessuna preselezione che riveli la soluzione.
2. **Concept 1: titolo e spazi.** Ridurre l'impostazione da copertina nelle attività ripetute; conservare gerarchia e respiro senza sacrificare il lavoro.
3. **Concept 2: navigazione divergente.** Allineare il menu ai tre ingressi canonici e applicare colori, controlli e titoli dello standard principale.
4. **Concept 2: passaggi richiudibili.** Non trasferire automaticamente la struttura a fisarmonica nelle lezioni. L'accesso alla spiegazione completa deve restare evidente.
5. **Concept 3: figura non pertinente.** Il bicchiere con la cannuccia evoca la rifrazione, mentre il caso proposto riguarda la dipendenza dal raggio. Per Poiseuille occorre una figura controllata di condotto, raggio e condizioni pertinenti.
6. **Tutti i concept: scienza e marchio.** Usare il marchio originale. Ricostruire e verificare diagrammi, versi, grandezze, proporzioni, unità e ipotesi. Le immagini generative sono riferimenti estetici e non figure scientifiche certificate.
7. **Supporto umano.** Il richiamo ad Andrea deve corrispondere al canale e ai tempi di supporto effettivamente definiti.

## 6. Criteri per la prima applicazione

La prima applicazione deve coprire un ciclo significativo con un contenuto già revisionato: **Oggi → attività → risposta → aiuto eventuale → feedback → quaderno → chiusura e ripresa**.

La verifica pertinente comprende:

- individuare il punto di partenza e poter scegliere un'altra attività;
- leggere la spiegazione completa senza ricostruirla fra tab;
- distinguere indizio, esempio, soluzione e risultato controllato;
- vedere uno stato di salvataggio attendibile e ritrovare il tentativo nel punto corretto;
- completare la stessa attività su telefono senza perdere dati o contesto;
- distinguere prima visita, nessuna ripresa dovuta, salvataggio fallito e sessione scaduta;
- usare controlli e navigazione da tastiera, con focus visibile;
- verificare zoom, formule, ordine di lettura e figure con strumenti e dispositivi pertinenti.

Per l'accessibilità, misurare almeno il contrasto del testo ordinario a 4,5:1 e del testo grande a 3:1. Verificare il reflow del contenuto ordinario alla larghezza equivalente di 320 CSS px, tenendo conto delle eccezioni per rappresentazioni che richiedono due dimensioni. Come obiettivo CRIC, prevedere aree di attivazione di almeno 44 × 44 CSS px per i controlli principali; il criterio WCAG 2.2 AA 2.5.8 usa una soglia di 24 × 24 CSS px con eccezioni definite.

Questi controlli non esauriscono un audit WCAG. Le immagini esaminate non certificano la conformità dell'implementazione.

Il checkpoint fornito dall'utente il 9 dicembre documenta già un prodotto locale con tre ingressi, ripresa, persistenza nativa e aiuti distinti. Lo standard va applicato al lavoro pertinente, preservando tali capacità. Il loro stato attuale dovrà essere riconfermato sul checkout reale prima di modificarlo.

## 7. Stato della consegna

- Direzione visiva: scelta in questa sessione.
- Specifica per il prossimo sviluppo UI: questo documento.
- Materiali esaminati: specifica del progetto e tutte e tre le immagini originali del repository.
- Implementazione UI in questa sessione: non eseguita.
- Repository e grafo in questa sessione: non modificati.
- Collaudo della UI risultante e valutazione con utenti: da eseguire.
- Decisioni commerciali, accettazione editoriale e pubblicazione: conservano il proprio perimetro.

Il checkpoint allegato riferisce un precedente blocco automatico del push del lavoro operativo. Questo documento non aggira quel blocco e non dichiara pubblicata la decisione nel repository.

## 8. Fonti e tracciabilità

Documenti e concept recuperati da `AndreaMarro/ardesia`; la main osservata in questa sessione è `11a5f29d7982e7135d675b587c9169f37f0bc980`.

- [Specifiche visive dell'8 dicembre](https://github.com/AndreaMarro/ardesia/blob/11a5f29d7982e7135d675b587c9169f37f0bc980/docs/cric-memory/projects/2026-12-08-studente/04_estetica_e_design.md), blob `1236a73000d72499fb23b31fac6243f6dd2d0e59`.
- [Indice dei tre concept e limiti](https://github.com/AndreaMarro/ardesia/blob/11a5f29d7982e7135d675b587c9169f37f0bc980/docs/cric-memory/projects/2026-12-08-studente/visuals/README.md).
- [Concept 1 — Quaderno essenziale](https://github.com/AndreaMarro/ardesia/blob/11a5f29d7982e7135d675b587c9169f37f0bc980/docs/cric-memory/projects/2026-12-08-studente/visuals/01_quaderno_essenziale.png), blob `987d4b14647723bf4972c909672d2de38ce375a7`.
- [Concept 2 — Banco del problema](https://github.com/AndreaMarro/ardesia/blob/11a5f29d7982e7135d675b587c9169f37f0bc980/docs/cric-memory/projects/2026-12-08-studente/visuals/02_banco_del_problema.png), blob `27ff5771b15bab88a087ed75a34e01773025ba9f`.
- [Concept 3 — Ripresa quotidiana](https://github.com/AndreaMarro/ardesia/blob/11a5f29d7982e7135d675b587c9169f37f0bc980/docs/cric-memory/projects/2026-12-08-studente/visuals/03_ripresa_quotidiana.png), blob `16310447590c428df790ed5a11587931eac6c101`.
- [Progetto studente](https://github.com/AndreaMarro/ardesia/blob/11a5f29d7982e7135d675b587c9169f37f0bc980/docs/cric-memory/projects/2026-12-08-studente/README.md).
- [Decisioni e rischi dell'8 dicembre](https://github.com/AndreaMarro/ardesia/blob/11a5f29d7982e7135d675b587c9169f37f0bc980/docs/cric-memory/projects/2026-12-08-studente/11_decisioni_domande_e_rischi.md).
- Checkpoint operativo del 9 dicembre: i due file NEXT-SESSION-PROMPT allegati dall'utente. Le informazioni sul prodotto locale provengono da tali checkpoint e non da una verifica live eseguita in questa sessione.
- [W3C — Contrast (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html).
- [W3C — Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html).
- [W3C — Target Size (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html).
