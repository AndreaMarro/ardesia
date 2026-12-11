# Rapporto nativo con modello — AND-290

**11 dicembre 2026, Europe/Rome. Registrazione del coordinatore: 2026-12-11T03:59:13.274192+01:00.**

## Risultato osservato

Il run `c8a9af1b-28c3-4bf4-bb09-8265057cab2c` ha concluso il percorso composto da modello, letture vincolate e consegna nativa: `succeeded` alle **03:52:35.129 CET**, codice di uscita 0; AND-290 `done`; documento nativo e rapporto identici, SHA256 `eed38a340458ef9e586873c859a02bef2d0c7e391717c1d40f193a9a58d78d56`. Il gate AND-283 non è stato modificato. Adapter, runtime e budget sono ripristinati esattamente alle **03:53:26.872921 CET**, con timer e wake disattivati.

Tre richieste provider a Luna, due letture verbatim di 3.584 e 2.010 caratteri. I 7.205 token in ingresso e 2.962 in uscita sono riconciliati alle ricevute complete. I tre esempi pubblici risultano coerenti anche alla rilettura indipendente del coordinatore: 13 kPa relativi e 113 kPa assoluti nella vasca; circa −2 kPa nel manometro; rapporto delle aree 9 e scambio fra forza e corsa con lavoro di 0,72 J nei pistoni ideali. Le proposte editoriali restano facoltative: il consenso fra modelli non certifica il contenuto.

## Costo e limite contabile

La stima nativa è **0,0022015 USD**, non una fattura. Il provider riporta anche **5.962 token di scrittura cache**, distinti dai **0 token letti dalla cache**. La stima nativa non valorizza separatamente quelle scritture: conserviamo il dato originale e il limite conservativo calcolato sui consumi osservati, **0,00328225 USD**, sotto il cap di 0,05 USD. Il saldo provider non è noto. Nessuna policy di spesa è stata aumentata. [Dettagli e limiti](receipts/pricing-limits.json).

## Prove, correzioni e limiti

Sono passati 34 test simulati nel cloud e, separatamente, gli stessi 34 sul Mac; il trasporto ha ricevuto 24 controlli puri indipendenti. Il primo tentativo sul Mac è fallito perché mancava il file originale dei dati dei test: 34 errori di preparazione, nessuna chiamata API. Copiato l'originale verificato per hash, lo stesso codice e le stesse asserzioni sono passati. Entrambe le ricevute sono preservate. Le esecuzioni ripetute degli stessi test non sono nuovi casi.

Le review hanno corretto il formato degli argomenti, la versione, i pin prima degli import, gli intenti persistenti e il ripristino dopo un cambiamento del gate o una risposta persa. La consegna nello stesso run ancora attivo e la riconciliazione in sola lettura sono distinte dal recupero dopo un run terminale. Non è stato installato un controller continuo generico.

Gli originali completi delle risposte provider e della configurazione privata restano nel percorso operativo del Mac. Questo dossier contiene codice fissato, input pubblici, rapporto, prove simulate, ricevute native e proiezioni dichiarate dei metadati d'uso. Credenziali, configurazioni private e ragionamenti interni del modello sono esclusi.

## Riferimenti riproducibili

- [Rapporto originale](report.md) e [review indipendente](receipts/root-report-review.json).
- [Osservazione nativa](receipts/native-observation.json), [consegna](receipts/delivery-result.json) e [ripristino](receipts/restored.json).
- [Codice e istruzioni del candidato](candidate/README.md), [review root](candidate/root-code-review.json).
- Per riprodurre soltanto i test offline: dalla directory `candidate`, eseguire `python3 -m unittest -v test_model_report.py`; il file originale dei dati di test è nella directory adiacente `handoff-v4-20261211`. Questa disposizione non distribuisce o autorizza una nuova inferenza.

Nessun risultato NotebookLM, accesso da secondo lettore, resa grafica del PDF, lettura delle fonti esterne o accettazione dell'intero libro deriva da questo pilot.

## Rappresentazione dell’originale nel repository

**2026-12-11T04:09:43.568773+01:00.** Il diff testuale originale conserva righe di contesto con un solo spazio: il normale controllo Git degli spazi le rifiuta. È archiviato senza perdita in `candidate/retained-runner.diff.gz`, con hash originale e prova di ricostruzione nella [ricevuta](receipts/diff-packaging.json). Codice eseguito, test, input e ricevute native sono invariati. Il manifest e l’autorizzazione originali descrivono il pacchetto prima di questa sola rappresentazione archivistica; il manifest precedente è preservato. Nessun gate è stato modificato.
