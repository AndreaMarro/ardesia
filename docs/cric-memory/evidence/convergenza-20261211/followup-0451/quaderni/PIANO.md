# Quaderni — rilascio degli accessi, conservazione PDF e adozione editoriale

**11 dicembre 2026 — Astra / notebook_sources.** Diagnosi di sola lettura dei sorgenti del commit `3e80a78b2b4a78f9fe7c90a3b0a737d4d17a5bb8`, confrontati dove indicato con la produzione dichiarata `b9e34a00a3c29579478288dffd38ece37608d207`. Nessun accesso al database, lettura di credenziali, provisioning, build o deployment eseguito dal revisore. I comandi sotto sono una sequenza da eseguire da root, non una ricevuta di esecuzione.

## Decisione operativa

**Il fix degli accessi può essere pubblicato conservando l’edizione didattica attualmente servita. L’adozione delle sei spiegazioni è un’operazione editoriale distinta.** Prima di sostituire i sei PDF del bundle occorre verificare che i PDF corrispondenti alle edizioni live siano già durevoli, oppure conservarli con lo strumento nativo. Il provisioning generale non serve a questo rilascio circoscritto.

La ricevuta pubblica letta da root alle **04:31:55 CET** riporta versione 1 per C1-Q009, C2-Q051, C3-Q051, C4-Q051 e C5-Q051. C6-Q053 è assente dalla ricerca pubblica: il seed lo marca `exam: true`, quindi l’assenza non dimostra che manchi dal database. Il payload, le bozze e lo storico effettivi dei sei record restano da leggere dal backup privato.

## Risultati decisivi dei sorgenti

| Aspetto | Comportamento verificato | Conseguenza |
| --- | --- | --- |
| Avvio Vercel | `api/index.py` importa l’handler; nel runtime ispezionato `initialize()` è richiamato soltanto da `app.py:58`. | Il deployment del codice non adotta il seed nel database esistente. |
| Sei target | Tutti hanno versione 2 nel seed, ma **nessuno dei sei è presente** in `migrations/edizioni-iniziali.json`. | `initialize()` non aggiorna automaticamente questi sei record già esistenti, neppure se sono alla versione 1. |
| Migrazione automatica | L’elenco contiene **89 altri record**; ciascuno richiede live=1, nessuna bozza, nessuna versione successiva e payload originale identico. | `--provision` può far avanzare altri record eleggibili. Il numero effettivo dipende dal database e non è stato osservato. |
| Firma del seed | `prepara_archivio_cloud.py:20–22,65–73` calcola la firma da content+migrations; se diversa o assente chiama `initialize()` e poi salva `hosted_seed_sha`. La normale lettura runtime non consulta questa chiave. | Una vecchia firma non impedisce il fix degli accessi. Aggiornarla non equivale a pubblicare i sei contenuti. |
| PDF | `printing.py:56–99` include versioni, payload, risorse e formato nel fingerprint; `locate:106–124` cerca cache, archivio durevole e infine bundle con stamp esatto. | Un PDF del seed v2 non è accettato al posto di un PDF live v1. |
| Download | `server/web.py:796–801` verifica il diritto e restituisce **409** se non trova il PDF della versione live. `multidiscipline/web.py:115–128` passa prima dal Core. | Senza conservazione, sostituire il vecchio bundle può rendere indisponibile il download; non produce uno scambio silenzioso di edizioni. |

Tra b9 e 3e80 risultano identici `printing.py`, i due adapter di archivio, il gestore composto, i due tool operatore, marchio e tre font del fingerprint. Non risultano modifiche alle figure o alle migrazioni. Nei materiali cambiano soltanto i cinque fascicoli **C1–C5 esercizi** e **C6 simulazioni**, con i rispettivi stamp. Quindi la conservazione sotto il fingerprint live usa lo stesso algoritmo nelle due versioni. Questo confronto del codice non prova che i vecchi bundle corrispondano a ogni payload attualmente nel database.

L’elenco delle 89 migrazioni ha SHA-256 `08131823807590cd2197caa2c2318f127bc90705e01c23801b84c58709877be8`. La tabella dei sei ID e il confronto dei sorgenti sono in `observations.json`.

## 1. Preparare l’operatore e il backup privato

Root ha confermato la configurazione della destinazione **Neon / production**. Il revisore non ne ha letto i segreti. `neon_archive.export_archive()` è la funzione nativa corretta: usa una transazione PostgreSQL **REPEATABLE READ READ ONLY**, acquisisce un’immagine SQLite coerente, verifica sequenza, dimensione e SHA-256 delle pagine e restituisce i byte (`neon_archive.py:88–103,130–149,220–225`).

