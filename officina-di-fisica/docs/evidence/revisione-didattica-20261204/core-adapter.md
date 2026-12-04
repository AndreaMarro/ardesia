# Collegamento della preview didattica al Core CRIC

Baseline letta: `77ce411db3b95afd45cb2a3ebe51588cbdded07c`, branch `officina-di-fisica` (4 dicembre 2026). L'adapter è `officina-di-fisica/preview/revisione/core-adapter.js`; server canonico, pubblicazione, modelli, diritti, ricevute, schema SQLite e client precedente non sono modificati da questo componente. Gli otto file della proposta sono separati dal bundle `static/` e vengono esposti soltanto dal launcher locale descritto sotto.

## Avvio e confini

La nuova pagina sta sotto `/revisione/index.html`, sulla medesima origine dell'app originale quando si usa il launcher della preview. Le chiamate `/api` usano cookie e identità del Core. Il normale avvio `app.py serve` non monta questi file. Non è consentito puntare l'adapter alla produzione o trasportare credenziali nell'URL. La preview è una proposta editoriale; i suoi nuovi testi non sostituiscono le edizioni pubblicate.

Dalla cartella `officina-di-fisica/`, il comando riproducibile è:

```sh
python3 tools/revision_preview.py --open
```

Il launcher avvia il Core originale sulla porta 4173 e apre `/revisione/index.html`. Crea soltanto un archivio sintetico dedicato in `var/revisione-didattica-20261204`, ignorando eventuali impostazioni di hosting e database ereditate dalla shell. Non crea credenziali: nella pagina si usa l'ingresso nativo «Apri il quaderno di prova». Per cambiare porta usare `--port`; per un nuovo archivio usare `--data-dir` indicando una cartella vuota. Una cartella non vuota senza la marca della preview viene rifiutata. Una cartella già marcata può essere riaperta; se non è più in modalità verifica il launcher non avvia il servizio. `--check` verifica questi confini senza avviare il server. L'ascolto predefinito è locale (`127.0.0.1`); `--host 0.0.0.0` serve soltanto a un ambiente preview configurato.

La prima preview cloud è stata avviata attraverso il broker dell'ambiente; il comando sopra permette di riprodurre lo stesso consumer da un clone, senza dipendere dai percorsi temporanei della sessione.

### Separazione dal bundle canonico

La prima candidata `006160f923cd3867b452c975dbef90104362b18f` collocava gli otto file sotto `static/revisione`. Il controllo corpus calcola l'impronta di tutti i file statici e ha correttamente rifiutato il riuso delle prove storiche: il bundle era diventato `ae1fbef9fea1361aa1a65cae7298d0bc508f50d7c212be7def5c042c367ee71c`, diverso dal bundle verificato `1a3502eb7459884e9278fd10c11211d5dfae3fa89c4fe489e4c3d116c72a8bba`.

La correzione sposta gli otto file, senza cambiarne un byte, in `preview/revisione`. Una sottoclasse di `multidiscipline.web.Handler`, definita soltanto in `tools/revision_preview.py`, serve una lista esplicita di quei nomi per richieste GET; rifiuta nomi diversi, attraversamenti del percorso, alias di filesystem esterni e scritture. Le altre richieste continuano a usare il Core originale. La risposta HTTP e la CSP rimangono quelle native; non viene aggiunto un permesso per iframe.

Nessuna esclusione è stata aggiunta a `runtime_fingerprint.py`, nessuna aspettativa scientifica è stata modificata e nessuna prova congelata è stata rinominata come prova del nuovo lettore. L'impronta `1a3502eb…` identifica **il bundle canonico**, non l'intera preview composta. `preview-launcher-receipt.json` identifica separatamente gli otto asset e il launcher. Nel controllo locale le tre dipendenze di audit Node non erano installate: il confronto verifica i byte presenti e ricostruisce esplicitamente l'impronta usando gli hash già registrati per quelle tre dipendenze. Non dichiara di aver eseguito il corpus o tali dipendenze. La CI sulla nuova candidata deve ancora essere osservata.


