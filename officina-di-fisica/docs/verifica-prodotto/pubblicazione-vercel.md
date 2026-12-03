# Pubblicazione HTTPS di Officina di Fisica

## Contratto di accettazione registrato prima del codice

Il servizio pubblica la stessa applicazione del ramo officina-di-fisica. Il visitatore apre il catalogo, il lettore apre un proprio quaderno e riprende un tentativo, l’autore ritrova i propri file. La promozione richiede una prova con una sessione conservata attraverso due distribuzioni.

| Confine | Verifica richiesta |
| --- | --- |
| Provenienza | Registrare commit, albero, deployment di prova e produzione. Verificare la release sulla destinazione effettiva. |
| Archivi | Isolare collaudo e produzione. Ripetere l’inizializzazione senza sostituire dati editoriali, risposte, account o storico. |
| Accessi | Esercitare catalogo anonimo, quaderno di prova, logout, due identità, accesso autore e prove C6. Disabilitare il biglietto desktop sul server remoto. |
| Risorse | Consegnare figure e PDF tramite il controllo di accesso canonico. Conservare allegati e fascicoli rigenerati fuori dal filesystem temporaneo. |
| Percorso didattico | Aprire lezione, banco 3D, alternativa testuale, recupero e quaderno agli stessi indirizzi. Controllare focus e navigazione con tastiera. |
| Dispositivi | Eseguire Chromium, WebKit e Firefox. Indicare sistema, viewport, input, riduzione del movimento e hardware effettivo per ciascuna evidenza. |
| Ripristino | Il ritorno alla distribuzione precedente conserva la base dati. Le migrazioni devono rimanere compatibili con il codice precedente. |

La validazione su telefono fisico è rinviata per decisione del proprietario. La validazione con studenti richiede osservazioni indipendenti. Il verbale indica separatamente prove eseguite e verifiche aperte.

## Esercizio del servizio

Il progetto Vercel `officina-di-fisica` ha la regione di esecuzione `dub1`. La funzione Python usa le rotte dell'applicazione locale. La CDN pubblica solo gli asset di `static/`, esclusa `figures/`. Figure, allegati e fascicoli passano dal medesimo controllo di autorizzazione di ogni installazione. La ricerca mantiene intatti i parametri dell'URL.

Per la produzione e le preview si collegano due risorse Turso distinte. URL e token appartengono all'ambiente Vercel corrispondente. Con le due variabili `TURSO_DATABASE_URL` e `TURSO_AUTH_TOKEN` già esportate nel terminale privato, l'operatore installa `requirements.txt` in un ambiente Python 3.12 ed esegue `python tools/prepara_archivio_cloud.py --provision`. Ripete l'operazione a ogni nuova edizione. L'inizializzazione usa i soli sorgenti editoriali distribuiti. Per un archivio esistente le migrazioni conservano bozze e versioni precedenti. Il livello di schema è salvato in `settings.hosted_schema` perché il servizio gestisce direttamente `PRAGMA user_version`.

Il database primario riceve le scritture transazionali. Prima di ogni lettura autorizzata la funzione sincronizza una replica privata nella directory temporanea dell'istanza. Un errore di sincronizzazione interrompe la richiesta. Allegati e PDF generati sono salvati in parti ordinate nella stessa base dati. Una rigenerazione termina quando il file è durevole. L'hash del pacchetto Chromium precede l'esecuzione e la stampa usa il protocollo DevTools su loopback. PDF e figure restano utilizzabili dal browser dello studente senza installare Chromium.

Per assegnare o cambiare le credenziali dell'autore, usare `ASTRA_HOSTED=1 ASTRA_DATA=/tmp/officina-operatore python app.py password-autore` con le credenziali del database della destinazione scelta. Il comando legge la password dal terminale. Il biglietto generato dal launcher Mac è riservato all'installazione locale. Prima di una migrazione amministrativa, creare un backup privato dell'archivio interessato. I quaderni e le credenziali sono esclusi dai sorgenti, dalle prove pubbliche e dai pacchetti.

## Promozione e ripristino

Dalla cartella dell'app sul commit pulito, collegare il progetto corretto con `vercel link --project officina-di-fisica`. Distribuire con `vercel deploy --target=preview`. Verificare la ricerca, due identità distinte, la ripresa del tentativo, il recupero e la rigenerazione di un PDF. Per la produzione usare `vercel deploy --prod --skip-domain -e OFFICINA_COMMIT=<SHA>` e verificare sul deployment esatto `/api/health`, il commit e il percorso autenticato. `vercel promote <URL-verificato>` assegna il dominio pubblico. Lo stesso comando può riassegnare la distribuzione precedente compatibile mantenendo l'archivio durevole.

