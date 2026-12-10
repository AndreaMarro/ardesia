# Prodotto integrato e materiali commerciali del 10 dicembre

Il manuale integrale e la copertina scelta aprono il lettore nativo. Il PDF conserva le 233 pagine dell’archivio. L’indice consente di raggiungere ognuna delle 232 pagine successive alla copertina. Le 184 pagine di testo e le 57 tavole con autoverifiche si collegano al quaderno e ai banchi esistenti. A pagina 176 il banco ottico si apre con i parametri della pagina e riporta il lettore allo stesso punto. [Prove del lettore](prove-lettore.json)

La preparazione delle lezioni si raggiunge dal normale ingresso autore. Le sei schede collegano prima risposta, spiegazione, variante, pagina del libro ed esercizio studente. Contenuto e stato delle schede derivano dal lavoro AND-22–28. Le prove hanno usato tre browser, dati sintetici e finestre nelle dimensioni di desktop, iPad e telefono. Un secondo controllo ha ricalcolato le sei coppie di risultati. Le prove non misurano l’apprendimento con persone. [Percorsi docente](prove-docente.json) · [Calcoli](esercizi-ricalcolati.json)

Il kit commerciale è stato completato alle 12:01 ora italiana. Comprende dieci schermate della piattaforma, due volantini A4, otto slide, due video con voce e sottotitoli, materiali social e testi promozionali. L’archivio consegnato ha SHA-256 `9aa7a5b10223abf215b8f69877992eb2112091facf4bbee9fd92692cf1293c11`. [Landing e materiali integrati](https://github.com/AndreaMarro/ardesia/tree/e1ad7188a80c064e303439543ac613eef974df76/officina-di-fisica/static/scopri) · [Ricevuta marketing](kit-commerciale.json)

Vercel ha completato il build di e1ad7188. Al momento di questa rilevazione i database di anteprima e produzione rifiutavano una semplice lettura. Il produttore di prove del corpus e la CI della candidata restano gate per il rilascio. La build ospitata, le prove di percorso e la disponibilità degli archivi vanno controllate separatamente. [Base della candidata](https://github.com/AndreaMarro/ardesia/pull/399) · [Archivio del manuale](https://github.com/AndreaMarro/ardesia/pull/401)

## Raccordo con la revisione Sol e la candidata successiva

AND-10 e AND-11 usavano entrambi gpt-6.2-sol con effort high. Le impronte dei due elaborati coincidono con le ricevute originali. AND-10 aveva descritto il richiamo a distanza che perdeva priorità dopo un ripasso aiutato. Il problema è stato riprodotto nella sessione di cinque minuti, sia via API sia nella pagina Oggi. La correzione mantiene il richiamo in primo piano e riconosce il consolidamento soltanto dopo un altro caso idoneo risolto autonomamente. [Ricevute originali](../receipt.json) · [Confronto della stessa sequenza](richiamo-dopo-ripasso.json)

I sei casi AND-7 ricalcolati da AND-11 sono ora raggiungibili nell’area autore. Ogni scheda propone un colloquio, uno svolgimento, una variante e il collegamento al quesito nativo. Il lettore espone contrasto, trascrizione e lettura per passaggi anche durante un’interruzione dell’archivio. In quel caso le preferenze si applicano alla pagina aperta. [Revisione del prodotto](https://github.com/AndreaMarro/ardesia/commit/7d59cec3c2acd999652a4ca7c61babaf955f4a9a)

La candidata è stata consegnata anche come applicazione locale. Il pacchetto contiene 603 file applicativi e due file di avvio e istruzioni. Il build Vercel sullo stesso codice è riuscito. Sulla preview protetta i percorsi pubblici funzionano su tre profili e l’archivio remoto continua a rispondere 503 all’ora della prova. [Impronta del pacchetto](pacchetto.json) · [Ricevuta Vercel](percorsi-vercel.json)

Il primo produttore era riferito al codice precedente alla correzione AND-10. Il suo artefatto è parziale. Il nuovo produttore verifica l’impronta c981dc1976e1203b75e15293c317d74322dcd9e9feb163ee8426e4fefaf4402b. [Run precedente](https://github.com/AndreaMarro/ardesia/actions/runs/48533232067) · [Run sulla candidata attuale](https://github.com/AndreaMarro/ardesia/actions/runs/48536504293)

## Edizione con i banchi dei fluidi verificati

Cinque banchi C2 hanno ricevuto una correzione alle etichette delle sonde, dei livelli e delle forze. Le 23 inquadrature inizialmente segnalate sono state ricontrollate. Le 32 coppie prima/dopo su tre formati passano da 30 sovrapposizioni a zero. Il controllo su 237 configurazioni e il confronto con altri 35 banchi confermano il perimetro del cambiamento. La prova riguarda l’inquadratura standard. [Correzione e test](https://github.com/AndreaMarro/ardesia/commit/1d4340cd4e9e1f0983228df25d133bd626f79422)

Sulla revisione c3b6a47ca14f3dec91f54a7f7e9d780386bdd10c il lanciatore Mac avvia lo ZIP estratto. Sono stati confrontati tutti i 603 file applicativi con Git. In locale passano 339 test Node e 132 Python. In HTTPS sono state verificate le pagine di landing, esercizio e manuale su tre profili. Nove audit automatici hanno restituito zero violazioni nelle regole esaminate. [Pacchetto](pacchetto-finale.json) · [Percorsi](percorsi-anteprima-finale.json) · [Accessibilità](audit-anteprima-finale.json) · [PDF, video e landing](materiali-anteprima-finale.json)

L’archivio remoto rispondeva ancora 503 all’ora del collaudo. Il produttore con la firma b9fa19b68afb957a16c10ac27bef8a5e2e0498ee6e75b0d646dd741b1e5409ee sostituisce i due run parziali delle revisioni precedenti. [Run dell’edizione](https://github.com/AndreaMarro/ardesia/actions/runs/48539052210) · [Anteprima Vercel](https://officina-di-fisica-1fk7xgdg4-andreas-projects-6d4e9791.vercel.app/scopri/index.html)

## Video docente, costi e stato dei controlli · 10 dicembre, ore 13

Il docente apre C2 in «Prepara la lezione», discute il raccordo e avvia lo stesso quesito C2-Q044 disponibile allo studente. La registrazione di 28,29 s mostra la risposta corretta di 22 mL/s, con voce e sottotitoli italiani. Riproduzione integrale a 1× con 706 fotogrammi, cinque battute e zero fotogrammi persi. Il video e il VTT sono supplementi separati al kit delle 12:01. I percorsi di consegna e le impronte di entrambi sono nella [ricevuta del video e dei controlli](checkpoint-docente-controlli.json).

Paperclip registra 48 ammissioni su 64, 43 ricevute terminali riconciliate per 1,255061 USD e 5 ammissioni aperte che impegnano 0,625 USD. La riserva pregressa è 0,508 USD. Ai tetti aziendale, di progetto e di campagna corrispondono rispettivamente 12, 10 e 5 USD. Il contatore aziendale è 3,5576144 USD su 284 eventi, di cui 252 stimati. Restano 21 eventi senza prezzo e due run senza ricevuta. I totali di campagna e azienda si sovrappongono. [Verbale e perimetro di fatturazione](regia-paperclip.md)

Nella prova delle 12:54, le due connessioni di destinazione hanno risposto separatamente HTTP 200 al provider, ma SELECT 1 ha restituito SQL BLOCKED sia in Preview sia in Production per superamento della quota gratuita. La piattaforma segnala l’indisponibilità con HTTP 503. Il preventivo Turso Developer è 5,99 USD al mese, più imposte o commissioni applicabili, con addebiti per uso eccedente disabilitati. Copre un’installazione con tre database collegati, di cui due per CRIC. La fatturazione è rimasta invariata. Il preventivo appartiene al servizio dati e non entra nel consumo Paperclip. [Prova di disponibilità e preventivo](disponibilita-archivi.json)

Alla rilevazione di questo checkpoint, il [produttore 48539052210](https://github.com/AndreaMarro/ardesia/actions/runs/48539052210) lavorava sugli input firmati della candidata e la [preintegrazione 48541110057](https://github.com/AndreaMarro/ardesia/actions/runs/48541110057) attendeva il mutex. I run precedenti conservano soltanto artefatti parziali. L’esito terminale sulla stessa impronta e il successivo controllo della candidata restano da registrare.

## Decisione sullo Starter e prove della candidata · 10 dicembre, dalle 13:40

Alle 13:40 Andrea ha scelto di mantenere il piano Starter gratuito dell’installazione Turso. Il preventivo Developer è stato annullato; addebiti per l’acquisto pari a zero. La scelta è stata registrata alle 13:41. Nell’ultima doppia lettura, HTTP 200 dal provider e SQL BLOCKED a SELECT 1 in Preview e Production. Nessuna migrazione eseguita; produzione non promossa. [Ricevuta aggiornata della scelta e delle letture](archivi-decisione-starter.json)

Due identità sintetiche hanno aperto il quaderno su due istanze HTTP locali successive con la stessa SQLite e cache separate. Dopo lo spegnimento della prima, lo studente ha ritrovato quesito, risposta e aiuto. Il secondo diario era vuoto e il tentativo dell’altro lettore restituiva 404. I 13 fascicoli scaricati (13.505.837 byte) coincidono con le rispettive impronte. La dispensa C6 è stata rigenerata in 8 pagine A4 e 3 parti durevoli. Le scritture remote sono state zero; la continuità fra deployment HTTPS resta da provare. [Ricevuta integrale del quaderno e dei fascicoli](quaderno-e-fascicoli.json)

Il [produttore 48539052210](https://github.com/AndreaMarro/ardesia/actions/runs/48539052210) ha concluso con successo alle 13:16 italiane su 534 input con impronta `b9fa19b68afb957a16c10ac27bef8a5e2e0498ee6e75b0d646dd741b1e5409ee`. Artefatto `16403849414` di 100.313.609 byte, SHA-256 `69e23634fa5cfc48766194862ea552c6d6efd33e282364ec819fa825e839d2c9`.

| Preintegrazione | Fine, ora italiana | Esito sulla revisione indicata |
| --- | --- | --- |
| [48541110057](https://github.com/AndreaMarro/ardesia/actions/runs/48541110057) · `558183d0f` | 13:15 | Cancellata prima dell’avvio dei job. |
| [48543735505](https://github.com/AndreaMarro/ardesia/actions/runs/48543735505) · `5cc2096e9` | 13:20 | Fallita al controllo ETL sulle sei chiusure C1 ancora riferite alla vecchia revisione. |
| [48545329528](https://github.com/AndreaMarro/ardesia/actions/runs/48545329528) · `71e8005c2` | 13:52 | Compilazioni da zero e in ripresa e prova di coesistenza riuscite. La suite completa ha eseguito 933 test con 3 errori sul confronto dei byte di una fixture congelata C2. |

La correzione in corso riguarda `tests/corpus/test_C2_hydraulics_buoyancy_code_partial.py`. Il successivo esito va acquisito sullo stesso input. La [candidata #399](https://github.com/AndreaMarro/ardesia/pull/399) punta direttamente alla base `officina-di-fisica`. [Impronte, passaggi ed esiti GitHub](esiti-preintegrazione-e-decisione.json).

## Preintegrazione del 10 dicembre, ore 14:21

Le otto suite storiche conservano i byte originali. GitHub ha verificato la compilazione da zero e in ripresa, la coesistenza di 3.329 bozze con 991 materiali pubblicati e tutti i 940 test su `7f4fb693585c02e039d7c6a18cc92e391ee15413`. Il pacchetto di consegna pesa 1.139.023 byte e l’archivio delle prove 149.716.089 byte. Gli identificativi e le impronte di entrambi sono nella ricevuta. [Run 48551098428](https://github.com/AndreaMarro/ardesia/actions/runs/48551098428) · [Esiti del corpus](esiti-preintegrazione-e-decisione.json)

Sei file commerciali sono stati scaricati tramite collegamento pubblico senza credenziali e confrontati byte per byte con il kit. Comprendono la presentazione, l’estratto sui fluidi, i due video per lo studente e i rispettivi sottotitoli. Il presidio Dots delle 13:45 ha rilevato il completamento del produttore e ha chiuso alle 13:51. Le successive verifiche Dots riguardano ricerca e controllo delle consegne. [Sei materiali accessibili e relative impronte](materiali-condivisibili.json)

Alle 14:20 il dominio pubblico sulla versione precedente ha restituito HTTP 400 all’endpoint di salute. La causa riportata era il rifiuto delle letture. Per Starter, Turso pubblica una quota mensile di 3 GB per le sincronizzazioni e documenta che il superamento di una singola soglia blocca anche gli altri tipi di operazione. Il pannello dell’installazione mostra il periodo dal primo al 31 dicembre. Il prossimo periodo comincia il 1° gennaio 2027. Per accertare la ripresa degli archivi occorre una nuova lettura su entrambe le destinazioni. [Piani e quote Turso](https://turso.tech/pricing) · [Misurazione del consumo](https://docs.turso.tech/help/usage-and-billing)

## Consegna della candidata e degli ingressi Mac · ore 14:28

Lo ZIP locale offre uno stesso quaderno ai due ingressi Mac, «Avvia Studente» e «Avvia Docente». L’impronta è `531d07298e0b232af3e96452caf8bc0165c31aaa16e4281c90475c2206603aed`. I 603 file applicativi coincidono con Git per contenuto e permessi, mentre quattro file accompagnano la consegna. L’avvio di entrambi gli ingressi su Chrome ha conservato una risposta aiutata già salvata. WebKit ha aperto il libro dallo studente e la guida dal docente e ha richiesto il ruolo previsto per lo stesso indirizzo. I due file di avvio sono stati eseguiti dopo l’estrazione. Il doppio clic nel Finder resta da provare. [Ricevuta e prove dei due ingressi](pacchetto-due-ingressi.json)

La #399 è aperta per revisione sulla base `officina-di-fisica` con testa `42cd993b05e4da4c98720ba6409731145589c310`. La CI della PR ha riportato fallimenti nel percorso multipiattaforma e nella simulazione C2 WebKit. Gli esiti per singolo job sono datati nella ricevuta. I 940 test superati dal protocollo di preintegrazione sono associati al run 48551098428. La produzione pubblica usa il deployment preesistente. [Istantanea dei job e link ai log](candidata-399.json) · [Candidata corrente](https://github.com/AndreaMarro/ardesia/pull/399)

## Quaderni su Neon Free · 10 dicembre, ore 15:43

La [PR #403](https://github.com/AndreaMarro/ardesia/pull/403) introduce la persistenza del quaderno SQLite su PostgreSQL con blocco prima delle scritture, rollback e verifica della revisione all’apertura. L’ambiente di collaudo e quello di produzione hanno archivi distinti a Francoforte, entrambi su Neon Free. Turso resta su Starter gratuito. Sulla versione `4df42bd41c7cbd5b8c294ddb9f0d6dd335de716f` il gate scientifico della PR aveva richiesto una nuova esecuzione. La verifica delle letture sul dominio pubblico segue la promozione della versione che supera il gate.

| Ambiente | Riscontro |
|---|---|
| Anteprima protetta | Uno studente registrato ha salvato una lezione riservata per ognuno dei sei microcorsi e ritrovato tutte le letture da un nuovo browser. Il secondo studente ha visto il proprio quaderno vuoto. Il docente ha aperto sei soluzioni. Due lettori demo hanno conservato sessioni distinte. Tredici PDF scaricati corrispondono ai file dell’edizione. |
| Produzione prima della promozione | Uno studente sintetico ha salvato le sei letture e un tentativo C2 con indizio, poi ha chiuso la sessione. Il pacchetto digitale è stato abilitato in modalità verifica con zero acquisti reali. Una copia dell’archivio attivo contiene le sei letture, il tentativo e 991 materiali, con integrità verificata. |
| Accesso da tablet e telefono | I due profili emulati hanno raggiunto il modulo da tastiera e mostrato l’avviso sui dati storici. axe ha rilevato zero violazioni nella schermata di accesso. |

[Prove studente e docente](neon-anteprima.json) · [Sei letture e secondo studente](neon-sei-corsi.json) · [Salvataggio in produzione](neon-prima-promozione.json) · [Copia verificata dell’archivio attivo](neon-copia-attiva.json) · [Accessibilità del modulo](neon-accessibilita-accesso.json)

**Copertura dello storico.** La copia del 3 dicembre alle 10:37 contiene 197 utenti, 187 sessioni di esercitazione e 162 tentativi. È custodita cifrata e separata dall’archivio attivo. Il ripristino di controllo ha restituito gli stessi 3.842.048 byte e l’integrità referenziale è valida. Il ruolo applicativo non può leggere la copia. Sono documentate scritture di produzione successive al backup. Per riunire gli storici servono una fonte aggiornata, il riscontro delle identità e una riconciliazione verificata delle attività. [Ricevuta di custodia e ripristino](custodia-storico.json)

La landing commerciale pubblica serve 17 file verificati con accesso anonimo. Sei schede si aprono da tastiera su desktop, iPad e telefono emulati. Entrambi i video si riproducono nei tre profili e accettano richieste parziali HTTP 206. [Landing](https://ardesia-cric-medicina.vercel.app/) · [Collaudo pubblico](landing-pubblica.json)
