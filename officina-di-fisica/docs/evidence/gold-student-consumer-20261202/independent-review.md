# Q071 — review indipendente del consumer studente

Data: 2 dicembre 2026. Revisore distinto: `reader_continuity_audit`.

**Esito: evidenza tecnica coerente e utilizzabile, con i due finding di continuità dichiarati.** Non ho individuato un'ulteriore correzione necessaria al pacchetto per descrivere onestamente questa esecuzione. Ho verificato script, ricevute, manifest, input, impronte, conteggi e immagini; non ho rilanciato il browser o modificato runtime, fixture o pacchetto.

Il giudizio riguarda una prova locale del consumer della candidata congelata, non la sua adozione editoriale, la correttezza scientifica dell'intero corpus, l'efficacia pedagogica, un'approvazione umana o una distribuzione. `OBSERVED_WITH_FINDINGS` descrive correttamente l'esito: non va abbreviato in un PASS complessivo del percorso.

Destinazione prevista per questa review: dentro `gold-student-consumer-20261202/`, accanto a `README.md`. I collegamenti relativi seguenti sono riferiti a quella collocazione. La review rimane distinta dai 28 file della consegna esaminata.

## Identità dell'esecuzione e degli artefatti

| Oggetto | Identità verificata |
|---|---|
| Runtime eseguito | `3c31fe930efe7ab6cc62a15d8894df9735bdc234` |
| [Manifest del nuovo pacchetto](manifest.json) | SHA-256 `cea030188b4693d76c110a22bda192852564fe8b575bffe228a43e416799757a` |
| [Candidata immutata](input/candidate-Q071.json) | SHA-256 `0d254a9c33389b90b3c409838d39d561dff3fee7c9a0e21a60c062131a74c0a5` |
| [Report eseguito](report.json) | SHA-256 `fcf37b9c15b3f880db22aa7e6f6ef9c5314b9d96592a7c365141a5b2f0e35d73` |
| [Driver eseguito](student-preview.mjs) | SHA-256 `c05a20d23f56fc90956eca4bd7775c26d3746f65beb3ee15dc6be52a43d102db` |
| [Ricevuta sintetica](receipt.json) | SHA-256 `98a61245191f4e9557880da0bac918e187ace888c72560f9ad967168c460301d` |
| [Manifest della proposta autore precedente](input/source-manifest.json) | SHA-256 `ba96df612eef0a35beb6e7d526b91f35f0b37dd81b11c50ac3616060906eb458` |

Il manifest corrente contiene 27 artefatti più il manifest stesso: dimensione e hash corrispondono per tutti. Il driver registra il proprio hash e il report coincide con l'impronta indicata nella ricevuta. I due input della candidata e degli asset sono byte per byte identici a quelli della proposta autore.

La prova finale è registrata dalle **16:49:20.552 alle 16:49:25.249 UTC**, ossia 17:49 in Italia, con Chromium `158.0.8127.0`. Il checkout iniziale è dichiarato pulito e fissato dal driver alla SHA canonica. Ho ricalcolato le impronte dei 19 file elencati usando i blob Git di quella SHA: tutte coincidono con quelle del report, prima e dopo l'esecuzione.

## La fixture è esplicita e non equivale a un'adozione

Il [driver](student-preview.mjs) crea una cartella nuova tramite `mkdtemp`, la passa al server come `ASTRA_DATA` e imposta `ASTRA_HOSTED=0`, `ASTRA_HTTPS=0`. Il server ascolta soltanto su `127.0.0.1` e porta effimera. Nel [contratto di storage](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/server/store.py), questa configurazione usa il file SQLite nella directory indicata, senza selezionare il backend hosted.

La preparazione non è una semplice preview autore: nel database temporaneo viene realmente creata una bozza e viene realmente eseguita la promozione applicativa. Il pacchetto lo dichiara correttamente. La distinzione è necessaria perché il consumer studente legge l'edizione servita dal database, non la copia di lavoro dell'editor.

La sequenza osservata è coerente con driver, chiamate e snapshot:

1. Seed canonico: Q071 `live=1`, `draft=null`, 991 head e 991 versioni.
2. Un ticket temporaneo hashato viene inserito nella sola fixture; `/api/owner` lo consuma. Il contesto autore è identificato come ruolo `autore` tramite `/api/state`.
3. `/api/author/import`, con `commit:true`, riceve la candidata e i due asset; il solo `baseVersion` necessario viene letto dalla fixture. Risultato: una bozza temporanea 2, due asset, un evento audit.
4. `/api/author/publish` promuove esclusivamente Q071 nella fixture: `live=2`, `draft=null`, secondo evento audit.
5. Un secondo contesto browser crea un account tramite `/api/demo`; il driver legge `/api/state`, asserisce ruolo `lettore`, ID diverso dall'autore e denominazione demo attesa.

