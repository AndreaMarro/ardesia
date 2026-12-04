# Review tecnica indipendente della prima preview didattica

4 dicembre 2026. Ambito: lettura dei file `static/revisione/app.js`, `index.html`, `styles.css`, `lesson.json`, adapter e contratti Core. Nessun browser e nessun Playwright usati da questo revisore. Le osservazioni visuali e la verifica di usabilità spettano alla cattura effettiva di root. Le correzioni UI sono di root; questo revisore modifica soltanto l'adapter e i propri test.

## Findings comunicati prima della prima consegna

| ID | Priorità | Difetto osservato nel codice iniziale | Impatto e correzione richiesta | Disposition |
|---|---|---|---|---|
| R1 | P0 | `clearPrivateView()` svuotava lo stato JS, lasciando input, textarea e feedback in `#sections`. `unlock()` riusava quella sezione se già popolata. | Cambio account → nascondi → riapri quaderno poteva far ricomparire parole della sessione precedente. Eliminare il DOM privato, disconnettere l'observer, svuotare iframe e liste, ricreare la vista dopo accesso. | Correzione letta nella revisione successiva; prova browser di cambio account ancora da eseguire da root. |
| R2 | P1 | Il Core restituisce i casi dal più recente, ma UI e `resumeLatest()` applicavano `reverse()`. | Il comando «Riprendi il tuo lavoro» apriva il caso più vecchio. Conservare l'ordine Core. | Correzione letta: `data.cases.find(...)` e lista senza inversione. |
| R3 | P1 | `resume()` ignorava `trace.variant`; la scelta finale `volumeAnswer` non era persistita. | La ripresa non riproduceva lo stato didattico scelto. Ripristinare variante, risposta finale e feedback coerente. | UI corretta per ripresa; adapter esteso e roundtrip verificato. |
| R4 | P1 | Durante il salvataggio gli input restavano modificabili, ma al termine `dirty=false` era incondizionato. | Una copia precedente poteva essere mostrata come completa mentre modifiche nuove non erano salvate. Usare snapshot del payload e contatore revisioni. | Correzione letta: copia dei tentativi, revisione catturata, dirty conservato quando cambia. |
| R5 | P1 | Riaprire un caso sostituiva immediatamente l'appunto non salvato. | Perdita di parole senza scelta esplicita. Offrire ritorno al lavoro o sostituzione. | Correzione letta: dialogo dedicato e annullamento anche via Escape. |
| R6 | P1 | Il cambio account era controllato solo con focus e visibilità. Il lettore originale è anche in iframe nella stessa pagina. | Un cambio nel lettore originale poteva non notificare la preview. Ascoltare i canali nativi di cambio accesso e ricontrollare prima del ritorno a una variante. | Correzione letta: ritorno alla variante controllato e `ascoltaCambioAccesso(clearPrivateView)` nativo collegato. Verifica browser separata. |
| R7 | P2 | `lesson.json.notebook.previewLocalNotice` dichiarava salvataggio soltanto browser e nessuna ricevuta Core. | Fonte editoriale in contraddizione con il comportamento reale. Correggere anche se al momento non renderizzata. | Campo obsoleto rimosso dalla fonte nella revisione successiva. |
| R8 | P2 | Il confronto conclusivo rendeva lo stesso feedback senza distinguere scelta corretta e scelta errata. | Lo studente non sapeva se la propria scelta fosse coerente. Collegare feedback e selezione. | Correzione letta: stato esplicito e attributi di selezione ripristinati. |
| R9 | P1 | Dopo la correzione R1, `save.catch` chiamava `handleError()` che poteva rimuovere `#save-state`, poi accedeva a quel nodo senza controllo. | Errore aggiuntivo proprio durante un cambio account. Usare un riferimento valido o verificarne l'esistenza. | Riprodotto RED nel test di stato; corretto con guard sul nodo e stesso test GREEN. |
| R10 | P1 | Per l'ospite «Cominciamo» puntava a `#problema` e «Prova tu» a `#prova`, prima che tali elementi fossero renderizzati. | I primi comandi di uno studente nuovo potevano non produrre alcuna azione visibile. Instradare al pannello di accesso/quaderno o aprire il quaderno esplicitamente con il comando primario. | Correzione letta: click di ingresso instradato al pannello accesso con focus sul quaderno. Prova browser ospite richiesta. |
| R11 | P2 | La creazione demo nell’adapter cambia il cookie, mentre un iframe originale già caricato come ospite può mantenere il vecchio stato UI. | Dopo un reale cambio di sessione notificare il canale nativo o ricaricare il frame originale. | Root ha osservato nel browser che la CSP vieta i frame. Il frame è stato eliminato e il confronto apre il lettore nativo in un’altra scheda; segnale di cambio accesso mantenuto. La CSP non è stata indebolita. |
| R12 | P1 | Il secondo tentativo dopo un feedback esplicativo veniva marcato senza aiuti se non erano stati aperti i pulsanti degli indizi. | Il feedback a 450/0,1/10/45 fornisce già una pista. Conservare il tentativo successivo come assistito e usare una descrizione chiara. | Root ha corretto il criterio e le etichette; test 450 → 50 senza indizi espliciti PASS. |
| R13 | P1 | `checkSession()` interpretava anche un JSON di errore HTTP 500 come stato dell'account; l'assenza di `draftSession` provocava la cancellazione della bozza. | Una risposta guasta non dimostra cambio account. Verificare HTTP e forma dello stato, conservando input e DOM in caso di errore. | Riprodotto RED; dopo controllo HTTP e validazione della risposta, lo stesso test è GREEN. Verificati anche JSON malformato e logout reale. |

