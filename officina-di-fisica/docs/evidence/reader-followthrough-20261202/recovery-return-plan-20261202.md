# CRIC — ritorno dalla spiegazione alla run e al corso d'origine

Data: 2 dicembre 2026. Ricognizione in sola lettura di `reader_continuity_audit`.

**Incremento futuro distinto dal fix dell'indice responsive. Nessun codice implementato e nessuna prova browser eseguita per questo percorso.** Il documento identifica consumer, controesempi ricavati dal sorgente, vincoli e cinque scenari di accettazione. Non attribuisce un RED/GREEN browser alla sola lettura del codice.

## Sorgenti e perimetro esatti

Checkout osservato durante la ricognizione: `ae25a7262087c90a24c9dae1be61eaf7b9dca2e1`. I file nativi di client/server, il contesto pubblico delle risorse e i test citati sotto risultano identici al canone `3c31fe930efe7ab6cc62a15d8894df9735bdc234` nel confronto Git effettuato. I link seguenti fissano tale canone, evitando di dipendere da un branch mobile. La [composizione CRIC](https://github.com/AndreaMarro/ardesia/blob/f4e43d92f2568f452ea17f3b9a4c81f31f5f7dbc/officina-di-fisica/multidiscipline/frontend.py) comprende anche l'incremento dell'indice in corso di consegna; non è stata modificata da questa ricognizione.

Nota di trasporto dei collegamenti, 2 dicembre 2026: il checkout locale osservato resta `ae25a7262087c90a24c9dae1be61eaf7b9dca2e1`. I due rimandi a `frontend.py` usano ora la corrispondente head pubblica `f4e43d92f2568f452ea17f3b9a4c81f31f5f7dbc`. Il tree locale e il campo `tree.sha` restituito dall'API GitHub del commit pubblico coincidono: `8780e3540e7571e1d0b87fc2446312fab47dba9f`. L'URL blob remoto, destinazione comune dei due rimandi, è stato risolto tramite GitHub e il contenuto recuperato coincide byte per byte con quello della SHA locale. Questo verifica la corrispondenza e il trasporto dei link, senza aggiungere una prova del comportamento. L'originale della mappa è conservato nello snapshot locale `recovery-return-plan-20261202.original-ae25a726.md`, SHA-256 `0a771974276d320559405b86bc65fe8caf35a27b080a8542c9722c998f06d37c`.

Il canone effettivo, i writer e i gate andranno riletti prima di implementare. L'esistenza di una mappa non assegna ownership né autorizza una modifica concorrente. Non occorre adottare la nuova proposta Q071 per riprodurre questo problema: il corpus canonico offre già quesiti con recupero verso una lezione.

## Che cosa emerge dalla lettura del codice

### Il corso d'origine viene perso dal link di recupero

In [`runPage()` / `draw()`](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/practice.js), il ramo `feedback && q.correct === false` costruisce «Rileggi la spiegazione» come `materiale/<target>` e il prerequisito come `materiale/<prerequisite>`. Non aggiunge `run.course`. Il ramo laboratorio ha la stessa omissione del corso.

In [`material(id, course)`](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/app.js), dopo la lettura autorizzata del materiale, `course = course || r.course`. Un quesito C2 studiato in una run C6 può quindi aprire la lezione nel contenitore C2. Breadcrumb, esempi, lezioni successive e avvio di nuovi problemi usano poi quel corso. Non è un errore dell'inclusione C6 nel catalogo: il contesto esiste nella risposta della run e viene omesso durante la navigazione.

### Il solo hash d'origine non identifica sempre il quesito da riprendere

[`startRun()`](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/ui.js) apre `#prova/<id>` senza indice. `runPage(id, initial, returnDraft)` usa, in assenza di `initial`, il primo quesito non inviato. Soltanto il ramo `q.formative` normalizza automaticamente la rotta con `/idx`.

Controesempio statico deterministico:

| Momento | Stato/rotta | Conseguenza del codice |
|---|---|---|
| Apertura della run | `#prova/R`, almeno due quesiti non inviati | Il quesito visibile è indice 0. |
| Risposta errata al primo quesito ordinario | `items[0].sent=true`, `items[1].sent=false`; nessun `q.formative` | Il feedback resta sull'indice 0, ma l'URL può essere ancora `#prova/R`. |
| Uscita verso la spiegazione | `materiale/<target>` | La pagina della run viene disposta. |
| Riapertura della rotta nuda | `runPage(R, undefined, …)` | `findIndex(q => !q.sent)` vale 1: non identifica il quesito appena lasciato. |

Questo è un **controesempio ricavato dal sorgente**, non un percorso browser osservato. La relativa prova UI resta **NOT_RUN**. Un futuro ritorno deve costruire `prova/<id>/<idx>` dalla closure della run autorizzata; non basta copiare `location.hash`, assumere indice 0 o cercare nuovamente il quesito per skill.

### «Torna al caso» e «Torna al quesito» hanno autorità diverse

Il [contesto delle risorse](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/multidiscipline/static/js/risorse-contesto.js) conserva condizioni pubbliche del modello e raccolta. `normalized()` ricodifica solo i campi ammessi; `withStudyContext()` produce la query `caso`/`raccolta`; `renderReference()` aggiunge «Torna al caso». Non è una memoria delle risposte o un'autorizzazione della run.

La pagina materiale non offre attualmente un ritorno esplicito alla run che ha originato il recupero. «Prova un problema» e «Controlla con un altro problema» chiamano invece `startRun()` e creano un'attività distinta: non sono un sostituto del ritorno.

## Mappa del consumer minimo

| Punto | Funzione/contratto attuale | Responsabilità dell'eventuale incremento |
|---|---|---|
| [Client pratica](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/practice.js) | `runPage()` possiede `run`, `id`, `idx`; `draw()` costruisce diagnosi e prerequisito. | Catturare il riferimento esatto della run e il corso già restituiti dal server. Conservare `run.course` nei link materiale/laboratorio pertinenti. |
| [Materiale e router](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/app.js) | `material()` accetta il corso; `router()` dispone la pagina precedente e richiama `runPage()` per `prova`. | Mostrare un solo ritorno chiaro quando esiste un'origine privata valida; rientrare dal router ordinario, senza riutilizzare il DOM privato della run. |
| [Ritorno nativo dal banco](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/app.js) | `returnPage` conserva pagina/focus/scroll; per `prova` il fragment è `null`, quindi la run viene riletta. | Preservare il giro annidato spiegazione → banco → spiegazione. Non sovrascrivere l'origine della run con l'unico slot già usato per il banco. |
| [Cambio sessione](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/app.js) | `changedSession()`, `visibilitychange`, `pageshow`; confronto con `draftSession`, pulizia delle bozze e reload delle pagine private. | Invalidare il riferimento di ritorno quando cambia la sessione, anche per lo stesso account autenticato nuovamente. |
| [UI condivisa](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/ui.js) | `api()`, `refresh()`, `go()` e `startRun()`; una sola istanza condivisa tramite composizione. | Usare il percorso di navigazione e le autorità esistenti. Non chiamare `startRun()` per tornare alla vecchia run. |
| [Composizione CRIC](https://github.com/AndreaMarro/ardesia/blob/f4e43d92f2568f452ea17f3b9a4c81f31f5f7dbc/officina-di-fisica/multidiscipline/frontend.py) | `_APP`, `_PRACTICE`, `compose_asset()` e whitelist `FILES`; ogni ancora deve comparire esattamente una volta. | Se si conferma la strategia di estensione composta, aggiungere solo i ganci necessari e verificare la composizione reale; preservare il client nativo firmato. |

### Candidato di soluzione da verificare prima di adottarlo

Il riferimento privato può essere un piccolo metadato di navigazione della singola history entry, associato a `draftSession`, rotta esatta `prova/<id>/<idx>` e corso d'origine. Non occorre copiare risposte, soluzioni, esiti o payload della run. Una nuova chiave di navigazione deve convivere con `cricResourceStudy` e `diary`, non sostituire l'intero `history.state`.

La scelta di trasporto va verificata nel consumer: la rotta della lezione deve restare condivisibile senza includere la run privata. Un'apertura indipendente della stessa lezione non deve inventare un'origine. Uscire deliberatamente dal recupero verso catalogo/studio o avviare un'altra attività deve interrompere il collegamento precedente. Il ritorno non deve diventare una preferenza globale «ultimo quesito».

Non estendere alla cieca il solo `returnPage`: nel codice attuale spiegazione → banco lo riassegna, e il rientro dal banco lo consuma. Senza una composizione esplicita, il giro annidato perderebbe l'origine della run. Questo è il principale caso limite del candidato minimo; non richiede un secondo database o un nuovo stato di apprendimento.

## Autorità e invarianti da preservare

Il ritorno deve passare da `GET /api/run/<id>` attraverso il router e il client attuali. In [`study.details()`](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/server/application/study.py), l'ordine è: utente richiesto; ricerca della run per ID **e utente**; diritto corrente al corso della run. La [repository SQLite](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/server/adapters/study_repository.py) applica `WHERE id=? AND user=?`. Ne derivano ospite 401, account diverso 404, proprietario senza accesso corrente al corso 403. Il riferimento locale non concede accesso.

La run conserva coppie ID/versione dei quesiti e le rilegge tramite `repo.record(id, version)`. Il ritorno deve conservare quella edizione, la risposta registrata e lo stesso tentativo; non sostituirli con il materiale pubblicato più recentemente. [`entitled()` / `can_read()`](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/server/store.py) e il [catalogo](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/server/domain/catalog.py) restano le autorità per inclusione C6 e accesso al materiale. Il parametro del corso nella rotta organizza la navigazione; non è un grant.

Il recupero in questione compare dopo un feedback errato: la risposta ordinaria è già inviata. Non occorre introdurre una nuova persistenza della risposta in bozza per quel link. Va invece preservata la bozza nativa già esistente nel giro quesito non inviato → banco → ritorno: `runPage()` la applica soltanto se modalità/stato permettono l'editing e coincidono `draftSession` e chiave `[run, idx, item, version]`.

Le modalità sigillate non espongono soluzione e feedback prima della consegna. L'incremento non deve anticiparli. Inoltre una lettura di una run d'esame scaduta può finalizzare legittimamente la consegna nel server: il contratto «nessuna nuova scrittura didattica per semplice navigazione» va provato su una pratica ordinaria non scaduta, senza impedire l'autorità temporale esistente. Il [web handler](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/server/web.py) contempla espressamente la rilettura autorizzata sul writer quando il GET deve finalizzare una scadenza.

Non usare `/api/recupero` come scorciatoia per ricostruire la pagina della run: è un consumer diverso, associato alla raccolta degli errori, e registra l'esposizione al quesito. Non inviare `/read`, risposte o nuovi `/runs` come effetto implicito del ritorno. Nessun ID di run, bozza, identità o risultato deve entrare nel token condiviso del caso, nella raccolta pubblica o negli asset.

## Cinque scenari di accettazione proposti

Tutti gli scenari seguenti sono **da eseguire**: nessun esito browser è assegnato da questa ricognizione. Il primo passo implementativo è ottenere una baseline riproducibile, registrando SHA, script, browser e stato dei registri; poi applicare la modifica minima e ripetere sullo stesso consumer.

1. **Run C6 con più quesiti ordinari, origine senza indice.** Con account sintetico autorizzato, aprire `materiale/C2-L006/C6` e usare «Prova un problema»: il consumer avvia una pratica C6 della competenza. Rispondere in modo errato al primo quesito, lasciandone altri non inviati. Aprire «Rileggi la spiegazione» e usare il nuovo ritorno esplicito. Accettazione: stesso ID run, indice 0, stesso ID/versione/risposta, corso C6; nessuna nuova run o secondo tentativo. La baseline deve distinguere omissione del corso, assenza del ritorno UI e comportamento della rotta nuda.

2. **Contenitore e libertà di navigazione.** Dalla spiegazione recuperata verificare breadcrumb C6, collegamenti a esempi/laboratorio e ritorno al corso, senza cambiare l'identità primaria del materiale C2. Aprire la stessa lezione direttamente o da un nuovo percorso: nessun ritorno privato residuo. Se si sceglie intenzionalmente «Prova un problema» o il retest, la nuova attività conserva il suo significato e non viene scambiata con la run precedente.

3. **Giro annidato e cronologia.** Run → spiegazione → banco → spiegazione → quesito, con Back/Forward e reload mirati. Il banco conserva lo stato/posizione già previsti; il ritorno esplicito resta legato all'indice originale. L'eventuale `caso`/`raccolta` pubblico resta corretto e separato. Tastiera e focus portano a un controllo visibile, senza perdita della scelta dell'indice del lettore o accumulo di listener.

4. **Identità, revoca e scadenza della sessione.** Copiare la rotta della run in ospite e in un altro account; verificare 401/404 e nessun DOM della risposta privata ripristinato. Revocare l'accesso al corso nella fixture del proprietario e verificare 403 al ritorno. Cambiare account o sessione nella stessa scheda e da un'altra scheda: riferimento privato e bozze non migrano. Una lezione aperta indipendentemente può restare leggibile secondo le sue regole; ciò non autorizza la run.

5. **Regressioni native pertinenti.** Conservare C2-Q071 numerico non inviato → banco → ritorno con valore in bozza e senza invio; conservare C1-Q027 con recupero formativo indicizzato e bozza locale. Nelle modalità sigillate restano assenti soluzione e recupero prima della consegna; consegna/scadenza continuano a usare l'autorità server. Il confronto dei registri distingue la risposta volutamente inviata, la semplice navigazione e la finalizzazione temporale legittima.

## Prove già presenti da riusare, senza attribuirne l'esito al nuovo percorso

| Sorgente | Copertura pertinente già codificata |
|---|---|
| [browser-resource-native-context.mjs](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/tests/browser-resource-native-context.mjs) | Consumer reale C1 formativo; bozza numerica C2 → banco → ritorno; run negata a ospite/altro account; uscita deliberata dal contesto pubblico. Non prova ancora spiegazione → run/C6. |
| [browser.mjs](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/tests/browser.mjs) | Materiali riusati in C6, stessa spiegazione, link `materiale/<id>/C6` e breadcrumb verso `corso/C6/lezioni`. |
| [resource-context.test.js](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/tests/resource-context.test.js) | Canonicalizzazione del solo caso pubblico, confini della history, uscite deliberate, query invalide/ambigue e rotta banco annidata. |
| [test_workflows.py](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/tests/test_workflows.py) | `test_shared_progress_remediation_and_session_idempotence`, `test_formative_return_requires_pinned_error_owned_practice_and_current_session`, `test_exam_format_grading_edits_expiry_and_no_early_solution`, `test_accounts_access_restart_and_other_device`. Autorità, riuso, isolamento, scadenza e nessuna soluzione anticipata. |
| [test_resource_composition.py](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/tests/test_resource_composition.py) | Ganci di composizione, import condivisi e sintassi. L'eventuale nuovo hook richiede una controprova pertinente, senza duplicare il client. |

## Consegna al prossimo agente

Prendere ownership solo dopo la chiusura dell'incremento corrente. Primo lavoro: riprodurre lo scenario 1 nel consumer composto sul canone allora effettivo e fotografare il percorso e i registri. La scelta del trasporto privato deve essere risolta provando lo scenario annidato, non aggiungendo campi al protocollo del caso pubblico. Conservare il controesempio statico come motivazione; produrre nuove ricevute RED/GREEN prima di dichiarare corretto il comportamento. Nessuna modifica editoriale, commerciale, di pubblicazione o del modello scientifico è necessaria per questo incremento UI.
