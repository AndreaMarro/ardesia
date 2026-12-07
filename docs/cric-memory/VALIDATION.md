# Verifiche della memoria CRIC

[Ingresso](README.md) · [Copertura](COVERAGE.md) · [Protocollo](AGENT-PROTOCOL.md)

## Verifica finale della candidata documentale del 7 dicembre

La candidata applicativa è `76072e79`, distinta dal commit di questa memoria. [Dossier hosted](evidence/daiana-review-20261207/hosted/README.md): 15 gruppi PASS, zero partecipanti umani; 18 schermate della suite e una del browser connesso, due problemi di ambiente preservati. La memoria ha **216 nodi e 797 relazioni** dopo l'aggiunta di una sola prova hosted collegata ai lavori esistenti. I **33 test memoria** sono PASS. Il controllo finale dei link registra **648 destinazioni, 425 verificate localmente, zero errori noti e 223 non verificate**, con zero richieste HTTP. NUL, secret scan, boundary, trigger dei workflow, doc claims e whitespace sono PASS. Il seguito con readback Space ha ripetuto validate/build/check e i 33 test con PASS; il conteggio iniziale 647/424 è conservato nella ricevuta. La [ricevuta finale](evidence/daiana-review-20261207/memory-validation-final.json) riporta i comandi e il perimetro del controllo link; i dati della sezione precedente alla pubblicazione, conservata sotto, restano storici.

Il controllo HTTP esteso è stato respinto dalla revisione automatica perché comprendeva destinazioni ricavate dai documenti, inclusi host non necessari al mandato e possibili metadati/query privati. Non è stato ripetuto né aggirato. Il controllo finale è locale, senza richieste HTTP; i link remoti non provati restano tali. Separatamente sono disponibili le letture autenticate GitHub/Space e le prove dell'alias della candidata esplicitamente autorizzato. Il controllo dei link non attesta verità scientifica, approvazione umana o accesso anonimo alla preview protetta.

## Ripresa locale del 7 dicembre 2026 — prima dei riferimenti finali

Il curatore ha recuperato l'intero incremento memoria della chat precedente in worktree isolato e aggiornato i record esistenti senza aggiungere una sessione o una coda concorrente. Eseguiti `validate`, `build` e `check --generated`: **215 nodi e 787 relazioni**, tutti i controlli superati. Eseguiti i **33 test memoria**, tutti riusciti; `git diff --check` senza rilievi. Il comando `context Daiana --limit 4` restituisce mandato, sessione aggiornata, autorità e limiti.

Il controllo dei link locale ha censito **625 destinazioni: 404 verificate, zero errori noti e 221 non verificate**, con zero richieste HTTP. Questi 221 casi non sono né link dichiarati validi da rete né link dichiarati rotti. Separatamente, le sei Pages fornite sono state lette tramite il connettore autenticato e confrontate con il manifest precedente, senza delta. Nessuna nuova destinazione remota è stata introdotta da questa ripresa.

Ricevuta macchina: `evidence/daiana-review-20261207/memory-validation-continuation.json`. La verifica riguarda l'incremento locale **prima** dell'aggiunta della SHA finale e del deployment: ulteriori modifiche ai record richiedono rigenerazione e controlli di coerenza pertinenti. Nessuna suite del prodotto è stata rieseguita dal curatore; le sei ricevute applicative recuperate sono state lette, identificate con SHA-256 e confrontate byte per byte con le copie preparate nella candidata dal collega responsabile dell'archivio. Il loro perimetro storico resta esplicito.

## Verifiche locali del 5 dicembre 2026

Il grafo è costruito da cinque file di record: **187 nodi, 698 relazioni e 467 riferimenti a fonti** nella revisione iniziale della consegna. I 57 principi e i 37 risultati attesi hanno ID stabili. Questi ultimi conservano le condizioni della matrice, senza trasformarne le righe miste in completamenti. Questi sono numeri della memoria, non nuovi contenuti didattici completati. Il manifesto nel [JSON](graph.json) registra hash e conteggi della versione effettiva.

Comandi eseguiti con esito positivo:

