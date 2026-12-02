# Q071 — revisione indipendente della proposta completa

Data: 2 dicembre 2026. Revisore: agente distinto `reader_continuity_audit`.

**Esito: nessun finding residuo che impedisca di consegnare questo dossier come proposta editoriale completa e di proseguirne l'adozione con le autorità esistenti.** Le quattro osservazioni della revisione sono state recepite e verificate sui nuovi byte. La lettura del testo, il controcalcolo e l'ispezione dell'immagine mobile non hanno evidenziato errori nel perimetro descritto sotto.

Questo esito non registra una bozza, non assegna una versione, non aggiorna un registro scientifico e non autorizza la pubblicazione. La candidata resta una proposta non salvata. Non vengono attribuiti alla candidata i PASS precedenti del corpus o della variante avanzata; l'efficacia pedagogica e il percorso studente della nuova soluzione non sono stati provati da questa attività.

## Oggetto e identità delle evidenze

Ho esaminato la [proposta completa](gold-complete-20261202/README.md), il record, le fonti e il confronto con le edizioni esistenti, i driver, la ricevuta della prova già eseguita e le immagini. Non ho rilanciato browser, corpus, generatore o importatore, né modificato il pacchetto, il prodotto o un archivio editoriale. Ho ricalcolato impronte e confronti fra artefatti ed eseguito un controcalcolo aritmetico e geometrico indipendente.

| Oggetto | SHA-256 dei byte esaminati |
|---|---|
| [Manifest corrente](gold-complete-20261202/manifest.json) | `ba96df612eef0a35beb6e7d526b91f35f0b37dd81b11c50ac3616060906eb458` |
| [Candidata Q071](gold-complete-20261202/candidate-Q071.json) | `0d254a9c33389b90b3c409838d39d561dff3fee7c9a0e21a60c062131a74c0a5` |
| [Ricevuta corrente](gold-complete-20261202/preview/report.json) | `afb3e463ae8d397b416bb625299afd81897e13c53d9d7a41dc2f2da851ffc721` |
| [Driver corrente](gold-complete-20261202/preview/preview.mjs) | `068418fcb653e7b64e1a1446a054b5ee62e63cb4cdfbb9122132fbee1795a7b5` |
| [Consegna precedente congelata](gold-complete-20261202/prior-complete-proposal.zip) | `42e626987484b379a06409a125b9e13ca6d76c674e99713818b1275b6c1b17a9` |

Il manifest corrente descrive 46 artefatti, più il manifest stesso: dimensione e SHA-256 coincidono per tutti. L'archivio precedente contiene 44 file, incluso il proprio manifest; tutte le 43 voci del manifest interno coincidono. L'impronta del vecchio manifest è `6e671331d53f97a30ccf6e3522a67548a5472d5e499326b85e88dc97d29ad40d`. La storia non è stata riscritta per attribuire il vecchio esito ai nuovi input.

## Osservazioni sollevate e chiuse

| Osservazione | Correzione verificata |
|---|---|
| La sola portata «costante» non escludeva Q=0, che rende indeterminato il rapporto delle due cadute nulle. | Il nuovo enunciato specifica **portata positiva e costante**. |
| La frase sul risultato 3/2 attribuiva direttamente una causa cognitiva alla risposta. | Ora invita a controllare di non aver trattato la dipendenza come lineare; non dichiara di conoscere il ragionamento dello studente. |
| Il README estendeva troppo l'assenza del controllo per passaggi osservata nella preview. | Ora circoscrive l'osservazione all'anteprima autore e riconosce che la pratica nativa può rendere la soluzione come `kind: worked`. Il nuovo percorso studente resta `NOT_RUN`. |
| Il controllo `.every()` sull'overflow avrebbe accettato anche un elenco vuoto di formule. | Il driver richiede prima che il numero di box `.math` corrisponda al numero di formule della candidata. La nuova ricevuta contiene effettivamente nove box per ciascuna larghezza. |

Il [delta conservato](gold-complete-20261202/review-changes.json) coincide con il confronto indipendente: nel record sono cambiati soltanto `prompt` e il blocco di testo all'indice 20. Formule, figure, risposta e altri campi sono invariati. I file delle immagini e dei dati restano identici alla consegna congelata. La candidata e la copia osservata, confrontate come oggetti JSON, coincidono integralmente; la diversa serializzazione non è stata scambiata per una differenza di contenuto.

## Identità editoriale e confronto con la candidata avanzata

