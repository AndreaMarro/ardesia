# Regia Paperclip e ricevuta di collaudo

10 dicembre 2026 · situazione alle 14:25, ora italiana. La candidata in prova contiene il commit `c3b6a47ca`. La sezione dedicata a GitHub distingue le esecuzioni interrotte dal controllo dell’edizione finale.

## Spesa e riserve

| Ambito | Importo o conteggio | Riscontro |
|---|---:|---|
| Tetto aziendale Paperclip | 12 USD | Politica aziendale attiva |
| Tetto progetto CRIC | 10 USD | Politica del progetto |
| Tetto della campagna di rilascio | 5 USD e 64 ammissioni | 48 ammissioni registrate nel libro della campagna |
| Consumi della campagna riconciliati | 1,255061 USD | 43 ricevute terminali con identificativo di risposta, modello, token e coincidenza fra ricevuta e ammissione |
| Riserva della campagna | 0,625 USD | Cinque ammissioni aperte in contabilità, tre senza ricevuta e due con ricevuta incompleta |
| Riserva pregressa | 0,508 USD | Registrata separatamente dalla campagna corrente |
| Totale aziendale registrato | 3,5576144 USD | Il contatore comprende prezzi stimati. L’estratto copre 284 eventi, di cui 252 classificati come stimati. La fattura del fornitore resta da riconciliare |
| Anomalie di contabilità aziendale | 21 eventi senza prezzo e 2 run senza ricevuta | Ripetuto il recupero su tutti i 23 identificativi. Nessuna riga ha acquisito una ricevuta valida |

Gli importi aziendali includono più attività. Sommarli al totale della campagna conterebbe due volte consumi già compresi. I rinnovi delle prove browser e i riesami locali hanno usato GitHub Actions e la quota Codex nativa già disponibile. Il registro Paperclip ha mantenuto 48 ammissioni. Gli eventuali costi dell’infrastruttura GitHub non sono riportati da questo registro.

Per Turso, la decisione dell’utente delle 13:40 mantiene il piano gratuito. L’upgrade è stato declinato e nessun importo Turso è stato addebitato per questa decisione.

## Agenti e proprietà del lavoro

La rosa CRIC comprende 18 specialisti e il coordinatore Astra. L’API li mostrava tutti disponibili. Il registro della giornata documenta eventi espliciti di riattivazione per Onde e ottica, Runtime e infrastruttura, Didattica e materiali, Design e frontend. Documenta anche rilasci di vincoli di budget per Revisore A, Revisore B e Astra. La disponibilità degli altri specialisti è stata verificata sul loro stato corrente.