## Contratto del componente

| Funzione | Effetto |
|---|---|
| `connectCore()` | Legge `/api/state` e lega il consumer alla sessione corrente. Restituisce user, mode, corsi e draftSession nativi. |
| `openDemoNotebook()` | Soltanto su invocazione dell'utente, usa l'ingresso `/api/demo` già previsto in modalità verifica; non sostituisce un utente autenticato. |
| `signIn(email,password)`, `signOut()` | Autenticazione nativa; nessuna nuova autorità di sessione. |
| `originalMaterial(id)` | Legge E007 o L004 attraverso l'autorizzazione nativa. Non segna come letto. |
| `caseSpecification()` | Legge l'edizione e il modello autorizzati del caso `SIM-C2-L004-03`. |
| `measureBuoyancy(density,volume)` | Chiama il modello nativo C2 e l'adapter di volume nativo; restituisce percentuale e volumi immerso/emerso, senza duplicare il solutore. |
| `saveNotebook({density,volume,step,stepTitle,prediction,reflection,personalNote,trace,requestId})` | Salva un documento `cric.resource-case/1` attraverso il Core. La nota rimane testo umano anche nel quaderno precedente. |
| `listNotebook()` | Elenca gli appunti di questo percorso, derivati dai documenti Core restituiti da `/me`. |
| `openCase(id)` | Riapre il documento dopo nuova verifica di diritti, edizione e modello; restituisce anche i campi `resume`. |
| `originalUrl(id)`, `nativeCaseUrl(id)` | Collegamenti all'app precedente per il confronto e alla vista nativa del caso. |

Il parametro `step` è facoltativo: intero 1–8 oppure uno degli identificatori `problema`, `densita`, `equilibrio`, `calcolo`, `variazione`, `errori`, `prova`, `quaderno`. È salvato in modo leggibile nel titolo del caso. `resume` contiene `step`, `stepId`, `stepTitle`, `prediction`, `reflection`, `personalNote`, `trace`, `density`, `volume`. `personalNote` è un alias della riflessione e prevale se specificato. Le funzioni pure `encodeNotebookNote` / `decodeNotebookNote` consentono il confronto del documento senza salvarlo. La previsione può essere errata: è una nota dello studente, non una verità scientifica né una valutazione automatica.

`measureBuoyancy` usa densità 200–1000 kg/m³ e volume 50–1000 cm³, entrambi a passi di 50. Gli esempi di riferimento sono 450/800 → 360 immersi e 90 emersi; 450/900 → 405 e 45; 500/900 → 450 e 50. Il fluido è l'acqua del modello nativo a 1000 kg/m³. A 1000 kg/m³ il modello limite è l'equilibrio completamente immerso: il testo non deve promettere una quota verticale determinata.

### Traccia della prova proposta

Il campo opzionale `trace` contiene `{answer, attempts:[{value,assisted,correct}], hintsOpened, solutionOpened, densityPrediction, volumeAnswer, variant}`. `hintsOpened` va da 0 a 2; `variant` è `racconto` o `affiancata`; `volumeAnswer` conserva la scelta nel confronto finale (`fraction-doubles`, `volume-doubles`, `nothing` o vuoto); `correct` è `true`, `false` o `null`. Sono ammessi al massimo 12 tentativi e 64 caratteri per risposta; la previsione della variazione può usare 120 caratteri. Tutto viene reso in italiano nel testo della nota, sotto «Autoverifica della proposta (non valutazione Core)». Una traccia non valida viene rifiutata, non tagliata silenziosamente. Il limite complessivo rimane 2000 caratteri nativi. Nessuna di queste osservazioni diventa un tentativo valutato dal Core.

## Salvataggio, ripresa e limiti

