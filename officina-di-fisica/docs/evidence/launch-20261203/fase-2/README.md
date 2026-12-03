# Ricerca e decisioni della fase 2

La fase 2 ha scelto come organizzare la spiegazione, il lavoro del tutor e la prima offerta. Le decisioni, i confronti e i criteri P0–P2 sono nel [radar](../../../RESEARCH-RADAR-20261202.md). Le sei proposte e il costo in ore si trovano in [LAUNCH](../../../LAUNCH-20261202.md); fonti, licenze e limiti del recupero nell’[inventario interprogetto](../../../RECOVERY-MAP-20261202.md). La [matrice e l’incarico F3](../../../HANDOFF-ASTRA-CLAUDE.md) distinguono i risultati di ricerca dal lavoro ancora da realizzare. [Traccia di coordinamento](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7381055403) · [Lezione e prove F1](../fase-1/README.md)

| Cosa esaminare | Evidenza prodotta e perimetro |
|---|---|
| Concorrenza e sostenibilità | [Prova di un simulatore esterno](mercato/prova-campione.json), [scenari di occupazione](mercato/scenari.json) e [due ordini sulla stessa variante](mercato/prova-replica.json). La ripetizione del medesimo ordine dà 200, cambiare data su una combinata già confermata dà 409 e preserva ricevuta e diritto. Gli importi del modello sono ipotetici. |
| Didattica e contenitori | [Ricerca scientifica](didattica/ricevuta-ricerca.json), [513 famiglie e copertura](didattica/ricevuta-famiglie.json), [12 percorsi più 7 controprove](didattica/ricevuta-lettore.json), [controlli PhET azionati](didattica/ricevuta-phet.json). Le varianti B e C sono prototipi isolati sul consumer reale. Una scorciatoia all’ultima lettura può portare al materiale diverso da quello assegnato. |
| Tutor e identità | [Tre direzioni da aprire offline](tutor/materiali/confronto-offline.zip), [percorso ripetuto sul canone](tutor/materiali/esiti/ricevuta-canone.json), [nove schermate e tre dispense del confronto](tutor/materiali/esiti/ricevuta-confronto.json), [12 figure misurate](tutor/materiali/esiti/ricevuta-geometria.json) e [ordine di tastiera](tutor/materiali/esiti/ricevuta-ordine.json). Le immagini dei prototipi sono etichettate come tali. Il dossier F1 conserva le schermate dell’app. La [controprova sui vettori](tutor/materiali/esiti/ricevuta-normalizzazione.json) confronta 2.584.536 pixel a due larghezze e l’[archivio offline](tutor/materiali/esiti/ricevuta-pacchetto.json) contiene gli stessi 22 file della sorgente normalizzata. |
| Annotazione e portabilità | [Mac con tipografia originale](tutor/materiali/esiti/pdfkit-tipografia-cric.json), [controllo tipografico](tutor/materiali/esiti/pdfkit-tipografia-statica.json), [PencilKit sintetico](tutor/materiali/esiti/ricevuta-pencilkit.json). La penna su dispositivo fisico e una lezione umana rimangono prove da svolgere. |
| Patrimonio e AI | [Inventario di 21 repository approfonditi](patrimonio/inventario.json), [tre derivazioni Millman](patrimonio/millman.json), [36 risposte del modello locale](tecnologia/benchmark-finale.json), [MCP → lettore autorizzato](tecnologia/mcp-c2.json). Prezzi e capacità cloud sono verifiche documentali. |

Il [riscontro puntuale di 138 riferimenti](patrimonio/fonti-ricerca.json) conserva i 127 riscontri HTTP/Git immediati e i canali alternativi per gli altri undici. Un HTTP 202 o 403 non documenta la lettura del testo integrale. I limiti dei singoli studi e delle testimonianze sono indicati nel radar.

Le [ricevute integrali sul canone e le quattro catture originali](review/ripetizione-canone.zip) sono conservate insieme. Le impronte sono ricontrollate dal verificatore del dossier.

