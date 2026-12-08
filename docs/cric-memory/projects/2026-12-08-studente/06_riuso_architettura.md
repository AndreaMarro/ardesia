# Riuso reale di CRIC e Ardesia

**Ricognizione mirata, 8 dicembre 2026.** Lettura via connettore GitHub di istruzioni, memoria, README e cinque sorgenti CRIC. Nessun checkout modificato, test eseguito o ambiente pubblicato. Questo documento non sostituisce lo stato generato, la memoria canonica o la revisione didattica.

## Revisioni distinte

| Linea osservata | SHA della testa letta | Significato |
|---|---|---|
| Ardesia `main` | `ab563bc78384f6f901c9fbba1ae7ff53da490877` | Monorepo e memoria CRIC; non coincide con il ramo prodotto |
| CRIC `officina-di-fisica` | `77ce411db3b95afd45cb2a3ebe51588cbdded07c` | Base dei cinque sorgenti qui letti |
| Ardesia Next `main` | `26e414777970d1eaddedc7069b78d4a9f6f738f2` | Altra applicazione, con Core e contratti propri |

`STATUS.md` conserva anche una candidata protetta su `76072e79…`, distinta dal prodotto canonico, e descrive prove sintetiche senza accettazione umana. Non ho ripetuto queste prove né verificato la preview. Il README Next conserva limitazioni datate: il suo stato remoto va ricontrollato, non dedotto dal numero di funzionalità documentate. [D1–D4]

## La scoperta che cambia il lavoro

**Il diario essenziale con prime regole adattive esiste già nel codice CRIC.** È quindi improprio stimarlo come funzionalità da costruire integralmente. Il lavoro utile consiste nel renderlo comprensibile, collegarlo alla nuova esperienza, correggere i limiti e verificarne la qualità.

Il dominio distingue risposta aiutata, successo autonomo in famiglia diversa e ulteriore famiglia risolta dopo almeno tre giorni. Seleziona un nuovo quesito considerando esposizione, famiglia e difficoltà. L'applicazione controlla utente e accesso al corso, rilegge l'edizione originale e riapre un tentativo con identificatore idempotente. Il client offre già una pagina del diario con ritorno alle risorse. [C1–C4]

Questo è **codice esistente**, non prova che l'esperienza attuale sia bella, scientificamente adeguata o facile da usare.

## Matrice di riuso

| Area | Elemento realmente trovato | Riuso proposto e limite |
|---|---|---|
| Rendering | `static/js/ui.js`: blocchi testo/formula/figura/allegato, KaTeX, collegamenti e stati d'errore | Conservare contenuto strutturato e accessibilità; ridisegnare gerarchia e spaziatura. Non serve cambiare framework per migliorare una pagina. |
| Provenienza | Diario legge record per coppia ID/versione, conserva risposta originale e famiglia; contratto `StudyRepository.record` | Mantenere identità/versioni anche nei nuovi pacchetti. Il contratto non prova da solo completezza delle licenze di ogni asset. |
| Tentativi e diario | `ErrorDiary`, `diary_attempts`, aiuti, stato esposto, retest idempotente | Esporre la prossima azione utile prima dell'archivio. Estendere lo stesso percorso di scrittura, senza secondo database di errori. |
| Ripasso e adattività | `follow_up`, `choose_retest`, `recommendation`; intervalli di uno/tre giorni e scelta 5/15 minuti | È una base leggibile, non adattività avanzata validata. Eventuali nuovi intervalli e durate richiedono modifica del dominio e prove, non solo etichette UI. |
| Privacy docente | Diario autenticato e filtrato per utente/corso | Gli aggregati di gruppo richiesti da Andrea non sono dimostrati dai file letti: aggiungere una proiezione autorizzata, senza aprire il diario personale al docente. |
| Laboratori | Diario collega già esperimenti, banchi e risorse; README descrive apertura contestuale | Riutilizzare pochi laboratori pertinenti e verificati. Non esporre l'intero catalogo come prerequisito per studiare; conteggi e test non equivalgono a qualità. |
| Pacchetti e fonti | README descrive JSON/SVG come base comune di lezioni, esercizi e fascicoli C1–C6 | Preparare sei manifesti selettivi verso Notebook; evitare copie divergenti e attribuire revisione editoriale a ogni fonte. |
| Audio, sequenza e authoring Next | README documenta audio/replay, revisioni, corsi personali, MCP Core, oggetti e provenienza | Patrimonio per la regia futura. La presenza in Next non prova disponibilità nello stesso consumer CRIC o integrazione già fatta. |

## Due limiti specifici da correggere

