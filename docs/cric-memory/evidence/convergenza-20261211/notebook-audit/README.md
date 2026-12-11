# Sei notebook CRIC — delta documentale e consegna AND-279

**Registrato e osservato: 2026-12-11T03:30:58+01:00. Responsabile: Astra / notebook_sources; coordinamento root.**

## Esito operativo

Recuperate le sei associazioni corso–notebook dal registro dell’applicazione alla base `b9e34a0`. Acquisiti dal Mac e verificati tramite SHA-256 i sette file originali del presidio AND-279. Non è stato aperto alcun notebook, eseguito alcun input in NotebookLM o usato un secondo account. Il controllo del lettore resta **NOT_VERIFIED**; i 18 casi restano **NOT_RUN**.

Gli ID e gli URL operativi sono conservati soltanto nella copia riservata sul Mac. La matrice distribuibile contiene gli hash degli URL e la provenienza del registro, senza ripubblicare i collegamenti. Questo dossier non modifica import, condivisioni o permessi.

## Le tre evidenze hanno portate diverse

| Corso | Tema | Registro del 9 dicembre | Import attestato dal proprietario il 10 dicembre | Manifesto bibliografico storico | Secondo lettore |
|---|---|---:|---:|---:|---|
| C1 | Strumenti e meccanica | 1 | 9 | 35 | NOT_VERIFIED |
| C2 | Fluidi | 1 | 9 | 21 | NOT_VERIFIED |
| C3 | Termodinamica | 1 | 9 | 22 | NOT_VERIFIED |
| C4 | Elettricità e magnetismo | 1 | 9 | 25 | NOT_VERIFIED |
| C5 | Onde, ottica e radiazioni | 1 | 9 | 32 | NOT_VERIFIED |
| C6 | Ripasso e simulazione | 1 | 50 | 30 | NOT_VERIFIED |

Il registro dell’app contiene ancora `pilot_draft`, `sourceCount: 1` e `studentAccessVerified: false`. Il [commento del proprietario in #404](https://github.com/AndreaMarro/ardesia/pull/404#issuecomment-7596829030), aggiornato il 10 dicembre alle 20:12:24 CET, attesta successivi import: otto fonti aggiunte per C1–C5 e 49 per C6, oltre all’esempio iniziale. Sono dichiarazioni storiche sul profilo proprietario, non una lettura attuale del pannello fonti. Non è stato recuperato un inventario diretto degli ID e dei titoli di tutte le fonti realmente importate. In particolare, la voce Coulomb di C4 e la citazione del fascicolo C6 pp. 211–219 sono soltanto controlli puntuali riportati nella ricevuta.

I sei manifesti del presidio e il catalogo di 79 schede descrivono selezioni bibliografiche, non 79 file caricati nei notebook. Il kit studenti da 49 file e la successiva edizione privata da 49 fonti/55 file non sono equiparati a tali manifesti. I sette allegati storicamente mancanti restano non recuperati in questo ciclo.

## Delta utile rispetto al presidio

1. **Identità recuperata.** Sei collegamenti distinti provengono dal registro alla revisione indicata; la copia operativa conserva i valori esatti, quella pubblicabile gli hash. L’albero `main` è diverso dal ramo dell’applicazione: il 404 del medesimo percorso su `317d8df` non dimostra un problema del prodotto.
2. **Descrizioni da riconciliare.** Lo stato iniziale a una fonte e la ricevuta successiva a 9/50 non devono essere mostrati come osservazioni contemporanee. Il responsabile dovrà aggiornare il metadato dell’app solo dopo aver confrontato import effettivi e politica di accesso.
3. **Condivisione da verificare.** La ricevuta #404 dichiara visualizzazione per chi possiede il link, mentre i mandati allegati richiedono notebook privati riservati e sole prove pubbliche. È un potenziale conflitto di accesso, non una fuga dimostrata: lo stato attuale dei permessi non è stato osservato. Non ripubblicare i collegamenti o ampliare gli accessi sulla base di questa sola ricevuta.
4. **Localizzatori e diritti.** Si conserva il rilievo AND-279 su DOUG1: l’indice letto dal presidio non mostrava capitoli dedicati a fluidi o termodinamica. Per C2 erano stati identificati passi MSU1, per C3 DOUG2 §5.13. Nessuna fonte viene sostituita. Il coordinatore ha inoltre comunicato una verifica diretta DOUG1/DOUG2 alle 03:30:23 CET: l’attribuzione della licenza DOUG1 CC BY 4.0 resta limitata ai materiali coperti, con esclusioni per logo/copertina; non autorizza automaticamente l’import. La sua prova MSU1 è terminata con errore interno dello strumento, senza attestare lettura né errore del sito. Questa seconda verifica è registrata con autore e limiti distinti in `fonti-diritti.json`. Lingua, collegamento, import e ridistribuzione rimangono campi distinti in `fonti-diritti.json`.
5. **C2 senza duplicazioni.** I tre input esistenti sono su continuità/Poiseuille; il possibile pilot Luna sulle pp. 72–74 copre un altro campione. Il raccordo è esplicito in `criteri-raccordo.md`.

## Consegna e limiti delle prove

`presidio-and279/` conserva intatti input ciechi, oracoli, matrice, localizzatori esterni, ricevuta vuota del lettore, README e receipt. I sei controcalcoli e i 22 localizzatori risolti sono attività dichiarate dalla consegna AND-279; questo audit ne verifica la conservazione dei byte e la separazione degli input, senza attribuirsi una nuova esecuzione in NotebookLM. La [consegna datata su #367](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7607529213) e il blocco di Convergenza sequenza 54 sono acquisiti in `sources/`.

Le cinque TXT sono state controllate per hash e passaggi pertinenti, non rilette integralmente. Due sono identiche byte per byte. I passaggi su fonti, citazioni e accessi sono indicizzati in `allegati-lettura.json`. La copia locale del catalogo e il catalogo dichiarato dal presidio hanno hash differenti: sono conservati come snapshot distinti, senza inferire corruzione o equivalenza.

## Prossimo passo concreto

Un lettore già autorizzato apre i sei notebook esistenti, registra accesso e ruolo, acquisisce titoli/versioni delle fonti, esegue i tre input per corso senza vedere la chiave e apre ogni citazione. Compila `ricevuta-lettore-vuota.json`; non crea nuovi notebook, nuovi account o nuove condivisioni. Il responsabile riconcilia poi l’inventario con il programma e con il regime di accesso previsto. Solo quella prova può aggiornare l’attuale esito `NOT_VERIFIED`.
