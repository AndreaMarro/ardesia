# Recupero persistente: candidata della nuova epoch

Il runtime verificato è `fd7a3e6aee0ccf14e8e2ce4c67a913473be9bd1a9fdf86b83b696fb408c86639` (538 input, dipendenze installate dal lock). Il parent sorgente della PR430 è `04043e590496cd072a81ea57d34317e1be5b9c31`. Questa è una candidata tecnica; il deployment del recupero, la migrazione della produzione e ogni accettazione umana restano atti distinti.

La raccolta reale è il run GitHub Actions **48791896671**, sul ramo autorizzato `feat/cric-recupero-rinvio-20261211`: entrambi i job sono riusciti. Artefatti originali:

| Ambito | Artifact ID | ZIP SHA256 |
| --- | ---: | --- |
| Nove protocolli, 632 casi | 16526762255 | a9adf0c2d0cc766417929282a7603bfaf41ec386576c0df587c00268b455f00b |
| Layout grouped e normal | 16526746387 | f3cafdf44d815659f2a8efd700a70331696939e994c5c27e7568f6900c5b8d47 |

Il Chrome effettivo della raccolta è **158.0.8127.88**. Request, manifest completo e runtime prima/dopo sono identici a quelli preparati e rivisti. Grouped comprende 352 casi, 1245 stati geometrici e 176 proiezioni native; normal comprende 128 casi, 32 configurazioni native e 64 frecce complete. Le viste campionate sono elencate nella ricevuta visuale. Tutti i 240 SVG corrispondono byte per byte alla precedente epoch; fra 848 asset di layout, 829 sono identici e 19 differiscono nel raster. Tre coppie variate sono state osservate senza nuovi tagli nei campioni. Non è un’ispezione di ogni immagine o di ogni telecamera.

I dati necessari ai validatori sono conservati in `editorial/reviews/current/fd7a3e6aee0ccf14e8e2ce4c67a913473be9bd1a9fdf86b83b696fb408c86639/`. I protocolli scaricati sono conservati come base64 inerte con relazione esatta ai byte originali; nessun codice scaricato è stato eseguito. I comparatori eseguiti provengono dal checkout Git verificato. Il file `artifact-representations.json` documenta la rappresentazione; i due file `*-origin.json` conservano ID, provenienza e hash ZIP, senza duplicare gli archivi nel repository.

I dieci moduli derivati modificano soltanto identità, pin e riferimenti alla nuova raccolta. Gli AST delle funzioni fisiche e degli oracoli restano invariati. I nove report sono stati prodotti nuovamente mediante esecuzione reale: 52 attività, tutte positive nel proprio perimetro. Soltanto i sei ID già ritirati ricevono closure nuove dopo i rispettivi report positivi; ritiri, pubblicazioni e vecchie closure sono conservati. `humanApproval` resta `NOT_RUN`, le nuove edizioni restano DRAFT, `publicationAction` resta `NONE`.

La fixture `archived_2b_consumer.py` ricostruisce la vera installazione storica dal commit `bbcac2884df669871c2f19eaed1df1f004d672d0`, verifica 536 file e il digest 2b0a, e preserva tutti i vecchi test e verifier byte per byte. I nuovi test di epoch restano sul runtime realmente installato. Le 12 controprove accoppiate sono riuscite, comprese alterazione del report, protocollo assente e runtime diverso rifiutati.

Il produttore privato canonico ha eseguito tutti i 219 pacchetti, 9987 casi, con 4 processi: 219 render reali, zero riusi e zero fallimenti. Il successivo controllo globale ha riusato 219 marker validi senza render ulteriori; è stato ripetuto sul nuovo registry. La coesistenza canonica ha creato 3329 sole bozze, con secondo import zero revisioni e 3329 invariati; tutti i 991 pubblicati mantengono lo stesso hash, nessuna nuova pubblicazione. Le prove storiche 2b0a, incluse tutte le 219 copie terminali, rimangono intatte.

La riproduzione fresh e incrementale del checkpoint, la suite corpus completa, le controprove dei marker e il confine del pacchetto seguono i producer nativi. Le ricevute terminali locali e la CI della SHA candidata distinguono i controlli riusciti da quelli ancora aperti. Il pacchetto legge HEAD e va verificato sulla revisione effettiva.

Il lavoro è nativo, fuori Paperclip. Le prove sono sintetiche e su installazioni isolate; non dimostrano calibrazione individuale, INP sul campo, certificazione WCAG completa o uso su un telefono fisico. Nessuna adozione editoriale dei sei v2, inizializzazione dell’archivio utenti o modifica alla produzione è dedotta.
