# Corpus consultabile nella candidata del 7 dicembre 2026

Questa consegna recupera i materiali editoriali del ramo avanzato nell'ambiente
di revisione richiesto da Andrea. Conserva i record e le ricevute pregresse;
non registra una nuova accettazione scientifica e non pubblica alcuna edizione.

## Fonti e composizione

- Base applicativa R1.1: [`8bee65dd82c0e6921ccaf4a10f791f04967d4e25`](https://github.com/AndreaMarro/ardesia/commit/8bee65dd82c0e6921ccaf4a10f791f04967d4e25), discendente di `77ce411db3b95afd45cb2a3ebe51588cbdded07c`.
- Fonte editoriale avanzata: [`4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa`](https://github.com/AndreaMarro/ardesia/commit/4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa).
- `inputs.json` identifica 1838 file con SHA-256, Git blob SHA e collocazione.
  I 615 file differenti sono preservati sotto `sources/`; i 1223 identici sono
  letti dal canone e verificati prima di ogni riproduzione. Nessuna riscrittura
  dei pacchetti o rigenerazione dei loro contenuti.
- `base-registry.json` è la copia esatta del registro della base. Il registro
  avanzato resta uno snapshot sotto `sources/editorial/batches/registry.json`:
  non sostituisce `editorial/batches/registry.json`.
- I 18 file `content/` e le 85 figure originali usate dall'export sono identici
  nelle due revisioni. Non è stato trapiantato un runtime divergente.

| Insieme | Base | Fonte avanzata | Recupero |
| --- | ---: | ---: | ---: |
| Quesiti nei batch di fonte | 3312 | 4606 | 1294 |
| ID di attività nel registro di revisione | 246 | 302 | 56 |
| Pratica supplementare C6, fuori dal conto di fonte | 0 | 5 | 5 |

I 97 batch di quesiti aggiunti non modificano le specifiche dei 206 batch già
presenti. Le attività aggiungono 17 batch; sei specifiche storiche cambiano il
verifier nel ramo avanzato. Queste variazioni sono conservate nello snapshot,
senza sostituire i verifier e i gate della base.

I 56 ID aggiunti alle revisioni di attività non sono 56 simulazioni inventate:
il catalogo riprende la scheda originale o la revisione esplicitamente registrata.
I sei record di corso in `content/catalog.json` non hanno campi `kind` e `course`;
solo l'involucro del catalogo li classifica, preservando il record originale.

## Percorso consultabile

La pagina è `preview/corpus/index.html`, montata dalla candidata a
`/corpus-revisione/`. Il collegamento diretto alla pratica supplementare è
`/corpus-revisione/?course=C6&origin=SUPPLEMENTAL`; sono raggiungibili
`C6-TR02`, `C6-TR03`, `C6-TR04`, `C6-TR05`, `C6-TR06`.

L'indice contiene 4913 identità: 4606 quesiti di fonte, 5 supplementi e 302
schede di attività. Sei file di corso contengono i record esatti, lo stato DRAFT,
la provenienza puntuale e le ricevute storiche. Le 413 figure sono conservate
con hash verificato; le formule sono renderizzate con il KaTeX già incluso
nell'applicazione. La ricerca filtra corso, tipo e provenienza della bozza.

Gli svolgimenti si aprono esplicitamente. Le schede degli esperimenti sono
consultabili; questa pagina non esegue il loro motore e lo dichiara. I 93 quesiti
d'esame C6 restano contrassegnati: leggere una soluzione in revisione elimina
la prima esposizione di quel quesito. L'export deve rimanere nel perimetro di
revisione protetto. L'accesso della candidata è gestito dall'applicazione e dal
deploy, non da questo catalogo statico.

Nessun database o ledger aggiuntivo, nessuna sessione alternativa, voto,
tentativo o azione editoriale viene creato dalla pagina. `editorial/` rimane
materiale di repository: il mount serve solo l'export `preview/corpus/`.

## Prove riprodotte

`export-verification.json` verifica tutti i file di fonte, l'uguaglianza integrale
dei 4913 record esportati, gli ID unici, l'inventario atteso, i percorsi confinati
e gli hash delle 413 figure. Tutti gli SVG importati dai pacchetti attraversano
anche `server.editor.asset_bytes`, senza cambiare quel validatore.

`candidate-import.json` riusa il codice `COHORT_CODE` del verificatore di
integrazione esistente e l'importer Core originale, in SQLite temporanea:

- 330 pacchetti; 4660 record salvati come DRAFT: 4606 quesiti di fonte, 5
  supplementi e 49 revisioni di attività.
- Secondo import: zero salvataggi e 4660 record invariati.
- 991 record pubblicati, prima e dopo, con SHA-256
  `99c8d805004c82ba63a19f7ad8c0825666ca813d4f15471b8df4db5657b7c9ee`.
- Preservate 991 versioni storiche, 655 live head e 181 ingressi degli esperimenti.
- Tentativi prima/dopo: 0/0. Nuove pubblicazioni: 0.
- Il controllo applica a tutti i quesiti i controlli esistenti di riferimenti,
  valutazione della risposta prevista e distinzione tra ripetizione, aiuto,
  trasferimento immediato e differito. Sono fixture sintetiche, non risultati
  di apprendimento di una persona.
- Ripetuto sul runtime della candidata principale, con fingerprint stabile
  `1a3502eb7459884e9278fd10c11211d5dfae3fa89c4fe489e4c3d116c72a8bba`.

`browser-verification.json` deriva da Chromium reale 153.0.8010.0: 20 casi,
tutti i cinque supplementi a 1440, 768 e 320 CSS px, svolgimenti e figure aperti,
deep link a quesito preesistente, recuperato, d'esame, attività e corso,
ricerca senza risultati e filtro delle 1350 registrazioni recuperate.
Nessun overflow del documento nei casi controllati, nessun errore JavaScript
o HTTP. Tutte le 13999 formule distinte dell'intero export sono state elaborate
dal KaTeX installato senza errori. La pagina C6 espansa controllata con axe non
ha violazioni automatiche: questo non è un audit completo di accessibilità.
320 CSS px è una finestra del browser, non una prova su un telefono fisico.

## Riproduzione

Da `officina-di-fisica/`, con le dipendenze del progetto installate:

```bash
python3 editorial/corpus/revision-20261207/replay.py build
python3 editorial/corpus/revision-20261207/replay.py verify
python3 editorial/corpus/revision-20261207/replay.py import
node editorial/corpus/revision-20261207/browser-check.mjs
```

`--runtime-app /percorso/assoluto/officina-di-fisica` consente di ripetere
l'import sul candidato finale, lasciando SQLite temporanea. `ASTRA_CHROME`
può indicare l'eseguibile Chromium disponibile nell'ambiente. Il test browser
usa un server locale confinato ai file del catalogo e al vendor KaTeX; la
protezione del deploy finale richiede la verifica del consumer integrato.

## Limiti mantenuti aperti

- **Approvazione scientifica della candidata: NOT_RUN. Approvazione umana:
  NOT_RUN.** Una verifica di byte, rendering e compatibilità di import non
  risolve nuovamente tutti i problemi fisici né approva le risposte.
- Le ricevute pregresse mantengono gli hash e la loro epoca. Non sono state
  riscritte con il fingerprint corrente per ottenere un gate verde. Le revoche
  di accettazione restano visibili nel catalogo; il recupero non le chiude.
- `inputs.json` registra anche i 75 nomi convenzionali `*-browser.json`
  assenti dalla fonte avanzata selezionata. Non sono state fabricate ricevute
  per riempire questi percorsi, né sostituite eventuali prove raccolte altrove.
- Il run storico di riconciliazione [`47434119259`](https://github.com/AndreaMarro/ardesia/actions/runs/47434119259)
  su `bd36dc0128874b0bd3a332f7565e4c87b70d831d` terminò con 17 failure e 28
  errori su 1806 test; i passi successivi furono saltati. I gate storici non
  vengono dichiarati risolti da questa consegna.
- Il catalogo è una vista di revisione delle fonti. Il registro canonico,
  contenuti pubblicati, Core, policy, modelli scientifici, CI esistenti e
  certificati restano invariati. La revisione e l'accettazione dei batch nel
  canone richiedono i rispettivi gate originali.
