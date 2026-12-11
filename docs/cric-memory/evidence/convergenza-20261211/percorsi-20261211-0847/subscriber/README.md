# Sei spiegazioni: sorgente candidata e contenuto corrente degli iscritti

**Registrazione: 11 dicembre 2026, ore 08:53 CET, Europe/Rome. Responsabile: /root/subscriber_content_audit.**

**Osservazione dell’archivio: 2026-12-11T08:49:07.883091+01:00.**

**Versione applicativa confrontata: `bbcac2884df669871c2f19eaed1df1f004d672d0`.**

## Esito

Le sei spiegazioni nuove sono presenti come **v2 nei sorgenti della release** ma **nessuna delle sei è adottata nell’archivio di produzione osservato**. Ogni record ha `live=1`, `draft=null` e una sola versione memorizzata, la v1. Le soluzioni differiscono realmente dalle v2: non è soltanto un’etichetta di versione rimasta indietro.

La lettura attuale rinnova la precedente prova delle 04:50: **991 heads e 991 versioni editoriali hanno ancora gli stessi hash**. Il codice seleziona la versione pubblicata dall’archivio. I metadati pubblici HTTP confermano la v1 per i cinque quesiti non appartenenti a simulazioni. C6-Q053 appartiene a una simulazione e per questo non viene restituito nell’elenco pubblico del corso.

Questa è una verifica corrente dell’archivio reale e del percorso di selezione del contenuto. **Non è una prova tramite browser autenticato di uno studente.** Nessuna sessione è stata aperta o riutilizzata. Il riscontro dei diritti è stato eseguito sulla fotografia immutabile, senza leggere credenziali.

## Matrice dei sei contenuti

| Corso e ID | Titolo corrente | Versione nell’archivio | Versione nei sorgenti | Blocchi della soluzione corrente → candidata |
| --- | --- | --- | --- | --- |
| C1-Q009 | Velocità annotata in reparto | v1, unica versione | v2 | 2 → 6 |
| C2-Q051 | Una stenosi idealizzata | v1, unica versione | v2 | 1 → 10 |
| C3-Q051 | Espansione con apporto limitato | v1, unica versione | v2 | 15 → 15, testo diverso |
| C4-Q051 | Un parallelo dentro una serie | v1, unica versione | v2 | 2 → 9 |
| C5-Q051 | Il mezzo mancante | v1, unica versione | v2 | 1 → 4 |
| C6-Q053 | Una focale da due distanze uguali | v1, unica versione | v2 | 1 → 10 |

Il numero di blocchi descrive la struttura; non misura da solo correttezza o qualità. In C3 il numero rimane uguale, ma l’hash e il testo della soluzione cambiano. La ricevuta conserva per ogni record hash del payload originale, hash canonico, hash dei blocchi, campi modificati, versione massima e appartenenza all’elenco degli aggiornamenti automatici. Nessuno dei sei ID appartiene a quell’elenco.

### Esempio C2

La soluzione v1 di **Una stenosi idealizzata**, effettivamente pubblicata nell’archivio, contiene un solo blocco:

> La stessa Q richiede v maggiore nella sezione piccola. A quota uguale, p + ρv²/2 resta costante lungo la linea di corrente; il termine di pressione diminuisce.

La candidata v2 contiene dieci blocchi e modifica anche il testo del problema. Il confronto non autorizza da solo l’adozione: rende evidente la distanza tra materiale presente nei sorgenti e materiale selezionato per chi studia.

## Fascicoli scaricabili e manuale integrale

Tutti i **13 fascicoli di corso** sono ancora presenti nell’archivio durevole, per **13.505.837 byte**, con gli stessi hash della conservazione delle 04:50. La selezione del PDF usa l’impronta delle versioni editoriali correnti.

Per i cinque fascicoli esercizi C1–C5 e la simulazione C6, il PDF incluso nella build è stato aggiornato insieme alle candidate. La sua impronta non corrisponde a quella dell’edizione corrente nell’archivio. Il selettore trova prima il PDF durevole dell’edizione v1: non sostituisce implicitamente il fascicolo corrente con la copia candidata. Gli altri sette fascicoli coincidono anche con il bundle.