```bash
python3 bin/cric_memory.py validate
python3 bin/cric_memory.py build
python3 bin/cric_memory.py check --generated
python3 -m unittest discover -s tests -p 'test_cric_memory*.py'
```

**33 test superati**: 14 per schema/generazione/ricerca e 19 per i collegamenti. Le fixture negative coprono ID duplicati, relazioni orfane, fonte mancante, path fuori root, frammenti, nodi isolati, cicli di supersessione, campi di prova, output obsoleti, chiusura prematura di script HTML, query/BFS, checkout sparsi, branch con slash, cache e limiti HTTP, 403/404/429 e modifica degli input durante un audit. Non sono stati aggiunti o rieseguiti test del corpus CRIC per questa modifica di memoria.

I sei esempi CLI del README sono stati eseguiti sui record reali: recupero limitato R1.1, ricerca corpus, dettaglio, vicinato e percorso dal principio di semplicità al feedback. Il controllo dei generati viene ripetuto dopo le modifiche a record, script e template.

## Browser reale

Percorso provato: ingresso → ricerca R1.1 → controllo numerico → due passi del grafo → file di implementazione → ritorno da tastiera → ricarica dello stesso nodo.

| Controllo | Esito e perimetro |
| --- | --- |
| Identità e pagina non vuota | Titolo «CRIC · Memoria del progetto», dati e relazioni reali caricati. |
| Ricerca | «R1.1» restituisce 23 voci; «controllo numerico» una voce. |
| Selezione, codice e backlink | Nodo feedback, stato distinto, audit e file `app.js` alla SHA pertinente visibili. Sulla versione completa, ricerca esatta di `WORK-MANDATE-07`, selezione del risultato, riga della matrice a SHA fissa e perimetro di accettazione letti nel browser. |
| Profondità | Dopo l’inserimento dei 37 risultati: un passo dal feedback R1.1 mostra 8 voci; due passi ne visualizzano 20 su 37 raggiungibili. Limite dichiarato e lista completa dei collegamenti diretti. |
| Tastiera e ripresa | Invio seleziona il nodo; l'hash conserva `WORK-R11-FEEDBACK` dopo reload. Ricerca e profondità tornano ai valori iniziali: non si dichiara persistenza di tutta la UI. |
| Desktop | Chrome, finestra osservata 1363 × 936 CSS px; documento 1348 px, nessun overflow orizzontale globale nel caso letto. |
| Larghezza ridotta | Frame di 320 px CSS, area utile 305 px con scrollbar: ricerca e dettaglio leggibili, documento largo 305 px. Non è un test su telefono, Safari, tocco o screen reader. |
| Console | Nessun errore applicativo osservato; messaggi di errore provenienti dall'estensione del browser sono distinti dai file della pagina. |

Le schermate sono state osservate durante il collaudo. Un primo comando di misura tentava di leggere `contentWindow` dal DOM esposto e non era supportato dal driver; la misura successiva è stata effettuata sul documento del frame. L'errore del comando non è presentato come difetto dell'applicazione. Le decorazioni di navigazione rese come glifi mancanti sono state rimosse; i comandi conservano testo esplicito.

La preview usa una copia del file HTML generato. Non è un deployment del prodotto didattico e non modifica il suo database. I link ai nuovi documenti di `main` diventano destinazioni remote dopo l'integrazione; prima del merge si verificano sul ramo della consegna e sui file locali.

## Collegamenti

Il controllo distingue file/anchor locali, oggetti Git già disponibili, HTTP verificato, non raggiungibile, non controllato per budget e frammento non verificato. Un timeout non diventa né PASS né link certamente rotto. Le ricevute non possono essere attribuite a un albero modificato mentre il controllo era in corso.

```bash
python3 bin/cric_memory_links.py --output /tmp/cric-links-local.json
python3 bin/cric_memory_links.py --remote --max-requests 150 --max-seconds 60 \
  --cache /tmp/cric-link-cache.json --output /tmp/cric-links-remote.json
```

Le ricevute della consegna sono in `evidence/`; riportano data, hash degli input, stabilità e copertura. La CI aggiunta esegue il controllo offline: non pretende di verificare la disponibilità futura di Internet o le pagine dinamiche di GitHub.

