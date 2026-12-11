# Confezionamento delle sorgenti degli osservatori

Registrazione: 11 dicembre 2026, Europe/Rome. Base della correzione: `84490a00d48f6049c19b680ac4299332cfe127aa`.

Il controllo `git diff --check` del [run 48707082080](https://github.com/AndreaMarro/ardesia/actions/runs/48707082080) ha trovato una riga vuota finale nei due nuovi sorgenti del produttore. Entrambi i file hanno un hash esplicito nelle richieste storiche; la fixture JavaScript è anche incorporata nei protocolli osservati. Correggere semplicemente i file e i pin avrebbe alterato la provenienza della raccolta.

## File presenti e significato

I due file `.b64` conservano integralmente gli originali, inclusa la riga finale. La rappresentazione è canonica: una sola riga base64 seguita da LF. Non vengono importati o eseguiti come moduli. I corrispondenti sorgenti in `tools/corpus_engineering/` differiscono dai rispettivi originali per la rimozione di **un solo byte LF finale**. Il manifest distingue gli hash degli originali dagli hash dei file ripuliti.

La funzione `reviewed_observer_bytes` ammette soltanto i due percorsi espliciti, decodifica gli originali con il lettore canonico già usato dalle prove e richiede il confronto esatto `current == original[:-1]`, con originale terminante in due LF. I chiamanti continuano a verificare i pin SHA256 originali delle richieste. Questa seconda verifica è necessaria: una coppia archivio/sorgente alterata coerentemente può rispettare la relazione di un LF, ma viene respinta dal pin storico.

La fixture inserita nei protocolli è l'originale completo decodificato. L'adattatore Python eseguito è invece il modulo ripulito, importato soltanto dopo il confronto e il controllo del pin; il suo AST è identico all'originale. Le eventuali nuove ricevute dei produttori distinguono esplicitamente `adapterOriginalSha256` e `adapterExecutedSourceSha256`, oltre agli hash originale e memorizzato della fixture. Non si attribuisce al sorgente eseguito l'hash del file originario.

## Verifiche effettuate

La ricevuta `reconstruction-verification.json` deriva dall'importazione dei moduli effettivi della candidata, senza stub delle funzioni: tutti i **9 protocolli principali e 6 protocolli aggiuntivi** sono stati ricostruiti byte per byte e confrontati con i file originali osservati e con i pin delle richieste. Otto controprove locali respingono modifiche ulteriori, rappresentazioni non canoniche e percorsi non ammessi. Il caso di modifica coerente di archivio e sorgente è respinto dal controllo SHA del chiamante; non viene attribuito al solo confronto della riga finale.

Le raccolte browser precedenti, le richieste, i verificatori scientifici, le chiusure e tutti i loro hash rimangono invariati. Questa è una verifica del confezionamento e della ricostruzione, non una nuova raccolta, un'approvazione scientifica o una pubblicazione editoriale. Non modifica alcuno dei 536 file del runtime H37 né le sorgenti selezionate per il pacchetto Vercel.

## Revisione indipendente

`independent-review.json` conserva la revisione di un secondo agente sui byte esatti della patch. Sono stati importati i moduli reali in una copia temporanea e ricostruiti gli stessi 15 protocolli; non sono una seconda raccolta da sommare alla prima. Le 15 controprove includono le alterazioni coerenti di archivio e sorgente per entrambi i file: il vero `collect_current.main()` le respinge tramite i pin originali prima del fingerprint e di qualsiasi sottoprocesso. Lo script originale è conservato byte-identico in `independent-verification-script.py`; riproduce il controllo nella struttura di lavoro indicata dal suo argomento, con gli artifact originali estratti e i sorgenti/API di riferimento. Non è un comando di produzione o un gate browser.

La CI della PR rimane una prova distinta, ancora necessaria dopo il commit correttivo. La revisione non dichiara riusciti anticipatamente i suoi job.

## Riproduzione dal repository

Le richieste originali sono in `docs/evidence/content-quality-20261211/runtime-observations/request.json` e `layout-observations/request.json`. Per ciascun protocollo, leggere la sorgente `sourcePath`, verificarne `sourceSha256` e `sourceGitBlob`, poi chiamare `adapt_protocol` o `generate` con la fixture restituita da `reviewed_observer_bytes`. Confrontare il risultato con il pin `observedProtocolSha256` o `observedSha256` e con i file `.b64` sotto `editorial/reviews/current/37f764f190399e4e1ce814528a948b1d164cad3d9f378d5850363a5c736e2aad/observations/protocols/` o `observations/layout/`. Il lettore `observed_bytes` decodifica quelle prove senza eseguirle.

La procedura completa dei produttori rimane disponibile; questa correzione non la rilancia e non duplica le schermate già raccolte.
