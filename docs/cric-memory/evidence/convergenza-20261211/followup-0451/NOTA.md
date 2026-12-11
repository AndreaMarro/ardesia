# Evidenze per il prossimo checkpoint della memoria

**11 dicembre 2026 — Astra / notebook_sources.** Pacchetto pubblico preparato per l’integrazione unica del coordinatore root. Contiene sei evidenze selezionate, questa nota e il manifest. La preparazione del pacchetto non costituisce una pubblicazione in Git o Pages né una modifica dello State Space.

## Contenuto e risultati verificati

| Evidenza | Ruolo |
| --- | --- |
| [Review AND-279](and279/review.md) | Revisione indipendente dei quattro addenda: ipotesi, unità, italiano, fonti e controcalcoli. Nessun errore nei quattro risultati; due precisazioni circoscritte. |
| [Ricevuta della review](and279/receipt.json) | Date, metodo, fonti, impronte e limiti. I controcalcoli sono locali; non sono risposte ottenute da NotebookLM. |
| [Ricevuta r2](and279/r2-receipt.json) | Attesta l’edizione privata r2 depositata e riletta sul Mac alle 04:31:05 CET: esempio C4 limitato al vuoto e localizzatore S6 completato. Undici righe di formule e quattro controlli invariati; originali conservati. |
| [Piano Quaderni](quaderni/PIANO.md) | Distingue il fix degli accessi, la conservazione dei PDF e la successiva adozione editoriale. Nessuno dei sei target è nell’allowlist delle 89 migrazioni automatiche. |
| [Ricevuta della diagnosi](quaderni/receipt.json) | Verifica di sei sorgenti contro i blob Git 3e80, confronto con b9 e limiti dell’ispezione. Il revisore non ha aperto il database. |
| [Osservazioni pubbliche](quaderni/observations-public.json) | Dati del confronto e della verifica operatore, con un solo percorso assoluto locale omesso. |

La review scientifica ha controllato direttamente i passi pertinenti delle sei fonti indicate e ha svolto quattro controcalcoli indipendenti. La r2 è stata prodotta, conservata privatamente e verificata con un confronto circoscritto. Il testo integrale dell’addendum, della r2 e dei loro diff non è incluso.

La diagnosi del rilascio ha identificato due fatti operativi: il deployment normale non adotta automaticamente il seed e i PDF devono corrispondere ai fingerprint dei record live. L’assenza del PDF corretto può produrre un download 409. Il tool nativo di conservazione gestisce 13 fascicoli e non inizializza il catalogo. I sei contenuti richiedono una successiva operazione editoriale, distinta dal fix degli accessi.

## Aggiornamento comunicato da root

Root ha comunicato il **successo del backup alle 04:42:56 CET dell’11 dicembre 2026** e questi esiti della sua ispezione: **«991 heads/versions»**, i sei target alla versione 1 senza bozze, e tutti i 13 PDF b9 corrispondenti oppure già durevoli. Questa nota conserva la formulazione del conteggio senza trasformarla in due contatori indipendenti.

È un esito riferito dal coordinatore, non una nuova ispezione del backup da parte di questo agente. Il backup e i suoi contenuti non sono presenti nel pacchetto. La corrispondenza dei PDF con i bundle o la loro presenza durevole non viene confusa con una ricevuta di successiva conservazione o deployment.

Le ricevute storiche restano immutate: i loro limiti descrivono ciò che il rispettivo autore aveva effettivamente verificato. L’aggiornamento di root è riportato separatamente qui.

## Minimizzazione e impronte

Cinque documenti sono copie byte per byte degli artefatti sorgente. In `observations-public.json` è omesso esclusivamente il valore del percorso assoluto dell’interprete sul Mac; il manifest registra hash e dimensione sia del sorgente sia della copia pubblica.

La ricevuta diagnostica originale conserva quindi l’hash dell’originale `observations.json`. **Quell’hash non va confrontato con la copia redatta:** l’hash della copia pubblica è nel manifest. Le ricevute possono inoltre riferirsi ad artefatti di supporto dei dossier originari che non fanno parte di questa selezione.

Prima dell’inclusione sono stati confrontati i testi con i sei URL e ID privati dei notebook ed eseguiti controlli per URI di database, URL notebook, percorsi locali assoluti e marcatori di credenziali. Le pagine web presenti nel pacchetto appartengono soltanto a OpenStax, NPTEL e BCcampus. I risultati e l’insieme dei file effettivamente controllati sono registrati nel manifest.

**NotebookLM: NOT_RUN. Secondo lettore e inventario delle fonti importate: NOT_VERIFIED.** Il pacchetto non cambia questi stati, non include credenziali, backup o originali riservati, e non duplica il piano strategico del progetto.
