# Q071 — verifica del consumer studente con fixture locale effimera

**Esito: `OBSERVED_WITH_FINDINGS`.** La candidata Q071 congelata è stata provata nel vero percorso di pratica: un account demo distinto ha avviato il quesito, inviato una risposta numerica e letto il risultato, lo svolgimento completo e il controllo per passaggi. La proposta ha raggiunto il consumer senza modifiche al runtime e senza mock HTTP o DOM. Sono emersi due limiti di continuità: manca un collegamento esplicito alla pratica di provenienza; tornando con la cronologia del browser, la risposta resta registrata e la modalità di lettura resta selezionata, ma il passaggio corrente riparte dal primo.

Questa ricevuta è **successiva e separata** dal pacchetto completo di revisione autore. I suoi 47 file sono rimasti identici. L’indicazione `NOT_RUN` del consumer studente in quel pacchetto descrive correttamente la prova precedente; qui si aggiunge una nuova evidenza, senza riscrivere il passato.

## Identità dell’evidenza

| Elemento | Valore |
| --- | --- |
| Runtime effettivamente eseguito | `3c31fe930efe7ab6cc62a15d8894df9735bdc234`, worktree dedicato, pulito |
| Candidata | `input/candidate-Q071.json`, SHA-256 `0d254a9c33389b90b3c409838d39d561dff3fee7c9a0e21a60c062131a74c0a5` |
| Manifest del pacchetto autore congelato | SHA-256 `ba96df612eef0a35beb6e7d526b91f35f0b37dd81b11c50ac3616060906eb458` |
| Browser | Chromium `158.0.8127.0`, Playwright locale, viewport 320 × 844 e 390 × 844 CSS px |
| Intervallo della prova finale | 2 dicembre 2026, 17:49:20–17:49:25, Europe/Rome; timestamp UTC esatti nel report |
| Consumer | UI nativa di pratica, soluzione passata al lettore come `kind: worked` |
| Account studente | Endpoint demo normale; ruolo `lettore`, ID diverso dall’autore, verificati tramite `/api/state` |
| Revisione umana/scientifica/pedagogica in questa prova | `NOT_RUN` |
| Adozione editoriale o pubblicazione effettiva | `NONE` |

Le impronte dei **19 file nativi** eseguiti o direttamente coinvolti sono presenti in `report.json`, prima e dopo la prova. Non si attribuisce a questo pacchetto una CI eseguita su altre revisioni, né la copertura di modifiche successive al commit indicato. `receipt.json` raccoglie SHA di input, driver e report; `manifest.json` enumera gli artefatti effettivi. `cleanup.json` attesta la rimozione dell’ambiente temporaneo e l’integrità dei 47 file precedenti.

## Come è arrivata la proposta al consumer

Il percorso reale di pratica legge le edizioni servite dal database. Una copia di lavoro dell’autore, da sola, non alimenta questo percorso. Per provare la candidata senza adottarla nel progetto è stato creato un database SQLite esclusivamente temporaneo, inizializzato dal seed canonico. Il server è stato avviato su loopback con `ASTRA_DATA` dedicato e configurazione locale.

Il seed contiene un autore locale sintetico. La fixture ha creato un solo ticket locale temporaneo, memorizzato come hash, e lo ha consumato tramite il normale endpoint `/api/owner`. Non è stata impersonata una persona né inserita un’attestazione di approvazione umana. Da quella sessione sono stati usati i contratti applicativi ordinari:

1. `GET /api/author/item/C2-Q071`: edizione iniziale 1, nessuna bozza.
2. `POST /api/author/import`, `commit: true`: un record derivato dalla candidata immutata, con il solo `baseVersion: 1` richiesto dal contratto, e i due asset originali. Nel **solo database temporaneo** è stata creata la bozza 2.
3. `POST /api/author/publish`, target temporaneo `C2-Q071: 2`: la bozza è stata promossa per permettere al normale consumer di leggerla. L’audit locale contiene i due eventi `salvataggio bozza` e `pubblicazione`, attore sintetico `owner`.
4. Un contesto browser separato ha creato il lettore tramite `/api/demo`. Ruolo e ID distinto sono stati verificati con `/api/state`.
5. Il lettore ha aperto il quesito, premuto **Inizia il quesito**, inserito `4,2` e premuto **Verifica risposta**. La correzione errata è quindi il risultato di un tentativo reale, non uno stato di interfaccia costruito dal test.

