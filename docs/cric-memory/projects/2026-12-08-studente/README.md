# CRIC — progetto studente, 8 dicembre 2026

**Proposta di riferimento v1.** Progetto completo e verificabile, con scelte raccomandate e decisioni aperte esplicite. La presenza dei documenti nella rete non equivale a prodotto realizzato, approvazione estetica o efficacia dimostrata.

[Memoria comune](../../README.md) · [Stato corrente](../../STATUS.md) · [Principi](../../PRINCIPLES.md) · [Grafo](../../INDEX.md)

## La scelta centrale

**CRIC deve aiutare uno studente a riconoscere, impostare e risolvere un problema nuovo senza aiuti.** Il servizio comprende microcorsi con Andrea, spiegazioni selezionate, un quaderno personale che ricorda dove si è bloccato e riprese mirate nei giorni successivi. Le integrazioni permettono di continuare questo lavoro anche partendo da altri materiali.

Il bisogno non è una nuova collezione di risorse. È sapere da dove cominciare, ricevere un aiuto comprensibile e verificare che sia rimasto qualcosa quando l'aiuto scompare. Questa è una tesi di prodotto sostenuta dalla letteratura, da verificare con il pubblico concreto; non un risultato sperimentale di CRIC.

**Raccomandazione:** rendere semplice il consumer CRIC e riusare i componenti validi. Il diario e una prima adattività esistono già nel codice esaminato. Ardesia conserva la visione di lezione persistente e gli strumenti del docente. Non si introduce un altro Core o archivio concorrente.

## Documenti, per decisione da prendere

| Documento | Serve a |
|---|---|
| [01 — Evoluzione delle idee e mandato](01_evoluzione_idee_e_mandato.md) | Conservare tutte le tappe della conversazione, priorità e vincoli |
| [02 — Evidenze didattiche](02_evidenze_didattiche.md) | Distinguere ricerca, inferenze progettuali e limiti |
| [02b — Percorso concreto e validazione](02b_percorso_studente_e_validazione.md) | Seguire un caso dall'errore alla prova autonoma differita |
| [03 — Prodotto definitivo proposto](03_prodotto_definitivo.md) | Requisiti, schermate, adattività, lezioni e dati |
| [04 — Estetica e design](04_estetica_e_design.md) | Identità, tre concept, regole responsive e qualità visiva |
| [05 — Integrazioni e fattibilità](05_integrazioni_fattibilita.md) | Notebook, Alpha Test, Testbusters, API/MCP e modelli locali |
| [06 — Riuso e architettura](06_riuso_architettura.md) | Sapere cosa esiste davvero e cosa manca |
| [07 — Mercato e sostenibilità](07_mercato_commerciale.md) | Concorrenti, offerta, landing, prezzi ipotizzati ed economia |
| [08 — Fasi e accettazione](08_fasi_e_criteri_di_accettazione.md) | Tradurre il progetto in incrementi sulla coda esistente |
| [09 — Regia, Andrea OS e sviluppi futuri](09_regia_andrea_os_e_idee_future.md) | Conservare l'ambizione senza renderla una dipendenza del lancio |
| [10 — Paperclip](10_paperclip_avvio.md) | Ripartire dall'istanza funzionante con un primo lavoro delimitato |
| [11 — Decisioni, domande e riscontri](11_decisioni_domande_e_rischi.md) | Vedere cosa è deciso, proposto, verificato o ancora sconosciuto |
| [12 — Modelli, Gemini e metodo di studio](12_dubbi_modelli_metodo.md) | Chiudere i dubbi storici su acquisti e metodo senza classifiche arbitrarie |

[Review indipendente del progetto](13_review_progetto.md): rilievi risolti e verifiche non eseguite, senza attribuzione di approvazione umana.

## Cosa riceve lo studente

Tre ingressi stabili: **Oggi · Microcorsi · Il mio quaderno**. Dentro trova una spiegazione continua, un esercizio alla volta, aiuti progressivi, una ripresa proposta con un motivo leggibile e l'invito «Se vuoi, mostrami il passaggio in cui ti blocchi». La sequenza della lezione resta consultabile. Andrea vede gli argomenti critici del gruppo; lo studente sceglie se condividere un caso personale.

Restano nel perimetro tutti i sei microcorsi, sei pacchetti di fonti curati e sei notebook condivisibili da collaudare. **Integrazioni esterne e adattività restano priorità alte**, con prove e dipendenze esplicite. La regia automatica resta una linea sperimentale successiva.

## Giudizio economico e stato

L'offerta più plausibile è un servizio didattico con strumenti inclusi. Non abbiamo prova che un diario indipendente sia acquistabile o che il progetto aumenti il superamento dell'esame. A 39 euro, sei partecipanti e dieci ore complessive di lavoro, un microcorso produce **23,40 euro lordi per ora prima dei costi**: scenario aritmetico, non previsione. Il tempo di sviluppo e assistenza deve essere misurato.

Sono stati prodotti ricerca, specifiche, tre concept visivi e una [mappa FigJam del percorso](https://www.figma.com/board/6xHXmAcii57xeLuPZTcLqP). Nessun nuovo notebook, connettore esterno, flusso di pagamento o modifica all'app è stato realizzato in questa consegna. Paperclip risulta avviato dai log forniti e funziona in Safari secondo Andrea; credenziale, budget e worker restano da configurare e verificare.

**Primo passo:** usare il ticket ristretto di Paperclip sul diario esistente; in parallelo scegliere la direzione visiva prima del codice UI. La coda operativa rimane quella della memoria CRIC; questo dossier ne organizza il progetto, non crea un secondo backlog.
