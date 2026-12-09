# Avvio operativo con Paperclip

**Aggiornamento operativo del 9 dicembre:** leggere [dossier, ricevute e limiti](../../evidence/paperclip-optics-20261209/README.md). AND-2 e AND-3 sono stati eseguiti: diagnosi, riproduzione del difetto numerico e patch candidata verificata sulla griglia; nove osservazioni candidate in 3D e Tavola 2D sono conformi. Consumo rettificato AND-2; tentativo AND-3 interrotto con ricevuta indisponibile. Le istruzioni dell’8 dicembre conservate sotto sono una fotografia storica.

**8 dicembre 2026 — istruzioni preparate, configurazione non eseguita.** Questo documento riguarda gli agenti che costruiranno il prodotto; Paperclip non è il servizio destinato agli studenti.

## Punto di partenza reale

Dai log e dalla risposta health forniti da Andrea: Paperclip `2026.1207.0` è pronto su `http://127.0.0.1:3100`, Node 24.23.0, PostgreSQL integrato, autenticazione pronta e recupero avvio completato. Andrea conferma che Safari funziona. Non occorre ripetere installazione, migrazioni o riparazione Node. Il controllo Remote Desktop Commander di questa sessione non trova dispositivi collegati: non abbiamo accesso diretto al suo Mac. Possiamo procedere attraverso la schermata dell'istanza in Safari senza imporre un'altra installazione.

Il controllo health segnala un backup di circa 49 ore rispetto alla soglia di 26: prima delle modifiche operative verificare che esista un backup recente. Il messaggio `Heartbeat enabled (30000ms)` riguarda il servizio e non prova che agenti a pagamento stiano lavorando. Esistono già riferimenti a una società e un agente: controllarli prima di crearne altri.

## Schermate ricevute durante la prosecuzione

Andrea ha mostrato dashboard e chat dell'istanza. La dashboard indica quattro agenti abilitati, zero in esecuzione, uno in pausa, zero task in corso e spesa mensile registrata0,00USD; il budget visualizzato è **Unlimited**. La chat elenca `orchestrator`, `openai`, `openai2`, `vision`, e per la chat aperta compare `gpt-6.2-astra`. Questi dati non dimostrano il saldo del provider, la compatibilità della credenziale o gli eventuali cap dei singoli progetti.

Il passo guidato corrente è chiudere con **Cancel** la domanda iniziale e aprire **More**, per osservare le voci effettive di configurazione. Prima del ticket si riusano gli agenti utili e si controllano connessione, workspace, timer e limiti. Nessuna nuova configurazione, pausa o attivazione è stata eseguita dall'assistente attraverso queste immagini.

## Credenziale e budget: prima verifica

Il connettore OpenAI documentato offre API key oppure login tramite abbonamento Codex. L'abbonamento autorizza i run compatibili con i suoi limiti, non fornisce una API key universale. Il connettore standard supporta il runtime Codex, incluso Paperclip Runner con provider Codex. [P1]

Distinguere il credito comprato da Andrea dal beneficio API di alcuni abbonamenti ChatGPT: la documentazione OpenAI **esclude dal beneficio Codex usato tramite API key**. Il beneficio non aumenta la quota Codex con login. Cambiare soltanto il runner non supera questa esclusione. Saldo, valuta, scadenza, organizzazione e tipo di credito dei «50 euro» devono essere osservati nell'account; non sono stati verificati qui. [O1]

**Scelta:** usare credito acquistato compatibile, oppure quota Codex già disponibile; non comprare Gemini/Claude per risolvere un problema non ancora osservato. Nessun modello o prezzo di adapter va assunto disponibile senza controllo.

Proposta di controllo: primo ticket con **budget di progetto 2 USD**, un solo esecutore e revisione del consumo. Se utile e il saldo effettivo è almeno 50 USD, estendere a **40 USD lifetime**, mantenendo 10 USD fuori dal progetto. Sono tetti organizzativi proposti, non una previsione di costo né garanzia di realizzazione. I budget Paperclip sono in USD; il cambio non è automatico. I cap non fermano istantaneamente ogni addebito e una riserva per run limita l'ammissione, non il costo massimo del singolo run. [P2]

## Sequenza in Safari