Il termine `pubblicazione` sopra è il nome dell’evento applicativo registrato nella fixture. Non indica una pubblicazione reale, una decisione editoriale, un’autorizzazione umana o un esito scientifico. La candidata salvata in `input/` resta senza numero di versione. Il numero 2 esisteva soltanto nel database di prova, poi eliminato; non risolve il confronto con la diversa proposta avanzata v2 già documentata, non modifica registry e non crea una nuova edizione nel repository.

## Risultati osservati

| Verifica | 320 CSS px | 390 CSS px |
| --- | --- | --- |
| Risposta rapida | Presente, primo blocco | Presente, primo blocco |
| Soluzione completa | 29 blocchi identici alla candidata | Gli stessi 29 blocchi |
| Formule native | 9, tutte renderizzate; zero errori KaTeX | 9, tutte renderizzate; zero errori KaTeX |
| Overflow orizzontale delle formule | 0 px su ciascuna | 0 px su ciascuna |
| Figure native | 2, asset originali | 2, asset originali |
| Minimo testo effettivo delle figure | 16,4436 CSS px per entrambe | 20 CSS px per entrambe |
| Overflow di pagina e feedback | 0 px | 0 px |
| Controllo per passaggi | Attraversati tutti i 9 passaggi; tutti i 29 blocchi accessibili una volta | Verificati avvio e avanzamento al secondo passaggio |
| Ritorno a **Mostra tutto** | Tutti i 29 blocchi nuovamente visibili | Tutti i 29 blocchi nuovamente visibili |

Il numero atteso delle formule viene ricavato dal JSON della candidata e confrontato esplicitamente con il numero di elementi renderizzati prima della verifica delle loro dimensioni. La prova non può quindi superare il controllo delle formule con una lista vuota. Prima della risposta, soluzione e chiave non erano presenti nel payload dello studente; dopo la risposta, `solution` corrispondeva integralmente ai blocchi della candidata e `error.target` era `C2-L008`.

Il calcolo del testo delle figure parte dalle dimensioni reali dell’immagine, sottrae bordi e padding e applica `object-fit` e la trasformazione `viewBox`/`preserveAspectRatio` dell’SVG. Il sorgente XML viene letto per le dimensioni esplicite dei font, senza inserirlo nel DOM. Il minimo di 14 CSS px usato dal driver è un criterio locale della verifica, non una certificazione di accessibilità. Le immagini mostrano le due sezioni e il grafico con il vincolo di portata positiva e costante; la candidata conserva anche il confronto distinto a Δp costante.

La segmentazione in 9 passaggi è quella del lettore nativo; non è una nuova progettazione pedagogica della soluzione. La copertura integrale a 320 px prova che ogni blocco è raggiungibile. A 390 px non è stato ripetuto l’intero attraversamento dei nove passaggi: sono stati verificati i primi due e il ritorno alla vista completa. Non è stato svolto uno studio di comprensione con studenti.

## Continuità del recupero: due finding distinti

### `NO_EXPLICIT_PRACTICE_RETURN_LINK`

Il pulsante **Rileggi la spiegazione** punta esattamente a `#materiale/C2-L008` e apre la lezione **Perché il raggio conta quattro volte**. La navigazione non porta con sé il riferimento alla pratica di provenienza e nella lezione non è stato trovato un link al run corrente. Lo screenshot della lezione documenta la destinazione; il driver controlla i collegamenti della pagina.

La cronologia del browser consente comunque il ritorno alla stessa pratica. Questo supporto esistente non equivale a un percorso esplicito nell’interfaccia. Non è stato introdotto un collegamento sostitutivo né un altro workaround.

### `STEP_POSITION_RESTARTS_ON_RETURN`

Prima di aprire la lezione, la soluzione era su **Passaggio 2 di 9**. Dopo **Indietro** del browser è tornata su **Passaggio 1 di 9**. Anche il reload ha conservato la modalità a passaggi e ripresentato il primo passaggio. Il payload del quesito era identico a quello dopo la risposta: tentativo inviato, risposta `4,2`, esito errato, edizione temporanea, soluzione completa e destinazione di recupero invariati.

La posizione interna ai passaggi è uno stato locale del lettore. Questa prova osserva il limite del runtime `3c31…`; non attribuisce l’esito a patch successive e non promette una ripresa del punto di lettura che l’applicazione non conserva.

## Scritture effettive e confini