Il record mantiene `C2-Q071`, corso C2, famiglia `la-pompa-mantiene-la-portata`, titolo e risposta numerica canonici: valore **5.0625**, unità vuota, tolleranza **0.006**. L'ordine è 71; il recupero punta alla lezione esistente `C2-L008`. I 29 blocchi comprendono nove formule e due figure. Non contiene `version`, `baseVersion` o `review` assegnati. Questi elementi sono leggibili nel [record](gold-complete-20261202/candidate-Q071.json) e nel [confronto per campo](gold-complete-20261202/comparison/field-comparison.json).

La [v1 canonica](gold-complete-20261202/comparison/canonical-v1-Q071.json), proveniente da `3c31fe930efe7ab6cc62a15d8894df9735bdc234`, è numerica e contiene due blocchi. La [candidata avanzata](gold-complete-20261202/comparison/advanced-v2-Q071.json), recuperata da `4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa`, ha già lo stesso ID, base 1, cinque alternative di risposta e una figura. Non è un lavoro assente da sostituire senza riconciliazione.

Ho letto la [review avanzata](gold-complete-20261202/comparison/advanced-v2-review.json), che contiene il controcalcolo di Q071, e il [certificato di riconciliazione della sezione](gold-complete-20261202/comparison/advanced-section-certificate.json). Quest'ultimo raccorda una modifica circoscritta della variante avanzata: non certifica le nuove spiegazioni, le due nuove figure o il formato numerico di questa proposta. Il dossier dichiara correttamente tale limite e non introduce una seconda v2 registrata. La base e la versione effettive vanno rilette dall'archivio destinatario prima di qualsiasi importazione persistente.

## Lettura scientifica e controcalcolo

La variabile controllata è Q positiva e costante; L e viscosità restano uguali. Dalla relazione di Poiseuille `Q = πr⁴ Δp / (8ηL)` segue `Δp = 8ηLQ / (πr⁴)`. Nel rapporto finale/iniziale si elimina il fattore comune e si ottiene:

`Δp₂/Δp₁ = (r₁/r₂)⁴ = (3/2)⁴ = 81/16 = 5.0625`.

Il verso è coerente: il raggio diminuisce e la caduta richiesta aumenta. Il rapporto è adimensionale e l'uso degli stessi millimetri nei due raggi non richiede una conversione separata. Il testo distingue correttamente la legge di resistenza dalla sola variazione dell'area.

Ho verificato anche i due confronti conclusivi: a Q fissata, raggio dimezzato implica un fattore 16 nella caduta; a Δp fissata, raggi 3→2 mm implicano un rapporto delle portate 16/81. L'esempio collegato «Mezzo raggio, nuova portata» usa invece il dimezzamento del raggio e produce 1/16: il testo esplicita sia il diverso vincolo sia il diverso rapporto geometrico. Non confonde le due esercitazioni.

Sono esplicitati tubo rigido, diritto e orizzontale, sezione circolare uniforme, regime stazionario, flusso laminare pienamente sviluppato, fluido newtoniano incomprimibile e aderenza alla parete. L'enunciato assume la validità del modello in entrambe le prove; la spiegazione non promette una generalizzazione fuori da quelle condizioni. Non ho individuato un passaggio algebrico scorretto nelle nove formule.

Le [sezioni SVG](gold-complete-20261202/source-gold/q071-sezioni.svg) usano raggi 66 e 44, esattamente nel rapporto 3:2. Testo e didascalia dichiarano due prove separate, evitando una lettura come due sezioni consecutive dello stesso tubo. Il [grafico](gold-complete-20261202/source-gold/q071-pressione.svg) rappresenta `x = r₂/r₁`, `y = Δp₂/Δp₁ = x⁻⁴`, con punto `(2/3, 81/16)` e riferimento `(1, 1)`.

Senza eseguire il generatore dell'autore, ho confrontato i 201 punti della polilinea con la trasformazione dichiarata degli assi: `x = 0.5 + i/200`, `px = 63 + (x−0.5)·274`, `py = 277 − x⁻⁴·202/16`. Lo scarto massimo è circa `4.98×10⁻⁷` unità SVG, compatibile con l'arrotondamento a sei decimali. Il CSV comprende 201 righe, dagli estremi `(0.5, 16)` a `(1.5, 0.197530864198)`. Il controllo indipendente con frazioni esatte conferma 81/16 e 16/81.

Questa è una lettura scientifica circoscritta del record e delle figure, documentata fuori dal registro. Non sostituisce la registrazione delle verifiche richieste dal processo editoriale sul payload da adottare.

## Qualità della spiegazione e prova mobile effettivamente osservata