1. Aprire l'istanza esistente. Rilevare società, agenti, progetto, lavori attivi e pianificazioni. Conservare ciò che è valido.
2. Controllare backup recente e workspace del progetto: repository e branch corretti, istruzioni `AGENTS.md`, nessuna credenziale nei file.
3. In **Connectors → OpenAI**, scegliere il metodo coerente con il credito/quota verificati. La chiave si inserisce nel campo segreto della UI, non in chat o nel repository. Assegnare la connessione solo agli agenti necessari. [P1]
4. Verificare runtime e permessi tramite il test dell'ambiente. Impostare esplicitamente sandbox/permessi: sul motore CLI classico la documentazione avverte che il bypass è attivo se lasciato implicito. I default dei nuovi agenti macOS possono usare il Runner sperimentale; non confondere configurazioni dei due adapter. [P3]
5. Configurare il cap del progetto; mantenere i timer degli agenti spenti e lavorare su assegnazione. Evitare funzioni opzionali di decisione in background finché non servono.
6. Collegare l'indice del progetto e assegnare il ticket pilota sotto. Al termine confrontare output, log e consumo provider. Un test di ambiente da solo non prova che il lavoro finale sia corretto.

La schermata della società/progetto e della configurazione agente in Safari è il prossimo dato necessario per dare indicazioni sui campi esatti dell'istanza; non serve un altro log di avvio.

## Squadra minima e confini

| Ruolo | Compito | Consegna |
|---|---|---|
| Builder | Flusso studente e collegamenti dati | Modifica piccola, percorso dimostrabile, evidenza di verifica |
| Curatore didattico | Risorse, esempi, quesiti, manifesti Notebook | Fonti e versioni, spiegazioni, revisione scientifica richiesta |
| Revisore su richiesta | Difetti scientifici, dati e UX | Rilievi riproducibili e criterio di accettazione |

Partire con un esecutore, poi al massimo due lavori contemporanei. Andrea decide offerta e pubblicazione. Niente CEO automatico, assunzioni autonome o budget ampliato dopo un fallimento. Dopo due tentativi infruttuosi sullo stesso blocco, produrre diagnosi e checkpoint. Due agenti non devono modificare gli stessi file in parallelo.

## Primo ticket pronto

> Incarico collegato a WORK-PAPERCLIP-LOCAL-BOOTSTRAP e WORK-MANDATE-09. Leggi AGENTS.md, genera lo stato previsto e apri docs/cric-memory/projects/2026-12-08-studente/README.md e 06_riuso_architettura.md. L'inventario iniziale è già svolto: non rifarlo e non costruire un nuovo diario. In un checkout isolato identifica lo SHA effettivo del consumer CRIC e verifica un solo caso sintetico del diario esistente in tre condizioni: risposta corretta con aiuto; risposta corretta autonoma su famiglia diversa; risposta autonoma su ulteriore famiglia dopo il tempo richiesto. Usa codice e test pertinenti esistenti, con tempo controllato; non aspettare realmente tre giorni. Consegna una tabella con input, stato osservato, reviewedAt/delayedAt, azione successiva, comando/prova e SHA. Distingui lettura del codice da test eseguito. Se individui una discrepanza, proponi un solo intervento minimo con criterio di accettazione, senza applicarlo in questo ticket. Niente accesso ai percorsi di studenti reali, migrazioni, pubblicazioni o nuovi connettori. Registra eventuale blocco e costo osservato nel runtime/provider; non stimarlo come se fosse misurato. Aggiorna la memoria pertinente attraverso il normale flusso di review. Fermati alla consegna, senza avviare altri lavori.

Il ticket è eseguibile senza aspettare la scelta visiva. Il successivo intervento UI attende quella scelta e usa il difetto o il divario effettivamente individuato, senza ripartire da una riscrittura. La creazione dei sei notebook procede dai pacchetti approvati; la verifica dell'integrazione esterna rimane un ticket prioritario separato. Budget e timebox impediscono che l'orchestrazione diventi più grande del prodotto.

## Fonti operative

- P1 — [Connettore OpenAI](https://docs.paperclip.ing/connectors/openai/).
- P2 — [Costi, budget e riserve](https://docs.paperclip.ing/guides/day-to-day/costs/).
- P3 — [Codex adapter, Runner e permessi](https://docs.paperclip.ing/reference/adapters/codex/).
- O1 — [Crediti API da abbonamento: eleggibilità ed esclusione Codex](https://developers.openai.com/api/docs/guides/chatgpt-api-credits).

La workspace controllata conteneva appunti di progetto, non codice OpenAI/Paperclip: la verifica tecnica usa perciò la documentazione ufficiale. Nessuna credenziale letta, nessun acquisto e nessun run a pagamento eseguito.
