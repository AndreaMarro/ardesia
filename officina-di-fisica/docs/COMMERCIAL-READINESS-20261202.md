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

## 5. Incremento realizzato dopo la ricognizione

La proposta del §4 è stata implementata nel consumer composto sul branch
`fix/cric-offer-receipt-20261202`, dipendente dalla [PR #368](https://github.com/AndreaMarro/ardesia/pull/368).
Il [contratto](commerce-promise.md) collega il modulo di presentazione e i
cinque hook controllati; il [dossier](evidence/commerce-promise-20261202/README.md)
conserva RED, GREEN, immagini, review indipendente e impronte del runtime.
La ricognizione delle sezioni precedenti resta riferita alla sua base, non
viene riscritta come se avesse eseguito queste prove.

**Risultato locale:** 11/11 controlli browser con server e SQLite temporanei;
sei test di composizione. Inclusioni e condizioni restano quelle dell'ordine
anche quando l'offerta corrente cambia; i soli incontri non promettono né
concedono materiali; C6 mostra nel checkout le inclusioni dal catalogo. Il
cambio account nello stesso browser non conserva le ricevute precedenti.
La prova rimane in modalità verifica a 1 EUR fittizio, non è un accredito o
una prova del prezzo reale. Stato remoto e integrazione vanno riconciliati
nella PR collegata da [#367](https://github.com/AndreaMarro/ardesia/issues/367).

**Decisione:** riusare snapshot, account, ordine e concessione esistenti.
Non aggiungere le inclusioni correnti alla ricevuta storica, perché non sono
un campo dello snapshot; non trasformare la dicitura sugli incontri in una
prenotazione automatica. `static`, `server`, `content` ed `editorial` mantengono
i sottoalberi della base. Non sono state approvate o pubblicate bozze.

## 6. Scheda dei dati da definire per l'offerta di lancio

Usare questa scheda per preparare la configurazione dell'autorità esistente,
non come copy pubblico già approvato. Le ipotesi sotto provengono dal mandato,
non dalla produzione; il numero dei materiali del §2 non certifica l'intera
promessa didattica.

| Percorso del catalogo | Ipotesi documentata per gli incontri | Dati ancora da fissare prima di esporre l'offerta |
|---|---|---|
| C1–C5, cinque microcorsi tematici | 4 × 90 minuti; 39 EUR; 6–10 studenti per gruppo | Per ciascun corso: tipo digitale/incontri/combinata, prezzo per quel tipo, date e orari, tutor, posti effettivamente gestibili, ID/edizioni dei materiali e campione approvato, condizioni |
| C6, Fisica completa, include C1–C5 | 6 × 90 minuti; 55 EUR; 6–10 studenti per gruppo | Distinguere il perimetro digitale incluso dagli incontri effettivi; confermare gli stessi dati sopra e il modo di evitare sovrapromesse sulla copertura |

Primo passo concreto: confrontare questa scheda con il programma live del
tutor e l'inventario delle edizioni autorizzate; registrare la decisione
commerciale, poi compilare `settings['commerce']` attraverso il banco autore.
Calendario e disponibilità devono essere espressi nelle inclusioni/condizioni
realmente applicabili: il prodotto non assegna posti automaticamente. Una
modalità reale priva dei dati richiesti deve restare chiusa come già previsto
dal server. Dopo la configurazione, verificare il riepilogo autorizzato,
lo snapshot, l'accesso e la riapertura sull'installazione di destinazione,
senza usare un pagamento reale come test. Nessun dato bancario o personale
va copiato in questo documento.

### Proposta da deliberare per il 10 dicembre · 3 dicembre 2026

Aprire una sola coorte **C2 Fluidi, materiali e incontri**, in preparazione al secondo appello. La disponibilità del docente, le date, il prezzo e le condizioni richiedono la decisione di Andrea. Il 3 dicembre il dominio pubblico espone C2 in modalità `verifica` con tre opzioni a 1 € fittizio. [Inventario delle edizioni esposte e degli accessi anonimi](https://github.com/AndreaMarro/ardesia/blob/docs/cric-launch-radar-20261202/officina-di-fisica/docs/evidence/launch-20261203/offerta-catalogo.json).

| Campo | Valore proposto per la delibera |
|---|---|
| Corso e pubblico | C2, variante `combinata`, per chi conosce le unità SI e vuole recuperare i problemi sui fluidi. Materiali digitali C2 e quattro incontri di gruppo. Il tutor sceglie liberamente fra lavagna, slide e banchi. |
| Calendario | Martedì 15, giovedì 17 e martedì 22 dicembre 2026, martedì 5 gennaio 2027. Ore 18.00–19.30, fuso Europe/Rome. Tutor proposto Andrea Marro, disponibilità da confermare. |
| Prezzo e posti | 39 € complessivi, massimo 6 partecipanti. Proposta di una sola coorte per verificare la capacità effettiva di erogazione. Al completo sono 234 € lordi per 6 ore live, prima di preparazione, assistenza e costi. |
| Assegnazione | Proponiamo di usare il collegamento WhatsApp già presente in fondo all’app. Il tutor conferma il posto individualmente prima di invitare a creare l’ordine o pagare. L’ordine in attesa conserva l’offerta. La conferma manuale dell’accredito concede C2. Al sesto posto l’autore chiude la variante nel banco esistente. |
| Servizio e condizioni | Assistenza didattica durante i quattro incontri. Da concordare con il titolare durata dell’accesso digitale, istruzioni di collegamento, rinvio/annullamento, condizioni applicabili e modalità di contatto. L’accesso digitale attuale resta attivo fino a revoca. Registrazioni e assistenza individuale sono fuori dal servizio proposto. Coordinate e dati degli iscritti restano nei sistemi privati. |
| Altre offerte | Lasciare senza prezzo reale C1, C3–C5, C6 e le altre varianti C2. C6 continua a comprendere C1–C5 per gli accessi che lo prevedono. Gli incontri da soli coprono il servizio live. |

| Incontro | Lavoro che lo studente può rifare | Edizioni del catalogo C2 |
|---|---|---|
| 15/12, densità, pressione e galleggiamento | Sottrarre la tara, convertire il volume e confrontare la spinta con il peso. | Anteprima libera C2-E001 v1 e C2-L001 v1, poi C2-L004 e C2-E007. |
| 17/12, portata e velocità | Scegliere una sezione di controllo e verificare il bilancio di volume. | C2-L005, C2-E009 e C2-E010. |
| 22/12, resistenza viscosa | Ripetere due prove in LAB3D-04, prima a pressione fissata e poi a portata fissata. | C2-L008, C2-E015 e C2-Q071 v1. La proposta numerica ampliata attende decisione editoriale. |
| 05/01, scelta della legge | Motivare un problema misto, correggere il passaggio sbagliato e riprenderlo nel quaderno. | C2-L009, C2-E017 e C2-E018, con allenamento e diario esistenti. |

Il catalogo pubblico elenca 177 materiali C2, fra cui 10 lezioni, 21 esempi svolti e 100 quesiti. Il seed offre 35 svolgimenti di un solo blocco su 100 quesiti. La scheda commerciale può descrivere gli esempi e gli incontri selezionati. Un’eventuale promessa di spiegazioni illustrate per tutti i quesiti richiede ulteriore lavoro editoriale. Il campione anonimo comprende C2-L001, C2-E001 e C2-Q001. Q071 e la lezione L008 richiedono accesso. Nel collaudo la stessa proposta a 39 € passa dalla scheda alla ricevuta, con rifiuto del riepilogo superato e del primo accredito difforme. Si usa solo SQLite temporaneo e dati sintetici. [Prova browser](../tests/browser-commerce-promise.mjs) · [Mandato](LAUNCH-20261202.md).

La [guida per il tutor](https://github.com/AndreaMarro/ardesia/blob/docs/cric-launch-radar-20261202/officina-di-fisica/docs/evidence/launch-20261203/guida-tutor-c2.md) contiene tempi, risultati numerici e problemi di uscita per i quattro incontri. La [scheda di decisione](https://github.com/AndreaMarro/ardesia/blob/docs/cric-launch-radar-20261202/officina-di-fisica/docs/evidence/launch-20261203/decisione-10-dicembre.md) propone condizioni di servizio, con disponibilità da confermare e approvazione editoriale indipendente.