Il canone alla chiusura della ricerca è [`62d2c037`](https://github.com/AndreaMarro/ardesia/commit/62d2c03791b9bfa782383f2d3f9b5d421749b690). La [#377](https://github.com/AndreaMarro/ardesia/pull/377) aggiunge sei righe in AGENTS e nei test del diario e dei casi. Il runtime conserva gli stessi byte della base scientifica. Il tree è identico alla head provata della PR. Sul merge effettivo sono stati ripetuti i 15 passi C2, la lettura MCP e le 12 condizioni del lettore con sette controprove. La memoria F1 integrata è [`249dfe7e`](https://github.com/AndreaMarro/ardesia/commit/249dfe7ee0a10320ff1c10ddb0c98e4a554902de). [Ricevuta sul merge](review/canone-integrato.json)

## Revisione indipendente e rettifiche

Astra ha integrato i contributi e controllato le rettifiche. Le verifiche effettuate da agenti separati sono review tecniche. La deliberazione editoriale e commerciale rimane ad Andrea.

| Chi ha controverificato | Dato che ha cambiato l’integrazione |
|---|---|
| Revisione didattica del confronto numerico | Il cursore comprende il bordo 1.000, la risposta anche ben formata può essere falsa e togliere le sole recinzioni Markdown cambia il conteggio. Dopo revisione sono stati eseguiti 9×4 casi con metrica stretta e tollerante separata e oracolo razionale. La prima esecuzione è conservata con il proprio prompt. [Resoconto](review/tecnologia.md) · [Risultato del secondo programma](review/ricevuta-review-benchmark.json) · [Prima serie](tecnologia/benchmark-precedente.json) |
| Revisione tutor/design della didattica | Nuovo archivio e ripetizione dei due runner. Confermati i 12 percorsi, tre controprove di rientro e quattro sul diario e sul C6 sigillato. Le differenze temporali appartengono alle esecuzioni. [Resoconto](review/didattica.md) · [Controprova](review/didattica.json) |
| Revisione mercato dell’uso live e della stampa | Ricontrollati previsione e bilancio durante la variazione, riapertura di nota e file e selezione del testo in un secondo motore PDF. I limiti osservati sono assegnati a F4/F5. [Resoconto](review/design.md) · [Ricevuta indipendente](review/design.json) |
| Revisione didattica del patrimonio | I 42 percorsi corrispondono a 41 blob distinti. Un secondo calcolo da Kirchhoff e per sovrapposizione concorda su `2452/911 A` nel verso dichiarato; sono stati ricontrollati i 23 membri del manifest E2. [Resoconto](review/patrimonio.md) |
| Revisione di integrazione del mercato | Astra ha verificato il listino AAMC e il calendario MUR, ricalcolato i formati per uno–sei partecipanti e ripetuto autonomamente l’ordine su un nuovo archivio con il prodotto integrato. Confermati HTTP 200 / 409, una sola ricevuta immutata e accesso a E007. Le testimonianze e i risultati del sondaggio sono segnali di terzi, la domanda CRIC resta da misurare. [Controprova dell’ordine](review/replica-ordine.json) · [Modello economico](mercato/scenari.py) |

Il canone è collegato dalla [PR dei rinvii presso il codice](https://github.com/AndreaMarro/ardesia/pull/377), con sei righe in AGENTS e nei test del diario e dei casi. La testa iniziale modificava un commento compreso nel profilo scientifico. Il gate ha segnalato 15 fallimenti e 27 errori su 924 test. Spostare i commenti nei test ha ripristinato l’impronta precedente sui 421 file del profilo. I due moduli applicativi coincidono byte per byte con la base e i 14 test mirati sono riusciti. [Impronte e primo CI](review/impronta-rinvii.json) · [Controverifica indipendente](review/rinvii.md). La [consegna documentale F1](https://github.com/AndreaMarro/ardesia/pull/376) collega il commit prodotto alle CI e al ramo della memoria. Il commento corrente della [#367](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7381055403) raccoglie gli esiti di integrazione F2.

Sulla revisione corretta `8f82bbb3` il primo job web del monorepo ha superato 11/12 casi Playwright pubblici. In quello della molla a 1.440 px Chromium ha segnalato «Unable to capture screenshot» durante la cattura iniziale. Il test e il consumer web coincidono con la base. Il solo job originale è stato ripetuto sulla stessa SHA, ha acquisito l’immagine e superato 12/12 casi. [Cattura fallita](https://github.com/AndreaMarro/ardesia/actions/runs/47130898803/job/144339976207) · [Seconda esecuzione](https://github.com/AndreaMarro/ardesia/actions/runs/47130898803/job/144343026529).

Nella CI Ubuntu della head documentale `fc74d779`, il checkout selezionato dalla ricevuta F2 è il merge prodotto `62d2c037`. I 15 passi comprendono 103 gesti sintetici, 4,643 secondi di attese esplicite e quattro schermate verificate. Dopo l’accesso in WebKit la nota conserva 900 kg/m³ e il banco riparte da 250. Il [job Ubuntu](https://github.com/AndreaMarro/ardesia/actions/runs/47140108514/job/144372955929) conserva l’esecuzione, l’[archivio sul canone](review/ripetizione-canone.zip) conserva le ricevute e le schermate della ripetizione locale. La review ha trovato che il verificatore chiedeva il replay anche al primo commit di ricerca, registrato prima del merge del prodotto. Ora controlla la coerenza dei due rinvii con i due file nello stesso tree. La rimozione della sola ricevuta da un tree finale deve interrompere il controllo.

## Come ripetere

Usare una checkout pulita del [prodotto provato](https://github.com/AndreaMarro/ardesia/tree/3d16757cc0760c046fe79fc894b7f3280222c3d2). Impostare `PRODOTTO` al percorso assoluto del suo package `officina-di-fisica` ed eseguire dalla directory di questo verbale. Il package fornisce Playwright e l’SDK MCP; occorrono i browser Chromium e WebKit. I runner usano dati sintetici e scrivono le ricevute in una directory temporanea. Le prove esterne su PhET/UniTest richiedono rete e possono cambiare con il servizio; i file JSON datano l’osservazione.

```sh
DESTINAZIONE_CRIC=$(mktemp -d)
python3 didattica/prova-famiglie.py "$PRODOTTO" "$DESTINAZIONE_CRIC/famiglie.json"
node didattica/prova-lettore.mjs "$PRODOTTO" "$DESTINAZIONE_CRIC/lettore.json"
node didattica/prova-phet.mjs "$PRODOTTO" "$DESTINAZIONE_CRIC/phet.json"
PYTHONPATH="$PRODOTTO" python3 mercato/replica.py > "$DESTINAZIONE_CRIC/ordine.json"
python3 mercato/scenari.py > "$DESTINAZIONE_CRIC/scenari.json"
python3 patrimonio/verifica-millman.py "$DESTINAZIONE_CRIC/millman.json"
python3 tecnologia/verifica-oracolo.py tecnologia/benchmark-finale.json
python3 review/verifica-benchmark.py tecnologia/benchmark-finale.json "$DESTINAZIONE_CRIC/review.json"
node ../mcp-c2/raccordo.mjs "$PRODOTTO" 3d16757cc0760c046fe79fc894b7f3280222c3d2 "$DESTINAZIONE_CRIC/mcp.json"
```

Per l’esperimento generativo facoltativo leggere opzioni CPU, versione e impronta dei pesi nella ricevuta. Avviare un `llama-server` compatibile sulla sola loopback con contesto 2.048, un solo slot, quattro thread e zero livelli GPU. Passare al [runner](tecnologia/confronto-locale.py) la directory **del repository** che contiene il package, i pesi Q4_K_M della revisione fissata, il numero di porta e il JSON di destinazione. Il file dei pesi resta esterno al repository. L’[eseguibile del confronto visivo](tutor/materiali/verifica-confronto.mjs) e gli script Swift riportano le dipendenze degli esperimenti nativi.
