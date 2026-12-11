# Riprendere il libro dopo la prova C2

Registrazione: 2026-12-11T09:01:29.804761+01:00. Responsabile: AndreaMarro; implementazione `mobile_journey_test`, review e integrazione `root`. Base `b15805900b869be44abea4a886c00eddae567343`; ultima vetrina pubblica verificata `4e1102b246f793ec2f5bfe6250ffebd2dedb9335` (#423).

## Problema osservato

Nelle prove pubbliche a 390 × 844 px dell’11 dicembre 2026, WebKit e Chromium aprono la landing, le pagine autentiche 72 e 73, la prova C2 e la spiegazione. Tornando al libro mediante il collegamento o Indietro, il lettore si ritrova alla copertina. La prova dichiara che non salva un tentativo personale: la perdita osservata riguarda l’orientamento della lettura. Home, prova C2 e controller serviti coincidono con gli hash della base #423. `live-observation` contiene il protocollo, la ricevuta e tre schermate selezionate; le altre immagini restano nell’archivio di lavoro originale.

## Correzione circoscritta

Il controller esistente conserva soltanto apertura e indice della pagina nella sessione della scheda, con la chiave `cric-book-preview:v1`. Non scrive niente al primo accesso; ricorda apertura, cambio pagina e chiusura volontaria. Il ritorno da C2 e Indietro riprendono la stessa pagina; una chiusura esplicita resta chiusa. Il valore letto deve avere un booleano e un indice intero entro le tre pagine. Dati non validi o storage negato lasciano funzionare l’anteprima dalla copertina.

`history.state` da sola coprirebbe Indietro, ma non il collegamento da C2 che crea una nuova voce di navigazione. Propagare una query fra i link aggiungerebbe un contratto di navigazione. La preferenza temporanea è limitata a due valori di interfaccia: nessun diario, risposta o dato personale viene creato. Non si aggiungono cookie o richieste esterne. Cambia un solo file pubblico su 27: `assets/anteprima.js`.

## Prove e limiti

`audit.cjs` usa due siti HTTP isolati ricostruiti dai manifest. La prima esecuzione conclude 11 dei 12 casi; l’ultima cattura senza JavaScript in Chromium incontra un timeout nello scorrimento del protocollo. Script, log e risultato sono conservati in `verification-first-attempt`. La controprova del solo caso mancante, dopo aver reso istantaneo lo scorrimento usato per ispezionare le immagini native, conclude 1/1 PASS in `verification-nojs-followup`. Il controller candidato rimane byte identico. Gli altri undici casi non vengono rieseguiti.

I dodici casi previsti hanno quindi esito conclusivo: due controesempi confermano il difetto della base, dieci verificano la candidata. Per entrambi i motori: ritorno alle pagine 72 e 73 mediante collegamento, Indietro e ricarica; chiusura volontaria; primo accesso in contesto vuoto; posizione non valida; storage negato; percorso nativo senza JavaScript. Nessun errore pagina/console/HTTP, overflow, richiesta esterna o metodo diverso da GET/HEAD nei casi conclusi. La review indipendente mantiene una ricevuta separata.

Senza JavaScript si vedono le tre pagine originali e la spiegazione nativa; non si promette di memorizzare una pagina selezionata. Con storage disabilitato la navigazione funziona, ma la posizione non si conserva. L’apertura della spiegazione C2 non viene memorizzata. Questa prova automatica non è un collaudo umano, una prova su telefono fisico, un accesso da iscritto o un’adozione del manuale integrale. La pubblicazione corrente resta la base fino al normale rilascio del coordinatore.

## Riproduzione

```sh
python3 build.py /percorso/nuovo-output
PLAYWRIGHT_PATH=/percorso/node_modules/playwright node audit.cjs /percorso/base /percorso/candidata /percorso/nuove-prove
```

Il build concatena `orientamento-fonti-20261211`, verifica il suo manifest, sostituisce un solo asset e confronta tutti e 27 gli hash. `AUDIT_ENGINE` e `AUDIT_CASE` consentono di ripetere una sola prova; il rapporto dichiara soltanto i casi realmente eseguiti. La variante mancante è stata verificata con `AUDIT_ENGINE=chromium AUDIT_CASE=no-javascript`.

I primi tentativi pubblici avevano selettori errati che includevano frecce nascoste dal nome accessibile: errori del collaudo, non del prodotto. Il fetch Python iniziale aveva una catena CA locale indisponibile; curl di sistema ha mantenuto la verifica TLS. Un checkout completo è fallito su blob non disponibili della copia parziale e si è annullato; il checkout sparse isolato è pulito. Nessuna produzione o storia degli studenti è stata modificata.