La soluzione offre subito il risultato con il controllo del verso, poi cinque passaggi sviluppati, due rappresentazioni visive, verifica degli errori possibili, ipotesi e consolidamento. Questa struttura permette una prima lettura rapida e una lettura successiva approfondita senza cambiare risposta o modello. La presenza dei due livelli è verificabile nel testo; la loro efficacia sugli studenti non è stata misurata.

Ho ispezionato personalmente la nuova [anteprima integrale a 320 px](gold-complete-20261202/preview/preview-320.png): enunciato corretto, nove formule complete e due figure leggibili; nessun taglio orizzontale apparente. La preview mostra intenzionalmente la risposta attesa perché appartiene al percorso autore: non costituisce prova di esposizione anticipata della risposta durante un tentativo studente.

La [ricevuta corrente](gold-complete-20261202/preview/report.json) descrive un run locale già eseguito dal suo autore il 2 dicembre, dalle 16:19:03 alle 16:19:11 UTC (17:19 in Italia), con Chromium 158.0.8127.0 e checkout detached pulito al canone `3c31fe930efe7ab6cc62a15d8894df9735bdc234`.

| Evidenza nella ricevuta | 320×844 | 390×844 |
|---|---:|---:|
| Box reali `.math` misurati | 9 | 9 |
| Overflow orizzontale di ciascuna formula | 0 | 0 |
| Overflow di pagina e pannello | 0 | 0 |
| Minimo testo effettivo nella figura delle sezioni | 14.5546875 CSS px | 18.21875 CSS px |
| Minimo testo effettivo nel grafico | 14.5546875 CSS px | 18.2178819444 CSS px |

La misura dei caratteri delle SVG è ricostruita dal box reale dell'immagine e dalla trasformazione `viewBox`; non è una lettura del DOM interno della SVG. La soglia locale di 14 px non viene presentata come certificazione di accessibilità. La ricevuta conta nove render KaTeX, nessun errore JavaScript e riapertura dell'anteprima sulla medesima copia di lavoro, con focus restituito al pulsante Anteprima.

## Immutabilità e provenienza

Il preflight dell'importatore usa `commit:false` e restituisce `count:1`, `errors:[]`, `saved:false`. Le due richieste di upload aggiungono soltanto asset alla fixture temporanea. La ricevuta non contiene azioni di salvataggio, pubblicazione, ripristino o ritiro. Prima e dopo risultano Q071 `live=1`, `draft=null`, medesimo hash del payload v1, medesimi hash dell'insieme delle head e di tutte le versioni. Tentativi, sessioni, letture e `lab_events` rimangono a zero. I fingerprint runtime prima/dopo coincidono; la ricevuta dichiara la pulizia dei dati temporanei.

Gli otto file `source-gold` sono copie del ramo documentale a `f7d8da4ad21161af299565cb665bf387a2802b70`. Ho ricalcolato per ciascuno SHA-256 e Git blob SHA-1 e li ho confrontati con [sources.json](gold-complete-20261202/sources.json): tutti coincidono. Le figure in `candidate-assets.json`, decodificate, coincidono con gli SVG sorgenti e con gli ID `/asset/` presenti nel record. Il README sorgente resta una copia congelata con i propri riferimenti storici; non è il nuovo indice di navigazione.

I tentativi precedenti restano consultabili: il primo si era fermato sulla separazione dei metadati editoriali; il secondo aveva due catene algebriche troppo larghe e un selettore di misura vuoto. La successiva divisione delle due catene ha prodotto 29 blocchi e nove formule. Il nuovo controllo sulla cardinalità rende esplicita una precondizione che mancava alla misura iniziale, senza cambiare un gate del prodotto.

## Prossimo passaggio e limiti di questa conclusione

Il dossier può essere collegato alla mappa e al passaggio di consegne come proposta completa, con questa review distinta. Prima dell'adozione persistente occorre rileggere lo stato dell'archivio destinatario, riconciliare il record con il lotto avanzato, registrare le verifiche pertinenti sul payload scelto e usare l'importatore esistente con la base corrente. Il consumer studente della nuova soluzione, i suoi controlli per passaggi e il percorso di recupero richiedono la propria prova sul record effettivamente adottato.

Lo [stato della proposta](gold-complete-20261202/proposal-status.json) conserva correttamente `UNSAVED_UNREGISTERED_EDITORIAL_PROPOSAL`, nessuna edizione assegnata, efficacia pedagogica e approvazione umana non eseguite, nessuna azione di pubblicazione. Questa review non cambia quegli stati e non estende le evidenze a checkout, browser, archivi o payload diversi.
