# P1 tutor — MathLive locale → LaTeX → KaTeX nativo CRIC

**Esito: `OBSERVED`, nel solo prototipo isolato.** La formula di Poiseuille viene composta con MathLive, restituita come LaTeX e renderizzata dalle funzioni `blocks()` e `typeset()` di CRIC, copiate byte per byte dal commit indicato sotto. Il compositore conserva l’input quando il renderer manca o la callback rifiuta il valore; dopo il recupero, la stessa revisione viene accettata una sola volta nella memoria della pagina.

La prova non integra una lavagna. Il ricevitore è una callback sintetica esplicitamente etichettata; non scrive contenuti, edizioni, ordini o progressi CRIC. Non sono stati copiati sorgenti privati Studio né modificati runtime, lock, branch o PR. Il prototipo è codice nuovo, limitato alle API pubbliche della libreria e all’uso del renderer CRIC esistente.

## Identità dell’esperimento

| Elemento | Versione/provenienza |
| --- | --- |
| Decisione precedente | Dossier `launch-followthrough-20261202/reuse-provenance`, sezione **Un solo esperimento minimo proposto**; letta anche la RECOVERY-MAP corrente |
| MathLive | `0.110.0`, stessa versione individuata nel donor, ottenuta dal pacchetto pubblico npm; non presentata come ultima versione disponibile |
| Integrità del pacchetto | `sha512-UOpJsQ6h1eeN0xZULGTl1MwUB/lZLCDuzKeHvKEh7Zra8U/rtgDNrssj5PZdJtBTIV48AfEhtv6rv47AeMOxJA==` |
| Renderer CRIC | Commit `3c31fe930efe7ab6cc62a15d8894df9735bdc234`, `static/js/ui.js`, import transitivi e asset locali identificati in [asset-provenance.json](asset-provenance.json) |
| KaTeX osservato | `0.16.47`; JavaScript, CSS e asset recuperati da quello stesso commit |
| Ambiente browser | Chromium `158.0.8127.0`; versione Playwright nel [report](report.json) |
| Dipendenze runtime esterne | Nessuna richiesta osservata; Compute Engine e suoni disabilitati |
| Stato persistente | Nessuno: registro del ricevitore soltanto in memoria; localStorage e sessionStorage vuoti nel controllo finale |

Il report identifica esattamente il driver e il manifest degli asset eseguiti. Le 66 sorgenti native recuperate e i 90 file serviti hanno impronte individuali; queste ultime sono verificate ancora dopo il run. Non si attribuiscono a questo spike CI o risultati di altri commit.

## Percorso realmente provato

1. Un nuovo contesto browser apre la pagina da un server locale. Le richieste verso origini esterne sono bloccate **prima della navigazione**; nessuna risposta viene sostituita con dati simulati.
2. Il driver inserisce nella textarea modificabile `Q=\frac{\pi r^4}{8\eta L}\Delta p`. La textarea alimenta il componente MathLive tramite l’API pubblica; il valore esportato dal componente coincide byte per byte con l’input di questa formula.
3. La fixture parte con `without-katex=1`: il renderer non è caricato. Il tentativo di consegna restituisce un errore esplicito, lascia intatti testo e formula e produce zero ricezioni.
4. Il comando **Carica renderer locale** carica realmente CSS e script KaTeX dal server locale. Il guasto controllato della callback rifiuta il valore **prima di qualsiasi accettazione**. L’anteprima nativa è presente; la formula resta identica e il ricevitore resta vuoto.
5. Rimosso il guasto, la consegna riesce. Ripetendo il comando senza modificare la revisione, il registro mantiene una sola ricezione.
6. Dopo il caricamento di libreria, renderer e font, Playwright imposta la rete offline e `navigator.onLine` diventa falso. Il driver dà **focus esplicito** al componente MathLive, invia `Control+End` e digita `+0`; attende un vero evento `input`. La modifica è sintetica per provare l’editing, non una nuova derivazione scientifica.
7. La nuova revisione passa al renderer e alla callback anche senza rete. Una seconda azione identica non aggiunge una terza ricezione: ci sono due valori accettati, uno per ciascuna revisione distinta.