**Precondizione concreta:** un interprete operatore con `psycopg` utilizzabile. Root ha segnalato che il Python 3.13 principale ne è privo. La ricerca limitata alla cartella OPS ha trovato il venv `replay219/officina-di-fisica/var/replay-venv`; anche lì `find_spec('psycopg')` restituisce falso, con Python 3.13.2. Il revisore non ha installato pacchetti. Sia l’esportazione sia la conservazione passano da `neon_archive._open()` e richiedono questa dipendenza. Il reader Turso non è una variante compatibile con l’archivio Neon.

**Aggiornamento comunicato da root dopo tale ricerca:** predisposti un venv operatore privato con `psycopg[binary] 3.2.13`, la configurazione della sola destinazione production ottenuta dal connettore autorizzato e un sorgente operatore b9 con 598 blob Git verificati. Il revisore non ha letto la configurazione né eseguito il backup; la ricevuta dell’esecuzione resta a carico di root. Questa preparazione soddisfa il requisito operativo segnalato, senza richiedere cambiamenti al runtime globale.

Quando root dispone dell’interprete e del caricamento riservato della configurazione production, l’esportazione usa l’API realmente presente, senza passare da `app.py`:

```sh
cd "$CRIC_OPERATOR_SOURCE"
CRIC_BACKUP_FILE="$CRIC_PRIVATE_BACKUP/quaderni-before-accessfix.sqlite3" \
  "$CRIC_OPERATOR_PYTHON" - <<'PY'
from pathlib import Path
import hashlib, os
from server.adapters.neon_archive import export_archive

target = Path(os.environ['CRIC_BACKUP_FILE'])
raw = export_archive()
fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, 'wb') as stream:
    stream.write(raw)
    stream.flush()
    os.fsync(stream.fileno())
if target.read_bytes() != raw:
    raise RuntimeError('Rilettura del backup differente')
print({'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
PY
```

`CRIC_PRIVATE_BACKUP` deve essere una directory privata nuova, con permessi 0700; i file del database non vanno nei dossier pubblici. `CRIC_OPERATOR_SOURCE` è un sorgente verificato che contiene l’adapter; il caricamento della configurazione deve selezionare l’archivio production senza stampare credenziali. Il comando crea un file esclusivo e non sovrascrive un backup esistente.

Conservare anche il riferimento al deployment b9 e i suoi PDF/stamp originali provenienti dal sorgente verificato. Un’esportazione editoriale `astra/1` non sostituisce il backup completo: quest’ultimo conserva anche storico, quaderni, diritti e blob. `import_if_absent()` non è un comando di ripristino di un archivio già esistente: in quel caso restituisce falso e lo conserva (`neon_archive.py:185–217`).

## 2. Ispezionare il backup, senza inizializzarlo

Aprire il file locale con SQLite in `mode=ro`. Eseguire `PRAGMA integrity_check` e `PRAGMA foreign_key_check`; registrare privatamente l’esito. Leggere:

- esistenza di `heads`, `versions`, `settings` e **`hosted_file_parts`**;
- `hosted_seed_sha`, `hosted_schema` e `PRAGMA user_version`, distinguendo firma del seed e versione dello schema;
- per i soli sei target: head live, bozza, `max(v)`, presenza del payload live, versione dichiarata nel payload e sua impronta;
- presenza e completezza delle parti PDF corrispondenti ai fingerprint live.

I campi necessari allo stato dei sei record si ricavano, per ciascun ID parametrizzato, con:

```sql
SELECT h.id, h.live, h.draft,
       (SELECT max(v) FROM versions WHERE id=h.id) AS latest_version,
       v.payload
FROM heads AS h
LEFT JOIN versions AS v ON v.id=h.id AND v.v=h.live
WHERE h.id=?;
```

Il payload resta nel controllo privato; nella ricevuta pubblica bastano stato, versione e hash. Non usare `app.py` per questa ispezione: tutte le sue azioni, compreso `pdf --pack`, eseguono prima `initialize()` (`app.py:58,100–117`). Una copia locale destinata all’ispezione deve restare intatta.

## 3. Conservare i PDF live con il tool nativo

Il tool è `tools/conserva_fascicoli.py`; non è incluso nello stage runtime ridotto. Usare un checkout/snapshot operatore verificato del sorgente precedentemente pubblicato e i suoi materiali b9. Questo tool **non chiama initialize**: acquisisce una transazione di scrittura, legge i record live, calcola i fingerprint e salva soltanto i blob mancanti con chiave `pdf/<stamp>` (`conserva_fascicoli.py:16–42`).

Dopo il backup, e soltanto nella fase operativa decisa da root:

