# Manuale illustrato e ciclo Paperclip

Consegna in bozza del 10 dicembre 2026. La [candidata #399](https://github.com/AndreaMarro/ardesia/pull/399) osservata è 1351da1aab8c2a557db37dcc406c89f52f7bf475. Il [libro con sorgenti, copertine e ricerche #401](https://github.com/AndreaMarro/ardesia/pull/401) è a b837bcf584b7bc5e54186992ee28956a5791e195. Le due linee di lavoro conservano le proprie revisioni.

## Cosa può usare lo studente

Il lettore locale Ardesia-CRIC.html contiene la copertina blu e gialla, il PDF originale di 233 pagine, 232 voci navigabili, 57 figure estratte dal PDF e 57 nuove prove legate alle figure. Ogni prova ha un indizio su richiesta, due alternative, una spiegazione e una riprova. La copertina del file PDF rimane quella originale. Il lettore mostra la copertina scelta da Andrea.

Le 184 domande con soluzione presenti nel sorgente LaTeX sono state convertite in HTML e MathML. Le 546 formule sono state conservate. La soluzione si apre su richiesta. Questa conversione conserva i contenuti del libro e non costituisce una nuova revisione scientifica delle 184 domande. I riferimenti interni rimandano alle pagine dell’indice.

Il diario registra tentativi e aiuti, presenta date selezionabili lungo una freccia temporale, distingue richiami futuri e attività effettive. Una risposta corretta subito dopo la spiegazione mantiene il richiamo del giorno successivo. Il salvataggio locale richiede di selezionare Ricorda. Le schede aperte nello stesso browser uniscono gli eventi prima di salvarli. Disattivare Ricorda elimina la copia memorizzata. Questo diario offline resta separato dal diario dell’app CRIC.

## Prove osservate

[Il registro browser](browser.log) comprende tutte le 57 prove e le 184 autoverifiche a 375 e 1280 pixel. Sono stati osservati apertura e zoom delle figure, formule, assenza di overflow, indizio, risposta, riprova, navigazione per date, ritorno da un richiamo futuro e due pagine aperte con salvataggi successivi. La verifica del diario dell’app e dei vettori C2 usa i moduli effettivi della candidata, serviti in un contesto browser isolato.

[Le 28 prove locali del codice](codice.log) riguardano selezione dell’ultima attività, richiami, stabilità dei banchi e portata in ingresso. Il controllo C2 copre 68 stati e i 130 campioni temporali del collector. Ventiquattro stati delle altre tre reti restano uguali. La [ricevuta](receipt.json) distingue queste prove dalla CI.

Sulla candidata indicata sono verdi 23 controlli. Evidence fallisce ancora con 15 fallimenti e 27 errori su 924 test. Il [nuovo replay 035](035/capture.json) ha raccolto dieci casi reali su cinque banchi, in 2D e 3D, con database temporaneo. Le osservazioni numeriche coincidono con il rapporto storico. Le immagini 2D dei banchi 01 e 05 differiscono nei byte. Nel confronto visivo effettuato formule, valori, etichette e direzioni coincidono. Le impronte storiche non sono state modificate.

## Produzione e riesame di Paperclip

[revisioni.json](revisioni.json) collega ogni figura ai ticket autore e ai due giudizi. Dieci lotti hanno completato il percorso delle 57 figure. Le descrizioni accessibili di tre schede sono state corrette dopo i rilievi dei revisori. Le risposte tronche sono rimaste escluse fino alla consegna e al riesame di una nuova risposta. Un recupero della sola revisione usa gruppi più piccoli e conserva il testo già prodotto.

Il coordinatore sul Mac è in Paperclip-Workspaces/ardesia-ops-20261210/officina. I servizi e la situazione aggiornata si consultano da PAPERCLIP.md, status.json, esiti.json e oggi/dist/index.html. Il ciclo successivo riguarda il consumer 035. AND-209 e AND-210 hanno raggiunto il limite di uscita. AND-211 e AND-212 hanno consegnato codice e controprove. AND-213 e AND-214 hanno richiesto di isolare la causa del rifiuto e verificare il digest restituito. La rettifica procede entro lo stesso limite del ciclo.

Sono stati corretti il blocco improprio sulla soglia di avviso, il ritorno degli agenti da errori conclusi e il recupero delle pause rilasciate da Paperclip. Le pause intenzionali, gli arresti reali e i vincoli economici restano operativi. I task e le ricevute conservano l’identità. Un invio incerto resta accantonato. Il loop ha un solo assegnatore e lavora in parallelo fino a 16 esecutori sui contributi indipendenti. Due revisori ricevono le consegne separatamente. Astra è riservata alla regia e alle scelte difficili. Il primo contributo di Astra del ciclo illustrato è incompleto e il ticket lo dichiara.

## Riproduzione e limiti

I file schede.json, lettore.html, indice.json e figure contengono i risultati osservati. Lo script assemble.py ricostruisce la consegna byte per byte usando i file originali del libro. La ricevuta include le impronte delle sette fonti.

Il tetto cumulativo del progetto locale è 3 USD, quello dell’azienda 5 USD. Il ciclo officina ha un limite applicato di 1,40 USD e 120 richieste. Ogni richiesta ha un limite di ingresso e di uscita. Il programma misura disponibilità, spazio e dipendenze. I controlli periodici non richiedono inferenze. La finestra di nuovi invii termina alle 23 del 10 dicembre. Il Mac deve rimanere acceso e connesso. La quota effettiva del piano Codex viene ricontrollata prima dell’incarico AND-21 dopo le 10:23.

Restano da risolvere la convalida complessiva del corpus, le letture online autorizzate e l’accettazione del prodotto da persone reali. Il lettore offline è fruibile, con contenuti in revisione. Nessun dato di produzione è stato modificato e nessuna bozza è stata promossa o pubblicata commercialmente.

## Aggiornamento del riesame 035

AND-215 ha corretto la controprova. AND-216 e AND-217 hanno dato parere favorevole. Il [selettore prodotto da Paperclip](selector.py) conserva il percorso storico predefinito e richiede percorso, immagini e digest insieme per una nuova raccolta. La [controprova di Paperclip](selector_test.py) distingue il motivo di ogni rifiuto. Il [controllo isolato](selector-check.json) ha verificato dieci casi di contratto e nove mutazioni. Il fingerprint atteso proviene dalla lettura indipendente di Git e delle dipendenze. Questo controllo riguarda il selettore sulle prove raccolte e non esegue nuovamente tutti i moduli dell’app.

[Il riepilogo di continuità](continuita.json) conserva la decisione di Astra AND-218 e le stime economiche. Astra ha indicato il corpus come priorità. Il prossimo passaggio è riconciliare le prove correnti con i consumer e mantenere il replay storico, quindi lanciare il collaudo complessivo sulla candidata modificata. Il log completo già disponibile su 1351da1aa resta valido per quella revisione. Il codice del selettore è una consegna operativa locale e non è ancora innestato nel runtime o nei verificatori della candidata.
