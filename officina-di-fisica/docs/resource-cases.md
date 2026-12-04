# Casi degli strumenti e raccolte per microcorsi

> **R&D 2 dicembre:** il contratto di caso esistente è il punto di partenza per gli artefatti didattici portabili; confrontare con il Creator di Ardesia Next e gli host esterni. [Inventario e compito tutor gold](RECOVERY-MAP-20261202.md) · [radar](RESEARCH-RADAR-20261202.md). Non introdurre un nuovo ledger, non alterare versione/identità o permessi, nessuna generazione live arbitraria. Estensione ad altri strumenti e nuove superfici sono ipotesi da collaudare.

## Scopo e confini

Il docente può aprire uno strumento durante una spiegazione, salvarne un caso e
condividere una raccolta di riferimenti con gli studenti. La raccolta non impone
una sequenza didattica e non introduce classi, presenze o un nuovo registro di
valutazione. Il contratto copre **LAB3D-04, Poiseuille nel capillare**, e
**SIM-C2-L004-03, Condizioni di galleggiamento e immersione**.

Aprire, modificare, salvare o condividere un caso non produce tentativi né
competenze. La pratica dello studente continua a usare i percorsi e i registri
esistenti. I contenuti scientifici DRAFT non diventano accessibili attraverso
questa integrazione.

## Uso live su telefono — incremento 2 dicembre 2026

Nel consumer **Uso libero**, viste, proiezione e tempo precedono la scena sui
viewport fino a 650 px; letture e parametri la seguono, prima della spiegazione.
Sono gli stessi nodi e gli stessi handler del banco nativo. Tornando a una
larghezza maggiore ritrovano le posizioni originali. Se un gruppo contiene il
controllo attivo, il riordino attende l'uscita dal gruppo: cambiare viewport non
deve confermare l'istante che il tutor sta ancora scrivendo. Il valore viene
confermato dal normale comportamento del campo, senza eventi sintetici.

La tavola conserva geometria e renderer scientifici; ha dimensione minima
430 × 198 più il padding nativo, così le etichette da 14 px non vengono
rimpicciolite per farla entrare nel telefono. Se necessario scorre **solo la
tavola**, con regione nominata e raggiungibile da tastiera; l'istruzione di
scorrimento, anche come descrizione accessibile, compare soltanto quando serve.
È una scelta circoscritta di leggibilità: non equivale a ridisegnare tutte le
figure né a una certificazione di accessibilità complessiva.

La didascalia «Istante (s)» resta una sola etichetta visibile e accessibile,
con l'unità aggiornata dal banco. Il contatore di fase mostra «Uso libero ·
Esplora/Comprendi/…» senza frazione di completamento. Le fasi e i disegni della
spiegazione restano disponibili; il percorso guidato nativo conserva previsione
e contatore. Nessun cambiamento a casi, accessi, ledger o criterio di padronanza.

Implementazione: [helper di fruizione](../multidiscipline/static/js/risorse-usabilita.js),
[consumer](../multidiscipline/static/js/risorse.js),
[hook composti](../multidiscipline/resource_frontend.py),
[stili](../multidiscipline/static/risorse.css).
Il cleanup è richiamato dal dispose nativo, anche su `pagehide`, e rimuove
listener/observer senza ricollocare campi in corso di modifica durante la
distruzione. Le ancore di composizione restano univoche e falliscono se il
runtime nativo cambia senza revisione.

[Prova browser](../tests/browser-resource-usability.mjs) e
[dossier con confronto, regressione intermedia e limiti](evidence/live-bench-usability-20261202/README.md).
Il dossier distingue integrazione #366, nuova verifica locale, CI sulla nuova
head e versione effettivamente pubblicata; nessun PASS si trasferisce per nome
del branch.

## Contratto del caso

Il server espone lo schema `cric.resource-case/1` con questi campi:

| Campo | Significato |
| --- | --- |
| `resource.id`, `resource.version`, `resource.sha256` | Risorsa pubblicata esatta, nella sua edizione corrente. |
| `model.id`, `model.sha256` | Modello `tubo` o `galleggiamento` e impronta dei suoi sorgenti. |
| `parameters` | I sette parametri del tubo oppure densità e volume del corpo, nelle unità dichiarate dalla specifica. |
| `time` | Istante in secondi per il tubo. L’equilibrio statico del galleggiamento usa zero. |
| `view` | `orbit`, `top`, `side` oppure `diagram`. |

La specifica iniziale arriva da `GET /api/v1/resource-cases/spec/{resource}`. Il client usa `initialCase` come base.
Il caso non contiene nome del docente, note personali, sessione, tentativi o
risposte dello studente. La vista identifica un'inquadratura standard; un'orbita
personalizzata della telecamera non è parte di questo primo contratto.

