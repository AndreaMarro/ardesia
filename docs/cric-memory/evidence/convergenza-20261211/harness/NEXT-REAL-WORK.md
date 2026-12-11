# Lavoro produttivo dopo il pilot

**Data:** 11 dicembre 2026, Europe/Rome. **Stato:** proposta non attivata. Il dispatch resta al coordinatore principale. Nessuna espansione implementata in questa fase.

## Condizione di passaggio

Avviare il pilot già preparato soltanto tramite l'ammissione nativa Paperclip. Verificare nel run reale: richiesta al provider, lettura effettiva del broker, risultato pertinente, usage ricevuto e contabilizzazione. I test locali e il deposito non soddisfano questa condizione.

Il pilot usa una baseline dichiarata di 35 file, SHA256 `57809ca9f2e57a570ade09f8ad4ec7aa342d1b643dc8615cc37d446bcd46675c`, base Git `68cc026c279836edf294874e0b808fac3251e0d2`. Il successivo lavoro di prodotto deve ripartire dalla candidata più recente, fissata con hash completo dall'integratore, senza chiamare attuale questa baseline.

## Piccola squadra con risultati utilizzabili

| Ruolo | Input fissato | Output verificabile | Limite |
| --- | --- | --- | --- |
| Luna: italiano e orientamento | Testi visibili della nuova landing, mappa delle azioni e collegamenti, hash del pacchetto | Elenco di problemi con citazione del passaggio, conseguenza per lo studente, riscrittura proposta e priorità | Nessun giudizio di resa visiva senza schermate; nessuna promessa non dimostrata |
| Luna: fonti e coerenza didattica | Unità del libro, quiz, soluzione e fonte pertinente in un pacchetto piccolo | Mappa delle affermazioni supportate/mancanti e segnalazioni di incoerenza | Lavoro inizialmente indipendente dall'altro revisore; le citazioni devono rinviare al testo letto |
| Sol: autore della correzione | Stessi file e hash, difetti accettati, perimetro di scrittura esplicito | JSON con proposta di patch, motivazione, file/base hash, verifiche richieste e parti non modificate | Nessuna esecuzione della patch prodotta dal modello; niente shell libera |
| Sol: revisore | Quesito originale o comportamento richiesto, prima della conclusione dell'autore; poi patch proposta | Controprova indipendente, difetti residui e decisione motivata per ogni correzione | Il consenso non sostituisce la verifica dei calcoli, delle fonti o del comportamento |

Il coordinatore applica soltanto patch controllate nel worktree proprietario, dopo verifica di base hash e perimetro dei file. Esegue i controlli pertinenti, conserva ricevute e aggiorna gli incarichi esistenti: AND-275 landing, AND-276 didattica, AND-277 diario/adattività. Non crea un secondo backlog o una seconda autorità contabile.

## Ordine utile per il lancio

1. Tutte le anteprime pubbliche: italiano, azione successiva comprensibile, collegamenti e corrispondenza tra promesse e contenuti.
2. Esempi pubblici dei sei corsi: soluzione indipendente, significato fisico, unità, passaggi e distrattori. Il rapporto indica esattamente quali elementi sono stati verificati.
3. Notebook e libro: pacchetti piccoli con origine, pagina/posizione, data, versione e hash. Il broker attuale legge testo approvato; per PDF occorrono estratti preparati e verificati dall'integratore, non accesso dichiarato ma inesistente.
4. Adattività: tracce riproducibili di errore, aiuto, nuova famiglia, richiamo differito, corpus esaurito e riavvio. Produzione e verifica lavorano sullo stesso schema di eventi e su versioni fissate.

## Cosa riusare e cosa cambiare

La verifica reale degli adapter l'11 dicembre 2026 ha mostrato che Corpus, Diario e Design puntano ancora a bridge `bounded` delle campagne precedenti. Tutti inviano Responses con `tools=[]` e scrivono `response.md` e `receipt.json`. Questi eseguibili non modificano autonomamente il repository. Un eventuale collector separato richiede verifica prima di riuso; un semplice wake-up non li trasforma in esecutori con strumenti.

Riutilizzare identità, incarichi, collegamento API gestito e contabilità. Preparare nuovi input e contratti della campagna corrente, non riattivare ciecamente i vecchi grant o prompt. Conservare il runner limitato, i controlli nativi, le ricevute e la separazione tra proposta e applicazione.

## Budget

Nessun acquisto e nessuna modifica automatica dei tetti. Per un Sol occorre ricalcolare la riserva con le sue tariffe: il limite Luna da 0,05 USD non è trasferibile. Il coordinatore sceglie dimensione dei pacchetti e numero di richieste compatibili con i residui nativi, mantenendo la riserva d'incertezza. Il primo aumento di capacità viene deciso dopo un risultato reale accettato, senza attendere la risoluzione di anomalie storiche che la policy nativa non considera bloccanti.

La contabilità del pilot deve distinguere uso osservato, stima nativa e fattura provider. L'eventuale `input_tokens_details.cache_write_tokens` rimane nella risposta originale; il parser Codex aggregato non viene esteso con campi inventati.