- La marca leggibile della proposta identifica i documenti del percorso. Un caso storico con un titolo simile resta disponibile in CRIC ma non viene reinterpretato dalla nuova UI.
- Nessun quaderno è scritto in `localStorage` o `sessionStorage`. Finché non arriva la ricevuta Core, la pagina deve dichiarare il lavoro non ancora salvato e conservare gli input.
- Il Core conserva documenti immutabili. Un appunto modificato produce una nuova versione del lavoro come nuovo caso; non è un aggiornamento distruttivo del caso precedente. L'interfaccia può mostrare per prima l'ultima ricevuta.
- Un salvataggio identico cerca prima la ricevuta già nel Core. WebCrypto rende inoltre stabile l'identificativo del comando per quella sessione. Se la risposta si interrompe dopo il commit, il successivo invio riusa la ricevuta. Senza WebCrypto c'è riconciliazione sul Core e un identificativo del comando in memoria.
- `/me` restituisce al massimo 200 casi; l'adapter non inventa un conteggio totale filtrato del percorso e non pretende di aver letto oltre il limite nativo. Il fallback senza WebCrypto non certifica deduplicazione di comandi simultanei da due browser distinti.
- Prima delle operazioni e dopo le letture viene controllata la sessione. Le scritture passano `X-Officina-Session`; un cambio account rende il consumer precedente obsoleto e causa 409.
- Un account estraneo riceve 404 sul caso; un accesso revocato non rende leggibile il documento, e un modello/edizione cambiati impediscono la riapertura. La UI deve cancellare dalla vista i dati della vecchia sessione quando cambia account.
- Salvare il percorso proposto **non** inserisce ricevute di lettura E007/L004 e **non** crea tentativi, mastery o eventi valutativi. Quelle autorità continuano a richiedere i loro percorsi nativi e le loro condizioni.
- Gli appunti non sono automaticamente condivisi: nessuna raccolta, consegna a studente o messaggio esterno è creato dall'adapter.

## Prove proporzionate

`tools/check_review_adapter.py` avvia il Core originale attraverso il wrapper locale in un database temporaneo e importa l'adapter reale in Node, cambiando soltanto i percorsi degli import per il test. Verifica numeri nativi, encode/decode della traccia su input congelato senza mutazioni, salvataggio/ripresa, pagina nuova, risposta interrotta dopo commit, cambio account, altro account, uscita e revoca. La ricevuta è `core-adapter-receipt.json`. Questo test riguarda integrità e compatibilità; non prova qualità didattica, usabilità o accettazione umana.

## Inventario di superfici per l'audit visivo

L'app esistente usa route hash: ingresso `/#home`, percorsi `/#discipline` e `/#percorsi`, corso `/#corso/C2`, ricerca `/#percorsi/cerca`, lezione/esempio `/#materiale/C2-E007/C2`, pratica `/#prova/{run}`, simulazioni `/#laboratori/C2/C2-L004`, banco libero `/#strumento/SIM-C2-L004-03`, risorse `/#risorse`, raccolte `/#raccolte`, quaderno `/#studio`, diario `/#studio/diario`, autenticazione `/#accedi`, acquisto `/#acquisto/C2`, autore `/#autore`, amministrazione `/#amministrazione`, PDF `/#edizioni`. La visualizzazione effettiva di ogni route deve essere fotografata dal browser prima di formulare conclusioni UX; la presenza del codice non equivale a verifica visiva.


## Riprodurre i controlli dell'integrazione

Dalla cartella del prodotto:

```sh
python3 tools/check_review_adapter.py
node tools/check_review_ui_state.mjs
python3 tools/check_review_preview.py
```

I comandi aggiornano soltanto le ricevute nel dossier e usano archivi temporanei per le prove. Il primo verifica il consumer contro il Core; il secondo verifica funzioni di stato della pagina senza browser; il terzo verifica l'isolamento del launcher, le otto risposte HTTP, i percorsi rifiutati, le intestazioni native e la separazione delle impronte. Non sostituiscono la prova del percorso nel browser né la valutazione di Andrea. `tools/build_review_lesson.py` scrive la lezione compilata in `preview/revisione/lesson.json`; la ricompilazione dopo il trasferimento è risultata identica byte per byte.
