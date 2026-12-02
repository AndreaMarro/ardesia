# Campione Poiseuille — ricognizione editoriale circoscritta

**Esito:** il seed contiene un candidato pertinente, **C2-Q071 v1, «La pompa mantiene la portata»**, e il materiale per costruire un percorso breve/profondo. Il quesito controlla però il **vincolo Q costante**, non il dimezzamento del raggio a Δp costante del gold. Quel caso esatto è già sviluppato in **C2-E015 v1** e **C2-L008 v1**. La correttezza del rapporto non rende da sola il percorso un campione eccellente: oggi spiegazione, figura e scelta del vincolo nel banco non formano ancora un percorso unitario.

## Identità, accesso e portata dell’evidenza

Lettura di `content/C2.json`, dei riferimenti di laboratorio e dei consumer della candidata locale. Un solo percorso browser di consultazione, Chromium **158.0.8127.0**, viewport **390 × 844**, sulla HEAD osservata **`69e7ff78904728af4b4d2360f4390a215e8dc1b9`**. Le impronte dei dodici file del percorso sono rimaste uguali durante la visita.

In una SQLite nuova, inizializzata dal seed, i cinque record sotto risultano **`heads.live=1`, `draft=NULL`**. Il campo `review` è «edizione Astra · controlli automatici», aggiunto dall’inizializzazione: **non è una nuova approvazione umana**. Lezioni/esempi/quesiti qui esaminati richiedono l’accesso al corso; la visita usa la sessione demo della sola installazione temporanea, non dati o configurazione online. I banchi C2 hanno la distinta regola di consultazione pubblica in `server/store.py::can_read`.

| Record, versione 1 | File del seed | SHA-256 del payload effettivo nella SQLite, prefisso |
|---|---|---|
| C2-Q071 | `content/C2.json` | `89234011a4e2f83a` |
| C2-L008 | `content/C2.json` | `807eb4b7e9e47a01` |
| C2-E015 | `content/C2.json` | `781816878c70cff4` |
| LAB-C2 | `content/labs.json` | `902c29082e6121b4` |
| LAB3D-04 | `content/banchi.json` | `8ae50513b622237e` |

Hash completi, payload e conteggi sono in [consultation.json](consultation.json); file e provenienza sono in [manifest.json](manifest.json). Il payload include il campo `review` aggiunto dal server; il suo hash non va confuso con quello del file JSON intero.

## Applicazione della rubrica LAUNCH

**Testo e risultato.** Q071 dichiara Q, lunghezza e viscosità costanti, raggi 3 e 2 mm, e chiede Δp₂/Δp₁. Richiama le condizioni del modello con «tubo di Poiseuille» e con il prerequisito L008, che le esplicita. Il controllo algebrico circoscritto dà `(3/2)^4 = 81/16 = 5,0625`, rapporto adimensionale coerente con la risposta registrata e con una pressione maggiore nel tubo più stretto. Non è stato eseguito un nuovo replay scientifico del corpus.

**Spiegazione breve e completa.** Q071 ha soltanto due blocchi: una formula che passa dall’isolamento di Δp direttamente al rapporto numerico, e una frase sull’aumento di resistenza. È una buona sintesi per chi conosce già il procedimento; manca nella stessa scheda il passaggio generale `(r₁/r₂)^4`, con la spiegazione di perché il rapporto dei raggi si inverte e di quali fattori si cancellano. `practice.js` mostra questi stessi blocchi nel feedback; `lettura.js` non ricava più passaggi da questa coppia formula/testo. Questa è lettura del consumer, non una nuova prova del feedback: durante la visita non ho avviato né risposto al quesito.