Nel codice letto, `category` e `diagnosis` derivano dai metadati del quesito originale. **Una classificazione prevista dall'autore non è la causa accertata dell'errore di quella persona.** L'interfaccia dovrebbe presentare «passaggio da verificare» e una breve domanda discriminante, permettendo allo studente di correggere l'ipotesi. [C2]

Inoltre `reviewedAt` può registrare una risposta corretta successiva alla scadenza senza imporre assenza di aiuti; `delayedAt` richiede invece successo autonomo e famiglia distinta. La distinzione esiste e va preservata: «ripasso svolto» non deve diventare automaticamente «competenza acquisita». [C1]

## Percorso semplice nel consumer CRIC

Una nuova entrata presenta **Oggi**, **Microcorsi**, **Il mio quaderno**, il vocabolario canonico di questo progetto. «Oggi» propone un solo compito principale con durata indicativa e motivo; la vista del corso conserva lezione, materiale selezionato e incontro live. La ripresa nel quaderno apre spiegazione/prerequisito/esempio, quindi torna al nuovo tentativo. L'archivio completo rimane secondario e raggiungibile.

Dietro questa superficie restano gli stessi ID, accessi, edizioni e tentativi. I collegamenti Notebook sono approfondimenti del medesimo concetto; non introducono un altro profilo studente. In lezione Andrea apre manualmente le quattro domande concordate; l'errore confluisce nello stesso diario. Un riepilogo di gruppo lo aiuta a scegliere cosa rispiegare, senza diventare una vista dei singoli percorsi.

Questa proposta è una semplificazione del consumer, non una migrazione obbligatoria di tutto CRIC su Next. `StudyRepository` è il punto di contatto esplicito osservato in CRIC; non è stato dimostrato che deleghi al Core di Next. Prima di unire applicazioni, bisogna verificare adapter e identità reali: vietato inventare una seconda autorità di sessione, ledger o pubblicazione per accelerare la demo. Le funzioni essenziali restano senza LLM, coerentemente con le istruzioni attuali. [C3, D1]

## Criterio di completamento

Per il primo flusso servono: corretto accesso, tentativo salvato e riaperto, aiuto distinguibile, ripresa su nuova famiglia, gestione di risposta persa, ritorno alla risorsa, privacy docente e prova mobile/desktop. A questo si aggiunge revisione scientifica e comprensione da parte di uno studente. Esistenza del sorgente, raggiungibilità del percorso e accettazione didattica sono tre stati separati.

Il servizio Percorsi su andreamarro.it è un ulteriore consumer: i suoi conteggi e health non devono essere attribuiti a CRIC o Next. Questa ricognizione non ne ha verificato il codice né ne propone la duplicazione.

## Fonti versionate

- D1 — [AGENTS Ardesia](https://github.com/AndreaMarro/ardesia/blob/ab563bc78384f6f901c9fbba1ae7ff53da490877/AGENTS.md), [AGENTS CRIC](https://github.com/AndreaMarro/ardesia/blob/77ce411db3b95afd45cb2a3ebe51588cbdded07c/officina-di-fisica/AGENTS.md).
- D2 — [STATUS memoria](https://github.com/AndreaMarro/ardesia/blob/ab563bc78384f6f901c9fbba1ae7ff53da490877/docs/cric-memory/STATUS.md), [Summa storica](https://github.com/AndreaMarro/ardesia/blob/ab563bc78384f6f901c9fbba1ae7ff53da490877/docs/cric-memory/sources/ARDESIA-SUMMA-20261206.md).
- D3 — [README CRIC](https://github.com/AndreaMarro/ardesia/blob/77ce411db3b95afd45cb2a3ebe51588cbdded07c/officina-di-fisica/README.md).
- D4 — [README Next](https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/README.md).
- C1 — [Dominio diario](https://github.com/AndreaMarro/ardesia/blob/77ce411db3b95afd45cb2a3ebe51588cbdded07c/officina-di-fisica/server/domain/error_diary.py).
- C2 — [Applicazione diario](https://github.com/AndreaMarro/ardesia/blob/77ce411db3b95afd45cb2a3ebe51588cbdded07c/officina-di-fisica/server/application/error_diary.py).
- C3 — [Contratto StudyRepository](https://github.com/AndreaMarro/ardesia/blob/77ce411db3b95afd45cb2a3ebe51588cbdded07c/officina-di-fisica/server/application/study_port.py).
- C4 — [Client diario](https://github.com/AndreaMarro/ardesia/blob/77ce411db3b95afd45cb2a3ebe51588cbdded07c/officina-di-fisica/static/js/diario.js).
- C5 — [Rendering UI](https://github.com/AndreaMarro/ardesia/blob/77ce411db3b95afd45cb2a3ebe51588cbdded07c/officina-di-fisica/static/js/ui.js).
