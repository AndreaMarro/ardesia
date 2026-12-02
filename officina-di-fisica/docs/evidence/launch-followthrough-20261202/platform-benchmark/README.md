# Tre confronti operativi: Lessonspace, Maven, UWorld

**Ricognizione documentale del 2 dicembre 2026, UTC.** Cinque fonti ufficiali pubbliche: due per Lessonspace, due per Maven, una per UWorld. Nessun account, acquisto, browser privato o test di interazione sulle piattaforme. Le caratteristiche sotto sono documentate nelle fonti; le decisioni e i criteri CRIC sono proposte del reviewer, non risultati già misurati.

## Differenza rispetto al radar

Letto `officina-di-fisica/docs/RESEARCH-RADAR-20261202.md` nel checkout `69e7ff78904728af4b4d2360f4390a215e8dc1b9`. Il radar aveva già indicato riapertura/condivisione per Lessonspace, feedback per alternative per UWorld, programma/campione/coorte per Maven, oltre a prezzi e discovery Maven. Qui non ripeto fasce di prezzo, soglie marketplace o inventario: aggiungo una sequenza documentata, la distinzione tra accessi e una forma concreta di feedback, poi verifico dove CRIC li supporta già.

## Matrice — tre casi, tre criteri

| Caso | Comportamento documentato / novità rispetto al radar | Decisione applicabile a CRIC, proposta | Criterio sul consumer esistente, non eseguito ora | Limite dell’evidenza |
| --- | --- | --- | --- | --- |
| **Lessonspace: preparare e ritrovare una lezione** | La guida collega preparazione, salvataggio automatico, riapertura e invito via link; distingue anche blocco dell’accesso e permessi di modifica. Gli strumenti includono selezione/trasformazione, equazioni e scaricamento della lavagna. [L1][L1] [L2][L2] | Usare questo come copione del tutor per **prepara → nomina → riapri → condividi** nei casi esistenti. Distinguere il link a condizioni del modello da uno spazio collaborativo: non proporre una nuova lavagna sincronizzata. | Sul banco Poiseuille già supportato: preparare parametri/istante, salvare con nome riconoscibile, riaprire e generare il link. Un destinatario autorizzato deve ritrovare lo stesso caso; nota privata e origine della raccolta non devono entrare nel link pubblico. Il docente può continuare l’esplorazione senza nuovi tentativi nel ledger. | Sono istruzioni ufficiali, non una prova di latenza, stilo o collaborazione. Il modello di stanza persistente non coincide con gli snapshot CRIC; non trasferire promesse di sincronizzazione. |
| **Maven: da programma e campione alla coorte** | Una pagina reale di corso presenta inclusioni, programma, risorse gratuite e iscrizione; la guida separa termine di pagamento, apertura del portale e rilascio dei moduli, i cui titoli possono essere visibili prima dei contenuti. [M1][M1] [M2][M2] | Nel percorso già esistente **corso → anteprima → checkout → ricevuta**, rendere verificabile ciò che si può provare ora e ciò che l’offerta comprende. Date o condizioni live entrano solo se confermate dall’owner; non aggiungere calendario, LMS o rilascio programmato. | Da visitatore: individuare programma e anteprima disponibile; aprirla e tornare allo stesso corso. Al checkout cambiare digitale/incontri/combinata: inclusioni e condizioni devono restare coerenti con il tipo. Riutilizzare la prova della ricevuta storica e degli accessi già svolta, senza ripeterla per questo benchmark. | Corso professionale a coorte, non campione rappresentativo dei microcorsi italiani di Fisica. Link gratuiti visibili, ma nessun download, email o acquisto eseguito. Nessuna conclusione su conversione, vendite o prezzo CRIC. |
| **UWorld: spiegare il distrattore** | Nei quesiti pubblici AP Physics la spiegazione non si ferma alla soluzione: collega alternative errate a errori specifici e chiude con un principio da ricordare. Un caso attribuisce un distrattore all’omissione del fattore un mezzo. [U1][U1] | Verificare la qualità del contenuto nel renderer CRIC già presente, senza crearne un altro. Il motivo della scelta fatta deve essere specifico; il confronto fra alternative deve spiegare l’errore o l’assunzione che le rende plausibili. | Su fixture propria autorizzata, scegliere un distrattore; verificare feedback corrispondente all’id, soluzione per passi e confronto di tutte le alternative, da tastiera e a 390 px. Review umana del contenuto: la ragione deve aggiungere informazione, non ripetere soltanto l’esito. | Esempi pubblici, non audit del corpus o della UI autenticata. Non certificano efficacia didattica, qualità generale o superiorità. Non copiare quesiti, spiegazioni o immagini. |