Il server respinge campi sconosciuti, valori non finiti, booleani al posto dei
numeri, parametri fuori dominio, istanti non validi e impronte incompatibili.
Il contratto v1 accetta soltanto valori rappresentabili con gli incrementi dei
controlli attuali: per esempio, `r=1.55` non può essere riprodotto dallo slider
con passo `0.1` e viene respinto. Questo è un limite di rappresentazione del
consumer, non un vincolo universale della legge fisica. Il confronto ammette
un errore di arrotondamento fino a `1e-7` nell'indice dell'incremento, così che i
valori legali ottenuti con aritmetica binaria restino validi. Il test confronta
parametri, unità e limiti direttamente con `tubo.js`; confronta anche i limiti
temporali in regime laminare e fuori regime.

L'impronta del modello comprende `static/js/banchi/modelli/tubo.js` e
`static/js/banchi/misure.js`. Una modifica a questi file richiede la verifica
dei casi precedenti: il server li segnala come non disponibili, conservandone
il documento originale. Non migra silenziosamente valori o significato fisico.
Questa versione non archivia né esegue vecchi motori arbitrari.

## API e persistenza

Il prefisso delle operazioni seguenti è `/api/v1/resource-cases`.

| Metodo e percorso | Operazione |
| --- | --- |
| `GET /spec/{resource}` | Legge il contratto dello strumento, applicando le autorizzazioni esistenti. |
| `POST /validate` | Valida `{case}` senza salvarlo. |
| `GET /me` | Legge i propri casi e le proprie raccolte. |
| `POST /cases` | Salva `{requestId,title,note?,case}` come documento immutabile. |
| `GET /cases/{id}` | Riapre il proprio caso e verifica nuovamente accesso ed edizione. |
| `POST /collections` | Crea `{requestId,title,note?,caseIds}`; una raccolta privata può nascere vuota. |
| `GET /collections/{id}` | Legge una propria raccolta con i casi ordinati. |
| `POST /collections/{id}` | Aggiorna `{revision,title,note?,caseIds}` con controllo delle modifiche concorrenti. |
| `POST /collections/{id}/share` | Applica `{revision,shared}`; condividere richiede almeno un caso. |
| `GET /shared/{token}` | Apre una raccolta condivisa e ricontrolla l'accesso a ciascuna risorsa. |

Le scritture usano il trasporto esistente: cookie di sessione, JSON,
`X-Astra-Request: 1`, controllo dell'origine e transazione SQLite. Il limite del
corpo è 16 KiB prima della lettura; titolo e nota hanno limiti rispettivamente
di 120 e 2.000 caratteri. Ogni raccolta contiene al massimo 24 casi distinti.
Quando il client invia `X-Officina-Session`, il server verifica il namespace
della sessione che ha aperto il modulo: una scheda rimasta sull'account precedente
riceve `409` e non attribuisce il salvataggio al nuovo account. Il campo resta
facoltativo per i client di contratto precedenti.

`resource_case_documents`, `resource_collections` e `resource_collection_deliveries` sono tabelle nello
stesso database. Sono create nella prima transazione di salvataggio autorizzata,
senza cambiare `PRAGMA user_version` né le tabelle editoriali, delle sessioni o
dei tentativi. Le letture non eseguono DDL e funzionano su snapshot in sola
lettura. La cancellazione dell'account usa le relazioni `ON DELETE CASCADE`.

Le creazioni sono idempotenti per utente e `requestId`. Riutilizzare la stessa
chiave con contenuto differente produce `409`. Una ripetizione dopo la modifica
di una risorsa restituisce il documento originario, marcato non disponibile.
Gli aggiornamenti delle raccolte richiedono la revisione corrente: un conflitto
produce `409`, senza sovrascrivere modifiche concorrenti. Le liste restituiscono
i 200 casi e le 100 raccolte più recenti, con i conteggi totali; la paginazione
del materiale più vecchio non è ancora implementata.

Una risposta di caso non disponibile conserva titolo e identificatore del
documento, con `available:false`, `case:null` e una motivazione. Il frontend può
quindi spiegare il problema senza ricostruire un caso differente dai default.

## Condivisione

Un caso salvato è privato. La raccolta nasce privata e la condivisione è una
scelta esplicita. Il link contiene un token casuale e restituisce titolo e nota
della raccolta, titoli dei casi e stati accessibili; le **note private dei singoli
casi sono escluse**. Non contiene l'identità dell'autore o la sua sessione.