Per il collaudo di una distribuzione impostare `OFFICINA_BASE_URL`, `OFFICINA_COMMIT_ATTESO` con la SHA completa della release autorizzata da verificare e `OFFICINA_TEST_COMMIT` con la SHA del codice del test. Eseguire `node tests/browser-pubblicazione.mjs chromium`, `firefox` o `webkit`. I profili `--telefono`, `--tablet` e `--senza-webgl` esercitano il layout e l'alternativa piana. Con `chromium --webgl` il test richiede anche un canvas attivo e misura i pixel che cambiano fra l’inversione del moto e l’arrivo. La suite registra dimensioni, motore, letture dello strumento, focus e screenshot. La pipeline HTTPS esercita anche Edge sul runner Windows. I profili touch locali usano emulazione. La riuscita di una navigazione non misura l'apprendimento.

### Versione attesa, smoke e provenienza del test — 2 dicembre 2026

Il [workflow HTTPS](../../../.github/workflows/officina-https.yml) mantiene
separate due prove:

| Avvio | Contratto | Cosa può dimostrare un PASS |
| --- | --- | --- |
| Push canonico nei percorsi già configurati | `release`, SHA attesa uguale alla SHA del push | Il dominio dichiarava quella versione prima e dopo il percorso misurato. Se il deploy non è ancora avvenuto, il controllo fallisce dopo l'attesa limitata. |
| Avvio manuale | `release`, input obbligatorio `expected_commit` | Il percorso sulla distribuzione esplicitamente richiesta, non soltanto sulla versione trovata online. L'input identifica la release; il branch selezionato identifica il codice del test. |
| Pull request nei percorsi già configurati | `smoke`, nessuna SHA attesa | Il percorso sulla release pubblica osservata. Non verifica la distribuzione della candidata PR. |

Da terminale la modalità predefinita è `release`. Sostituire il valore tra
virgolette con la SHA completa della distribuzione già autorizzata:

```sh
OFFICINA_BASE_URL=https://officina-di-fisica.vercel.app \
OFFICINA_COMMIT_ATTESO="<SHA della distribuzione da verificare>" \
OFFICINA_TEST_COMMIT="$(git rev-parse HEAD)" \
node tests/browser-pubblicazione.mjs chromium
```

Una SHA assente, abbreviata o malformata è un errore di configurazione prima
di importare i driver browser o aprire il quaderno di prova. Il modo `smoke`
richiede `OFFICINA_HTTPS_MODE=smoke` esplicito e rifiuta una SHA attesa;
push e dispatch non possono degradare a smoke. Non usare uno smoke come
condizione sufficiente per promuovere una distribuzione.

La ricevuta JSON conserva tipo di verifica, esito e fase, SHA attesa, prima
e ultima SHA osservata prima del percorso, SHA riletta dopo il percorso,
SHA dichiarata del codice del test e impronte SHA-256 dei due file eseguiti.
Se il test locale non riceve `OFFICINA_TEST_COMMIT`, il campo resta `null`:
le impronte dei file sono comunque presenti, senza inventare una provenienza
Git. In caso di errore si conserva una ricevuta FAIL; i campi delle osservazioni
non effettuate rimangono `null`. `/api/health` espone il valore `OFFICINA_COMMIT`
configurato nel deployment: il confronto non sostituisce la verifica della
provenienza degli asset o del tree distribuito.

I filtri PR/push restano invariati. In particolare, una modifica soltanto al
consumer `multidiscipline/**` non fa partire questo workflow: assenza di run
significa NOT_RUN. Il workflow prodotto verifica il codice applicativo con
prove proprie. Nessun trigger di deploy, promozione o approvazione editoriale
è aggiunto da questa correzione. [Contratto locale, RED/GREEN e limiti](../evidence/https-version-20261202/README.md).

## Evidenze sul dominio pubblico

La prima distribuzione candidata verificata espone il commit `387cbad7cf8cf9b4acdd1f48c30b67856d0e8025`. La ricerca «lente» restituisce 18 materiali. Due quaderni di prova hanno conservato letture e preferenze distinte. Il test ha confrontato i 13 PDF scaricati con le rispettive impronte e ha rigenerato C6 in produzione. Nel recupero, il passaggio da 4 s a 11 s cambia il 3,53% dei pixel del canvas alla risoluzione misurata. Il valore finale è −2 m, con distanza percorsa 26 m, anche nella tavola per telefono. [Risultati e configurazioni](prove/pubblicazione/risultati.json) · [Desktop](prove/pubblicazione/pista-desktop.png) · [Telefono emulato](prove/pubblicazione/pista-telefono.png)