Il Codex già titolare di AND-268 ha completato la propria implementazione con codice di uscita 0. Un precedente tentativo amministrativo era terminato con HTTP 422 prima di avviare l’inferenza. È stata riutilizzata la patch del titolare. AND-269–272 sono passati alla revisione con proprietà disgiunta dei file scientifici. I riesami A e B sono stati serializzati con il mutex di quota dopo la verifica della finestra nativa, e riguardano il delta affidato a ciascuno. I due riesami sulla correzione di Stevino sono entrambi favorevoli. [Revisione del calcolo di Stevino](https://github.com/AndreaMarro/ardesia/commit/0aeaa0f18f7da98eb53745b908d7a36ce8497c49)

Il servizio in background legge il run ufficiale tramite l’API pubblica GitHub con il client TLS di sistema. Il presidio ha riscontrato lo stato effettivo `in_progress` e la SHA `ce4ef083a` dopo la correzione del collegamento.

Il confronto ripetuto sulla candidata finale copre 129 schede e 2.004 stati in 20 gruppi. Nei dieci apparati C2 sono state rieseguite 40 prove di attività e 188 prove al limite. Le 94 proiezioni native sono passate da 23 interferenze a zero. Il calcolo separato ha verificato 140 stati geometrici. [Correzione delle etichette C2](https://github.com/AndreaMarro/ardesia/commit/c3b6a47ca14f3dec91f54a7f7e9d780386bdd10c)

Il revisore A ha approvato il controllo delle 12 fonti matematiche dopo un test che modifica intenzionalmente una fonte e ne verifica il rifiuto. Il revisore B ha approvato la procedura di ricezione dopo il controllo del mutex, dei tentativi GitHub, del padre Git e di tutti i digest. Sulla generazione storica la procedura ha letto 219 pacchetti, 9.987 casi e 711 file verificati. Sul run corrente ha correttamente rifiutato la consegna durante l’esecuzione.

## Esecuzioni GitHub

| Esecuzione | Oggetto | Esito |
|---|---|---|
| [48533232067](https://github.com/AndreaMarro/ardesia/actions/runs/48533232067) | Primo produttore, precedente alla correzione del richiamo dello studente | Interrotto. Artefatto parziale 16400269097, 59.767.604 byte, SHA-256 `a14bc6d4c9e539dafa93613799a747054f3f49ed0239e03b2c17b6182daaff78` |
| [48536504293](https://github.com/AndreaMarro/ardesia/actions/runs/48536504293) | Secondo produttore, precedente alla correzione delle etichette C2 | Interrotto. Artefatto parziale 16402947807, 51.396.487 byte, SHA-256 `6d925da79602db30a678eba4f565c5fc9cf6ba77ba75b97acc3012f08479f396` |
| [48539052210](https://github.com/AndreaMarro/ardesia/actions/runs/48539052210) | Produttore della candidata, richiesta `ce4ef083a`, impronta `b9fa19b68afb957a16c10ac27bef8a5e2e0498ee6e75b0d646dd741b1e5409ee` su 534 file | Successo. Artefatto 16403849414, 100.313.609 byte, SHA-256 `69e23634fa5cfc48766194862ea552c6d6efd33e282364ec819fa825e839d2c9` |
| [48541110057](https://github.com/AndreaMarro/ardesia/actions/runs/48541110057) | Prima richiesta di preintegrazione sulla SHA delle prove `558183d0f` | Sostituita mentre era in coda, zero job avviati |
| [48543735505](https://github.com/AndreaMarro/ardesia/actions/runs/48543735505) | Preintegrazione sulla SHA `5cc2096e9` con verifica delle 12 fonti degli oracoli matematici | Interrotta dal gate del registro. Sei chiusure C1 facevano ancora riferimento alla precedente edizione. Artefatto parziale 16403868041 |
| [48545329528](https://github.com/AndreaMarro/ardesia/actions/runs/48545329528) | Preintegrazione sulla SHA `71e8005c2` con i sei ID verificati e le chiusure originali archiviate. Il registro è immutato per tutti gli input del browser | ETL completa e incrementale concordi, coesistenza riuscita. Suite interrotta da tre errori del controllo sui file di test congelati |
| [48551098428](https://github.com/AndreaMarro/ardesia/actions/runs/48551098428) | Preintegrazione sulla SHA `7f4fb6935`. Otto suite storiche ripristinate byte per byte | Superata. Il runner ha eseguito 940 test, verificato la coesistenza e costruito il pacchetto riproducibile |

La richiesta originaria di anteprima identifica il registro effettivamente letto dal produttore. La richiesta di preintegrazione identifica il nuovo digest del ledger scientifico. Il confronto esclude solo il riferimento a quel ledger e richiede uguaglianza di ogni altro campo del registro, quindi controlla nuovamente tutti gli ID e i pacchetti.

## Ricezione e integrazione nella candidata

Il ricevitore ha acquisito da GitHub il bundle compatto di 1.139.023 byte. Sotto mutex ha verificato l’identità e l’esito di entrambi i run, il tentativo di esecuzione, i digest degli artefatti, il padre Git e il contenuto della generazione. L’indice terminale comprende 219 serie e 9.987 casi. I 711 digest di file controllati corrispondono al manifesto. Il checkpoint contiene 4.606 quesiti. [Produttore](https://github.com/AndreaMarro/ardesia/actions/runs/48539052210) · [Preintegrazione e artefatti](https://github.com/AndreaMarro/ardesia/actions/runs/48551098428)

| Riscontro | Valore |
|---|---|
| Artefatto compatto GitHub | `16411115104` |
| SHA-256 dell’artefatto | `c609d5376a2a6c40c9eab9387448e476147e7ac4ce88ebd27c176827c8863461` |
| SHA-256 del bundle Git | `26a931b8687aa5f5802f6f37eb6654dd0323d3eaa5792fc01eebcee1e4f3186c` |
| SHA-256 del manifesto | `fc71da695e877c3181178d0de96ecad81b3079deacf62d40b7aa3399fe7b545a` |
| Albero Git consegnato | `3cb08ef57bb9deb1dc2ad3f2e7e49e1b926c44ff` |

La ref della candidata #399 è passata da `2752bd802` a `42cd993b05e4da4c98720ba6409731145589c310` con fast-forward. La base è `officina-di-fisica`. GitHub ha avviato i controlli sulla nuova testa. Il dominio pubblico dipende ancora dalla lettura degli archivi Turso sul piano gratuito. [Candidata e controlli](https://github.com/AndreaMarro/ardesia/pull/399/checks) · [Commit integrato nella candidata](https://github.com/AndreaMarro/ardesia/commit/42cd993b05e4da4c98720ba6409731145589c310)
