# Ardesia–CRIC: audit di contenuti, fonti e adattività

**Osservazione:** 11 dicembre 2026, 00:03 Europe/Rome. **Eventi documentati:** 10 dicembre 2026, con orari specificati quando disponibili. **Autore:** agente di revisione indipendente `content_audit`, coordinato dall’agente principale. **Stato:** audit del codice e dei testi; proposte locali, non pubblicate.

## Esito

Il patrimonio esiste ed è consistente, ma la qualità delle spiegazioni è disomogenea. Il manuale contiene esempi che motivano il modello, esplicitano ipotesi e collegano rappresentazioni. Numerosi quesiti della piattaforma forniscono invece una risposta corretta accompagnata da una spiegazione troppo compressa per lo standard richiesto da Andrea. L’adattività è una regola deterministica verificabile, ma la granularità delle competenze e delle famiglie limita ciò che si può concludere da tre risposte corrette.

La priorità concreta è uniformare i contenuti che il visitatore incontrerà nelle anteprime, poi estendere la revisione per lotti controllati. Ampliare il catalogo prima di rendere affidabile il percorso attuale moltiplicherebbe la superficie da controllare.

## 1. Perimetro e provenienza

| Oggetto | Data dell’evento o versione | Data di osservazione | Fonte e limite |
| --- | --- | --- | --- |
| Prodotto Fisica | SHA `b9e34a00a3c29579478288dffd38ece37608d207`, commit del 10 dicembre | 10 dicembre sera / 11 dicembre 00:03 CET | Acquisiti e analizzati strutturalmente tutti i sei JSON `content/C1.json`–`C6.json`; letti tre moduli di dominio e un campione di spiegazioni. Nessuna prova con uno studente reale. |
| Archivio del manuale e delle ricerche | Main `45a781a20b51fde3dad9990b24815975cbe2ce18`, #401 integrata il 10 dicembre alle 21:43:50 UTC | 10 dicembre sera / 11 dicembre 00:03 CET | Acquisito il sorgente LaTeX integrale; analisi approfondita di sei unità e conteggio dei richiami web. Non ricompilato né ispezionato visivamente il PDF in questa revisione. |
| Biblioteca v0.1 | Ricevuta datata 10 dicembre, ora non indicata | 11 dicembre 00:03 CET | Catalogo 79 fonti e ricevuta esplicita dei limiti: import/playback/revisione indipendente non eseguiti in quello snapshot. |
| Aggiornamento notebook | Commento #404 creato 10 dicembre 18:50:24 UTC, aggiornato 19:12:24 UTC | Letto direttamente 11 dicembre 00:00 CET | Riferisce controlli nell’account proprietario, 9 fonti per C1–C5 e 50 per C6. Prova con secondo account ancora aperta. Non è stato ripetuto l’accesso Google in questo audit. |
| ZIP notebook successivo | Hash `d6a828c30b4261ba9a327572d3ece845eaf045b901d63891ea5f5e01989af98a`, comunicato dall’agente principale | Ricevuto 11 dicembre 00:01 CET | Non acquisito da questo agente. Non confonderlo con il precedente ZIP `7ec57…` citato nel commento #404. I conteggi diversi richiedono confronto dei manifesti prima di essere unificati. |
| Nuove spiegazioni campione | Sei proposte locali su base `b9e34…` | 11 dicembre 00:03 CET | Risposte, ID, competenze e famiglie preservati; versioni incrementate; controlli aritmetici indipendenti eseguiti. Rendering e accettazione editoriale umana non eseguiti. |

Fonti riproducibili:

