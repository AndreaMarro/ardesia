# Revisione Ardesia–CRIC

Data (Europe/Rome): 2026-12-11T01:31:36+01:00

Modello: gpt-6.2-astra

Stato: rapporto del modello, revisione indipendente richiesta. Nessuna pubblicazione o approvazione umana.

# Ardesia–CRIC — rapporto di sintesi sullo snapshot `08227b5`

**Esito:** il rilievo bloccante riguarda ciò che la landing e il diario fanno credere allo studente: non aprire un suggerimento non dimostra autonomia; ripetere un problema non dimostra trasferimento a problemi nuovi. Non emerge invece dagli estratti un errore di calcolo che imponga di correggere i sei esempi controllati. Il primo esito riguarda il significato delle affermazioni, il secondo un campione didattico: nessuno dei due vale come giudizio sull’intero prodotto. **Questo rapporto non autorizza la pubblicazione.**

**Lettura effettiva e condizione di avvio.** Ho letto integralmente il solo pacchetto Astra `review/astra-join.txt`, offset 0, lunghezza 10 647 caratteri, datato 11 dicembre 2026 alle 01:21:14 +01:00, SHA256 `583fe1f523008688efc49c5f7eb7d88d31fa0bc05ae61cc3d05d517a5d6b53e9`. **Non ho letto integralmente gli otto originali**; la selezione può omettere dettagli, comprese controprove. La presenza di otto rapporti completi e datati è attestata dal coordinatore, che riferisce la lettura integrale da parte del root e l’accettazione dei quattro recuperi. Quattro run nativi risultano `succeeded`; negli altri quattro il modello aveva completato il rapporto ma la consegna era fallita con HTTP400. Il recupero non ha comportato nuova inferenza e non cambia lo stato `failed`. È su questa attestazione, non su un mio controllo indipendente degli originali, che si fonda l’avvio della sintesi.

## 1. Difetti bloccanti per le affermazioni interessate

| Priorità e fonte nel pacchetto | Difetto e forza della prova | Intervento, owner e criterio di accettazione |
|---|---|---|
| **1 — Diario/lavagna: attribuzione di autonomia.** `sol-adversary`, estr. 1 | **Alta.** Il worker descrive un ramo di rendering che tratta un valore falso **o mancante** di `assisted` come autonomia. È un rilievo preciso sul testo generato, non una prova di come il backend abbia prodotto il campo. Anche un `false` valido non esclude aiuti esterni o una soluzione consultata prima. | **Owner: responsabile diario, con QA dati.** Confermare il significato del campo. Se misura l’apertura di suggerimenti nel tentativo, usare «Nessun suggerimento aperto in questo tentativo» per il negativo noto e «Uso dei suggerimenti non disponibile» per il dato ignoto. **Accettazione:** casi documentati con `true`, `false`, `null` e campo assente; nessuno attribuisce autonomia e nessun valore ignoto è mostrato come negativo noto. |
| **2 — Landing: portata della promessa didattica.** `sol-adversary`, estr. 3–4 | **Alta per il marketing.** Il caso descritto documenta un secondo tentativo sullo *stesso* problema. La vista cambia presentazione e azioni in base a campi ricevuti: ciò non dimostra trasferimento, pianificazione automatica, persistenza o efficacia. Non dimostra neppure che queste capacità siano assenti. | **Owner: responsabile marketing, con responsabile didattico.** Descrivere l’esempio come «Secondo tentativo sullo stesso problema». Distinguere la dimostrazione in landing dagli stati effettivi della lavagna. **Accettazione:** per ciascuna promessa resta identificabile un comportamento osservato o una prova pertinente; senza tale prova, la formulazione più ampia viene circoscritta. Il secondo tentativo non è usato come prova di trasferimento. |

Questi blocchi riguardano formulazioni e inferenze specifiche. Gli estratti non giustificano né il rifacimento dell’intero diario né il ritiro indiscriminato dei dati quantitativi dalla landing.

## 2. Miglioramenti di marketing e fruibilità, in ordine di priorità

