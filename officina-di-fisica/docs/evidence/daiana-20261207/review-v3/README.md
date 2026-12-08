# CRIC · Revisione rapida, completa e riprendibile per persona

## Mandato e stato del checkpoint

Andrea chiede un sistema più veloce che mostri la candidata corrente, identifichi chi osserva, incoraggi critiche e idee dettagliate e conservi ciò che resta da guardare o provare, anche passando tra dispositivi. Il nuovo mandato estende lo strumento della revisione; non approva le alternative didattiche o il corpus DRAFT.

Base applicativa: `f4135b271ce9f4e027cc011c20194220b2473dbd`, già pubblicata nella preview protetta della [PR #391](https://github.com/AndreaMarro/ardesia/pull/391). Il ramo canonico di prodotto resta `officina-di-fisica`, osservato a `77ce411db3b95afd45cb2a3ebe51588cbdded07c`. La nuova versione applicativa è `cric-review-20261207.3`.

**Riprova dell'8 dicembre completata sulla correzione `a6ec349bbe8bf86b3e22fd4b601d6b62ad7b19ce`.** Il deployment protetto `dpl_FhrCuMMeMfASRr9pfV8FPYB6XWyW` è READY; manifest, backend e file dell'annotatore corrispondono alla SHA. Il collegamento https://cric-revisione-v3-andreamarro.vercel.app/daiana/ e l'alias storico conservano i grant precedenti. Il parametro privato di accesso resta escluso da Git.

**Esiti terminali sulla nuova candidata applicativa:** 27 check SUCCESS e due FAILURE. L'intero job principale `collaudo` è PASS: 346/346 JavaScript, 2/2 contratti e 149/149 Python. Il consumer ripete due volte recupero ed export e verifica una sola annotazione con stesso ID, immagine e punto, nel browser e nel backend. Hygiene è PASS. Restano aperti corpus evidence (924 test, 15 failure, 27 errori) e accesso alla lente nel test C6 WebKit tablet; il precedente C1 WebKit passa su questa candidata. Non viene dichiarata verde l'intera pipeline.

La [ricevuta della riprova](retry-20261208.json), l'[estratto CI](retry-ci-success.txt) e la [schermata recuperata](retry-20261208-annotazione.jpg) documentano il nuovo risultato. Nel browser HTTPS è stato caricato un JPEG, aggiunto un punto e conservata una sola osservazione. Due riaperture e gli export JSON/HTML restituiscono una sola annotazione con testo, immagine e segno. L'app normalizza l'immagine in PNG: i pixel decodificati coincidono esattamente con il JPEG scelto; il dossier incorpora gli stessi dati del backup. I codici personali restano esclusi. La prova ha anche trovato e corretto il duplicato causato dalla normalizzazione dell'URI vuoto del pannello hub in un indirizzo fittizio. Le copie storiche già prodotte restano conservate, senza deduplica distruttiva.

La [prima ricevuta di pubblicazione e CI](publication.json), `sources-sha256.json` e `local-checks.json` restano prove storiche delle rispettive SHA. La prima interruzione hosted e il limite locale del binario Chromium non sono stati trasformati retroattivamente in PASS: la riprova HTTPS e la CI successiva hanno evidenze proprie. Nessun merge o rilascio pubblico è implicito.

Andrea riferisce che Daiana ha già svolto la revisione precedente. Alla richiesta del suo JSON o dossier HTML ha risposto «dopo»: i suoi riscontri non sono stati inventati, importati o usati come esito dei collaudi. Il collegamento precedente funzionante era sull'host immutabile del deployment v2; gli archivi locali su quell'origine restano da esportare lì. Copiare il vecchio modulo su una nuova origine non trasferisce i dati del browser.

## Risultato raggiungibile dal revisore

L'ingresso `/daiana/` e `/daiana/revisione.html` apre la nuova revisione. Il quaderno precedente è conservato in `/daiana/quaderno-precedente.html`; il questionario v2 rimane in `/daiana/sessione.html`. La [guida rapida](../../../../preview/daiana/guida-rapida.html) descrive la sequenza, i tipi di prova, la critica motivata, gli appunti visivi, la pausa e il cambio di dispositivo.

1. La persona indica nome o pseudonimo e punto di vista. Sono informazioni dichiarate, non una verifica anagrafica. L'identificatore stabile è quello dell'account Core.
2. **Rapida** propone 20 schede con prove concrete: ingressi, un campione nativo per corso, due alternative R1.2, un PDF, una voce editoriale e un'idea. Non impone una durata o il completamento dei sei corsi.
3. **Completa** e **Tutto il materiale** espongono l'indice intero, ricercabile e filtrabile per corso, area e stato. Il corpus si carica quando serve; la vista contiene al massimo 24 schede alla volta.
4. **Apri**, **Ho guardato**, **Ho provato**, **Da riprendere** e i feedback hanno significati distinti. L'apertura non equivale a lettura o riuscita; una raccolta o un PDF non completa i suoi contenuti. Le conferme possono essere corrette e gli eventi precedenti restano conservati.
5. La persona descrive episodio, attesa, effetto e proposta. Può segnalare un problema, una parte poco chiara, un'idea o qualcosa da conservare. Testo, selezioni, punti, aree, disegni e schermate accompagnano una risorsa e una versione precise.
6. La bozza si conserva sul dispositivo e va in coda al servizio. Il messaggio distingue salvataggio locale, invio pendente, conferma online, conflitto ed errore. Il codice personale permette di riprendere il medesimo profilo; non è inserito nell'URL o nel dossier.
7. Il backup JSON conserva dati, eventi, bozze e immagini; il dossier HTML si legge nel browser e include le prove visive. I riscontri di persone diverse restano separati. La consegna del dossier al coordinatore è esplicita; non vengono spedite email o messaggi.

## Inventario e copertura

L'inventario deriva dal loader e dal filtro dei contenuti pubblicati nel runtime, confrontati con un database temporaneo isolato. Non deriva dalla sola presenza di file. I conteggi rappresentano gruppi differenti e non vengono sommati in una percentuale di qualità o di completamento del patrimonio.

| Gruppo | Elementi |
| --- | ---: |
| Corsi nativi | 6 |
| Risorse native uniche | 985 |
| Lezioni / esempi / quesiti | 56 / 117 / 606 |
| Esperienze / banchi / laboratori / metodo | 181 / 10 / 5 / 10 |
| Quesiti di simulazione inclusi nei 606 | 93 |
| Fascicoli PDF nativi | 13 |
| Ingressi di strumenti in uso libero | 11 |
| Elementi della banca editoriale DRAFT | 4.913 |
| Materiali recuperati / pagine R1.2 | 4 / 3 |
| Schede della mappa / selezione rapida | 109 / 20 |

C6 riusa i materiali degli altri corsi: gli identificatori non vengono duplicati. Il catalogo ordinario C6 restituisce 892 voci; i 93 quesiti delle tre simulazioni si consultano attraverso i fascicoli o la simulazione, non tramite la pratica singola che li rifiuta. Le attività di metodo usano il loro percorso dedicato. Le capacità riservate all'autore sono descritte come tali, senza offrire comandi amministrativi al revisore.

Il dataset editoriale usa 4.913 record. Una sua voce figura anche nel campione rapido con lo stesso ID: dopo la deduplicazione, l'indice espanso contiene 6.006 schede, comprendenti livelli differenti. I contatori dell'interfaccia dichiarano gli stati della selezione visualizzata; non certificano efficacia didattica o approvazione scientifica.

## Persistenza e scelte tecniche

La revisione riusa `users`, la sessione Core `astra_session` e l'archivio SQLite/libSQL già previsto dall'installazione. Non viene introdotta una seconda autorità di sessione o un altro servizio dati. In modalità `verifica`, iscrizione e ripresa mantengono i diritti di lettore: il ruolo dichiarato nel questionario non attribuisce privilegi di autore.

Le tabelle del modulo sono additive e create nella stessa transazione del Core. Non aumentano la versione globale delle migrazioni: il precedente deployment deve poter riaprire lo stesso archivio. Il codice di ripresa generato contiene 160 bit casuali; sul servizio resta soltanto la sua impronta. La rotazione sostituisce il codice precedente mantenendo le sessioni già aperte.

La coda locale precede l'invio; ogni record usa revisione attesa e ricevuta idempotente. Un invio con risposta persa può essere ripetuto. Due modifiche concorrenti conservano una variante esplicita. Le scritture automatiche non riscaricano l'intero archivio a ogni carattere; la lettura completa avviene all'avvio, alla ripresa e alla sincronizzazione esplicita. Gli allegati viaggiano in parti limitate, con controllo dell'impronta e proprietà del profilo.

Se un'altra scheda cambia persona, il vecchio client conserva la propria copia esportabile e sospende la scrittura. L'asserzione dell'identità attesa protegge anche letture e download da una corsa tra verifica della sessione e richiesta successiva. Le annotazioni v3 hanno database e canali separati per profilo; l'archivio v1/v2 conserva il comportamento precedente.

L'importazione esegue una validazione completa prima delle fasi di scrittura. Un'interruzione successiva, per esempio esaurimento dello spazio, è dichiarata come possibile importazione parziale; i dati esistenti e il file originale rimangono recuperabili. Un backup di un'altra persona non viene riattribuito al profilo corrente.

## Evidenze e limiti della verifica

- [Percorso completo v3](browser-workspace.json): 10 scenari con API reale, due persone, ripresa da contesto inizialmente vuoto, interruzione di rete, screenshot, confronto byte per byte delle immagini, dossier e tastiera.
- [Impronte UI](ui-sha256.json), [mappa desktop](review-map-desktop.png) e [scheda a 320 px](review-dialog-320.png).
- [Percorso v2 conservato](browser-legacy-session.json): questionario, vecchi appunti, annotazioni e ripristino su un'origine verificata vuota.
- [RED del collegamento da tastiera](browser-workspace-red-anchor.json): un anchor di navigazione veniva scambiato per ID di materiale. Correzione osservata nel percorso finale.
- [RED della fixture immagini](browser-workspace-red-fixture.json): il confronto iniziale non considerava l'etichetta vuota aggiunta dal normalizzatore. La controprova mantiene confronto integrale dei byte e dei segni semanticamente equivalenti.

I test usano dati sintetici e Chromium. Le viste a 320, 390 e 768 CSS px e la simulazione touch non sono prove su telefoni fisici, Safari o lettori di schermo reali. Il browser della fixture viene installato fuori dal repository; il wrapper Chromium preesistente era privo del binario e il CDN di Playwright ha restituito 403. Il fallback pubblico da npm ha permesso i collaudi di interazione senza modificare protezioni del prodotto.

Il riepilogo macchina delle prove e la ricevuta della pubblicazione completano questo checkpoint. I risultati storici del corpus, della revisione v2 o di altre SHA non vengono attribuiti al nuovo candidato.

## Prossimo lavoro utile

1. Isolare i due controlli residui della nuova ricevuta: accesso alla lente C6 su WebKit tablet ed evidenze del corpus non allineate al runtime. La prova hosted degli allegati è completata; non ripeterla come attività pendente e non confonderla con prove fisiche su ogni dispositivo o con l'approvazione del corpus.
2. Quando Andrea fornisce il backup precedente, incorporare i riscontri di Daiana con attribuzione, versione, segni e immagini verificabili; non richiederle di rifare attività già documentate.
3. Raccogliere episodi da persone con ruoli e dispositivi reali diversi. Lasciare distinti non osservato, non provato, bloccato e giudizio espresso.
4. Scegliere poche correzioni in base a impatto, evidenze e frequenza tra chi ha effettivamente incontrato quella parte. Far riprovare lo stesso scenario dopo la modifica, mantenendo la versione precedente come riferimento.

La raccolta dei riscontri e il miglioramento dell'esperienza restano distinti dall'accettazione delle edizioni scientifiche e dal lancio pubblico.
