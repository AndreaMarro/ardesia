# Decisioni, domande aperte e riscontri

**8 dicembre 2026.** Il progetto è completo come riferimento di lavoro. «Definitivo» non significa che prezzo, comportamento dei fornitori, accettazione visiva ed efficacia siano conosciuti prima delle relative prove.

## Dubbi chiusi o delimitati

| Domanda | Risposta sostenibile | Stato della prova |
|---|---|---|
| Serve creare un modello personale? | No, per quiz, diario e prime regole bastano software e materiali revisionati; AI facoltativa per compiti specifici | Scelta architetturale, coerente con codice esistente |
| Il diario richiede API AI a pagamento? | No. Le nostre API applicative possono salvare e selezionare senza un LLM | Codice CRIC letto su revisione esatta |
| Notebook ha API/MCP? | Sì, API ufficiale in preview; non equivale a accesso ai risultati dei quiz | Documentazione Google consultata |
| Possiamo registrare automaticamente i quiz nativi Notebook? | Non è documentata una telemetria ufficiale sufficiente nelle capacità esaminate | Limite documentale; prova account non eseguita |
| Sei notebook sono fattibili? | Preparare fonti e crearli è plausibile; condivisibilità e flusso vanno provati per tutti e sei | Specifica pronta, notebook non creati |
| Alpha Test/Testbusters sono integrabili? | Collegamenti e segnalazioni personali sono semplici; automazione richiede un canale autorizzato e dati affidabili | Nessuna API pubblica per terzi identificata; accordi privati non esclusi |
| Esiste materiale ufficiale MUR pertinente? | Sì, Universitaly indica esercitazioni e simulazioni2026/27 CRUI–MUR–CISIA. API, export e diritti di importazione restano non verificati | Fonte ufficiale letta; nessun account o tentativo importato, dettagli in05 |
| Basta il consenso dello studente? | Non attribuisce i diritti sui materiali altrui né autorizza ogni forma di estrazione | Condizioni dei fornitori e principi privacy consultati |
| Possiamo osservare qualunque app? | Nessuna integrazione universale è dimostrata; un'estensione ha perimetro e limiti specifici | Proposta da verificare per piattaforma |
| È già tutto in CRIC? | Esistono diario e prime regole; qualità, raggiungibilità e aggregati docente richiedono altre prove | Cinque sorgenti letti; nessun collaudo completo del prodotto |
| Va buttata CRIC? | No. Si semplifica l'ingresso e si selezionano i componenti validi, conservando il resto con il proprio stato | Raccomandazione progettuale |
| Cosa vede Andrea? | Aggregati utili; condivisione individuale scelta dallo studente | Requisito dell'utente; applicazione API da verificare |
| Paperclip è rotto? | I log forniti riportano server ready e Andrea conferma Safari; questo non prova agenti configurati | Dichiarazione e log dell'utente, non accesso diretto al Mac |
| Dobbiamo comprare Gemini/Claude? | Non prima di aver provato il runtime e il credito già disponibili | Raccomandazione economica; saldo non verificato |
| Il prodotto sarà nuovo sul mercato? | Non nei singoli ingredienti. La combinazione può essere utile se l'esecuzione è migliore sul bisogno specifico | Concorrenza verificata, vantaggio CRIC da dimostrare |
| Il 10 gli studenti sapranno già di essere bocciati? | Il calendario distingue prova e risultati: comunicare la difficoltà percepita senza attribuire esiti | Calendario MUR, dettagli in 07 |

## Le poche decisioni che richiedono Andrea

1. **Direzione visiva.** Scegliere una delle tre proposte o la combinazione motivata descritta in 04. Serve prima del codice UI, non prima della verifica read-only o della configurazione Paperclip.
2. **Offerta.** Confermare calendario, prezzi finali, posti, durata e ruolo di C6. Le cifre 39/55 euro restano ipotesi ricostruite, non un listino appena approvato.
3. **Supporto.** Stabilire canale, tempi di risposta e limiti del supporto incluso. Il messaggio «Se vuoi, ti aiuto» deve corrispondere a una disponibilità reale e sostenibile.
4. **Account operativi.** Individuare account Notebook e disponibilità del canale di integrazione esterna; verificare credito/quota realmente utilizzabile da Paperclip senza condividere segreti in chat.
5. **Accettazione del contenuto.** Identificare i materiali effettivamente pronti e il revisore; una bozza generata non diventa approvata perché appare ordinata.

## Riscontri tecnici di questa sessione

