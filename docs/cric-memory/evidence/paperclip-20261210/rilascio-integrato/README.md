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