## Adapter: correzioni di competenza del revisore

- Aggiunta `trace.volumeAnswer` con i tre identificatori previsti, convertiti in testo leggibile nel documento Core e ricostruiti alla riapertura.
- Aggiunta la marca leggibile «Galleggiamento — revisione didattica del 4 dicembre 2026». Il filtro quaderno richiede titolo e intestazione della proposta, non soltanto un titolo generico. Conservata la lettura delle note della prima iterazione che avevano già l'intestazione univoca.
- Escluso un caso storico non pertinente con lo stesso prefisso nel titolo; il caso rimane nel Core e nel quaderno originale.
- `openCase` evita di reinterpretare un documento appartenente a un altro percorso come traccia della proposta.
- Il Core mantiene schema, autorizzazioni, modelli e persistenza. Le note e le risposte nella traccia rimangono appunti: zero tentativi valutativi o ricevute di lettura aggiunti.

## Prove e limiti

La ricevuta `core-adapter-receipt.json` registra il test su HTTP + Node contro il Core originale con SQLite temporaneo e dati sintetici. Sono verificati modello nativo, encode/decode su oggetti congelati, ripresa, risposta persa, riconciliazione, account estraneo, cambio account, uscita e revoca. I tre documenti risultanti comprendono due tracce della proposta e un documento storico escluso dal filtro. Letture, tentativi e osservazioni valutative rimangono a zero.

Le verifiche statiche e di contratto non misurano comprensione, carico cognitivo, leggibilità sul telefono o preferenza fra le due strutture. La prima proposta di confronto in iframe è stata scartata dopo il blocco CSP osservato da root. Il confronto con il lettore originale usa una scheda nativa; la prova a larghezza ridotta usa lo stesso consumer con un contenitore CSS dichiarato. Non è emulazione di un dispositivo o di Safari. La bozza resta da valutare direttamente da Andrea.


## Verifica delle correzioni di stato

`node tools/check_review_ui_state.mjs` esegue le funzioni del sorgente reale in un banco minimo per lo stato DOM; non apre browser. La ricevuta `ui-state-receipt.json` collega la SHA-256 effettiva del file ai controlli: cancellazione dei campi privati al cambio account, selezione del documento più recente, modifica sopraggiunta durante un salvataggio, errore di sessione durante il salvataggio senza eccezione secondaria; distinzione fra primo tentativo e tentativo successivo al feedback; errore HTTP distinto da un vero stato di uscita. Il controllo sul nodo rimosso è stato prima osservato fallire e poi passare dopo la correzione. Il controllo HTTP 500 è stato osservato fallire prima della correzione indicata nella tabella.

## Avvio riproducibile e protezione degli archivi

`python3 tools/revision_preview.py --open`, dalla cartella del prodotto, apre la nuova UI usando il Core originale e una cartella dedicata con marca di preview. Non usa le impostazioni di hosting ereditate, non contiene credenziali e non tocca archivi esistenti non marcati. `python3 tools/check_review_preview.py` verifica cinque condizioni di isolamento, registrate in `preview-launcher-receipt.json`, incluse cartella sconosciuta rifiutata e modalità reale rifiutata senza riattivazione automatica. Il server cloud della sessione rimane quello già avviato da root; questi controlli usano cartelle temporanee.


### Impronte della verifica finale di questo revisore

- Adapter: `45893efd62feb02d2c0a4d138b186836e49ef8ab519dd7fed430c21f160376b7`.
- Funzioni UI: `3641554739a3ce09390be8a6656e6237cc2b79cf139f53da9c589ddefd55c663`, sei prove mirate PASS.
- Launcher: `5095cff540c0bc9b86f62319a017525e50c56dac938c443842a4d9164d3f74a0`, cinque condizioni di isolamento PASS.

Queste impronte descrivono i file effettivamente verificati dal revisore; eventuali modifiche successive richiedono la rilettura della ricevuta aggiornata. Non sono SHA di merge o attestazioni della qualità complessiva.