Il report conserva azioni e stati intermedi. Il focus esplicito fa parte del copione: questa prova **non certifica** che un singolo tap su un dispositivo touch sia sufficiente, né valuta tastiera virtuale, uso dello stilo o scorrevolezza per un tutor reale.

## Risultati tecnici

- **29 richieste, tutte locali**, tutte con risposta 200; zero richieste verso origini esterne e zero richieste dopo il passaggio offline.
- **20 font MathLive richiesti localmente**, senza font in stato di errore nella verifica. L’inventario conserva anche i font nativi CRIC disponibili, senza considerarli tutti esercitati.
- Zero errori JavaScript, console o richieste fallite nel run finale.
- A **980 e 390 CSS px**, una formula KaTeX effettiva, zero `.katex-error`, zero overflow orizzontale di pagina o della formula.
- L’annotazione LaTeX prodotta dal renderer è confrontata con il valore MathLive passato alla callback; non viene considerata sufficiente la sola assenza di eccezioni.
- Testo e valore del compositore conservati dopo entrambi i guasti controllati; due ricezioni finali per due revisioni diverse, nessun duplicato quando si ripete la stessa revisione in memoria.

Sono stati visionati gli screenshot desktop e mobile del recupero e quello della modifica offline: glifi, frazione e potenza risultano visibili nel compositore e nell’anteprima. Questa è un’osservazione tecnica circoscritta alla formula usata, non un audit di accessibilità o compatibilità LaTeX generale.

### Il renderer esistente richiede un controllo dell’esito

`typeset()` ritorna senza eccezione se KaTeX manca e imposta `throwOnError:false`, oltre a `trust:false`. Lo spike conserva il file originale e controlla prima la disponibilità del renderer, poi la presenza di una resa valida e l’assenza di `.katex-error`. Il guard aggiunto appartiene al prototipo; non è una modifica già adottata in CRIC. È stato provocato il caso **renderer assente**; non è stata svolta una campagna di formule sintatticamente non supportate.

### Font: comportamento osservato, senza duplicare download per costruire un PASS

Nel primo tentativo il CSS KaTeX veniva caricato prima del compositore: MathLive utilizzava i font locali già definiti, facendo fallire l’asserzione del driver che si aspettava una richiesta al proprio percorso. Nel secondo tentativo l’ordine era inverso: venivano caricati i font MathLive e non era necessaria una richiesta aggiuntiva ai font CRIC per questa formula. La prova finale verifica il caricamento MathLive locale, l’esito visivo e tutte le richieste effettive.

[font-comparison.json](font-comparison.json) mostra che i **20 file WOFF2 corrispondenti sono byte-identici** fra i due insiemi fissati: non è una deduzione dai soli nomi. Questa corrispondenza è coerente con il riuso osservato; non dimostra l’equivalenza di altre versioni, font o formule.

## Confini del risultato

| Aspetto | Stato |
| --- | --- |
| Prima apertura da server locale con richieste esterne bloccate | Osservata |
| Editing e consegna dopo perdita di rete, a risorse già caricate | Osservati |
| Prima apertura completamente offline, PWA, service worker | **NOT_RUN** |
| Font mancanti o CSS KaTeX non disponibile | **NOT_RUN**; sono stati usati asset presenti |
| Callback rifiutata prima dell’accettazione | Osservata, guasto controllato della fixture |
| Callback fallita dopo un effetto già eseguito, conferma perduta o retry dopo reload | **NOT_RUN**; serve un contratto del consumer reale |
| Deduplicazione | Solo stessa revisione, stessa memoria della pagina; non è una garanzia distribuita |
| Canvas, spostamento, ridimensionamento, SVG, export, salvataggio/riapertura | **NOT_RUN**, nessuna integrazione simulata |
| App CRIC composta, autenticazione, accessi o pubblicazione | Non coinvolti; soltanto renderer nativo importato |
| Valutazione scientifica, pedagogica o approvazione umana del contenuto | **NOT_RUN** |
| Benchmark di prestazioni o valutazione tutor | **NOT_RUN**; nessun tempo del run presentato come latenza utente |