Il test `tests/browser-pubblicazione-banchi.mjs` confronta il catalogo online con i 181 ID dell'edizione e misura entrambe le configurazioni di riferimento di ciascun banco. Percorrere una volta il test normale e una volta `--senza-webgl` con `OFFICINA_BASE_URL` impostato sul dominio HTTPS. Ogni esecuzione salva ID, lezione, corso, valori strumentali e riferimenti confrontati.

Una controprova con quattro quaderni in parallelo ha rilevato una contesa nelle transazioni interattive del driver. Le richieste di lettura di un tentativo ora usano una replica sincronizzata. Una scadenza che richiede la consegna viene riverificata sotto transazione di scrittura. Nella stessa istanza i writer attendono il proprio turno prima di entrare nel driver nativo. Durante una transazione il catalogo si può leggere dalla replica sincronizzata sotto lock fino alla prima modifica. In preview quattro quaderni hanno aperto, inviato e ritrovato la propria risposta nello stesso intervallo. Il comando ripetibile è `python3 tests/quaderni_https.py` con `OFFICINA_BASE_URL` impostato sul servizio da provare.

### Allegati e importazioni di grandi dimensioni

Il limite dell'editor è 4 MiB per allegato e 40.000.000 byte per richiesta JSON di importazione. Sul web, il client autore suddivide i lotti grandi in parti da 256 KiB. La sessione, la lunghezza, la posizione delle parti e l'impronta SHA-256 vengono verificate prima dell'operazione editoriale. Un invio finale ripetuto restituisce lo stesso esito. Il logout invalida i trasferimenti pendenti dell’autore. L'esportazione legge un’unica versione del documento e controlla l'impronta prima di consegnare il file JSON nel formato `astra/1`.

In preview è stata caricata una vera immagine PNG da 4.002.288 byte. La richiesta JSON equivalente misura 5.336.395 byte. Il download conserva tutti i byte. L’archivio esportato da 6.537.183 byte conserva l’immagine e supera la verifica d’importazione per i 991 materiali. [Misure del trasferimento](prove/pubblicazione/allegato-grande.json)

### Collaudo della candidata in preview protetta · 3 dicembre

La destinazione di prova è la preview del progetto `officina-di-fisica`, con il proprio archivio. Dall’elenco delle variabili si verificano gli ambienti assegnati. Confrontare in privato anche gli hostname effettivi dei due archivi. Conservare solo l’esito di questa verifica. Prima dell’upload, preparare da Git i file necessari al runtime e alla build. Le esclusioni `/editorial/` e `/tools/corpus_engineering/` in `.vercelignore` partono dalla radice. Il modulo applicativo `server/editorial/service.py` deve essere incluso. Una preview con il pattern generico `editorial` terminava la build ma rispondeva 500 già su health. [Regressione del pacchetto](../../tests/test_hosted_package.py).

La suite HTTPS accetta `OFFICINA_PREVIEW_STORAGE_STATE` per una preview protetta. Puntarlo a uno stato Playwright temporaneo, ristretto al dominio della preview e contenente il solo cookie di protezione rilasciato al collaudo autorizzato. Il test esegue il login demo dell’app e confronta `OFFICINA_COMMIT_ATTESO` prima e dopo il percorso. Trattare il file come una credenziale ed eliminarlo a fine prova. Il dominio pubblico mantiene il proprio controllo di versione. [Ricevute di candidatura e ripristino](https://github.com/AndreaMarro/ardesia/tree/docs/cric-launch-radar-20261202/officina-di-fisica/docs/evidence/launch-20261203).

### Fascicoli del 3 dicembre

Per un utente con diritto di accesso, la route composta usa il fascicolo del pacchetto quando lo stamp corrisponde al fingerprint del contenuto corrente. Il Core continua a verificare utente, diritto ed edizione prima della risposta. Dopo la pubblicazione di un’edizione personalizzata, quella edizione richiede il proprio fascicolo. [Test di consegna e revoca](../../tests/test_hosted_pdf_delivery.py).

La stampa ospitata legge Open Sans dalla directory del browser fissato e i caratteri del prodotto dalla configurazione Fontconfig. DejaVu Sans completo copre anche gli esponenti con segno e i pedici in prosa. Il file originale della release 2.37, SHA-256 `7da195a74c55bef988d0d48f9508bd5d849425c1770dba5d7bfc6ce9ed848954`, è incluso con la relativa licenza. Prima della promozione, confrontare con il pacchetto i tredici download autorizzati. Nella rigenerazione Linux verificare pagine, i dodici titoli C6, il meno in apice negli esempi e la leggibilità delle figure. [Release DejaVu](https://github.com/dejavu-fonts/dejavu-fonts/releases/tag/version_2_37) · [Configurazione](../../multidiscipline/fonts.conf) · [Ricevute di stampa](https://github.com/AndreaMarro/ardesia/tree/docs/cric-launch-radar-20261202/officina-di-fisica/docs/evidence/launch-20261203).