## Fonti selezionate, date ed estratti minimi

Consultazione di tutte le fonti: **2 dicembre 2026, UTC**, tramite ricerca e apertura della pagina pubblica. Nessuna data assoluta è ricostruita da un aggiornamento relativo.

| ID | Fonte ufficiale | Data mostrata | Estratto minimo / punto da ritrovare |
| --- | --- | --- | --- |
| L1 | [Preparazione della lezione][L1] | 24 giugno 2026 | “Your Space will always autosave”. Passi 2–5 e sezioni sui permessi. |
| L2 | [Strumenti della lavagna][L2] | Aggiornamento relativo; giorno assoluto non indicato | “Select, move, resize and rotate objects”. Strumenti, equazioni, download. |
| M1 | [Pagina pubblica di un corso a coorte][M1] | Data editoriale non indicata; offerta letta nella consultazione | “Free resources”. Leggere anche inclusioni, programma e riquadro di iscrizione. |
| M2 | [Preparazione all’apertura delle iscrizioni][M2] | 3 luglio 2026 | “Students will only be able to see the titles”. Date del portale e del rilascio dei contenuti. |
| U1 | [Esempi pubblici di Fisica][U1] | Data editoriale non rilevata nel testo letto | “forgetting the factor of one half”. Prima spiegazione della sezione cinematica; razionali delle alternative e promemoria conclusivo. |

## Riscontro sui consumer CRIC

**Lessonspace → casi già disponibili.** In `multidiscipline/static/js/risorse.js`, `tool()` espone nome/nota, `[data-save-case]`, `[data-case-link]` e riapertura del caso. Il link viene costruito dal caso validato e conserva solo le condizioni del modello; la fonte stessa del consumer avverte che l’accesso viene ricontrollato. Il salvataggio strutturato è attivo sul banco Poiseuille. Il riferimento di regressione resta `tests/browser-resources.mjs`: questa nota non riapre il lavoro di continuità già chiuso. L’eventuale confronto tutor valuta soprattutto reperibilità dei comandi e riconoscibilità del nome, senza nuovo backend.

**Maven → corso/anteprima e promessa già corretta.** `static/js/app.js`, `coursePage()` alla riga 185, costruisce tab del programma e il collegamento all’anteprima quando `data.preview` è disponibile. `static/js/account.js`, `checkout()` alla riga 116, e `multidiscipline/static/js/commerce-promise.js` sono i consumer del riepilogo. La copertura nuova ipotizzata è l’orientamento dall’offerta al campione e ritorno; `tests/browser-commerce-promise.mjs` copre già il nucleo di offerta, snapshot e accessi. Non dedurre da Maven l’esigenza di replicare gestione delle coorti o promesse di accesso differito.

**UWorld → rubrica editoriale, non nuova UI.** `multidiscipline/static/js/discipline-pratica.js`, `correction()` alla riga 26, mostra già `result.feedback[picked.id]`, soluzione per passi, `.discipline-alternatives details` per ogni opzione e un eventuale quesito di trasferimento. `tests/browser-discipline.mjs` verifica già il numero delle alternative: il delta proposto è controllarne ragioni specifiche e utilità sul contenuto approvato. Nel consumer nativo, `static/js/practice.js` usa invece `q.solution` e `q.error` per il recupero; non introdurre un secondo schema o pubblicare una banca DRAFT per imitare il confronto. Conservare il rilascio differito delle soluzioni nelle verifiche sigillate.

I percorsi sopra sono relativi a `/workspace/scratch/4b0b9a73354c/ardesia-cric-commerce/officina-di-fisica/`; [sources.json](sources.json) conserva URL, date, estratti e impronte del radar e dei consumer letti. Sono stati letti i file; **nessun test CRIC è stato eseguito per questa ricognizione**.

## Decisione di perimetro

Le opportunità riguardano il copione d’uso del tutor, la chiarezza della promessa e la qualità delle spiegazioni già servite. Non richiedono provider specifici, account esterni, import di dati, nuove automazioni o un nuovo LMS. Nessun nuovo gate o P0 è assegnato da questa nota; root può raccordare i criteri al lavoro già autorizzato. Le affermazioni delle piattaforme non sono prove comparative di apprendimento o risultati commerciali.

[L1]: https://help.thelessonspace.com/en/articles/15621808-can-i-prep-a-lesson-beforehand
[L2]: https://help.thelessonspace.com/en/articles/15655189-whiteboard-tools-and-features
[M1]: https://maven.com/parlance-labs/evals
[M2]: https://help.maven.com/en/articles/9760439-checklist-opening-your-cohort-for-enrollment
[U1]: https://collegeprep.uworld.com/ap/ap-physics-1/practice-tests-and-questions/