| Fase nel solo ambiente temporaneo | Scritture osservate |
| --- | --- |
| Inizializzazione | Schema e seed canonico; 991 edizioni/heads iniziali, autore locale sintetico |
| Accesso autore | Un ticket creato e consumato; una sessione |
| Import della fixture | Due asset; una versione temporanea aggiunta; head Q071 aggiornato; un evento audit |
| Promozione della fixture | Head Q071 portato a live 2, draft nullo; secondo evento audit |
| Accesso demo | Un lettore e una seconda sessione |
| Avvio del quesito | Un run |
| Risposta inviata tramite UI | Un tentativo, un record `exposed`, aggiornamento del run |
| Modalità di lettura | Cinque POST alle preferenze; inserimenti/rimozioni secondo il contratto nativo, una preferenza finale conservata nella fixture |
| Recupero, cronologia e reload | Nessun nuovo tentativo, run, lettura, evento laboratorio o record `exposed` |

I dettagli sono in `report.json`: `apiCalls` e `requests` distinguono gli endpoint della preparazione da quelli usati dalla UI; `snapshots` e `databaseDeltas` registrano conteggi e impronte di tutte le tabelle a ogni confine. Le preferenze possono essere create e rimosse fra due snapshot: per questo i cinque POST sono elencati anche separatamente. Non si afferma che il ledger sia rimasto immutato dall’inizio: il tentativo e il run richiesti dalla verifica sono stati davvero registrati. L’invarianza è verificata **dopo il tentativo**, durante lettura e ritorno.

Le altre 990 risorse, heads e versioni sono rimaste identiche nel database di prova; il payload della Q071 v1 è rimasto identico. Nessuna modifica è stata apportata ai file di runtime, al corpus canonico, ai DRAFT esistenti, ai registry o a GitHub. Non sono state eseguite richieste di rete esterne dalla pagina. Browser e server sono stati chiusi; il database temporaneo e il worktree dedicato sono stati rimossi.

## Artefatti da leggere

- [Report completo](report.json): misure, payload verificati, stati dei passaggi, audit, scritture, impronte prima/dopo.
- [Ricevuta sintetica](receipt.json) e [pulizia](cleanup.json): identità dell’evidenza e confini.
- [Driver effettivamente eseguito](student-preview.mjs): interazione UI e contratti reali; nessun mock.
- [Feedback completo a 320 px](feedback-320.png) e [390 px](feedback-390.png).
- [Passaggi a 320 px](steps-320.png), [passaggi a 390 px](steps-390.png), [lezione di recupero](recovery-lesson-390.png), [feedback dopo il ritorno](returned-feedback-390.png).
- [Candidata immutata](input/candidate-Q071.json), [asset](input/candidate-assets.json), [manifest della proposta autore](input/source-manifest.json).
- `attempts/01-browser-runtime-missing/`: tentativo interrotto per mancanza dell’eseguibile dopo il riavvio del runtime, prima dell’autenticazione e dell’import.
- `attempts/02-role-not-asserted/`: prima prova UI completa conservata; il ruolo era letto dal payload di login, che restituisce soltanto `ok`. Il driver finale usa `/api/state` e asserisce ruolo e ID distinto. Il `role: null` del rapporto precedente non è stato riscritto.

## Fonti e passaggio di consegne

Per il percorso tecnico, leggere i sorgenti del commit eseguito:

- [Pratica: risposta, soluzione, lettore e recupero](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/practice.js).
- [Lettore e segmentazione in passaggi](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/lettura.js).
- [Import e scrittura della bozza](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/server/editor.py).
- [Promozione applicativa](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/server/application/publication.py) e [adattatore SQLite](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/server/adapters/publication.py).
- [Identità locale/demo e API dello stato](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/server/web.py).

Per riaprire il contesto, partire da [START-HERE](https://github.com/AndreaMarro/ardesia/blob/docs/cric-launch-radar-20261202/officina-di-fisica/docs/START-HERE-20261202.md) e [issue #367](https://github.com/AndreaMarro/ardesia/issues/367), poi dal pacchetto autore identificato dal manifest sopra. Questa verifica riduce l’incertezza sul consumer, ma non adotta la proposta: resta da riconciliare il lavoro editoriale avanzato, svolgere le verifiche di competenza e decidere separatamente l’edizione da distribuire.

Per riprodurre la prova serve un worktree pulito del commit esatto nella posizione `.runtime-3c31/` accanto al driver, la proposta autore congelata nel percorso fratello `gold-complete-20261202/`, Playwright nel percorso indicato nel driver e un Chromium compatibile in `ASTRA_CHROME`. Il driver inizializza e rimuove un database nuovo a ogni esecuzione. La riproduzione va eseguita in **una nuova copia del pacchetto**, senza sovrascrivere questi rapporti. Eventuali adattamenti dei percorsi producono un nuovo hash del driver e richiedono una nuova ricevuta.
