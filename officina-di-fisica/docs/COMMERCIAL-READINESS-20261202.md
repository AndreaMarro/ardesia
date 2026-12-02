# CRIC — promessa commerciale e prossimo P0

**Ricognizione in sola lettura, 2 dicembre 2026, 12:30 Europe/Rome.** Base: `dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e`, checkout `fix/cric-live-bench-20261202`; incremento UX in lavorazione. Non ho consultato database di produzione, creato ordini, effettuato pagamenti o eseguito nuovi collaudi. I conteggi sotto derivano soltanto dai JSON del repository; tutti i file applicativi commerciali letti coincidono con la base. Il mandato locale contiene anche un successivo aggiornamento tecnico, distinto dalle sue condizioni commerciali.

**Conclusione:** esiste già un’unica filiera commerciale utilizzabile. Restano da rendere coerenti la promessa visibile, la ricevuta e le inclusioni dell’offerta; il repository non dimostra che prezzi, incontri e disponibilità del lancio siano stati configurati in produzione.

## 1. Autorità effettiva: conservare questa filiera

| Passaggio | Autorità e comportamento letto nel codice |
|---|---|
| Offerta | `settings['commerce']`: modalità, prezzi, descrizioni, condizioni e istruzioni di bonifico. `GET /api/course/{id}` espone le offerte; `POST /api/author/commerce` configura la stessa autorità. [orders.update/offers](https://github.com/AndreaMarro/ardesia/blob/dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e/officina-di-fisica/server/application/orders.py). |
| Ordine | `POST /api/orders` richiede account personale e accettazione. Salva importo, modalità e snapshot di titolo, tipo, inclusioni, condizioni e coordinate; riusa un ordine già aperto/confermato dello stesso tipo. [SQLiteOrders](https://github.com/AndreaMarro/ardesia/blob/dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e/officina-di-fisica/server/adapters/orders.py). |
| Accredito → accesso | `POST /api/order/{id}`: solo l’autore può confermare l’importo verificato. Importo difforme: ordine ancora in attesa. **Digitale/combinata** aggiungono una concessione in `access(user,course,mode)`; **incontri** registra l’incasso senza concedere materiali. L’ordine confermato non si annulla con l’azione ordinaria `cancel`. [orders.operation](https://github.com/AndreaMarro/ardesia/blob/dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e/officina-di-fisica/server/application/orders.py). |
| Materiali | `heads.live` determina l’edizione pubblicata; `store.published` filtra dipendenze ritirate, `can_read/entitled` applicano concessioni e inclusioni. Ordini e accessi di verifica restano separati da quelli reali. Prime lezione/esempio/domanda non d’esame per corso e banchi/laboratori C2 hanno accessi pubblici specifici. [store.py](https://github.com/AndreaMarro/ardesia/blob/dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e/officina-di-fisica/server/store.py). |

Le altre discipline riusano ordini/accessi con chiavi `D~disciplina~corso`; soltanto edizioni `published` entrano in `sale_courses`. Non serve un secondo checkout o ledger. [editions.py](https://github.com/AndreaMarro/ardesia/blob/dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e/officina-di-fisica/multidiscipline/editions.py), [web.py composto](https://github.com/AndreaMarro/ardesia/blob/dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e/officina-di-fisica/multidiscipline/web.py).

## 2. Sei percorsi: inventario del seed, non attestazione del sito pubblico

| ID | Titolo configurato | Lezioni proprie | Esempi propri | Quesiti propri |
|---|---|---:|---:|---:|
| C1 | Strumenti e Meccanica | 10 | 23 | 100 |
| C2 | Fluidi | 10 | 21 | 100 |
| C3 | Termodinamica | 10 | 23 | 100 |
| C4 | Elettricità e Magnetismo | 10 | 21 | 100 |
| C5 | Onde, Ottica e Radiazioni | 10 | 22 | 100 |
| C6 | **Fisica completa** | 6 | 7 | 106: 13 di studio + 93 d’esame |

**C6 include già C1–C5**, con accesso transitivo ai loro materiali: chiamarlo soltanto «ripasso» omette una parte sostanziale dell’offerta. Il seed contiene 985 materiali distinti più 6 record di corso, non sei collezioni indipendenti da sommare. Fonte: [content/catalog.json](https://github.com/AndreaMarro/ardesia/blob/dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e/officina-di-fisica/content/catalog.json), altri `content/*.json`, [domain/catalog.py](https://github.com/AndreaMarro/ardesia/blob/dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e/officina-di-fisica/server/domain/catalog.py). Conteggi e impronte nel [JSON della ricognizione](evidence/commercial-readiness-20261202.json).

L’installazione nuova carica il seed come edizione live; un’installazione esistente può avere versioni, ritiri e configurazione diversi. Le revisioni `editorial/` DRAFT non equivalgono a materiale acquistabile: pubblicazione tecnica tramite autore, verifica scientifica e autorizzazione editoriale restano distinte. Il pacchetto esclude quelle sorgenti; [release_check.py](https://github.com/AndreaMarro/ardesia/blob/dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e/officina-di-fisica/tools/corpus_engineering/release_check.py) controlla anche l’archivio effettivo.

## 3. Configurazione e ipotesi da non mescolare

- **Default effettivo:** configurazione iniziale `{}`, quindi modalità `verifica` e tre tipi di offerta a **1 € fittizio**. In modalità reale un prezzo mancante chiude quella specifica offerta; attivarla richiede intestatario, IBAN valido, condizioni, prezzi e causale. È comportamento del codice, non lettura della configurazione del servizio online.
- **Solo ipotesi documentate:** C1–C5 a 39 €, 4×90 minuti; C6 a 55 €, 6×90 minuti; gruppi di 6–10 studenti. Nessuno di questi valori è nel catalogo o nel default commerciale. Calendario delle lezioni e capienza non hanno campi o vincoli propri nella filiera letta: possono essere descritti nelle inclusioni/condizioni, ma non risultano gestiti da prenotazioni automatiche.
- **Calendario istituzionale:** il mandato documenta lancio 10 dicembre e secondo appello 11 gennaio. Non determina gli orari dei tutor o la disponibilità dei corsi. Dopo la prima prova la promessa riguarda recupero e preparazione successiva, senza garanzia d’esito. [Mandato e fonti già riverificate](https://github.com/AndreaMarro/ardesia/blob/dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e/officina-di-fisica/docs/LAUNCH-20261202.md).

## 4. Prossimo incremento P0: ricevuta fedele all’offerta acquistata

**Due discrepanze visibili alla lettura:** `checkout()` mostra sempre «I materiali acquistati compaiono nel tuo studio», anche selezionando soli incontri; `orderView()` non visualizza `snapshot.description` e `snapshot.terms`, benché il server le conservi. Così la promessa non segue integralmente lo studente dopo l’ordine. Fonte: [static/js/account.js](https://github.com/AndreaMarro/ardesia/blob/dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e/officina-di-fisica/static/js/account.js).

**Intervento proposto, circoscritto:** rendere il riepilogo coerente col tipo scelto e mostrare nel quaderno inclusioni e condizioni dello snapshot, conservando la conferma manuale dell’accredito. Esplicitare l’inclusione C1–C5 quando si acquista C6; nessuna modifica a ledger, prezzi, concessioni o pubblicazione scientifica.

**Accettazione riproducibile successiva:** fixture C2 `combinata` con descrizione identificabile; ordine di verifica; modifica della descrizione corrente; ricevuta ancora fedele allo snapshot originale; conferma sintetica → accesso a `C2-L002`. Un secondo account con soli `incontri` resta senza quell’accesso. Tutto con server/SQLite temporanei. In parallelo preparare per l’owner una scheda concreta dei dati mancanti di ciascuna offerta: prezzo, date, posti, inclusioni e condizioni. Nessuna ipotesi diventa pubblica per effetto di questa correzione.

**Prove esistenti, soltanto lette qui:** [test_workflows.py](https://github.com/AndreaMarro/ardesia/blob/dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e/officina-di-fisica/tests/test_workflows.py) copre duplicati, importi difformi, annullamento, audit e distinzione incontri/combinata; [browser.mjs](https://github.com/AndreaMarro/ardesia/blob/dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e/officina-di-fisica/tests/browser.mjs) contiene acquisto C1 di verifica → conferma autore → lezione protetta. Non sono nuovi PASS di questa ricognizione, né una prova di vendita reale.