| Sistema | Osservazione | Cosa non prova |
|---|---|---|
| `ardesia/main` | Base documentale `ab563bc78384f6f901c9fbba1ae7ff53da490877`; rete esistente `docs/cric-memory` | Stato permanente dopo questa sessione |
| CRIC canonico | `officina-di-fisica@77ce411db3b95afd45cb2a3ebe51588cbdded07c`; cinque file diario letti, dettagli in 06 | Test funzionale sul deploy o diagnosi personale corretta |
| Candidata Daiana | Ramo `review/cric-daiana-20261207`, head osservata `76072e798031e168569f8437b6faaf5e963382e5`, draft PR391 | Approvazione umana o rilascio del nuovo progetto |
| Ardesia Next | `main@26e414777970d1eaddedc7069b78d4a9f6f738f2`; patrimonio e confini documentati | Collegamento già operativo con il repository del diario CRIC |
| CRIC pubblico | Nel browser cloud la home mostrava «Dati non validi»; documento HTTP200, `/api/state`400 con errore interno di lettura403; stesso esito a un tentativo di riapertura | Indisponibilità universale, causa definitiva o comportamento sul Mac di Andrea |
| Percorsi | Health del servizio distinto `percorsi-v14-20261012-feedback-tracking`: query DB riuscita, 637 quiz, 90 famiglie, 0/16 risorse scritte marcate revisionate | Qualità di 637 quiz, prontezza editoriale, salute della diversa app CRIC |
| Sito Andrea | Sito `andreamarro.it` trovato tra i progetti accessibili; WordPress non ha restituito un sito Andrea modificabile nella ricerca eseguita | Necessità di ricreare il sito o assenza assoluta di altri account WordPress |
| Paperclip | Dai log utente: versione2026.1207.0, startup ready, uso in Safari; warning backup di49,4ore rispetto a26. Il controllo Remote Desktop Commander non trova dispositivi collegati; schermate successive mostrano quattro agenti, zero task in corso e budget visualizzato Unlimited (dettagli in10) | Backup aggiornato ora, credenziali valide, costi sotto controllo o worker già attivo |

Il generatore di stato repository è stato eseguito; la CLI GitHub locale non autenticata lascia PR/check non disponibili in quel report. Le letture via connettore sono un riscontro distinto. Non trasferire i conteggi o gli health fra prodotti.

## Rischi che cambiano una decisione

**Contenuti mediocri confezionati meglio.** Mitigazione: selezionare meno passaggi per pagina, ma spiegazioni complete, controlli scientifici e varianti autentiche. La pulizia visiva non certifica qualità.

**Integrazione promessa prima dei dati.** Mitigazione: contratto di evento, prova su un fornitore e stati espliciti. Se il canale manca, dichiararlo; il ponte manuale non va venduto come sincronizzazione automatica.

**Dipendenza dall'aiuto.** Mitigazione: registrare gli aiuti, ridurli e verificare un problema nuovo a distanza. Non usare il punteggio assistito come prova di autonomia.

**Tempo del docente sottostimato.** Mitigazione: registrare preparazione, supporto e revisione, oltre alle ore live; rivalutare prezzo e formato sui costi osservati. Le simulazioni economiche non prevedono la domanda.

**Semplicità ottenuta perdendo valore.** Mitigazione: conservare corpus, strumenti, storia e provenienza; esporre progressivamente solo il necessario. Nessuna cancellazione o riscrittura totale è richiesta da questo progetto.

## Strumenti applicati e limiti della consegna

Product Design ha guidato brief, alternative e criteri; Superpowers la struttura del progetto e la review indipendente. Consensus e SciSpace sono stati usati per cercare/verificare ricerca, poi confrontata con fonti primarie. Hugging Face ha consentito ispezione di modelli/licenze, senza benchmark locale. Figma contiene una mappa FigJam reale; le tre immagini sono concept generativi. Il plugin del sito Andrea ha fornito un health circoscritto, non un audit dell'intera esperienza.

WordPress è stato interrogato senza trovare il target ricercato. Sales ha sostenuto posizionamento e sostenibilità. Visualizzazione web, Hyperframes e opzioni native/web hanno informato le specifiche: non sono stati implementati grafici interattivi, video o app macOS per giustificare la presenza dei plugin. Il prodotto usa uno strumento quando semplifica un compito concreto.

Le osservazioni umane degli studenti, i notebook, le integrazioni, il benchmark dei modelli, i pagamenti e la configurazione agenti sono **non eseguiti** in questa consegna. L'avanzamento documentale e quello del prodotto rimangono separati.