Il link non concede accesso a materiali protetti: il server rilegge pubblicazione
e autorizzazioni con l'identità di chi apre la raccolta. Una risorsa ritirata,
un'edizione incompatibile o l'assenza di accesso rendono il caso indisponibile.
Una revoca invalida subito il token. Condividere nuovamente genera un token
diverso e non riattiva quello revocato. Prima di svuotare una raccolta condivisa
occorre revocare il link.

Un link diretto che serializza lo stato di uno strumento pubblico è invece una
copia autonoma di quei parametri: revocare la raccolta non cancella gli stati
pubblici già copiati. Anche un link diretto passa dalla validazione dell'edizione
quando viene riaperto.

## Continuità del riferimento nello studio — incremento 2 dicembre 2026

Il consumer composto conserva il caso di partenza durante **lezione → esempio →
pratica nativa → correzione → recupero**, con due ritorni espliciti in testa alla
pagina: «Torna al caso» e, quando presente, «Torna alla raccolta». La raccolta può
essere privata o condivisa; il server rilegge i diritti alla riapertura. La
ricevuta tecnica, le prove negative e i limiti sono nel
[dossier di continuità](evidence/collection-continuity-20261202/README.md).

Il frammento di navigazione ha forma
`#materiale/C2-L007/C2?caso=<caso-base64url>&raccolta=<route-codificata>`.
`caso` usa il contratto pubblico `cric.resource-case/1` già esistente; `raccolta`
è facoltativa e ammette solo `raccolta/rcol-…` oppure `condivisione/<token>`.
Questi parametri appartengono al fragment del client: **non sono credenziali,
grant, un nuovo schema del caso o un'associazione persistente fra caso e
tentativo**. La route della raccolta condivisa resta comunque un collegamento
da condividere intenzionalmente; il token non va inviato a provider AI o
telemetria per conservare il contesto. Titoli, note private e identità non
vengono aggiunti al link. Il normale pulsante «Collegamento a questo caso»
continua a produrre la sola copia autonoma dei parametri, senza raccolta.

Il riferimento percorre solo `materiale`, `corso`, `allenamento`, `prova`,
`banco`, `lab` e `laboratori`. Uscire verso navigazione generale, quaderno,
accesso/acquisto o un altro contenitore lo termina; il cambio sessione lo
azzera. La cronologia distingue un ingresso senza riferimento da uno
contestuale: non usa una preferenza globale «ultima raccolta». Un link
esplicito a un altro caso sostituisce il riferimento precedente; dati malformati,
duplicati o fuori limite lo eliminano senza bloccare la route nativa. Ricarica
e apertura in un'altra scheda conservano i dati presenti nel link, subordinati
agli accessi. Non è una sincronizzazione del quaderno fra dispositivi.

Quando si lascia lo strumento, i link verso lo studio acquisiscono le
condizioni effettive, comprese le modifiche non salvate. L'acquisizione copre
attivazione da tastiera, clic e apertura del menu/nuova scheda; non blocca
l'animazione all'ingresso nello strumento. Il modello nativo continua a gestire
il proprio tempo, incluso l'azzeramento quando un parametro lo richiede.
«Torna al caso» riapre quel riferimento, non aggiorna il caso salvato nella
raccolta. La revoca impedisce di riaprire la raccolta ma non cancella una copia
di parametri pubblici già ottenuta.

Il contesto è fuori dal `main` che la pratica ridisegna a ogni risposta. Il
parser riceve la route nativa, mentre i link di ritorno del banco mantengono la
route completa codificata; le bozze restano gestite dal meccanismo nativo. Il
checkpoint formativo usa una composizione esplicita di `practice.js` per
conservare il riferimento quando aggiorna l'indice con `replaceState`. Gli
import di `ui.js` mantengono un'unica istanza. Nessuna lettura, navigazione o
esplorazione crea un tentativo; soltanto la pratica esplicitamente avviata usa
le autorità preesistenti.

Codice: [risorse-contesto.js](../multidiscipline/static/js/risorse-contesto.js),
[risorse.js](../multidiscipline/static/js/risorse.js),
[composizione](../multidiscipline/frontend.py). Prove:
[confini delle route](../tests/resource-context.test.js),
[percorso reale](../tests/browser-resources.mjs),
[compatibilità con pratica e banco](../tests/browser-resource-native-context.mjs).
La prima verifica completa riguarda LAB3D-04 e il percorso C2; non certifica
altri modelli, l'adeguatezza pedagogica dei collegamenti o un host MCP esterno.

## Verifica riproducibile

Da `officina-di-fisica/`:

```sh
python3 -m unittest -v tests.test_resource_cases
```

