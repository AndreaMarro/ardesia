# Revisione indipendente: falso blocco del preflight Paperclip

**Osservazione:** 11 dicembre 2026, 00:03 CET, Europe/Rome.
**Responsabile:** agente `science_quality`.
**Metodo:** sola lettura sul MacBook-Air-di-Andrea; nessuna modifica, ammissione o chiamata al modello eseguita.

## Verdetto

**Il requisito “risolvere tutti i 10 eventi e le 2 ricevute prima di riprendere qualsiasi lavoro” è aggiunto dal preflight personalizzato; non corrisponde alla policy di ammissione nativa osservata.** È corretto rimuovere questa equivalenza dal preflight e riprendere un pilot strettamente limitato, purché l'ammissione nativa autorizzi effettivamente la nuova operazione. Non occorre falsificare a zero i costi incerti, modificare gli arresti di spesa o aspettare che il contatore grezzo delle anomalie diventi zero.

## Prove lette direttamente

1. `/Users/andreamarro/.npm/_npx/43414d9b790239bb/node_modules/@paperclipai/server/dist/services/budget-exposure.js`, 188 righe.
   - La query `exemptFromUnpricedBlock` distingue ricevute finali indisponibili, chiusura scaduta, cattura fallita, costo parziale noto e consumo API/subscription senza token osservati.
   - Il contatore di eventi effettivamente bloccanti esclude esplicitamente quei casi; gli eventi restano nel sistema dei costi.
   - Il codice indica che la contabilità incompleta è esposizione, non un blocco generale; le riserve e i costi osservati alimentano l'esposizione. Richiama SPEC 11.6, invariant 3. Questa revisione ha letto il codice, non il testo separato della specifica.
2. `/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211/preflight.py`, 38 righe.
   - La condizione `if quality or h['pendingRunCount']` impone `HOLD_ACCOUNTING_AND_PROVIDER_BALANCE` quando esiste qualsiasi anomalia grezza o ricevuta pendente.
   - La decisione ignora `status` e `unpricedEventCount` della valutazione nativa per lo scope.
   - Anche il ramo senza anomalie rimane in attesa del saldo provider; non è una dimostrazione di credito esaurito.
3. GET `http://127.0.0.1:3100/api/companies/f481b77b-34ab-40a9-8e1d-5d7456b74dbd/budgets/overview`.
   - Company: `status=ok`, `hardStopEnabled=true`, `unpricedUsagePolicy=block`, `unpricedEventCount=0`, `pendingRunCount=2`.
   - Progetto `090d98eb-333b-4bba-8c95-236e8fd27dae`: stessi stati; riserva nativa osservata pari a zero.
   - Spesa osservata company/progetto: 355,76144 centesimi USD, cioè **3,5576144 USD**. Residuo dei tetti: **8,4423856 USD** company e **6,4423856 USD** progetto.
   - Le otto nuove policy di Luna/Sol risultano `ok`, senza eventi non prezzati bloccanti. Questo descrive il budget; non dimostra che gli agenti siano già in esecuzione.
   - Nessun incidente attivo o approvazione pendente nell'overview. Due agenti precedenti risultano in pausa manuale/setup; non è una pausa generale dovuta al budget.

I residui sono **residui dei tetti Paperclip**, non saldo bancario, credito promozionale disponibile o fattura riconciliata del provider. Gli importi del ledger non dimostrano che tutti i costi del provider siano già stati acquisiti.

## Pilot raccomandato e controlli obbligatori

**Ambito proposto:** una Luna, incarico utile in sola lettura, massimo tre richieste al modello, nessun accesso shell deciso dal modello, un unico artefatto di uscita, limite complessivo **0,05 USD**. La riserva d'incertezza già prevista di **1,133 USD** resta preservata e identificabile; non deve essere cancellata né conteggiata due volte come nuovo consumo. Questa revisione conferma la necessità di conservarla, non riconcilia nuovamente tutti gli eventi che ne determinano l'importo.

1. **Ammissione effettiva:** usare la procedura nativa prima del nuovo lavoro e prima delle successive richieste/operazioni a pagamento secondo il relativo contratto. Una lettura `status=ok` non è una prenotazione atomica e non protegge da una corsa con altri processi.
2. **Costo massimo calcolabile:** verificare disponibilità e tariffa del modello scelto; derivare un limite superiore complessivo dai massimi di input e output di tutte e tre le richieste, compresi storia, risultati degli strumenti e token di ragionamento se fatturati nell'output. Il limite di 12.000 input/2.000 output deve valere sul conteggio effettivo, non sul solo prompt iniziale o su una stima per caratteri. Non attivare strumenti con tariffe aggiuntive non incluse.
3. **Nessuna ripetizione invisibile:** disabilitare i retry automatici del client per le richieste a pagamento. Persistenza prima dell'invio di identificativo, richiesta prevista e riserva; dopo l'invio, conservare request/response ID e uso ricevuto. Un esito ignoto mantiene riserva e stato ignoto: prima riconciliare, poi decidere se ripetere.
4. **Strumenti limitati:** broker con percorsi consentiti, letture limitate e strumenti tipizzati; il modello non fornisce comandi shell arbitrari. Scrittura solo nel percorso assegnato al pilot. Nessuna modifica di produzione, credenziali o policy di budget.
5. **Controllo positivo:** la traccia deve dimostrare almeno una lettura reale tramite strumento e un risultato che dipende dall'artefatto letto, con riferimento al suo hash/versione. Messaggi di avvio, un comando `--version` o un output precompilato non bastano.
6. **Accettazione:** revisore distinto controlla la pertinenza del risultato. Registrare separatamente: esecuzione riuscita, artefatto utile, verifica superata, contabilità ricevuta. Soltanto dopo il pilot valutare l'aumento della concorrenza.
7. **Errori del provider:** credito esaurito, modello non disponibile o rifiuto della richiesta sono esiti da registrare. Non autorizzano acquisti, aumenti automatici di tetto o ripetizioni continue. Il saldo provider sconosciuto non va descritto come zero né come 50.

Tra CLI matura e piccolo ciclo Responses con broker esistente, scegliere quella che dimostra concretamente questi limiti. Una CLI conosciuta senza limite dimostrabile di richieste/costo non è automaticamente preferibile per questo pilot.

## Stato da riportare nello State Space

`verified`: falso blocco identificato nel preflight; ammissione di budget nativa attualmente non bloccata.
`proposed`: correzione del preflight e pilot da massimo 0,05 USD alle condizioni sopra.
`not_executed_by_this_review`: patch, avvio agente, inferenza, aumento dei tetti e riconciliazione delle ricevute pendenti.
`next_check`: ammissione atomica al momento dell'avvio e ricevuta del pilot; aggiornare con nuova data e conservare questo record.