**Figure e grafici effettivi.** Q071 non contiene `promptBlocks` o blocchi figura/grafico. L008/E015 usano il vero asset [`C2-raggio.svg`](https://github.com/AndreaMarro/ardesia/blob/4153d7a7f080d4bbe9f3d74205a5ee208006a0be/officina-di-fisica/static/figures/C2-raggio.svg): cerchi di raggio 66 e 33, stessa scala, confronto a Δp, L e viscosità uguali. È coerente con il dimezzamento di E015; **non rappresenta i raggi 3→2 mm a Q costante di Q071**. Nell’esempio a 390 px la tavola misura 361,89 px su viewBox 580: le etichette SVG da 17 unità diventano **10,61 CSS px**. Nessun overflow della pagina; ciò non basta a renderle ben leggibili. La lunga formula è in un contenitore con scorrimento orizzontale previsto dal CSS, quindi la porzione fuori inquadratura non dimostra contenuto perso.

Un grafico `Q/Q₀` contro `r/r₀` esiste già in `static/js/metodo.js`, sezione C2, e `grafico-metodo.js`: legge di quarta potenza, punti evidenziati `(1,1)` e `(2,16)`. Non è incorporato in Q071 né in E015; non va dichiarato assente dall’intera piattaforma. Non è stata verificata la sua fruizione in questa visita.

**Raccordo al banco.** Dall’ingresso Q071 il link reale è `#banco/LAB3D-04/materiale%2FC2-Q071%2FC2`. La visita mostra la previsione «dimezzi il raggio a pressione … costante», con selettore iniziale `mode=pressure`; i controlli restano nascosti nella fase Prevedi. Il quesito richiedeva Q costante e raggi 3→2: il banco è valido, ma il cambio di problema non viene spiegato in quel passaggio. Il ritorno all’attività conserva correttamente il riferimento Q071. La cattura del banco è stata presa mentre la scena riportava «Preparazione della vista»: documenta previsione e navigazione, **non un difetto o una valutazione del rendering 3D**.

## Tre miglioramenti circoscritti candidati al P0

1. **Rendere esplicito il vincolo nel raccordo Q071 → banco.** Offrire un collegamento dichiarato «Osserva a portata costante», basato sul contratto `cric.resource-case/1`, oppure spiegare prima il diverso confronto del banco generale. Accettazione: Q fissata visibile, due raggi 3 e 2 mm, rapporto delle Δp 81/16 tramite il modello esistente, ritorno alla stessa domanda/bozza; un caso già aperto dall’utente non viene sovrascritto tacitamente. Moduli: composizione dei collegamenti in `multidiscipline/frontend.py` e helper `risorse-stato.js`/`risorse-contesto.js`, con associazione editoriale ID/edizione. Rischio: cambiare il vincolo o perdere un caso preesistente; evitare nuovi solutori e non cambiare il default del banco nativo.

2. **Dare a Q071 una spiegazione completa facoltativa, mantenendo la sintesi rapida.** Partire da risultato e principio; rendere disponibili cancellazione dei fattori, inversione del rapporto, calcolo mentale `(9/4)^2` e controllo «raggio minore → pressione maggiore». Accettazione: stesso esito e stesse ipotesi nei due livelli, niente calcolatrice obbligatoria, distinzione fra consultazione e tentativo autonomo, risposta/contesto conservati. Record da revisionare: C2-Q071 in una **nuova edizione**; consumer pertinenti `practice.js`/`lettura.js`, da raggiungere attraverso il compositore dove opportuno. Rischio: modificare silenziosamente v1 o gonfiare tutti i quesiti con una struttura generica; il solo aggiornamento del seed non sostituisce le edizioni già presenti in un’installazione.

3. **Rendere leggibile il supporto visivo del gold sui telefoni e collegare il grafico giusto.** Intervento mirato su `C2-raggio.svg` e sul suo consumer: proporre almeno 14 CSS px effettivi per le etichette a 320/390 px, mantenendo scala 2:1, didascalia e navigazione accessibili, senza overflow della pagina. Collegare il grafico di metodo già esistente al campione a Δp costante e rendere distinguibile `(0,5; 1/16)`; non usarlo come se descrivesse Q071 a Q fissata. Moduli: asset, composizione/CSS del lettore, `metodo.js`/`grafico-metodo.js` se si interviene sul grafico. Rischio: distorcere proporzioni, confondere i vincoli o generalizzare una modifica visuale a tutto il corpus. L’eventuale nuova figura specifica per Q071 richiederebbe una propria revisione: oggi non esiste nel record esaminato.

Sono proposte editoriali/tecniche per rendere mantenibile **questa dimostrazione di qualità**, non nuovi blocchi globali attribuiti alla CI. Nessuna efficacia sperimentale, prontezza commerciale o approvazione DRAFT deriva dalla ricognizione.

## Prova e limiti

Percorso unico E015 → ingresso Q071 → banco → ritorno Q071, sessione demo temporanea. Durante la consultazione nessuna richiesta non-GET; solo l’autenticazione di setup ha usato POST `/api/demo`. `attempts`, `lab_events`, `reads`, `runs`: **0 prima e 0 dopo**. Nessuna modifica al repository, ordine, pagamento, pubblicazione o corpus avanzato. SQLite rimossa al termine.

- [Cattura E015, 390 px](example-C2-E015-390.png)
- [Cattura del raccordo al banco, 390 px](question-to-bench-390.png)
- [Procedura di consultazione riproducibile](consultation.mjs)

Fonti locali lette, oltre ai file citati: `docs/LAUNCH-20261202.md` (rubrica), `server/store.py` (inizializzazione/accessi), `server/domain/identity.py` (serializzazione), `static/js/app.js`, `static/js/banchi/collegamenti.js`, `static/js/banchi/banco.js`, `static/js/banchi/modelli/tubo.js`, `static/style.css`. Percorsi relativi a `officina-di-fisica/`; impronte e corrispondenza con la base pubblicata nel manifest.