La suite verifica riapertura esatta, contratto con il modello JavaScript,
preservazione dei dati preesistenti, retry concorrenti senza duplicati, isolamento
fra utenti, raccolte ordinate e inizialmente vuote, revisioni concorrenti,
condivisione e revoca, note private escluse, risorse ritirate e DRAFT, input
malformati, origine HTTP, limite del corpo e corrispondenza al JSON Schema.

Il contratto è disponibile a
`/api/v1/schemas/resource-cases-v1.schema.json`; i percorsi sono inclusi nel
contratto composto `/api/v1/openapi.json`. I test browser del consumer e la
verifica scientifica della candidata composta restano prove distinte: questa
suite non certifica l'intero corpus né sostituisce l'approvazione umana.

## Caso di galleggiamento e consegna nominativa

La specifica del banco SIM-C2-L004-03 identifica l’asset pubblicato, il modello `galleggiamento` e l’acqua con densità 1000 kg/m³. Lo strumento libero apre un corpo di 450 cm³ con densità 800 kg/m³. Il banco guidato propone il riferimento iniziale della propria edizione. Il controllo `x` ammette 200–1000 kg/m³ a intervalli di 50. Il controllo `volume` ammette 50–1000 cm³ a intervalli di 50. Le viste standard sono Orbita, Alto, Lato e Tavola 2D. La tavola funziona anche senza WebGL.

Il motore scientifico calcola la percentuale immersa. Il banco ricava i due volumi da questa stessa misura. Su 450 cm³ e 900 kg/m³ risultano 405 cm³ immersi e 45 emersi. A 800 kg/m³ risultano 360 e 90. A 1000 kg/m³ tutto il corpo è immerso. Il modello descrive l’equilibrio e salva `time: 0`. La specifica espone il mezzo in `medium` e le unità in `parameters`. [Legge pubblicata](../static/js/banchi/voci/modelli/C2.js) · [Letture dei volumi](../multidiscipline/static/js/galleggiamento.js)

L’impronta dell’edizione è la SHA-256 della rappresentazione JSON canonica del record pubblicato. L’impronta del modello è la SHA-256 della concatenazione ordinata di nome UTF-8, byte NUL, contenuto del file, byte NUL per ciascuna delle seguenti sorgenti.

1. `static/js/banchi/voci/modelli/C2.js`
2. `static/js/banchi/voci/esperimento.js`
3. `static/js/banchi/misure.js`
4. `multidiscipline/static/js/galleggiamento.js`

Il tutor salva i casi nel proprio quaderno e li ordina nella raccolta. Per consegnare una revisione indica l’indirizzo dell’account destinatario e un’istruzione. Il destinatario vede l’istruzione e il titolo editoriale della risorsa. I titoli assegnati dal tutor e le sue note restano nei documenti personali. La consegna può essere effettuata con la raccolta privata. [Contratto JSON](../multidiscipline/contracts/resource-cases-v1.schema.json) · [Percorsi HTTP](../multidiscipline/contracts/resource-case-paths.json)

| Operazione sotto `/api/v1/resource-cases` | Esito |
| --- | --- |
| `POST /collections/{collection}/deliver` | Richiede `requestId`, `revision`, `recipient` e `instruction`. Restituisce la ricevuta con ID stabile, revisione, destinatario, istruzione, creazione e revoca. |
| `GET /deliveries` | Restituisce le ricevute inviate dal proprio account e le consegne ricevute attualmente accessibili. |
| `GET /deliveries/{delivery}` | Il destinatario autenticato riapre nell’ordine assegnato i casi originali. Ogni caso contiene il riferimento editoriale e i parametri verificati. |
| `POST /deliveries/{delivery}/revoke` | Il mittente invia un oggetto vuoto. La ricevuta resta consultabile dal mittente con `revoked: true`. |

Il Core verifica i diritti di entrambi gli account alla consegna e quelli del destinatario a ogni riapertura. Conserva nella stessa transazione l’istruzione e una copia ordinata dei soli ID dei casi della revisione assegnata. Se in seguito il tutor modifica la raccolta, il destinatario può ancora riaprire quella revisione. Il retry dello stesso comando restituisce la stessa ricevuta anche dopo una risposta persa. Una richiesta che riutilizza la chiave per un’altra istruzione riceve HTTP 409.

Una sessione mancante riceve HTTP 401. Un account estraneo o una consegna revocata riceve 404. Il diritto al corso revocato dà 403. Un cambiamento di edizione o impronta del modello dà 409 prima di esporre lo stato del banco. I test confrontano le tabelle di letture, tentativi e attività prima e dopo la consegna. Per provare le due versioni del caso e le raccolte miste si usa `python3 -m unittest -v tests.test_resource_cases`. [Test di contratto e concorrenza](../tests/test_resource_cases.py)
