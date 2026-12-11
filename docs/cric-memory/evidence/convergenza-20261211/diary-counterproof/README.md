# Diario: controprove su backend e interfaccia

Verifiche eseguite l’11 dicembre 2026 alle 02:32:46 CET; nota redatta alle 02:35:45 CET. Commit osservato: `f7629793f417707272de58e77a8653552690fcda`, ramo della correzione degli accessi #411. La produzione non è stata modificata. Sono stati usati il backend composto reale, SQLite temporaneo e account sintetici su loopback; nessuna richiesta a un modello.

## Esito

**Le quattro ipotesi principali non dimostrano un difetto del backend.** Il server conserva gli aiuti osservati, genera le date, restituisce i campi previsti e offre il retest nella versione effettivamente implementata. L’interfaccia ha invece una fragilità riprodotta con risposte alterate fuori contratto e usa un testo più forte del dato osservabile: «Risposta iniziale autonoma».

| Controprova | Risultato osservato | Interpretazione |
| --- | --- | --- |
| Risposta senza aiuti registrati | `assisted: false`, `hints: 0`, data intera | Il sistema non ha registrato supporto per quel tentativo; non misura aiuti esterni. |
| Aiuto aperto, poi invio di `assisted: false` e data non valida dal client | `assisted: true`, un aiuto, data intera prodotta dal server | I campi del client non cancellano l’evidenza di supporto e non impongono la data. |
| Nuovo tentativo sullo stesso quesito dopo il riscontro | `assisted: true`, nessun nuovo aiuto | Anche l’esposizione precedente è supporto: non è corretto equiparare il flag al solo clic su un suggerimento. |
| Campi nelle risposte V1 e V2 | Flag sempre booleano; date osservate sempre intere o `null`; `assistedCorrectAt` solo in V2 | I casi mancanti/non validi simulati sotto non sono output normali osservati. |
| Retest | POST V1: 200; ripetizione con stesso identificativo: stesso run; POST V2: 404 | Le route implementano lettura V2 e retest V1. Il 404 V2 non dimostra un retest guasto. |
| Identità e diritti | Ospite: 401; corso posseduto: 200; altro corso: 403; dopo revoca lettura e retest: 403 | I diritti vengono riletti. Nessun accesso vivo è stato creato o modificato. |

La ricevuta contiene 18 osservazioni native, 10 verifiche degli schemi e 6 osservazioni browser. Queste cifre descrivono i casi eseguiti: non sono un punteggio di qualità né una verifica esaustiva dell’adattività.

## Fragilità dell’interfaccia riprodotte

Le due risposte native V1 e V2 rispettano i rispettivi schemi JSON. Otto mutazioni mirate — `assisted` assente o `null`, `reviewedAt` assente o stringa, per entrambe le versioni — sono rifiutate dagli schemi. Il browser è stato poi osservato su sei casi a 390 × 844 pixel.

- Nel caso nativo `assisted: false`, sia l’ingresso precedente sia `/studente.html` mostrano «Risposta iniziale autonoma». È un’etichetta del supporto osservato dalla piattaforma, non una prova dell’assenza di aiuti esterni.
- Con `assisted` assente o `null`, l’interfaccia mostra ancora «autonoma». Queste risposte sono state alterate dalla prova; il server non le ha prodotte.
- Con `reviewedAt` omesso, compaiono «Invalid Date» e un ripasso dichiarato registrato usando la data prevista di ritorno. È una gestione errata di una risposta fuori contratto.
- Con `reviewedAt` non valido, il diario viene sostituito dall’ingresso «Apri il tuo quaderno» e dal messaggio «Invalid time value». L’errore è intercettato dall’applicazione; non è comparso alcun errore pagina non gestito.

Una correzione successiva può distinguere esplicitamente supporto registrato, supporto non registrato e dato sconosciuto; validare le date prima di presentare un ripasso come avvenuto; mantenere il diario leggibile con un messaggio circoscritto quando una risposta è incompleta. Non sono stati modificati file di prodotto: la raccolta corpus in corso resta riferita agli stessi byte.

## Adattività: ciò che il codice consente di affermare

La lettura di `server/domain/error_diary.py` distingue una successiva risposta corretta senza supporto in una diversa famiglia, una verifica in un’altra famiglia dopo almeno tre giorni e un ripasso corretto dopo la scadenza. Quest’ultimo può essere assistito ed è distinto dalla verifica differita. `choose_retest` cerca una famiglia diversa e dà priorità a quesiti non già affrontati.

Queste sono regole operative osservate nel codice, non una stima causale dell’apprendimento o una validazione scientifica del prodotto. Le controprove non misurano il trasferimento fuori dal corpus, l’efficacia del calendario o la precisione della diagnosi individuale.

## Prove e riproducibilità

- `counterproof.json`: risposta completa delle verifiche, date, commit e hash dei sei sorgenti osservati. SHA-256 verificata anche sul Mac: `d2fd4cc9f43680ef8cdc860e80f455c85e1fc37f43aa3d2848d5cf4dab49ab5b`.
- `verify_diary.py`: prepara il backend e gli account temporanei, esegue le richieste native e avvia il controllo browser.
- `verify_diary.mjs`: valida gli schemi reali con Ajv e distingue i due casi nativi dalle quattro risposte alterate nell’interfaccia.
- `manifest.json`: impronte di questo dossier. Le prove sono osservazioni su quel commit; non attestano un deploy o un comportamento di account reali.

Non sono stati chiamati provider, modificati account reali o cambiate policy di produzione. Non si propone di ripetere una costosa revisione multiagente per questi casi deterministici.