| Priorità e fonte | Valutazione critica | Intervento, owner e criterio di accettazione |
|---|---|---|
| **1 — Distinguere diario ed esempio.** `luna-links`, estr. 1–2 | **Media.** Le destinazioni sono distinte nel markup; non è documentato che lo siano altrettanto per chi legge le etichette. Il worker non ha verificato un ostacolo di login. | **Owner: UX landing.** Riservare «Esplora il diario» al percorso `/diario/` e usare «Apri l’esempio sul sito esterno» per l’altra destinazione. **Accettazione:** destinazione e natura dell’esempio si distinguono senza ispezionare l’URL; ogni indicazione sull’accesso coincide con la prova da sessione anonima descritta sotto. |
| **2 — Rendere decidibile da dove iniziare.** `luna-index`, estr. 1–2 | **Media.** La scelta per argomento è utile per il ripasso, ma la descrizione di C6 lascia incerto l’ordine per chi inizia. «Esempi introduttivi» descrive gli esempi, non i prerequisiti del corso. Non è provato che C6 debba venire per ultimo. | **Owner: responsabile dei corsi.** Indicare nell’indice l’ordine libero, consigliato o obbligatorio effettivo; esplicitare prerequisiti e condizioni di accesso ai quesiti. **Accettazione:** per ciascuno dei sei corsi si può stabilire cosa occorre sapere e se si può iniziare da lì; C6 distingue esplicitamente consiglio didattico e vincolo d’accesso. |
| **3 — Chiarire il bilancio di portata senza inventare un errore numerico.** `luna-coverage`, estr. 1; `sol-oracle`, estr. 1–2 | **Media per la comprensione.** «Senza perdite» può far pensare alle perdite di carico, diverse da una fuga di fluido. L’osservazione linguistica non smentisce il valore di 22 mL/s; il controllo di Sol su sei esempi non risolve l’ambiguità di questo passo. | **Owner: redattore scientifico.** Verificare dati, rami e ipotesi del problema. Se l’ipotesi pertinente è l’assenza di fughe, scrivere «In regime stazionario, per un liquido incomprimibile e in assenza di fughe di fluido, dall’altro ramo escono 22 mL/s». **Accettazione:** il responsabile ricava il valore dai dati del quesito mediante continuità e il testo non suggerisce che occorra annullare le perdite di carico. |
| **4 — Correggere solo refusi riproducibili.** `luna-coverage`, estr. 2 | **Bassa, condizionata.** Le parole unite sono certe nell’estrazione, non nella pagina visualizzata; un’interruzione HTML omessa è una spiegazione alternativa. | **Owner: QA editoriale.** Confrontare i passaggi segnalati con la pagina resa. **Accettazione:** per ogni occorrenza, registrare «visibile» o «solo estrazione»; modificare il prodotto soltanto nel primo caso. |

## 3. Verifiche mancanti e decisioni che ne dipendono

1. **Prove a sostegno del marketing — priorità alta.** `luna-claims`, estr. 1–2, ha ragione sul limite della preview: tre pagine mostrano pressione idrostatica, manometro e principio di Pascal con formule ed esempi, non la correttezza del manuale completo. **Non segue però che vadano rimossi «233 pagine» e «sei corsi»:** il root riferisce ricevute già verificate per questi dati, le immagini e la pubblicazione. Sono prove riferite dal coordinatore, non lette da me o da Luna in quel campione. **Owner: responsabile marketing con custode delle ricevute. Accettazione:** associare ogni affermazione alla ricevuta della versione pertinente; presentare le tre pagine come anteprima. Per «senza login» o formule analoghe (`luna-links`, estr. 2), documentare invece il percorso effettivo in una sessione anonima, inclusi eventuali passaggi intermedi. Una ricevuta sul libro non prova l’accessibilità del diario.

2. **Accesso ai percorsi e retest — priorità alta per la fruibilità della lavagna.** `luna-negatives`, estr. 1–2, individua il passaggio verso `api` con `course` presente e `owned` vuoto. Non dimostra che venga concesso accesso né che `/v1` sia errato. **Owner: responsabile applicativo e QA. Accettazione:** definire prima l’esito atteso e registrare, su entrambi gli shell, esito, messaggio e versione dell’endpoint per corso posseduto, non posseduto e inesistente, oltre al caso senza `course` e senza percorsi. Se il contratto esclude l’interrogazione per il corso non posseduto, introdurre la validazione e un messaggio quale «Non hai accesso a questo percorso. Vai ai percorsi disponibili». Cambiare il retest solo se si riscontra uno scostamento dal contratto.

3. **Coerenza degli stati del diario — priorità media.** `sol-adversary`, estr. 2–4, segnala una possibile divergenza fra `!== null` e `Number.isFinite`; non ha letto il contratto dei dati né la funzione `date`. **Owner: responsabile diario e QA. Accettazione:** confrontare contratto e resa per timestamp valido, nullo, assente e non numerico; verificare che data, stato e azioni concordino o mostrino coerentemente l’indisponibilità. Confrontare a parte gli stati reali con quelli illustrati in landing. Le sole proprietà leggibili riguardano condizioni di rendering e selezione di azioni: nessuna certificazione SOLID, di scalabilità o del backend, e nessun refactoring prima della controprova.

