# CRIC — contenuti serviti, recupero C2 e continuità del percorso

**Aggiornamento 2026-12-11T09:26:42.169472+01:00:** il difetto mobile descritto sotto è ora corretto e pubblicato nella [#425](../release-425/README.md). Il controllo pubblico alle 09:20:49 CET conserva la pagina 73 in entrambi i motori. Le sezioni originali conservano il contesto della scoperta; [outcome corrente](outcome.json) e [ricevuta di rilascio](../release-425/release-receipt.json) ne precisano la disposizione.

**11 dicembre 2026. Responsabile: root.** Le date e le versioni delle singole prove sono conservate nelle ricevute collegate. La richiesta corrente di Andrea comprende tre verifiche: contenuti disponibili agli iscritti, recupero facoltativo C2, percorso mobile dal libro all'esercizio e ritorno; include una prima domanda reale con citazione in NotebookLM.

## 1. Le sei spiegazioni nuove non sono ancora quelle pubblicate nell'archivio

La lettura nativa delle **08:49:07 CET**, in transazione di sola lettura, trova tutti i sei target alla **v1**, con `draft=null` e una sola versione conservata. Nei sorgenti della release `bbcac288` sono presenti le v2. Il percorso applicativo seleziona la versione pubblicata dall'archivio; le attività già avviate conservano la propria coppia ID/versione.

| ID | Titolo corrente | Archivio osservato | Sorgenti della release |
| --- | --- | --- | --- |
| C1-Q009 | Velocità annotata in reparto | v1 | v2 |
| C2-Q051 | Una stenosi idealizzata | v1 | v2 |
| C3-Q051 | Espansione con apporto limitato | v1 | v2 |
| C4-Q051 | Un parallelo dentro una serie | v1 | v2 |
| C5-Q051 | Il mezzo mancante | v1 | v2 |
| C6-Q053 | Una focale da due distanze uguali | v1 | v2 |

Gli hash delle **991 heads, 991 versioni e 13 fascicoli** coincidono ancora con la conservazione delle 04:50. Sei PDF inclusi nella build sono già candidati aggiornati, ma il selettore trova prima i fascicoli durevoli coerenti con l'edizione v1. Il manuale integrale statico è una risorsa diversa e non eredita questo riscontro.

Le sette GET anonime verificano health e cataloghi C1–C6; cinque target compaiono come v1 e C6-Q053 è escluso dall'elenco pubblico perché appartenente a simulazione. La verifica dei diritti sull'immagine immutabile trova profili non autore abilitati, che possono essere sintetici: non attesta un cliente pagante. Il browser disponibile a root apre Quaderni come ospite. **Nessuna sessione autenticata di uno studente è attestata.**

Nessuna adozione v2, reinizializzazione o modifica allo storico. La copia temporanea dell'archivio usata dall'audit è stata rimossa dopo il confronto; i backup preesistenti sono intatti.

[Dossier dei contenuti](subscriber/README.md) · [ricevuta corrente](subscriber/current-content-receipt.json) · [percorso di selezione nel codice](subscriber/source-paths.json).

## 2. C2: scelta e persistenza provate su un caso concreto

Sul codice `bbcac288`, con browser reali **Chromium a 320 px e WebKit a 390 px** e account sintetici su localhost, il test registra l'errore 18 in C2-Q044, lascia il recupero tramite **Torna al quaderno**, ricarica e ritrova il tentativo con lo stesso hash. Anche il nuovo esercizio aperto ma non ancora risposto si conserva dopo uscita e ricarica. Il successivo risultato corretto non riscrive l'errore.

| Primo problema | Nuovo problema |
| --- | --- |
| C2-Q044 v1: trovare la portata del secondo ramo di un raccordo in regime stazionario. | C2-Q041 v1: trovare il volume accumulato in un recipiente durante un intervallo. |
| 840 mL/min = 14 mL/s; 36 − 14 = **22 mL/s**. | 9 − 5 = 4 L/min; 45 s = 0,75 min; 4 × 0,75 = **3 L**. |
| Bilancio senza accumulo, incognita una portata. | Bilancio con accumulo, incognita un volume e tempo esplicito. |

La diversità è accertata esaminando il ragionamento dei due problemi. Il solo campo `family` non certifica ogni coppia del catalogo. I due payload sono identici a quelli osservati in produzione alle 08:49; account e ambiente restano quelli della prova isolata.

Il diario spiega la proposta in relazione ai 5 o 15 minuti scelti e distingue l'indicazione associata al quesito dalla causa non accertata del singolo errore. Offre unità, ripartizione tra rami e «Non so ancora» come aiuti facoltativi. **Non esiste un comando esplicito «Salta per ora»: uscire non salva una preferenza di rinvio e non nasconde il consiglio.**

La #424 non implementa queste regole: cambia due frasi server ed è ancora una bozza distinta. Nella shell studente restano altre etichette che parlano di «da solo», da correggere separatamente. Una risposta corretta successiva non dimostra autonomia generale o trasferimento dell'apprendimento.

[Dossier C2](c2/README.md) · [protocollo e risultati](c2/behavior-report.json) · [integrità finale](c2/closure-receipt.json) · [raccordo con la produzione](c2/c2-content-binding.json). Il primo FAIL del protocollo è conservato. L'assenza di overflow è misurata soltanto sulla schermata finale, non su ogni stato del percorso.

## 3. Telefono: percorso raggiungibile, difetto nel ritorno al libro

La prova pubblica a **390 × 844 px**, su WebKit e Chromium, percorre la landing, apre la pagina 72 del libro, passa alla 73 e torna alla 72, apre la prova sui fluidi e la spiegazione, quindi usa il ritorno al libro. Sulla release #423 il ritorno riapre la copertina, perdendo la pagina sfogliata. Anche la navigazione Indietro conferma il difetto.

Questa anteprima dichiara che non salva tentativi personali: il difetto riguarda la posizione di lettura. La correzione circoscritta conserva apertura e indice nella sola scheda, con gestione dello storage indisponibile. Il suo stato di review, integrazione e pubblicazione va letto nella ricevuta mobile corrente: non viene dedotto dal successo della prova locale.

## 4. Notebook: una nuova domanda e una citazione aperta realmente

Root ha aperto il notebook **C2 — Fluidodinamica · Bozza di revisione** nella sessione autorizzata di Andrea. La lista e la casella di domanda indicano **nove fonti selezionate**; l'intestazione storica con otto fonti conserva la propria data. L'osservazione corrente non deriva dal vecchio registro di un'unica fonte.

È stata inviata **una sola domanda nuova**, formulata nella sessione, sul confronto fra due tubi identici collegati prima in serie e poi in parallelo, mantenendo la stessa differenza di pressione. La risposta distingue la continuità all'interno di una configurazione dal confronto fra configurazioni e ricava correttamente, nel modello ideale adottato, questi rapporti parallelo/serie:

| Grandezza | Rapporto osservato e verificato |
| --- | --- |
| Resistenza equivalente | 1/4 |
| Portata totale | 4 |
| Portata di ciascun tubo | 2 |
| Caduta di pressione di ciascun tubo | 2 |

La **citazione 6, C2-dispensa.pdf**, è stata aperta: mostra il diagramma e le relazioni di serie e parallelo pertinenti al calcolo. È stata aperta anche una citazione della precedente risposta del 9 dicembre, nella nota pilota originale. La nuova risposta distingue principi riportati nelle fonti e rapporti ricavati.

La prova usa il profilo di Andrea, con comandi di modifica disponibili. **Non prova l'accesso di un secondo lettore o di uno studente.** Nessun import, modifica di fonti, nuova nota, condivisione o invito. Le due attese scadute durante la generazione non hanno causato il reinvio della domanda. La ricevuta è una trascrizione redatta delle osservazioni UI e del DOM visibile, non un export nativo della risposta o del PDF.

[Ricevuta del pilot reale](notebook/live-pilot-receipt.json). I 18 input preparati restano un lotto distinto non eseguito: questo è un nuovo caso esterno a quel lotto. Il precedente blocco delle 06:18 riguarda il contesto dell'estensione ed è conservato; la prova corrente usa una sessione autorizzata disponibile nel browser cloud.

## Verifica e continuità

Le ricevute separano ambiente reale, fixture, proposta, implementazione, pubblicazione e accettazione umana. Root conserva l'integrazione della memoria; ogni artefatto acquisito mantiene i propri byte e il proprio manifest. La review C2/Notebook è documentale e matematica, non una seconda esecuzione del notebook.

Le priorità residue sono l'accesso effettivo con un account studente, l'adozione editoriale delle sei v2 preservando le v1, la maggiore chiarezza della scelta di rinvio e le etichette ancora troppo assertive del diario. L'automazione oraria risulta in pausa nell'osservazione delle 08:46; questa sessione non ne modifica lo stato.

### Provenienza della correzione mobile — 2026-12-11T09:11:00.888024+01:00

La candidata revisionata è la [PR #425](https://github.com/AndreaMarro/ardesia/pull/425), commit `35356d8c3074e18f081c13b43b0a3d35a2469d83`. Questa registrazione precede merge e pubblicazione; il loro eventuale esito viene attestato separatamente. I riferimenti in `outcome.json` si risolvono dalla radice dichiarata in `evidence_base`. La lettura corrente della #424 ha un intervallo di acquisizione esplicito in `pr424-readonly-current.json`; la data delle 09:04 nella sintesi iniziale non costituisce un’ora indipendente della lettura.

### Conservazione dei sorgenti acquisiti

Il [pacchetto originale dell’audit](subscriber-source-originals.zip) conserva i sette file nativi byte per byte e il loro manifest. La copia leggibile del README usa paragrafi al posto di due a-capo Markdown con spazi finali, per rispettare il controllo del repository. [Ricevuta e hash](subscriber-readme-normalization.json); le altre sei copie sono identiche agli originali.
