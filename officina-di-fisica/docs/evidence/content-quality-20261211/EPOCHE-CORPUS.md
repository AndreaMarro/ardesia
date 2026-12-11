# Prove attuali e prove storiche — 11 dicembre 2026

Preparazione: 2026-12-11T03:11:23.029834+01:00. Astra / content_audit.

La correzione di sei spiegazioni e dell’etichetta del percorso, insieme al controllo degli accessi della PR #411, ha modificato il fingerprint complessivo. I risultati storici f7a1 non sono prove dell’installazione nuova. Per questo la candidata aggiunge moduli datati, selezionati esplicitamente dalla registry soltanto dopo la generazione di report positivi.

## Che cosa cambia e che cosa attesta

Dieci nuovi moduli separano le nuove osservazioni dai verificatori precedenti. `epoch-module-diff.json` elenca gli SHA e le funzioni modificate; le funzioni degli oracoli matematici, dei confronti e della raccolta numerica sono identiche nell’AST. I nuovi percorsi e SHA corrispondono ai file osservati nel job e depositati una sola volta. Le descrizioni delle precedenti revisioni scientifiche restano attribuite al lavoro precedente; non sono una nuova ispezione di tutte le immagini.

Il nuovo contratto delle tre revisioni e il lettore base64 sono stati letti indipendentemente da science_quality. La ricevuta descrive esattamente questo perimetro e non rinnova alcuna accettazione. La revisione visiva corrente riguarda dieci immagini e conserva tre fragilità note, descritte in `visual-observations.json`.

I test storici ricevono una ricostruzione autentica di `b9e34a00a3c29579478288dffd38ece37608d207`, con fingerprint f7a1 verificato. Non cambiano i loro assert o i pin dei verificatori. La fixture conserva le vecchie edizioni, i vecchi report e i precedenti registri nei loro byte. Le controprove correnti restano separate e richiedono H37f.

## Generazione e chiusure

`refresh_current_epoch_20261211.py` esegue i confronti originali sul runtime corrente; controlla ogni identità di attività e genera nove report. Solo dopo un report positivo sullo stesso ID, nello stesso batch e sullo stesso runtime, rinnova ciascuna delle sei chiusure già esistenti. Archivia prima i vecchi report e il vecchio ledger, senza riscrivere il motivo o la prova del ritiro. `humanApproval` resta `NOT_RUN`; non avviene pubblicazione.

I digest del contenuto pubblicato cambiano con le sei spiegazioni. Il generatore ripete quindi gli import originali in SQLite temporanei per i 219 pacchetti, preservando tutti i loro assert. Non sostituisce a mano un digest nei report. Il risultato è una candidata locale nel runner, da scaricare e controllare prima di qualsiasi commit dei derivati.

## Denominatori e verifiche ancora necessarie

La raccolta delle anteprime legge la registry originale: 206 pacchetti di domande, che comprendono 3.312 record storici, più 13 pacchetti di revisioni di attività, per 219 pacchetti complessivi. La precedente descrizione di tre revisioni si riferiva alle sole revisioni di esperimenti rinnovate qui; non descriveva tutte le revisioni della registry. Il runner non contiene una lista ridotta e controlla i pacchetti effettivi.

Questo patrimonio DRAFT storico appartiene al corpus di 4.606 quesiti; è distinto dai sei JSON principali del prodotto, che contengono 605 quesiti e 767 record, e dal catalogo completo di 991 record / 606 quesiti (513 studio e 93 simulazione). Il lavoro non dichiara una validazione scientifica completa dei 605 quesiti.

Il workflow della generazione ha esclusivamente permessi di lettura. Non esegue codice ricevuto negli artifact, non modifica GitHub, non effettua merge e non distribuisce il prodotto. Restano necessari i report browser attuali, il gate corpus ordinario e la riproduzione del checkpoint. Gli esiti reali saranno registrati dopo l’esecuzione, senza trasformare la preparazione in un PASS.
