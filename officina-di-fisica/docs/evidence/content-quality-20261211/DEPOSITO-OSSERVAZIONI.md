# Deposito circoscritto delle osservazioni — 11 dicembre 2026

Preparazione: 2026-12-11T02:57:33.466658+01:00. Autore operativo: Astra / content_audit. Proprietario della decisione di integrazione: Andrea Marro, tramite root.

## Perché serve

I verificatori del corpus richiedono dati del consumatore sul runtime integrato `37f764f190399e4e1ce814528a948b1d164cad3d9f378d5850363a5c736e2aad`. I due produttori originali, con adattamenti espliciti del contesto di prova e diritti assegnati soltanto a utenti sintetici nei database temporanei, hanno prodotto:

| Raccolta | Commit osservato | Risultato |
| --- | --- | --- |
| Nove protocolli | `cf1057209f68d467cee615036c50f77ce318ff3c` | 632 casi; 754 file con hash nei manifest, oltre a sei ricevute complessive |
| Visibilità del banco e della normale | `b30df43ee7c7f8001ad1c54abea9ce96e3f0b259` | 352 + 128 casi browser; controlli geometrici conservati separatamente |

Il controllo del runtime prima e dopo ciascuna raccolta coincide. Il deposito non rinnova alcuna accettazione scientifica. La revisione visiva è circoscritta a dieci immagini; due fragilità di leggibilità a 320 px sono registrate in `visual-observations.json` e richiedono un intervento successivo.

## File, volume e dati

I due archivi hanno SHA256 e identità del produttore fissati in `deposit-preflight.json`; contengono 1.639 file e 87.190.703 byte non compressi. Il deposito conserva un’unica copia nella branch `fix/cric-runtime-evidence-20261211`, nella cartella `editorial/reviews/current/<runtime>/observations`. Questo aumenta il costo di clone del repository pubblico di circa 87 MB prima della compressione Git. Non si aggiungono un manuale completo o un archivio Notebook.

Sono ammesse solo prove dei produttori e relativi manifest/log. File di sessione, storage state, cookie, credenziali e database sono esclusi. La validazione rifiuta tali percorsi, campi JSON e valori riconoscibili; i protocolli usano utenti sintetici e database temporanei. Non vengono pubblicate identità di studenti reali. I sorgenti dei protocolli osservati sono conservati come `.mjs.b64`, con hash sia dei byte originali sia della rappresentazione archiviata: restano dati inerti e non sono eseguiti dal job di deposito.

## Attivazione concreta e confini

Il workflow dedicato `cric-deposit-observations-20261211.yml` si attiva esclusivamente quando cambia `deposit-activation.json` nella branch indicata. Non modifica le permission degli altri workflow. Solo il job dedicato ha `contents: write` e `actions: read`.

Il commit di attivazione deve cambiare soltanto quel file. Il suo primo parent, `github.event.before` e `preparedParent` devono coincidere; la richiesta deve fissare gli hash dei due file eseguibili del checkout e dei due artifact. Il job verifica l’HEAD remoto prima del deposito e prima del push. Un altro writer causa arresto; il push è ordinario, senza force. Non esegue merge o deployment, né codice ricevuto negli artifact. Il token è inviato soltanto a GitHub, non al reindirizzamento del download, e non è scritto nei file.

Il deposito è attribuito a `github-actions[bot]`. L’esito concreto e il commit prodotti saranno aggiunti dopo l’esecuzione; questa preparazione e la prova locale non attestano un push già avvenuto.

## Riproduzione e limiti

Le ricette e i manifest di raccolta sono versionati nella stessa branch. Le prove storiche mantengono hash e provenienza originali; i nuovi verificatori devono usare i nuovi file, gli stessi oracoli fisici e il runtime esatto. L’inventario, le soglie o il numero di casi non attestano la qualità dell’intero insieme dei 605 quesiti principali. Nessuna autorizzazione alla pubblicazione del prodotto deriva da questo deposito.
