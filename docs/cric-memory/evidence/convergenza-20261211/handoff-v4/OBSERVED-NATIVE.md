# Consegna nativa v4: esiti osservati

**11 dicembre 2026 · Europe/Rome · responsabile: Astra coordinatore.**

Il principio unificatore chiede evidenze prima delle affermazioni. La v4 è stata quindi portata oltre gli schemi simulati, con una prova HTTP sul server Paperclip installato, versione 2026.1207.0. Il risultato riguarda la consegna circoscritta di un rapporto. Nessun modello è stato chiamato in questi esperimenti e nessun prodotto è stato approvato.

## Sequenza verificata

| Evento | Data dell'evento, CET | Esito e fonte |
| --- | --- | --- |
| Review del contratto offline | 11 dicembre, 02:33–02:46 | Il root ha rilevato lo scope nativo inesistente `task`; la versione corretta usa esplicitamente `board`. La controprova sullo schema installato conserva il rifiuto originale. |
| Primo esperimento, AND-288 | 11 dicembre, 02:43:24–02:43:29 | Documento registrato e riletto; seconda creazione senza revisione rifiutata con 409. PATCH finale rifiutato con 422; run `75d0f71d-289a-4de4-82a8-5dc0cba60a81` fallito e conservato. |
| Diagnosi del 422 | 11 dicembre, 02:44–02:46 | La route consente `expectedExecutionPolicy` soltanto in un aggiornamento delle sole policy. La risposta JSON ricavata da quel messaggio è di 65 byte e ha lo stesso SHA-256 `b1e2cbc6a65c36014b797bbca03d37fb3aefe51cb0b34f8607b7603ea80f7696` conservato dalla richiesta fallita. Lo schema generale non bastava a rilevare il vincolo. |
| Retry automatico nativo | 11 dicembre, concluso alle 02:44:05 | Run `af809b84-d03c-4585-85b7-66e063fa99d4` respinto dal lease prima di chiamate HTTP. Il coordinatore ha disabilitato il risveglio e ripristinato il binding; nessuna inferenza ripetuta. |
| Versione corretta, AND-289 | 11 dicembre, 02:49:09–02:49:16 | Run `6a127fd3-9ecb-47d2-9644-a9baaf8fe3ac` **succeeded**, exit 0. Documento registrato identico, conflitto 409 verificato, PATCH del solo rapporto 200, ticket done. |
| Verifica e ripristino | 11 dicembre, 02:49:55 | Configurazione e budget Luna ripristinati; timer e wake spenti. AND-283 mantiene fingerprint, stato backlog e proprietario fissati prima della prova. AND-288 cancellata come variante fallita/sostituita, mai trasformata in test riuscito. |

La [ricevuta finale](native-corrected/restoration-and-final.json) distingue stato del ticket, stato del run, byte del rapporto e stato del gate. Il [risultato del worker](native-corrected/probe-spool/6a127fd3-9ecb-47d2-9644-a9baaf8fe3ac/result.json) conserva **modelState: not_requested** e **providerRequests: 0**. Il rapporto ha SHA-256 `cc66fe6c015e29d322427a30e04f2e28341afd6074868d79bf88adb712943895`.

## Confini della conclusione

- La consegna di un nuovo rapporto delimitato funziona nel percorso HTTP osservato. Non è la prova di un esecutore multiagente continuo, né di un successivo incarico con modello.
- Il PATCH non cambia policy, assegnazioni o gate. Il preflight legge condizioni e ownership; la route mantiene i propri controlli. La versione installata non offre qui un confronto atomico generico dello stato dichiarato dal client.
- Il gate AND-283 era privo di proprietario; il coordinatore lo ha assegnato al ruolo Astra già previsto dal titolo. L'assegnazione ha incrementato statusVersion da 0 a 1, lasciando invariati stato, policy, parent e dipendenze. Non è stata inventata un'approvazione umana.
- Il codice dei test precedenti e le ricevute fallite restano disponibili. La prima lettura del controllo di versione era troppo restrittiva; la relativa [rettifica](../astra-gate-owner-assessment-20261211.json) conserva l'assert fallito e la differenza reale.
- **Zero richieste provider** è un fatto di queste esecuzioni delimitate. I valori contabili nativi non sono una fattura né una verifica del saldo corrente presso il provider.

## Riproducibilità e limiti operativi

Il dossier include planner, fixture offline, controprove sul codice installato, due esecutori nativi fissati ai rispettivi contratti e intenzioni/esiti delle richieste. Le ricevute attuali distinguono 37 test Python e 11 verifiche mirate sul sorgente installato dalla prova HTTP completa. I backup delle configurazioni con eventuali credenziali sono esclusi. Gli input già presenti in Git sono identificati dal commit e dai loro hash, senza duplicarli.

Questi contratti appartengono agli esperimenti registrati, hanno scadenza e lease monouso. **Non rieseguirli per avviare un nuovo lavoro.** Un incarico futuro richiede input e ticket propri, un binding esplicito, protezioni di costo e responsabilità di revisione; i vecchi wrapper restano vincolati ai loro incarichi storici.