Il passaggio locale e sugli oggetti Git già disponibili ha esaminato **466 destinazioni**: 380 riscontrate e 86 da approfondire, senza errori locali noti. La [ricevuta remota supplementare](evidence/links-remote-20261205.json) copre tutte le 86 voci: **85 riscontrate**, mentre un URL MUR del piano storico resta indisponibile, senza prova di rimozione. Le 86 rappresentazioni corrispondono a 82 URL normalizzati distinti, perché quattro frammenti compaiono anche con codifica percentuale. La verifica distingue esistenza, frammento quando richiesto e perimetro del riscontro. Il contenuto e il limite storico vengono conservati; trovare una fonte non significa approvarne le affermazioni. La ricevuta include il mapping ai due passaggi di verifica conservati e gli hash degli input. Gli aggiornamenti editoriali successivi sono ricontrollati nel passaggio locale finale e nella CI della consegna.

## Review e strumenti

Due riletture indipendenti hanno verificato principi, attribuzioni, stati e comandi di recupero. Sono stati corretti il percorso dedotto della matrice, l'ID inesistente nell'esempio CLI, campi opzionali vuoti, la duplicazione delle cinque fasi, l'ambiguità fra accettazione di Andrea e proposta con studenti, il dettaglio sul calcolo senza calcolatrice e la traduzione della relazione `related_to`.

**CodeRabbit CLI 0.9.8:** installazione ufficiale riuscita; autenticazione assente. `auth login --agent` restituisce `environment_unsupported`: l'accesso browser non è disponibile in questo ambiente e il servizio richiede una credenziale agentica o un terminale dell'utente. Nessuna review CodeRabbit locale eseguita, nessuna approvazione simulata. I test e le riletture sopra sono verifiche distinte.

**Figma:** la generazione della copia FigJam richiede la selezione del team nel widget. Finché questa non avviene, non è dichiarata creata. Il grafo completo offline è indipendente da quel passaggio. SciSpace e documentazione primaria hanno informato l'ADR; nessun database Neon o servizio Graphiti è stato creato.

## Integrazione e qualità didattica

La prima head della PR #388, `fc9af9318b01641cdfa0e50d60394cb90ae2206e`, ha superato il job della memoria ma fallito `hygiene`: il gate generale `workflow_trigger_gate.py` ha rilevato il filtro `branches: [main]` sotto `pull_request` nel nuovo workflow. Il repository richiede copertura delle PR indipendente dal ramo di base. La correzione rimuove quel solo filtro e conserva il filtro dei push. Il gate generale è stato riprodotto localmente con esito positivo sul candidato corretto. La precedente review tecnica aveva eseguito la suite memoria, non questo gate generale; il suo perimetro non viene esteso retroattivamente. Il fallimento resta nel [run originale](https://github.com/AndreaMarro/ardesia/actions/runs/47473329405/job/145526854256); la CI successiva va letta sulla nuova SHA.

Gli esiti GitHub della PR e della CI vanno letti sulla SHA effettiva, separatamente da queste prove locali. Questa memoria non autorizza il merge della PR #386, la pubblicazione di DRAFT, la generalizzazione del percorso, la riapertura di F6 o degli incassi. Non certifica la comprensione di studenti reali.

## Seguito del 7 dicembre: CI finale e correzione della fixture

La [ricevuta del seguito](evidence/daiana-review-20261207/ci/memory-validation.json) registra validate/build/check PASS su 216 nodi / 797 relazioni e 33 test memoria PASS. I file della CI candidata, del merge #392, del failure originale e della controprova locale sono conservati con hash e limiti distinti. Le copie di cinque log sono normalizzate solo nel whitespace; gli originali esatti restano in ZIP e la provenienza distingue i relativi hash. Nessun gate è stato indebolito.

La correzione web ha prove locali del collega e review tecnica distinta. Le future verifiche sulla SHA della PR e la CI post-merge devono essere lette su GitHub: questo checkpoint non le anticipa. Il controllo dei link resta locale, senza ripetere la scansione remota generale già respinta.