L'audit mostra esattamente `salvataggio bozza` e `pubblicazione`, attore sintetico `owner`, oggetto Q071, dettaglio 2. La parola «pubblicazione» è quindi presente come evento reale dell'applicazione **nel database di prova**, e non va cancellata dalla descrizione. Non documenta una decisione editoriale né una pubblicazione nell'archivio destinatario o sul sito. La candidata in `input/` resta senza edizione assegnata; la versione temporanea non riconcilia la diversa candidata avanzata v2.

L'identità del lettore è verificata nel run finale, non dedotta dal solo fatto di avere aperto una seconda pagina. La precedente esecuzione con `role:null` resta nel dossier e non viene riscritta come se avesse contenuto la nuova asserzione.

## Il consumer e la risposta sono reali

La navigazione apre `#materiale/C2-Q071/C2`, preme «Inizia il quesito», inserisce `4,2` nel campo numerico e preme «Verifica risposta». Il driver non sostituisce il DOM e non intercetta le risposte HTTP per fabbricare lo svolgimento. Le letture API affiancano l'interazione per verificarne lo stato.

Prima dell'invio, il payload studente non contiene `solution` né `key` e non esiste la sezione `.feedback`. Dopo l'invio, il quesito risulta `sent=true`, `correct=false`, `answer="4,2"`, versione temporanea 2. Il driver confronta integralmente `q.solution` con i 29 blocchi della candidata e verifica `q.error.target === "C2-L008"`. Queste asserzioni sostengono l'identità della soluzione mostrata; non si limitano alla presenza del titolo o a un conteggio di elementi.

Il percorso usa il [client pratica canonico](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/practice.js): la soluzione viene passata al lettore come `kind: worked`. Questa nuova esecuzione fornisce quindi la prova studente che mancava alla precedente preview autore. Il vecchio `NOT_RUN` resta una descrizione corretta della consegna precedente e non deve essere sostituito retroattivamente.

## Copertura dei blocchi, formule e figure

Le misure sono riferite al feedback reale del lettore. A entrambe le larghezze il driver confronta esplicitamente il numero di KaTeX e di box `.math` con il numero delle formule nella candidata, prima di esaminare le dimensioni. Il controllo non può essere soddisfatto da una lista vuota.

| Misura registrata | 320×844 | 390×844 |
|---|---:|---:|
| Formule KaTeX e box `.math` | 9 / 9 | 9 / 9 |
| Overflow orizzontale di ciascuna formula | 0 px | 0 px |
| Figure native osservate | 2 | 2 |
| Minimo testo effettivo in ciascuna figura | 16.4435763889 CSS px | 20 CSS px |
| Overflow di pagina / feedback | 0 / 0 px | 0 / 0 px |
| Stati dei passaggi attraversati | tutti e 9 | primi 2 |

