# Avvio esplicito delle raccolte e storia Git verificabile

Registrazione: 11 dicembre 2026, Europe/Rome. Sorgente osservata: `50fd3221838023bdd9116b226a622e270666aef7`.

Il push della correzione delle righe finali ha riattivato due workflow di raccolta una tantum: i loro filtri `push.paths` comprendevano anche i file dei produttori. Questo effetto non era voluto; non va presentato come una nuova raccolta approvata o sommato alle prove già conservate.

## Osservazioni conservate

Il [run 48708483988](https://github.com/AndreaMarro/ardesia/actions/runs/48708483988) è fallito alle 04:49:10 CET al controllo `git merge-base --is-ancestor`. I pin delle sorgenti e il runtime avevano superato il preflight; il job non aveva ancora creato la cartella di output o avviato il browser. Il checkout aveva profondità 16 e recuperava il commit sorgente con profondità 1. Il risultato negativo riguarda quella storia incompleta, non dimostra l'assenza dell'antenato nel repository.

Root ha eseguito separatamente il medesimo controllo nativo sulla catena necessaria presente nel checkout locale: esito 0 alle 04:52:51 CET. Il repository locale risultava ancora globalmente shallow; la ricevuta distingue esplicitamente questo limite e non lo chiama clone completo. Nessuna raccolta è stata rilanciata per questa verifica.

Il [run 48708483932](https://github.com/AndreaMarro/ardesia/actions/runs/48708483932) aveva invece già avviato il browser. Root ne ha richiesto l'annullamento alle 04:51:31 CET; GitHub conferma lo step di raccolta `CANCELLED` e il deposito delle prove parziali riuscito. La ricevuta parziale contiene il gruppo da 352 casi e 1.245 stati geometrici; non contiene uno stato terminale della raccolta né il runtime finale. Non è un PASS completo e non aggiunge casi accettati al corpus. L'artifact da 5.770.263 byte contiene 549 file; il suo hash e la scadenza sono registrati, mentre le immagini non vengono duplicate in Git.

I due log originali sono conservati in base64 inerte. `cancelled-collection-original.json` mantiene i byte della ricevuta parziale, senza inventare uno stato finale. `cancelled-artifact-inventory.json` descrive i soli dati selezionati dall'archivio il cui hash è stato verificato. L'archivio completo rimane anche nella copia locale dell'incidente; nessuno dei suoi file viene eseguito.

## Correzione circoscritta

Entrambi i workflow di raccolta richiedono ora `workflow_dispatch`; modificare il codice o la documentazione non li riavvia. Il checkout recupera la storia completa con `fetch-depth: 0`; i successivi fetch dei commit espliciti non introducono più limiti di profondità. Un controllo `git rev-parse --is-shallow-repository` deve restituire `false` prima delle dipendenze e del produttore.

Restano identici i comandi dei produttori, i pin, gli assert scientifici e di ancestry, le autorizzazioni di sola lettura, i timeout e gli upload delle prove. Il workflow ordinario `cric-corpus.yml` della PR non cambia: i suoi controlli rimangono obbligatori. La revisione indipendente confronta il YAML effettivo con la sorgente GitHub della head 50fd e distingue la lettura del codice da una nuova esecuzione.

Non è stato eseguito alcun dispatch una tantum dopo la correzione. I gate ordinari della nuova head devono concludersi prima dell'integrazione.