Il **manuale integrale statico** protetto dagli accessi è un’altra risorsa. Non va confuso con questi tredici fascicoli generati. In questo audit non è stato aperto come iscritto e non gli si attribuisce il risultato del confronto dei fascicoli.

## Come il codice conserva le versioni

Gli estratti verificati contro gli oggetti Git della release sono in [source-paths.json](source-paths.json).

- `published()` e `record()` selezionano `heads.live`; il normale ingresso Vercel non richiama l’inizializzazione.
- All’avvio di un’esercitazione il sistema conserva ID e versione di ciascun quesito.
- Alla riapertura carica proprio quella versione; quando la soluzione è visibile, restituisce i blocchi della versione conservata.
- Il diario usa a sua volta la coppia ID/versione del tentativo.
- `printing.locate()` cerca il PDF corrispondente all’impronta dei record pubblicati, prima di considerare un file incluso nella build.

Una futura adozione deve quindi usare il normale percorso editoriale e preservare le vecchie versioni. Questa sessione **non ha eseguito alcuna adozione** e non ha cambiato heads, versioni, tentativi, letture o sessioni.

## Metodo e limiti

È stato riutilizzato l’operatore Neon autorizzato già presente. La connessione usa TLS con verifica completa del certificato. L’export nativo esegue **REPEATABLE READ READ ONLY**; anche l’impostazione predefinita della connessione vieta le scritture. L’immagine esportata è stata aperta con SQLite `mode=ro` ed è integra.

Sono stati confrontati con Git **27 file di input**, inclusi contenuti, archivio, selettore PDF e ingressi. I nove estratti del percorso di selezione sono stati verificati separatamente. La verifica HTTP ha eseguito soltanto sette GET anonime: health e cataloghi C1–C6, tutte 200, con commit bbcac288 osservato.

Il controllo dei diritti ha trovato un profilo non autore già abilitato a ciascun corso; i sei quesiti risultano leggibili per quel profilo usando le regole correnti sulla fotografia. **Un profilo abilitato può essere sintetico e non prova l’esistenza di un cliente pagante né una prova umana.** Email, password, token e identificativi personali non compaiono nelle ricevute condivisibili.

La configurazione del database proviene dall’operatore autorizzato esistente; non sono state decrittate impostazioni del deployment. I cinque record pubblici sono coerenti con l’archivio. Non si dichiara osservata una risposta HTTP privata autenticata.

Non sono stati chiamati `initialize`, `--provision`, migrazioni, procedure di pubblicazione, moduli commerciali o provider di modelli. Nessuna nuova spesa API.

## Raccordo con la prova di recupero C2

Su richiesta dell’agente del recupero, la stessa fotografia corrente è stata usata per misurare anche C2-Q044 e C2-Q041. Non è stato eseguito un secondo accesso al database live. La [ricevuta di raccordo](c2-fixture-binding.json), registrata alle 08:50:55 CET, conserva ID, v1, famiglia, competenza e SHA-256 dei due payload.

Questo permette all’altra prova di confrontare i contenuti della fixture isolata con l’edizione osservata in produzione. **Non trasforma una prova locale in una prova autenticata live.**

## Evidenze

- [Ricevuta corrente dell’archivio, dei PDF e dei metadati HTTP](current-content-receipt.json)
- [Operatore riproducibile, con configurazione privata esterna](read_current_content.py)
- [Percorsi applicativi e sorgenti verificati](source-paths.json)
- [Raccordo dei due quesiti C2 con la fotografia corrente](c2-fixture-binding.json)
- [Manifest dei file condivisibili](manifest.json)

L’immagine SQLite completa è stata usata temporaneamente solo sul dispositivo autorizzato, senza inviarla in chat o nel repository. Dopo i confronti è stata rimossa dalla sola cartella di questo audit; hash e osservazione iniziale rimangono nella ricevuta, con una [disposizione successiva](private-snapshot-cleanup.json). I backup preesistenti non sono stati toccati. Il primo tentativo di scrittura del solo script ha incontrato una cartella inesistente; la cartella è stata creata e lo script salvato. Nessuna richiesta al database era stata eseguita in quel tentativo di preparazione.