```sh
for CRIC_COURSE in C1 C2 C3 C4 C5 C6; do
  ASTRA_HOSTED=1 \
    "$CRIC_OPERATOR_PYTHON" "$CRIC_OLD_SOURCE/tools/conserva_fascicoli.py" \
    "$CRIC_COURSE" --materiali "$CRIC_OLD_SOURCE/materials" \
    > "$CRIC_PRIVATE_BACKUP/conservazione-$CRIC_COURSE.json" || exit 1
done
```

Sono **13 fascicoli**: due per C1–C5 e tre per C6. La fase comporta scritture limitate alla conservazione dei blob, non una pubblicazione editoriale. Il tool rifiuta un bundle il cui stamp non corrisponde ai record live e rilegge gli hash dal database dopo il salvataggio. Ogni corso ha una propria transazione: se il ciclo si interrompe, controllare le ricevute già prodotte; una riesecuzione trova i blob immutabili esistenti. Non alterare gli stamp per far passare il confronto.

Precondizioni da sciogliere dal backup: `hosted_file_parts` deve già esistere e ogni PDF live deve essere disponibile nel deposito durevole o nel bundle corretto. Se la tabella manca, il tool non può procedere; non sostituire questo passo con il provisioning generale. Se un payload è già stato modificato rispetto al bundle b9, occorre il PDF della sua edizione effettiva, oppure una rigenerazione editoriale separata. Registrare i casi reali, senza assumere che tutti e 13 siano già pronti.

Il salvataggio è immutabile (`hosted.py:195–206`): un nome PDF già presente non viene sovrascritto. La conservazione non aggiorna `hosted_seed_sha` e non cambia le heads.

## 4. Pubblicare il fix degli accessi

Dopo aver confermato la conservazione, root può distribuire il sorgente verificato con i sei PDF nuovi del bundle e lasciare invariato l’archivio editoriale. I download continueranno a risolvere i fingerprint live tramite i blob conservati; i bundle nuovi saranno utilizzabili soltanto quando coincideranno con le versioni pubblicate.

La ricevuta del rilascio deve distinguere: SHA del codice, esito del confine degli accessi, versioni didattiche osservate e disponibilità dei PDF effettivamente serviti. Per i cinque record pubblicamente osservati ancora v1, mantenere v1 è l’esito atteso di questo rilascio. C6 richiede il riscontro privato. Non attribuire al rilascio l’adozione delle sei spiegazioni finché tale adozione non è stata eseguita e riletta.

## 5. Adozione successiva dei sei contenuti

La via nativa circoscritta è il contratto editoriale **astra/1**. `baseVersion` deve essere **la massima versione esistente**, non necessariamente la head live, perché possono esistere bozze o versioni successive (`editor.py:39–62,206–244`). Una head live v1 non basta a concludere che la nuova bozza sarà v2.

Con l’autorità editoriale prevista dall’applicazione, i percorsi esistenti sono:

1. `POST /api/author/import`, con `package` contenente esattamente i sei record e `commit: false`, per validazione senza salvataggio.
2. Lo stesso percorso con `commit: true`, dopo riscontro dei conflitti, per creare le sei nuove bozze.
3. `POST /api/author/publish`, con i soli sei target e le versioni effettivamente create.
4. `GET /api/author/pdf` per disponibilità; `POST /api/author/pdf` con `course` e `book` soltanto per i fascicoli da generare. Il ramo hosted attende la generazione e salva il PDF sotto il fingerprint nel deposito durevole (`printing.py:733–745`).

Queste rotte richiedono il ruolo autore (`server/web.py:492–502,915–930,954–958`). Non sono state chiamate. Il PDF del bundle può essere usato solo se lo stamp corrisponde alle versioni finali: se viene creata v3 anziché v2, il testo coincidente non basta a far coincidere il fingerprint.

**Nessun `--provision` generale è previsto per l’accessfix o per adottare questi sei ID.** La migrazione dei 89 altri record è una scelta distinta, da valutare sui dati effettivi.

## Evidenze e limiti

`source-pins.json` registra i sei sorgenti acquisiti dallo stage autorizzato, con SHA-256 e Git blob. I tool operatore ed `editor.py` provengono dal dossier di rilascio già verificato contro i blob 3e80. `observations.json` conserva il confronto Git, l’esclusione dei sei ID dalla migrazione e la prova limitata della dipendenza Python. Gli estratti di `server/web.py` sono conservati con l’hash del file intero.

Non è stata letta alcuna credenziale o configurazione privata, né aperto il database. Stato di schema, blob durevoli, bozze e storico restano **NOT_VERIFIED** fino al backup e alla relativa ispezione da parte di root. Le funzioni, le condizioni e le rotte descritte sono osservazioni del codice; non costituiscono una ricevuta di backup o di rilascio.