- [Contenuti del prodotto alla SHA osservata](https://github.com/AndreaMarro/ardesia/tree/b9e34a00a3c29579478288dffd38ece37608d207/officina-di-fisica/content).
- [Manuale LaTeX conservato in #401](https://github.com/AndreaMarro/ardesia/blob/45a781a20b51fde3dad9990b24815975cbe2ce18/docs/cric-memory/evidence/biblioteca-manuale-20261210/manuale/Fisica_per_Medicina_Semestre_Filtro_2026-27.tex).
- [Catalogo delle 79 fonti](https://github.com/AndreaMarro/ardesia/blob/45a781a20b51fde3dad9990b24815975cbe2ce18/docs/cric-memory/evidence/biblioteca-manuale-20261210/ricerca/01-biblioteca-v0.1/04_catalogo.json).
- [Ricevuta bibliografica con limiti dichiarati](https://github.com/AndreaMarro/ardesia/blob/45a781a20b51fde3dad9990b24815975cbe2ce18/docs/cric-memory/evidence/biblioteca-manuale-20261210/ricerca/01-biblioteca-v0.1/16_ricevuta_verifica.json).
- [Ricevuta successiva dei sei notebook, #404](https://github.com/AndreaMarro/ardesia/pull/404#issuecomment-7596829030).

## 2. Inventario verificato e significato dei numeri

| Corso | Quesiti | Esempi | Lezioni | Soluzioni in un solo blocco | Mediana dei token separati da spazi nella soluzione |
| --- | ---: | ---: | ---: | ---: | ---: |
| C1 | 100 | 20 | 10 | 28 | 22 |
| C2 | 100 | 20 | 10 | 35 | 22 |
| C3 | 100 | 20 | 10 | 36 | 23 |
| C4 | 100 | 20 | 10 | 26 | 26 |
| C5 | 100 | 20 | 10 | 48 | 26,5 |
| C6 | 105 | 6 | 6 | 100 | 27 |
| Totale | **605** | **106** | **56** | **273** | — |

Il conteggio dei token comprende le formule come stringhe: non equivale a un conteggio linguistico delle parole. Una soluzione breve può essere appropriata a una domanda definitoria. Il dato diventa un problema quando una consegna richiede più passaggi e la spiegazione non rende visibile il motivo delle operazioni.

Nessun riferimento a `skill` o prerequisito nei sei JSON punta a un ID assente dal medesimo insieme. Ciò verifica la risoluzione dei riferimenti, non l’appropriatezza didattica delle associazioni. Nei quesiti esistono 605 valori `family` distinti su 605 quesiti. Il campo `review` di tutti i 200 quesiti C3 e C4 contiene una descrizione generica di revisione assistita e controllo strutturale: quel testo, da solo, non identifica revisore, versione della prova o data e non certifica la correttezza dell’item.

## 3. Campione delle spiegazioni: sei corsi

| Item esaminato | Esito sostanziale | Scarto rispetto alla richiesta di Andrea |
| --- | --- | --- |
| C1-Q051, soglia di scorrimento | Calcolo 18/60 = 0,30 coerente. Distingue attrito statico massimo e valore prima della soglia; include controllo e unità. | È un buon riferimento breve. Non va gonfiato per raggiungere una quota di parole. |
| C2-Q051, stenosi idealizzata | Risposta coerente con continuità e Bernoulli nel modello indicato. | Un unico paragrafo salta da Q costante a pressione minore. Mancano definizione dei simboli e passaggi del confronto; «scorre stazionario» è poco naturale. |
| C3-Q051, espansione con apporto limitato | 15 blocchi: convenzione dei segni, dati, lavoro contro pressione esterna, conversione kPa·L, primo principio, verifica inversa e errore frequente. Risultato −25 J corretto. | È il campione più vicino alla richiesta. Rendere uniforme la notazione della pressione esterna evita di confonderla con quella interna. |
| C4-Q051, parallelo dentro serie | Equivalente 20 Ω, totale 30 Ω, corrente 0,30 A: risultati corretti. | La soluzione attuale comprime tre passaggi in una sola formula. Non spiega la tensione comune ai rami, la somma delle correnti o perché ridurre prima il parallelo. |
| C5-Q051, propagazione nel vuoto | Corretta distinzione fra impulso luminoso e onde meccaniche. | Una spiegazione breve è ammissibile, ma l’anteprima didattica migliora se spiega singolarmente i distrattori e il criterio fisico della scelta. |
| C6-Q053, lente e schermo | Focale 16 cm corretta. | Salta l’ingrandimento −q/p e il motivo per cui p = q; il rapporto fra i 64 cm totali e i 32 cm dei due tratti merita un passaggio esplicito. «Stesso modulo di altezza» suona innaturale. |

Sono stati letti anche i primi esempi svolti C1-E001–C6-E001. Il livello è variabile: le conversioni di C1 e l’oscillatore di C5 sono più guidati; l’esempio di Coulomb C4-E001 parte quasi direttamente dalla sostituzione numerica. Nel campione non sono stati rilevati risultati numerici errati; questa osservazione non si estende automaticamente a tutti i 605 quesiti.

### Proposte pronte per la revisione

`spiegazioni-campione.patch` e `spiegazioni-campione.json` contengono sei modifiche: C1-Q009, C2-Q051, C3-Q051, C4-Q051, C5-Q051 e C6-Q053. C1-Q051 resta invariato perché già adeguato alla sua complessità; C1-Q009 rende visibile invece la conversione m/s → km/h.

Ogni proposta conserva risposta, ID, competenza e famiglia. C2 esplicita l’approssimazione di velocità uniforme in ciascuna sezione; C4 chiarisce che 9 V sono applicati all’intero circuito; C6 chiarisce altezza in valore assoluto. L’incremento di versione è deliberato: una spiegazione cambiata richiede nuove prove e non deve ereditare silenziosamente una ricevuta precedente.

Le patch sono **proposte non applicate**. Prima di integrarle occorrono owner del modulo, revisione indipendente, verifica delle formule renderizzate e nuova evidenza sul fingerprint del prodotto. Non modificare semplicemente le impronte delle prove vecchie.

## 4. Manuale: cosa regge nel campione e cosa resta da controllare

Sei unità del LaTeX sono state analizzate in dettaglio:

- **C1.14:** distingue spostamento 20 m e distanza 29 m dal grafico della velocità; disegno TikZ con aree di segno opposto e inversione a 7 s. Calcoli coerenti.
- **C2.16:** distingue portata imposta da differenza di pressione imposta e applica correttamente la quarta potenza del raggio. Esplicita i limiti del regime di Poiseuille e dell’analogia con il sangue.
- **C3.12:** usa pressione esterna nell’integrale del lavoro e distingue il caso quasi statico; i due percorsi danno 400 J e 200 J, coerentemente con la figura.
- **C4.13:** distingue carica con segno e verso di attraversamento; i due contributi ionici danno 5 μA nel caso iniziale e 1 μA nella variante.
- **C5.17:** distingue energia del singolo fotone, energia totale, potenza, intensità ed efficienza del rivelatore; i conteggi sono coerenti con gli arrotondamenti adottati.
- **C6.09:** confronta energia potenziale gravitazionale ed elettrica, evidenziando il ruolo del segno della carica e un limite dell’analogia.

Questi esempi sono più maturi di molte soluzioni brevi della banca. Non dimostrano che l’intero manuale sia privo di errori. Serve una matrice per ogni unità: ipotesi, simboli, unità, passaggi, figure, rimandi, fonti e casi limite. Il sorgente contiene 266 richiami `web` a 148 URL distinti; non è stata eseguita una verifica HTTP integrale né una verifica scientifica pagina per pagina delle destinazioni.

**Controllo visivo non eseguito qui:** overflow, dimensione del testo, qualità delle figure su telefono, contrasto, pagine doppie, navigazione del PDF e coerenza fra cover, libro pubblico e nuova edizione. Il LaTeX leggibile non prova da solo un’impaginazione riuscita. Non usare l’etichetta «italiano perfetto» prima della revisione integrale: il campione migliora ma il corpus resta molto più ampio.

## 5. Notebook e fonti: recuperare, riconciliare, verificare

L’archivio conserva un catalogo utile, con data di consultazione per tutte le 79 voci. I livelli registrati sono 1 voce V3-testo, 32 V2 e 46 V1; 30 voci non hanno un localizzatore puntuale. La ricevuta v0.1 conta 26 risorse video, di cui cinque con link diretto; 17 temi senza video e 19 senza laboratorio. La videoteca C2 dichiara che nessun video è stato visionato integralmente e che la valutazione delle immagini resta aperta.

Questo è uno stato documentale datato, non lo stato corrente di Google. La ricevuta successiva #404 riferisce upload e controllo dei titoli: **9 fonti visibili per ciascuno dei notebook C1–C5 e 50 per C6**, inclusa la fonte pilota preesistente. Riporta l’apertura di una voce su Coulomb in C4 e una risposta di C6 verificata contro le pagine del fascicolo. La prova da un secondo account Google lettore resta aperta. Il solo numero di fonti non dimostra copertura o qualità delle risposte.

Le due generazioni devono essere riconciliate per ID, versione e hash. Non duplicare i sei notebook, non importare indiscriminatamente l’intero catalogo, non trattare un link inserito nel testo come un documento effettivamente acquisito. I sette allegati della seconda ricerca restano da recuperare separatamente: il commento #404 segnala che i loro rinvii nella copia conservata puntano alla stessa destinazione.

### Prova minima di accettazione per ciascun notebook

1. Manifesto dei file effettivamente importati: ID, titolo, versione, hash, data, diritti, corso, livello e stato.
2. Tre domande almeno: una sul significato fisico, una con tutti i passaggi numerici e una che richieda esplicitamente di riconoscere una lacuna o un limite. La difficoltà va scelta sul corso, non ripetendo un quesito di altri corsi.
3. Apertura delle citazioni e confronto con pagina o paragrafo originale. Una citazione presente ma non pertinente è un esito negativo.
4. Prova lettore con account diverso: aprire notebook, leggere le fonti consentite, effettuare una domanda e ritrovare il punto del libro. Registrare errori, senza inferire l’accesso dalla configurazione del proprietario.
5. Selezione di fonti essenziali per ridurre conflitti di convenzioni e ridondanza; fonti di approfondimento riconoscibili. Conservare separatamente banca inedita d’esame e guide docente.

## 6. Adattività: caso avversario riprodotto

Fonte: [assessment.py alla SHA osservata](https://github.com/AndreaMarro/ardesia/blob/b9e34a00a3c29579478288dffd38ece37608d207/officina-di-fisica/server/domain/assessment.py), [error_diary.py](https://github.com/AndreaMarro/ardesia/blob/b9e34a00a3c29579478288dffd38ece37608d207/officina-di-fisica/server/domain/error_diary.py) e [pathway.py](https://github.com/AndreaMarro/ardesia/blob/b9e34a00a3c29579478288dffd38ece37608d207/officina-di-fisica/server/domain/pathway.py).

`assessment.trace` conserva l’ultimo tentativo autonomo per famiglia, prende le ultime cinque famiglie e produce «risultati stabili» quando vi sono almeno tre risposte corrette e almeno il 75% di corrette. Il termine di richiamo diventa sette giorni dall’ultima prova. È un algoritmo esplicito e riproducibile, non una stima probabilistica della padronanza.

**Riproduzione:** tre risposte corrette senza aiuti a C4-Q003 («nano»), C4-Q007 («attrattiva») e C4-Q009 («ha perso elettroni»), tutte di difficoltà 1, producono «risultati stabili» per C4-L01. La lezione dichiara come copertura anche la legge di Coulomb, ma nessuna delle tre risposte dimostra capacità di calcolo o ragionamento sulla dipendenza inversa dal quadrato della distanza. La prova è stata eseguita importando la funzione reale, con storia sintetica; risultato conservato in `audit-evidence.json`.

Il fatto che ogni item abbia una `family` diversa rende necessario un controllo editoriale di quelle famiglie. Oggi la diversità della stringa non prova automaticamente diversità del contesto o del procedimento. Non va venduta come misura già validata del trasferimento.

Il diario distingue correttamente risposta assistita, primo successo autonomo in famiglia diversa e richiamo dopo almeno tre giorni su una terza famiglia. Questo è un punto solido del disegno. La validità didattica dipende però da quali item appartengono alle famiglie, dai prerequisiti e dalla qualità delle spiegazioni. `reviewedAt` e `delayedAt` sono campi distinti: un ripasso corretto con aiuto può essere registrato senza diventare prova autonoma differita. Occorre mantenere questa distinzione anche nell’interfaccia e nella landing.

### Correzione consigliata

Prima rendere le etichette aderenti all’evidenza («tre risposte autonome corrette nelle prove recenti») ed esplicitare ciò che resta da verificare. Poi aggiungere una tassonomia editoriale di sottocompetenze e famiglie controllate: riconoscimento, applicazione numerica, rappresentazione, scelta del modello e variazione di contesto. Una regola di stabilità può richiedere copertura di più tipi di prova; i parametri vanno confrontati su casi avversari e successivamente su uso reale. La presente proposta non fornisce una nuova soglia scientificamente validata.

## 7. Standard di spiegazione e italiano da applicare

Per un problema quantitativo: testo fedele, schema quando utile, dati e incognite, significato dei simboli, ipotesi e convenzioni, scelta motivata del modello, formula generale, isolamento dell’incognita, sostituzione con unità, calcolo leggibile, risultato con significato fisico, controllo indipendente e errore frequente pertinente. I passaggi vanno calibrati sulla difficoltà: evitare sia salti logici sia paragrafi ripetuti senza valore.

Per una scelta multipla: spiegare il criterio che rende corretta una risposta e il motivo concreto per cui ciascun distrattore è incompatibile con dati o modello. Per un completamento definitorio: dare definizione e contesto, senza gonfiare artificialmente una risposta di una parola. Per una figura: testo e disegno devono usare gli stessi simboli, versi, numeri e condizioni.

La revisione linguistica controlla concordanze, accenti, apostrofi, virgola decimale, spazi fra numero e unità, termini uniformi e frasi naturali. Evitare calchi o formulazioni opache come «scorre stazionario» e «stesso modulo di altezza». Esplicitare le convenzioni quando testi diversi usano segni diversi. Non chiamare «errore di calcolo» qualunque risposta sbagliata se il sistema non può distinguerne la causa.

## 8. Priorità e passaggio di consegne

| Priorità | Azione | Primo passo | Dipendenza | Prova di accettazione |
| --- | --- | --- | --- | --- |
| P0 | Portare le anteprime allo standard esplicativo richiesto | Revisionare e renderizzare le sei proposte locali | Owner contenuti e head corrente | Risposta corretta, passaggi leggibili su mobile, figure/formule coerenti e reviewer identificato |
| P0 | Evitare claim eccessivi sull’adattività | Riprodurre il caso C4 sul prodotto e circoscrivere le etichette | Owner dominio/UI | Il percorso non presenta tre definizioni corrette come copertura di tutta la legge di Coulomb |
| P0 | Convalidare il percorso lettore dei notebook | Aprire i sei notebook con secondo account e verificare tre risposte ciascuno | Accesso lettore effettivo | Registro datato di accesso, citazioni pertinenti, lacune dichiarate |
| P1 | Rivedere le soluzioni per lotti semantici | Partire da C6 e dalle soluzioni multi-passaggio C2/C4 | Tassonomia e standard condivisi | Ogni item del lotto ha versione, review indipendente, controlli specifici e rendering verificato |
| P1 | Allineare libro, fonti e manifesti | Confrontare hash/edizioni e recuperare sette allegati mancanti | Materiale originale della ricerca | Unica mappa per fonte/versione; nessuna duplicazione silenziosa e nessun link morto dichiarato verificato |

Per lo State Space riusare i principi `CRIC-PR-001`, `005`, `006`, `007`, `010`, `043`, `044`, `046` e `057` già esistenti. Separare `documents` da `verified_by`; conservare data dell’evento e data dell’osservazione. Integrare questo audit nei record pertinenti e nel RUNLOG/NEXT canonici tramite l’agente principale. Non è stato generato lo stato tecnico dell’intero repository in questo ambiente privo di checkout; sono stati usati file e SHA remoti verificati.

## Artefatti prodotti e limiti finali

### Controllo indipendente della nuova landing

**Osservazione:** 11 dicembre 2026, circa 00:05 CET. File `candidate/index.html` dell’agente landing, SHA-256 iniziale `b1a698bbef0808cb2cf76f2a9619617512accbf46ebc64073a0261f8f8dcdcc7`. Letti i sei esempi e i 24 passaggi: risultati e ipotesi principali coerenti. C1 distingue accelerazione media da costante; C2 fornisce 2 kPa di differenza; C3 risolve correttamente il bilancio a 40 °C; C4 dà 2 A e 4 A, totale 6 A; C5 dà 2 Hz; C6 distingue 20 W utili dalla potenza assorbita. Italiano del campione naturale. Suggerimento non bloccante comunicato all’owner: nel bilancio C3 definire l’unità del calore specifico se si usano le masse in grammi, oppure usare 0,200 kg e 0,100 kg. Nessun errore numerico individuato nel campione; controllo visivo e fonti esterne non eseguiti.

**Delta ricontrollato, 11 dicembre 00:06 CET:** l’owner ha recepito il suggerimento in C3. Riletto il bilancio con 0,200 kg e 0,100 kg, calore specifico in J/(kg·K), spiegazione dell’uguaglianza numerica fra intervalli in kelvin e gradi Celsius, divisione per 0,100c e controllo finale. Nuova SHA-256 `482590fb02b45807eaa30df97fb65f833290931b5f858a6433a7cb6363bae125`; risultato 40 °C preservato. La verifica riguarda i sei esempi della landing e il delta specificato: non è una certificazione del corpus, del rendering o delle fonti esterne.

- `audit-evidence.json`: inventario completo dei sei JSON, hash delle copie lette e riproduzione del caso avversario.
- `audit_inventory.py`: rigenera i conteggi e il caso avversario dalle copie delle fonti.
- `spiegazioni-campione.patch`: proposta di modifica per sei item, senza applicazione al repository.
- `spiegazioni-campione.json`: precondizioni, versioni, hash degli item iniziali e limiti della verifica.
- `build_proposals.py`: rigenera la proposta e controlla che risposte, famiglie, competenze e item estranei siano preservati.

Nessuna spesa API aggiuntiva, mutazione del Mac, modifica di Paperclip, pubblicazione o contatto commerciale è stata eseguita da questo agente. Questo audit non certifica tutti i quesiti, tutti i video, tutti i link, il rendering del PDF o l’efficacia didattica su studenti.
