# Schema e comandi della memoria CRIC

[Ingresso](README.md) · [Protocollo](AGENT-PROTOCOL.md). Schema 1, introdotto il 5 dicembre 2026. Le modifiche allo schema richiedono migrazione dei record e aggiornamento di CLI, viewer e test nello stesso incremento.

## Record

- Config: `docs/cric-memory/meta.json`: `{ "schema_version": 1, "project": "CRIC", "as_of": "2026-12-05", "entry_id": "PROJECT-CRIC" }`.
- Input: `docs/cric-memory/records/*.json`, ogni file contiene  `nodes` e `edges`, entrambi array.
- Nodo: `id`, `type`, `title`, `summary`, `work_status`, `evidence_status`, `acceptance_status`, `sources` obbligatori.
- Tipi nodo: `project`, `principle`, `decision`, `work`, `claim`, `artifact`, `evidence`, `question`, `session`, `milestone`, `branch`.
- `work_status`: `active`, `proposed`, `in_progress`, `blocked`, `implemented`, `integrated`, `completed`, `superseded`, `historical`, `unknown`, `not_applicable`.
- `evidence_status`: `unverified`, `claimed`, `observed`, `verified`, `disputed`, `not_applicable`.
- `acceptance_status`: `not_applicable`, `not_requested`, `pending`, `accepted`, `rejected`, `unknown`.
- Ogni nodo ha almeno una fonte. Fonte: esattamente uno fra `path` (relativo alla root del repository, senza traversal) e `url` (HTTP/HTTPS), con eventuali `label`, `revision`, `observed_at`, `method`. Fonti locali devono esistere; i frammenti Markdown sono controllati. `validate` non compie richieste di rete.
- Per `evidence_status: verified` sono obbligatori `scope` non vuoto e `observed_at` ISO 8601 (data o istante con timezone). Una nota che riporta un risultato altrui non è sufficiente: usare `claimed`/`unverified`, salvo verifica diretta esplicitamente delimitata nello scope.
- Opzionali nodo: `scope` (oggetto), `observed_at`, `recorded_at`, `valid_from`, `valid_to`, `tags` (array di stringhe).
- Arco: `id`, `from`, `to`, `type` obbligatori, `reason` facoltativo. Tipi: `implements`, `motivated_by`, `documents`, `supported_by`, `verified_by`, `depends_on`, `blocked_by`, `part_of`, `supersedes`, `contradicts`, `located_at`, `related_to`. Quest'ultimo indica un collegamento concettuale senza implicare causalità, prova o dipendenza.
- `supersedes`: diretto dal nuovo al precedente. Vietati self-loop e cicli per questa relazione. Gli altri cicli non sono in sé un errore.
- ID unici globalmente fra nodi e fra archi; riferimenti a nodi esistenti; ogni nodo raggiungibile da `entry_id` considerando gli archi in entrambi i versi.

## Build e viewer

- Il grafo generato `docs/cric-memory/graph.json` ha `{schema_version, project, as_of, entry_id, nodes, edges, manifest}`; nodi e archi sono ordinati per ID.
- `manifest`: `{generator, source_hash, counts:{nodes,edges,sources,record_files}, inputs:[{path,sha256}]}`. Input: meta, record, script e template se presente. Nessun timestamp di esecuzione volatile.
- Il template del viewer deve essere `docs/cric-memory/viewer.template.html` e contenere esattamente una volta `__CRIC_GRAPH_JSON__`, dentro `<script id="cric-graph-data" type="application/json">__CRIC_GRAPH_JSON__</script>` (o contesto JSON equivalente).
- La build sostituisce il token con JSON valido, escapando `<`, `>`, `&`, U+2028 e U+2029. Il viewer deve leggere `.textContent` e usare `JSON.parse`; i dati non sono HTML attendibile.
- Generati: `graph.json`, `INDEX.md` con indice e backlink e, se presente il template, `index.html`.
- Il manifest può essere mostrato nel viewer. I `source.path` sono relativi alla root del repository, non alla cartella del viewer.

## CLI

- `python3 bin/cric_memory.py validate`
- `python3 bin/cric_memory.py build`
- `python3 bin/cric_memory.py check --generated` (verifica schema e parità dei generati, senza scritture)
- `python3 bin/cric_memory.py query "testo" --limit 10 --json`
- `python3 bin/cric_memory.py show ID [--json]`
- `python3 bin/cric_memory.py neighbors ID --depth 1 [--json]` (profondità 1 oppure 2)
- `python3 bin/cric_memory.py path ID ID [--json]` (BFS, entrambe le direzioni, restituisce direzione reale degli archi)
- `python3 bin/cric_memory.py context "testo" --limit 10 [--json]` (limite totale dei nodi, massimo 100)
- Opzione globale `--root PATH` per fixture o clone alternativo; gli esempi normali usano la root dedotta dalla posizione dello script.
- Query/contesto usano record, non una cache potenzialmente vecchia. Ordinamento stabile; la ricerca è testuale, senza AI/embedding/rete.
- Exit code 0 successo; 1 errori di validazione/generati mancanti o vecchi/ID non trovato/percorso assente; 2 sintassi argparse non valida.

## Limiti espliciti

Il validatore controlla struttura, riferimenti e fonti locali, non la verità scientifica, la qualità didattica, il contenuto remoto o l'approvazione umana effettiva. `verified` deve quindi essere assegnato dall'autore sulla base di una prova dichiarata, non inferito dalla CLI.