Non viene proposto un nuovo archivio di stato: il registro visibile serve soltanto a osservare la callback di prova e scompare al reload. La futura integrazione dovrà restituire un esito del consumer reale; questa ricevuta non autorizza il porting né introduce una dipendenza del lancio.

## Artefatti, tentativi e fonti

- [Report del run finale](report.json), [driver eseguito](driver.mjs), [manifest](manifest.json).
- Prototipo: [HTML](index.html), [modulo](spike.mjs), [stile](style.css).
- [Preparazione riproducibile](prepare.py), [metadati npm originali](npm-pack.json), [impronte degli asset](asset-provenance.json).
- [Renderer mancante](renderer-missing.png), [callback rifiutata](callback-rejected.png), [recupero desktop](recovered-980.png), [recupero a 390 px](recovered-390.png), [modifica offline](offline-edited-390.png).
- [Fonti, versioni e limiti](sources.json), [licenza MathLive](licenses/MathLive-LICENSE.txt), [licenza KaTeX](licenses/KaTeX-LICENSE), [ricevuta di pulizia](cleanup.json).

`attempts/01-font-source-assumption` e `02-shared-font-faces` conservano le aspettative errate del driver sulle richieste dei font. `03-mathlive-input-not-observed` conserva il tentativo nel quale l’evento di editing non era ancora stato osservato con quel copione; l’aggiunta di focus esplicito e attesa dell’evento non dimostra da sola la causa del primo esito. `04-observed-before-replay-parameters` conserva il primo run riuscito, prima di rendere espliciti i parametri delle dipendenze del driver. Il run finale è nuovo e identifica il proprio script esatto. Non sono stati sovrascritti gli errori.

Fonti primarie consultate il 2 dicembre 2026: [integrazione MathLive](https://mathlive.io/mathfield/guides/integration/), [lettura/scrittura ed eventi](https://mathlive.io/mathfield/guides/interacting/), [API](https://mathlive.io/mathfield/api/), pacchetto npm fissato e [renderer CRIC](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/ui.js). Le guide correnti descrivono le API; i byte eseguiti sono quelli delle versioni identificate. Le licenze copiate sono quelle effettivamente presenti nel pacchetto pubblico e nel commit, non una certificazione legale dell’intero futuro prodotto.

## Riprodurre in una nuova copia

Non rieseguire sopra questi rapporti. Copiare il dossier in una directory nuova. Servono Python 3 con estrazione tar `filter='data'`, Node, npm, un checkout Git che contenga il commit CRIC fissato, Playwright e un eseguibile Chromium compatibile.

```bash
python3 prepare.py /percorso/assoluto/al/checkout/ardesia
ASTRA_PLAYWRIGHT_PACKAGE=/percorso/assoluto/al/package-con-playwright/package.json \
ASTRA_CHROME=/percorso/assoluto/a/chromium \
node driver.mjs
```

Il primo comando scarica **solo il pacchetto npm pubblico fissato**, con `--ignore-scripts`, cache nella sottodirectory `.runtime` e verifica SHA-512 del tarball; legge i file CRIC con `git show` e non cambia il checkout. Non effettua `npm install` nel prodotto e non modifica il suo lock. Le dipendenze del runner sono parametri espliciti, non riferimenti obbligatori al vecchio percorso scratch. Le versioni del runner effettivamente usate sono nel report.

La cartella `.runtime` contiene soltanto asset, tarball, cache e sito temporaneo. È esclusa dal manifest degli artefatti ed è stata rimossa dopo la prova, dopo averne registrato le impronte. La riproduzione la ricrea; non occorre conservare un intero vendor tree o un browser nel repository. La preparazione richiede rete per il download iniziale: non viene presentata come installazione offline.
