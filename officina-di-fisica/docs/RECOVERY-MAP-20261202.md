# CRIC — inventario interprogetto e riuso, 2 dicembre 2026
[Indice](START-HERE-20261202.md) · [Lancio](LAUNCH-20261202.md) · [Radar](RESEARCH-RADAR-20261202.md). Ricognizione GitHub: 35 repository visibili dalla lista owner AndreaMarro; non equivale a verifica di tutti i branch o di tutte le chat. Le osservazioni sotto derivano dalla lettura dei README pubblici; non sono nuovi test.

| Repository e fonte | Capacità dichiarata / idea recuperabile | Disposizione proposta |
|---|---|---|
| [Ardesia Next](https://github.com/AndreaMarro/ardesia-next/blob/main/README.md), [AGENTS](https://github.com/AndreaMarro/ardesia-next/blob/main/AGENTS.md) | Creator dichiarativo (controlli, risultati, grafici, scene), versione/licenza/provenienza/import-export, MCP Core stdio, lavagna/dock, lavoro personale offline | Primo candidato da verificare, non importare Core, DB, auth o app. Leggere [ADR Creator](https://github.com/AndreaMarro/ardesia-next/blob/main/docs/adr/0015-open-creator-studio.md), [MCP](https://github.com/AndreaMarro/ardesia-next/blob/main/packages/mcp-core/README.md), [offline](https://github.com/AndreaMarro/ardesia-next/blob/main/docs/adr/0010-own-lessons-offline.md); provare portabilità con un caso Poiseuille e preservare identità/edizione. M3 e remoto non automaticamente accettati. Rispettare cursor claim; nessuna scrittura in Next in questo incremento. |
| [Ardesia monorepo](https://github.com/AndreaMarro/ardesia/blob/main/AGENTS.md) | mappa, contratti, modularità, gate, loop e protocollo memoria | Riutilizzare metodo e componenti isolabili; non confondere main con branch officina-di-fisica. Leggere stato generato, CANON-INDEX e mappe quando si lavora sul monorepo. |
| [ardesia-studio](https://github.com/AndreaMarro/ardesia-studio/blob/main/README.md) (archiviato) | Excalidraw, MathLive/MathJax→SVG, PDF.js, Meet esterno, salvataggio per stanza | Confrontare flusso leggero rispetto a nuova lavagna. Verificare codice/licenze e reale penna/PDF/stato, vecchio README non prova affidabilità attuale. |
| [whiteboard-studio-sim](https://github.com/AndreaMarro/whiteboard-studio-sim/blob/main/README.md) (archiviato) | unica IR per emettitore e interprete, netlist separata dalla geometria | Invariante utile a tutti gli artefatti: modello scientifico unica verità; UI proietta. Non importare simulatore Arduino per Fisica senza bisogno. |
| [lessonos](https://github.com/AndreaMarro/lessonos/blob/auto/main/README.md) (archiviato) | recupero graph-aware con ponti prerequisiti, gold set sintetico | Candidato per ricerca/prerequisiti e continuità tutor; replicare eval su Fisica, non trasferire metriche o creare secondo grafo/ledger. |
| [kirchhoff](https://github.com/AndreaMarro/kirchhoff/blob/main/README.md) | CircuitCheck: soluzioni, derivazione, precondizioni e lineage, separazione verità visuale; HTTP/MCP, DC/AC/Laplace a copertura diversa | Riuso concettuale per C4 e gold explanation; testare perimetro DC supportato. Non importare runtime intero né assumere copertura generale. |
| [numeria](https://github.com/AndreaMarro/numeria/blob/auto/main/README.md) | microcorso MATLAB/calcolo numerico, CodeLab, quiz mirati, memoria errori, fallback deterministico e runner opzionale | Riferimento estendibilità a microcorsi non Fisica, modelli di esercizio e fallback. Non aprire catalogo MATLAB al lancio. |
| [elab-tutor](https://github.com/AndreaMarro/elab-tutor/blob/main/README.md) | elettronica/Arduino, simulazioni, canvas e giochi, PWA | Idee di interazione e report; pubblico diverso. Next vieta eLab runtime: non violare il vincolo né trapiantare runtime. |
| [ardesia-tools](https://github.com/AndreaMarro/ardesia-tools/blob/main/README.md) | automazione, ricerca, monitoraggio, PR con gate | Riutilizzare concetti di quota, durata, persistenza e check; non toccare scheduler o credenziali, non riprodurre configurazioni operative. |

### Coda inventario (non ispezionata in profondità)
Visibili: ardesia-lavagna, ardesia-simulator, ardesia-knowledge (README su default branch non trovato); ardesia-vault, ardesia-wiki, elab-website, elab-galileo-nanobot, unlim-intelligente, elab-volumi, numerical-lab-journey, numeria-lab, FILTRO, DM418Reasoning, StressTest, claudeco, Apocalisse, sito, LASTversion, BrutalDesignClone-3, WebMirrorClone-12, cautious-giggle, sturdy-disco, symmetrical-octo-couscous, woooo, COVID-19, solid-octo-lamp. Per ciascuno identificare scopo, branch e file rilevanti, licenza, test, stato e disposizione. Non dedurre contenuti dal nome. JEV e Timestral non risultano nella lista restituita; potrebbero essere idee, progetti con nome diverso o non accessibili. Ricercare alias nelle conversazioni accessibili e nella documentazione senza inventare descrizioni. L'inventario non è un censimento di progetti in account non connessi.

## Ipotesi di riuso più importante: artefatti scientifici portabili
Esiste già un contratto circoscritto, [cric.resource-case/1](resource-cases.md). Salva risorsa/versione/impronta, modello/impronta, parametri, tempo e vista standard. Riapertura verifica accessi/versione; nessuna competenza per esplorazione. NON inventare un secondo schema prima di valutare questo contratto e quello Creator. Il riferimento concettuale a un artefatto più generale (modello, parametri, renderer, contenuto, evidenze, provenienza, accessi) è ipotesi, non implementazione o schema approvato.
- P0: mantenere strumenti web esistenti, link e raccolte, correggere continuità e qualità; docente può aprirli accanto alla propria lavagna.
- P1: prototipo isolato con lo stesso modello/caso in CRIC, una lavagna o widget esterno (possibile Creator); dimostrare riapertura di parametri e annotazioni consentite, no duplicazione solutore/ledger.
- R&D: Claude artifact desktop, MCP Apps, Gemini Canvas, client macOS/iPadOS nativo, PWA o wrapper. Confrontare sullo stesso compito, non per spettacolarità. Prima verifica di licenze, sandbox, dipendenze, schema, costi e compatibilità.
- Core: sola verità scientifica, identità/edizione/permessi e stato; provider e host sono adattatori, non autorità. Servizi deterministici funzionano senza modello. Non trasferire dati studente/credenziali a provider o artefatti. Non eseguire codice generato con privilegi del tutor.

### Compito tutor gold
Da una lavagna già aperta: cerca «Poiseuille» e apri il caso; varia r, torna al disegno libero, salva, condividi il riferimento, aprilo da un secondo contesto con accesso appropriato; controlla parametri, istante, vista, revoca, assenza note private. Ripeti con rete/provider indisponibile nel perimetro supportato. Misura azioni, tempo di apertura, latenza p50/p95 delle modifiche, stabilità e perdita del contesto, numero di interruzioni. Obiettivi proposti: accesso ad una risorsa preparata in ≤2 azioni dopo ricerca, manipolazione senza roundtrip LLM, ripresa esatta dello stato. Misurare la baseline prima di fissare soglie temporali. Confrontare web/link, Ardesia/Next, artefatto Claude, native/ibrido. In beta o senza account compatibile riportare BLOCKED, non inventare un'esecuzione.

### Identità
[Identità visiva esistente](identita-visiva.md): mascotte chiave inglese e matita, SVG, palette carta/inchiostro/viola/lilla/cedro, Work Sans/Baskervville, stile di tavole. Conservare e provare una grammatica visuale unica per disegni, strumenti, PDF, offerta, live; non partire da una dashboard generica. Esplorare acronimo CRIC (es. Comprendere, Ragionare, Imparare, Consolidare; solo ipotesi linguistica), nomi degli attrezzi con sottotitoli funzionali. Confrontare 3 proposte e applicarle a home/quesito/figura/offerta, valutare leggibilità, immediatezza, originalità, estendibilità e contrasto. Nessuna approvazione del naming qui.

## Integrazione ricognizione 2 dicembre — codice MCP e Creator
Lettura diretta di estratti indicizzati, non esecuzione. Riferimenti a commit immutabili:
- [Creator.tsx](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/apps/web/src/creator/Creator.tsx): export JSON validato da ExtensionDataSchema. [ADR 0017](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/docs/adr/0017-programmable-creator.md) e [test Creator](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/e2e/creator.spec.ts). Valutare mapping caso CRIC → oggetto Creator senza migrare DB/Core.
- [MCP Next README](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/packages/mcp-core/README.md) e [ADR0011](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/docs/adr/0011-mcp-core-stdio.md): adapter stdio usa API autorizzata; host ChatGPT/Claude/Gemini e HTTP/OAuth non collaudati in quell'incremento. [AGENTS](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/packages/mcp-core/AGENTS.md): scope, revoca, limiti, niente cache dopo perdita autorizzazione.
- [Kirchhoff MCP server](https://github.com/AndreaMarro/kirchhoff/blob/b35a8b5da0616f00a7764397bda0e6b95aca3c95/src/kirchhoff/api/mcp_server.py), [MCP app](https://github.com/AndreaMarro/kirchhoff/blob/b35a8b5da0616f00a7764397bda0e6b95aca3c95/web/src/mcp-app.ts), [build](https://github.com/AndreaMarro/kirchhoff/blob/b35a8b5da0616f00a7764397bda0e6b95aca3c95/web/vite.mcp.config.ts), [analisi riuso Ardesia](https://github.com/AndreaMarro/kirchhoff/blob/b35a8b5da0616f00a7764397bda0e6b95aca3c95/docs/inbox/kirchhoff_02_mcp_apps_valore_per_ardesia.md): esiste già distinzione tool canonico e UI host opzionale. Prima ipotesi da confrontare con Next per un adapter CRIC read-only, non trapiantare runtime. Verificare su fixture sintetica e host reale; nessuna compatibilità certificata da questa lettura.

### Esperimento comparativo minimo (P1/R&D, non blocca P0)
Stesso caso Poiseuille e stesso compito live: aprire, cambiare R a pressione fissata, osservare Q/velocità, annotare, salvare, riaprire/condividere e ritornare alla spiegazione. A: web CRIC esistente; B: wrapper/oggetto Creator; C: adapter MCP Apps ispirato a Kirchhoff; D: artefatto Claude desktop; E: eventuale spike nativo. Per ogni modalità misurare azioni, tempo apertura, latenza p50/p95, perdita di stato, esattezza numerica, permessi, funzionamento senza LLM e possibilità di export. Un solo modello scientifico e un solo ledger; non introdurre schema universale fino a prova di riuso. In assenza di ambiente o account dichiarare BLOCKED. Non modificare la candidata #366 per questi spike.

## Recupero mirato del 2 dicembre — penna e PDF, oltre i README

**Accesso e provenienza.** I GET pubblici senza credenziali a `api.github.com/repos/AndreaMarro/ardesia-studio` e `api.github.com/repos/AndreaMarro/ardesia-lavagna` hanno restituito HTTP 404. Non dimostrano inesistenza né permettono di confermare branch, codice o licenza: le relative righe dell'inventario restano una ricognizione precedente, non una verifica rinnovata. Come fonte alternativa già documentata è stato letto **Ardesia Next, `main` a `26e414777970d1eaddedc7069b78d4a9f6f738f2`**, confermato dal GET del branch; albero Git non troncato. Di seguito lettura di sorgenti e test, **nessuna esecuzione o nuova misura di fluidità**.

| Componente effettivo | Evidenza nel codice e nei test | Trasferibilità e limiti |
| --- | --- | --- |
| [Geometria della penna](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/apps/web/src/components/board-geometry.ts) | Coordinate mondo e zoom ancorato, pressione conservata nei campioni, tracciato SVG derivato, segmentazione dei gesti lunghi, gomma sui segmenti effettivi. Geometria originale a capsule; nessun import `perfect-freehand` nel file. [Unit test](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/apps/web/src/components/board-geometry.test.ts) per zoom, pressione, segmentazione e gomma; [test browser](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/e2e/spatial-board.spec.ts) per riapertura, eventi accorpati, touch/penna e perdita rete. | Buon candidato per un nucleo geometrico isolato: il file importa soltanto un tipo dei contratti. Il [consumer Board](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/apps/web/src/components/Board.tsx) ha invece UI Preact/compat, contratti e interfacce di recupero Remote Client; non trapiantarlo insieme allo stato dell'app. I test dichiarano PointerEvents sintetici, non latenza o palm rejection di una Pencil fisica. |
| [Apertura PDF](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/apps/web/src/materials/pdf-engine.ts) e [renderer](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/apps/web/src/materials/render.ts) | PDF.js legacy e worker locali, input in byte, XFA disabilitato; il task viene distrutto se il documento richiede password. Renderer caricato su richiesta, coda di decodifica, limiti di raster, annullamento e cleanup. [Test della coda](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/apps/web/src/materials/render-queue.test.ts) e [test browser materiali](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/e2e/materials.spec.ts) contengono asserzioni su limiti, originali, ancoraggio delle annotazioni, riapertura offline e import interrotto. | Il decoder può essere valutato separatamente dal caricamento degli asset. Servono worker, CMap, font/WASM same-origin e strumenti di build compatibili; il consumer usa tipi `MaterialData` e API browser. La persistenza/offline del sistema Next non viene trasferita importando il decoder. Non importare Core, auth, DB o `/api/m3`; non dichiarare supportati PDF protetti da password. |

**Licenze e dipendenze.** [Documentazione delle dipendenze](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/docs/dependencies.md) e [registro delle licenze](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/docs/sources/dependency-licenses.json) dichiarano codice nuovo `UNLICENSED`: la visibilità pubblica osservata non lo rende open source. Prima di copiare codice distinguere titolarità del componente, dipendenze e diritti dei materiali. Preact 11.2.0 usa compat per le API React; PDF.js 6.5.438 è Apache-2.0, con core-js 3.51.0 MIT e supporti/notices da preservare; la [licenza PDF.js distribuita](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/apps/web/public/licenses/pdfjs/LICENSE) è presente. Un helper di poche righe non elimina il costo del decoder, worker e asset.

**Prossimo esperimento P1, NOT_RUN:** in un prototipo isolato con PDF originale sintetico, affiancare il caso Poiseuille CRIC a una superficie di annotazione; scrivere, fare zoom, spostare la pagina e tornare ai controlli del caso. Misurare azioni, perdita del punto di lavoro e tempi sul dispositivo del tutor; verificare campioni/pressione e ancoraggio dopo riapertura della fixture, annullamento di un PDF in coda e originale byte-identico. Confrontare con la lavagna già usata dal tutor prima di introdurre un contenitore nuovo. Il caso conserva [contratto e autorità CRIC](resource-cases.md); eventuale persistenza di penna/PDF richiede un confine esplicito, non un'estensione implicita di `cric.resource-case/1` o un secondo archivio autorevole. Solo dopo questa prova decidere quali helper riusare; nessuna modifica al prodotto o approvazione di contenuti deriva dalla presente lettura.

## Materiali di conversazione recuperati il 2 dicembre

Sono stati resi leggibili i tre allegati forniti dall'utente e letti nei
passaggi pertinenti. Sono versioni del mandato, senza date o URL di chat:
non attestano la lettura di conversazioni degli ultimi tre giorni né
l'attribuzione di ogni frase all'utente. Il tentativo mirato con
`personal_context` ha restituito «Personal context is unavailable for this
conversation»: **nessuna chat storica recuperata**. I testi completi non
vengono ricopiati nel repository; le impronte permettono di riconoscere le
fonti fornite alla sessione.

| Allegato | Byte | SHA-256 |
| --- | --- | --- |
| `Testo incollato(3).txt` | 12.834 | `2e0a06df1050b818414a93c6687175582f7d995c0e4f8cfa3f3374e20e1f3efa` |
| `Testo incollato(4).txt` | 57.443 | `39f45736b9b8d09955c8962cf956cf65547c2a5c12a8200e8cd9e952e8f8577f` |
| `Testo incollato(5).txt` | 84.619 | `d8daab38fb0ad297c011b0d0e7113a6807a5ca499f067abb5c3a70048b41ae02` |

Il testo più esteso, §12.2–12.3, suggerisce una vista privata del docente e
una vista pulita per lo studente, e la possibilità di Ardesia come ambiente
professionale autonomo collegato a CRIC. Il §12 descrive valore quotidiano
del tutor anche fuori dai microcorsi; il §12.8 richiede di confrontare cambio
improvviso di argomento, ripresa del contesto e provider indisponibile. Sono
precisazioni utili al confronto live già proposto: non cambiano la centralità
commerciale del lancio né aggiungono automaticamente nuove funzioni al P0.
Il §18 conferma la separazione fra generazione, verifica, orchestrazione e
pubblicazione; non conferisce un'approvazione dei materiali.

**JEV e Timestral restano non identificati:** compaiono in elenchi di progetti
e nomi di documenti suggeriti, senza definizione, URL o alias. Il §17 del file
(5) associa Millman a idee per strumenti circuitali e Andrea OS all'automazione
del lavoro del tutor; sono descrizioni del materiale fornito, non identità
di repository verificate. Il prossimo recupero deve cercare un riferimento
concreto prima di proporre adozioni o attribuire capacità a questi nomi.

## Recupero del raccordo documentale, 2 dicembre

Questo addendum riprende la ricognizione già registrata nel ramo documentale
[7f816f0](https://github.com/AndreaMarro/ardesia/blob/7f816f01176d511f75e3c788e712177534661c62/officina-di-fisica/docs/RECOVERY-MAP-20261202.md).
Era successiva alla candidata poi integrata con #366: viene riallineata qui
per evitare che le opportunità restino soltanto nel vecchio punto di ingresso.
Non è una nuova esecuzione dei test o un porting. I riferimenti pubblici 404
precedenti restano lo storico di quel canale, non la conclusione aggiornata.

### Recupero autenticato del 2 dicembre 2026 — formule per le lezioni live

Una seconda verifica, tramite il connettore GitHub autenticato, ha consentito di leggere `AndreaMarro/ardesia-studio` e `AndreaMarro/ardesia-lavagna`. Entrambi risultano privati e archiviati. I precedenti GET pubblici 404 documentano il limite di quel canale, non l'assenza dei repository.

Revisioni osservate:

- **Studio:** `main` → `839e009b5fd8a52f9b89afe6eaad814bbaa677ec`; [README letto](https://github.com/AndreaMarro/ardesia-studio/blob/839e009b5fd8a52f9b89afe6eaad814bbaa677ec/README.md).
- **Lavagna:** `main` → `82b5d5df5c4a51237816a96d2ffc4bb1ac26792a`; `README.md` restituisce 404 anche con accesso autenticato. Nessuna ulteriore ricognizione: questo esito non dimostra l'assenza di componenti recuperabili.

**Candidato concreto:** il [compositore di formule di Studio](https://github.com/AndreaMarro/ardesia-studio/blob/839e009b5fd8a52f9b89afe6eaad814bbaa677ec/src/MathComposer.tsx) usa MathLive e consegna il LaTeX mediante callback; un [helper dedicato](https://github.com/AndreaMarro/ardesia-studio/blob/839e009b5fd8a52f9b89afe6eaad814bbaa677ec/src/latexToImage.ts) lo converte in SVG con MathJax. Sono candidati a un adattamento circoscritto per i tutor, attraverso il formato LaTeX e l'API della lavagna esistente. Non serve trasferire autenticazione, database o stato di stanza del progetto precedente. Il collegamento effettivo alla lavagna attuale resta da realizzare e verificare.

**Evidenza e limiti:** letti i [cinque test del compositore](https://github.com/AndreaMarro/ardesia-studio/blob/839e009b5fd8a52f9b89afe6eaad814bbaa677ec/src/__tests__/MathComposer.test.tsx), che simulano MathLive e controllano soprattutto struttura e interazioni elementari. Nessun test eseguito; rendering reale, inserimento sul canvas e continuità senza rete non sono verificati. Il codice dipende da CDN per renderer/font e non espone un recupero completo dopo errori di caricamento. Nel tree completo e nel manifest di Studio non è stata individuata una licenza del repository; le licenze delle dipendenze non la sostituiscono. I permalink privati richiedono accesso autorizzato; qui non sono riprodotti sorgenti.

**Prossimo esperimento, non eseguito:** collegare il compositore all'API di lavagna già presente, usando una formula del campione di Fisica. Verificare composizione, inserimento unico, spostamento, ridimensionamento, esportazione e riapertura; ripetere con rete indisponibile e callback fallita. Misurare passaggi e tempo del tutor, mantenendo un'unica autorità per contenuti e stato. Verificare le licenze e la disponibilità locale di renderer/font prima del porting. L'esperimento resta isolato dai P0 del lancio.

Questa è un'opportunità di recupero documentata, non una funzionalità CRIC implementata o validata. La lettura dei due file principali e dei metadati è stata ripetuta anche dal coordinatore; i test e la ricerca di licenza sono una ricognizione indipendente in sola lettura.
