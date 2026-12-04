# Review tecnica indipendente della prima preview didattica

4 dicembre 2026. Ambito: lettura dei file della proposta, inizialmente `static/revisione/app.js`, `index.html`, `styles.css`, `lesson.json`, adapter e contratti Core. Dopo il difetto di packaging R14, gli otto file sono stati trasferiti byte per byte in `preview/revisione`. Nessun browser e nessun Playwright usati da questo revisore. Le osservazioni visuali e la verifica di usabilità spettano alla cattura effettiva di root. Le correzioni UI sono di root; questo revisore interviene sull'adapter, sul wrapper locale, sul packaging autorizzato e sui propri test.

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
| R14 | P1 | La candidata `006160f9` aggiungeva gli otto asset sperimentali a `static/`, incluso nell'impronta completa del bundle canonico. | Il controllo corpus rifiutava il riuso delle prove legate all'impronta precedente. Separare fisicamente la preview dal bundle senza ignorare file nel fingerprint o cambiare i pin delle prove. | Causa isolata rispetto alla baseline; asset trasferiti byte per byte fuori da `static/`, wrapper locale a lista esplicita. Contratti e confronto delle impronte PASS; nuova CI ancora da osservare. |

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

`python3 tools/revision_preview.py --open`, dalla cartella del prodotto, apre la nuova UI usando il Core originale e una cartella dedicata con marca di preview. Non usa le impostazioni di hosting ereditate, non contiene credenziali e non tocca archivi esistenti non marcati. `python3 tools/check_review_preview.py` verifica le condizioni di isolamento, incluse cartella sconosciuta rifiutata e modalità reale rifiutata senza riattivazione automatica. Dopo R14 verifica anche le otto risposte HTTP, undici URL rifiutati, POST rifiutato, delega della home e delle API, controllo dell'origine, CSP nativa e distinzione delle impronte. Le osservazioni sono registrate in `preview-launcher-receipt.json`. Il revisore non ha riavviato il server cloud; questi controlli usano cartelle temporanee e porte assegnate automaticamente.


### Impronte della prima verifica di questo revisore

- Adapter: `45893efd62feb02d2c0a4d138b186836e49ef8ab519dd7fed430c21f160376b7`.
- Funzioni UI: `3641554739a3ce09390be8a6656e6237cc2b79cf139f53da9c589ddefd55c663`, sei prove mirate PASS.
- Launcher: `5095cff540c0bc9b86f62319a017525e50c56dac938c443842a4d9164d3f74a0`, cinque condizioni di isolamento PASS.

Queste impronte descrivono i file effettivamente verificati dal revisore; eventuali modifiche successive richiedono la rilettura della ricevuta aggiornata. Non sono SHA di merge o attestazioni della qualità complessiva.

## Diagnosi della CI e separazione della preview

La [baseline `77ce411d`](https://github.com/AndreaMarro/ardesia/actions/runs/47235833885) ha superato il job corpus `evidence`. Sulla [candidata `006160f9`](https://github.com/AndreaMarro/ardesia/actions/runs/47380927568), lo stesso job è terminato con 15 failure e 27 errori su 924 test: i traceback rifiutavano il runtime sconosciuto o le prove UI legate a un'altra impronta. Gli altri due run monitorati, [collaudo](https://github.com/AndreaMarro/ardesia/actions/runs/47380927581) e [marketing](https://github.com/AndreaMarro/ardesia/actions/runs/47380927456), sono terminati con successo. Nessun rerun è stato richiesto dal revisore.

Il confronto dei dizionari di hash ha isolato esattamente otto aggiunte in `static/revisione`. Tolte quelle aggiunte, ogni file del bundle coincide con il manifesto revisionato `floating-fraction-085-browser.json`. Con gli hash delle dipendenze di audit registrate, le due impronte ricostruite sono esattamente quelle del log: `ae1fbef9fea1361aa1a65cae7298d0bc508f50d7c212be7def5c042c367ee71c` per la candidata iniziale e `1a3502eb7459884e9278fd10c11211d5dfae3fa89c4fe489e4c3d116c72a8bba` per il bundle canonico. Il problema è un'incompatibilità del nuovo packaging con l'identità delle prove, non un guasto infrastrutturale e non una regressione fisica o di Core dimostrata da quei traceback.

La correzione autorizzata monta soltanto gli otto file in `preview/revisione`, tramite una sottoclasse locale di `multidiscipline.web.Handler`. I file restano identici alla candidata iniziale; nomi non previsti, attraversamenti del percorso, symlink esterni e scritture sono rifiutati. Le altre route e le intestazioni di sicurezza restano native. `runtime_fingerprint.py`, server canonico, modelli e aspettative del corpus non sono stati modificati.

### Verifica locale dopo la separazione

- Adapter: `45893efd62feb02d2c0a4d138b186836e49ef8ab519dd7fed430c21f160376b7`; undici prove contro il Core attraverso il wrapper locale PASS.
- Funzioni UI: `67e1918ca1e76cc0705fb678ace26822c188a462a677d4be531e598455c1568b`; sei prove di stato PASS, senza browser.
- Launcher: `49ed1533e120e6cd1a4216f23bed316452bf0b57498dacd4b4f0b45ebc571405`; isolamento e route HTTP PASS.
- Manifesto composto da launcher e otto asset: `9210c1aea4a1db2892ce3522177b2b4f6305037d03167edd96a2381e0052ba38`. Il Core è identificato separatamente.
- Ricompilazione della lezione nel nuovo percorso: identica byte per byte.

Le tre dipendenze di audit Node non sono installate nell'ambiente locale di questo revisore. La ricevuta distingue l'hash effettivo dei file presenti dalla ricostruzione dell'impronta canonica con i tre hash registrati; quest'ultima è un confronto, non un'esecuzione del corpus. La nuova CI e la prova browser del launcher aggiornato devono essere registrate sulla nuova candidata. La qualità didattica resta aperta alla valutazione di Andrea.