4. **Tracciabilità del pilot — priorità media per la comunicazione.** `luna-memory`, estr. 1–2, non rileva una contraddizione temporale. `succeeded` con `scope: partial review` non distingue da solo esecuzione reale e simulata; il root riferisce separatamente ricevute di POST reali per il pilot35. Ciò non trasforma la preview da 39 file in uno sciame eseguito. **Owner: coordinamento delle evidenze. Accettazione:** una cronologia distingue ora d’osservazione della memoria, finestra degli eventi e ora dello snapshot; collega i POST al pilot da 35 file e mantiene la preview da 39 e lo sciame preparato ma non eseguito come elementi distinti. Non classificare specifici run come simulati senza una prova che li identifichi.

5. **Portata del controllo scientifico e cambio di versione — condizione per qualsiasi estensione del giudizio.** `sol-oracle`, estr. 1–2, riporta C1 **+2 m/s²** rispetto all’asse, C2 **+2 kPa** scendendo, C3 **40 °C** nelle ipotesi termiche dichiarate, C4 **2 A e 4 A** a pari tensione, C5 **2 Hz** con due estremi fissi e C6 **20 W utili medi**, non potenza assorbita. È la verifica più specifica sui risultati, ma resta quella del worker su sei esempi, non un mio ricalcolo o una revisione del corpus. **Owner: responsabile scientifico e responsabile di versione. Accettazione:** attribuire il giudizio ai sei casi e alle loro ipotesi; ogni estensione indica i nuovi esercizi effettivamente controllati. Prezzi, copy e prove del successivo incremento di `cric.studio` richiedono un confronto datato: non sono coperti da `08227b5`.

## Tracciabilità dei rapporti

Identificativi, orari e hash **riportati nel pacchetto**, non ricalcolati sugli originali. Tutti gli orari sono dell’**11 dicembre 2026, +01:00**. La colonna di stato conserva l’esito nativo, non quello del recupero.

| Rapporto | Ora | Stato nativo | SHA256 del rapporto |
|---|---|---|---|
| luna-links · AND-274 | 00:55:39 | succeeded | `6bab86ca501e8dd5966e4ea73564bedab01c1b1c774c3e5a1e658148a5b97454` |
| luna-index · AND-279 | 00:55:41 | succeeded | `e4d984c0a1dc859f64ad3f1d56a72836a92b0ed4fc6725980b5fff061644e167` |
| luna-coverage · AND-275 | 01:08:44 | failed | `e7a9c10969c23a3b576e6eaedb1fc25b2ef5355594bd7e31c938c7c56a23e399` |
| luna-negatives · AND-277 | 00:55:48 | succeeded | `1311ddaeb06cf89891eb106238776367e1b4e6acd5968caeb02d1f0bf287351a` |
| luna-claims · AND-278 | 00:55:48 | succeeded | `2abde2d3b6058cf6c98d9db62582da042b8750b70db5be9d0eb1735596560080` |
| luna-memory · AND-284 | 01:08:41 | failed | `b7b0d9ce70c09e2f1ec199e0ab23272def25c2b6d4c3fc97e89dea6127c2527b` |
| sol-oracle · AND-285 | 01:09:24 | failed | `13c9be18beed4272123d6547e4ff8cba3c8bc212217456be52fda56353429702` |
| sol-adversary · AND-286 | 01:09:02 | failed | `c388aacb7ab7cf54d4f4276563aef3f8fcb3d4f3e6f2f098bd1889c81320fe7d` |

**SHA256 dei quattro recuperi di consegna**, distinti dagli hash dei rapporti:

- AND-275: `aaec070f6ae8ec01e613de80181026fda73272fb8851ba20c91d05ea9c2832ec`
- AND-284: `10e21eed0e51a2a9c9589df5232cd5553667519bab6c927401031b1497cbb721`
- AND-285: `666f1a4ef65d2c302b33e826fffb1b8d0e82dd08f5042a70818b1d6db362dfa5`
- AND-286: `ae063fa766eb00a6586364c667b4a1f589372c1296d22ac522550870e2d9a628`

Le priorità dipendono dalla pertinenza della prova rispetto alla singola affermazione, non dal numero di rapporti concordi. I criteri di accettazione sono controlli **da svolgere**, non verifiche già superate.

## Ricevuta delle letture effettive

- review/astra-join.txt — SHA256 `583fe1f523008688efc49c5f7eb7d88d31fa0bc05ae61cc3d05d517a5d6b53e9`; offset 0, caratteri 10647.