Ho ispezionato personalmente il [feedback completo a 320 px](feedback-320.png): nove formule complete e due figure leggibili, senza tagli orizzontali apparenti. Ho visto anche [l'ultimo passaggio a 320 px](steps-320.png) e il [feedback dopo il ritorno](returned-feedback-390.png). La soglia locale per il testo delle figure non è una certificazione di accessibilità; i font sono ricostruiti da box dell'immagine, bordi/padding, `object-fit` e trasformazione SVG, non da un DOM interno esposto dall'elemento `img`.

Gli indici di blocco osservati a 320 px, contati da zero, sono:

| Passaggio UI | Blocchi visibili | Quantità |
|---|---|---:|
| 1 | 0–1 | 2 |
| 2 | 2–6 | 5 |
| 3 | 7 | 1 |
| 4 | 8–9 | 2 |
| 5 | 10–12 | 3 |
| 6 | 13–16 | 4 |
| 7 | 17–24 | 8 |
| 8 | 25–26 | 2 |
| 9 | 27–28 | 2 |

Ho ricomposto gli elenchi del report: coincidono esattamente con gli indici 0–28, in ordine, senza omissioni o duplicati. «Mostra tutto» rende di nuovo visibili tutti i 29 blocchi a entrambe le larghezze. A 390 px non è stato ripetuto l'attraversamento completo; il README delimita correttamente la copertura ai primi due passaggi e al ritorno alla vista intera.

Questi nove gruppi derivano dall'algoritmo nativo in [`lettura.js`](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/lettura.js). Non corrispondono automaticamente ai cinque passaggi logici numerati nel testo. In particolare, il terzo gruppo contiene una sola formula e il settimo otto blocchi: la raggiungibilità tecnica è verificata, l'equilibrio didattico della segmentazione non è certificato. Non è stato modificato l'algoritmo per far passare questa prova.

## I due finding e i loro limiti precisi

**Assenza del ritorno esplicito.** Il link di recupero è `#materiale/C2-L008` e apre la lezione attesa. Il driver non trova un link con la rotta della pratica di origine; il codice canonico della pagina materiale è coerente con l'assenza del relativo controllo. Il ritorno esercitato è quello della cronologia del browser. Non è un ritorno UI aggiunto dal prodotto.

**Posizione interna ripartita dal primo passaggio.** Prima del recupero il report registra «Passaggio 2 di 9»; dopo `goBack()` registra «Passaggio 1 di 9». Il confronto integrale del payload conferma che risposta, versione, soluzione ed esito del quesito sono conservati. La modalità a passaggi rimane selezionata: si perde la posizione interna, non la risposta registrata.

La verifica è coerente con il sorgente: `installaPassaggi()` mantiene `current` nell'istanza del lettore; l'attivazione della modalità chiama `show(0)`. Le [preferenze native](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/preferenze-lettura.js) conservano la modalità, non l'indice del gruppo.

**Precisazione sul reload:** viene eseguito dopo il ritorno che ha già riportato la pagina al passaggio 1. Dimostra persistenza della modalità e stato 1→1; non è una seconda osservazione indipendente del salto 2→1 provocato dal solo reload. Il testo del README rispetta questa sequenza.

**Precisazione sul corso e sull'indice della run:** questa è una run C2 di un solo quesito. Non prova ancora la preservazione dell'indice in una run con più quesiti, né il contenitore C6. Il controesempio statico della rotta senza indice, descritto nella mappa del prossimo incremento, resta da riprodurre separatamente nel browser. Questa ricevuta non risolve quel rischio.

## Scritture, immutabilità e pulizia

La prova effettua scritture deliberate: preparazione editoriale temporanea, avvio di una run, invio di una risposta e preferenze del lettore. Il README non sostiene che il database sia rimasto immutato dall'inizio. Ho confrontato `snapshots`, `databaseDeltas`, `apiCalls` e `requests`:

- L'import porta le versioni da 991 a 992, crea due asset e un evento audit; la promozione aggiunge soltanto l'evento e la modifica della head previsti.
- L'account demo e la sessione sono distinti; l'avvio crea una run; la risposta crea un tentativo e un record `exposed` e aggiorna la run.
- I cinque POST alle preferenze sono azioni esplicite del lettore. Gli inserimenti/ripristini possono annullarsi fra due snapshot: il loro elenco nelle richieste conserva una visibilità che il solo delta finale non avrebbe.
- Dopo il tentativo, gli hash di `attempts`, `runs`, `reads`, `lab_events` ed `exposed` restano identici durante lettura, recupero, cronologia e reload. Una preferenza finale rimane nella fixture.
- Hash delle altre head, delle altre versioni e degli altri materiali pubblicati restano identici; la v1 di Q071 resta identica. Nessun errore JavaScript o richiesta esterna dalla pagina è registrato.

Le impronte dei 47 file della proposta autore coincidono prima/dopo e con i file ancora presenti al momento della review. Il driver chiude browser/server e rimuove il database in `finally`; la [ricevuta di pulizia](cleanup.json) documenta anche il controllo finale e la rimozione del worktree. Ho verificato che il worktree e le directory `temporary-data-*` non sono più presenti. Non ho ricostruito la fixture per ripetere il test.

## Uso corretto di questa consegna

Il pacchetto può essere collegato alla mappa e al passaggio di consegne come **nuova prova tecnica del consumer studente**, con i due limiti osservati. Può sostituire l'incertezza operativa precedente su rendering e raggiungibilità della soluzione nel percorso provato; non sostituisce una decisione sull'edizione da adottare.

Non copre telefoni fisici, tecnologie assistive, comprensione degli studenti, revoca/cambio account nel ritorno, run C6 con più quesiti, integrazione della candidata avanzata o una release pubblica. Il prossimo incremento di continuità deve avere le proprie prove sulla SHA effettiva, preservare l'autorizzazione della run e mantenere separato il contesto privato dal caso pubblico. I 28 file esaminati e il precedente pacchetto autore devono restare fonti congelate delle rispettive esecuzioni.
