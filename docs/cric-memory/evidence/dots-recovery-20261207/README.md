# Recupero Dots del 7 dicembre: fonti, artefatti e limiti

[Memoria canonica](../../README.md) · [Manifest delle fonti e dei byte](source-manifest.json) · [Mandato corrente integrale](../../sources/MANDATO-DAIANA-20261207.md) · [Checkpoint della candidata](../daiana-review-20261207/checkpoint.json)


## Seguito corrente dopo la pubblicazione

Il [verbale dei due blocchi aggiornati](space-current-followup.json) conserva contenuti completi, hash e readback: Piano unico sequenza15, Sei microcorsi sequenza9. La rilettura immediata ha trovato un intervento Dot concorrente, preservato integralmente: LAB3D-09 esteso ancora a passi di1cm e correzione locale dichiarata fuori build, senza nuovo link a patch nel blocco. È una fonte attribuita, non una patch recuperata né una parte del nostro PASS. Sono aggiunte soltanto le prove hosted reali, il dossier remoto e i limiti per corso; nessun token. La rilettura iniziale delle sei Pages senza delta rimane lo snapshot storico precedente, non una misura permanente dello Space.

## Che cosa è stato recuperato

Le sei Pages richieste nel mandato sono state lette integralmente nei blocchi correnti. Sono state recuperate undici risorse effettive, conservate con ID, versione, dimensione e SHA-256 nel manifest. Le copie delle Pages sono fotografie temporanee del contenuto letto; questa consegna non crea un secondo Piano unico. Nessuna Page o fonte esterna è stata modificata. Le affermazioni storiche interne a una Page restano datate anche quando la Page ha un aggiornamento recente.

| Fonte | Revisione letta | Ultimo aggiornamento UTC | Copertura |
| --- | --- | --- | --- |
| [Piano unico V4](https://chatgpt.com/space/page_6bc21ec3547c8191b5f109cf64959fed) | sequenza 13 | 7 dicembre, 10:00:13 | Tutti gli 86 blocchi correnti. |
| [Mappa operativa](https://chatgpt.com/space/page_fd335b009744819183a6b600bcdde880) | sequenza 8 | 6 dicembre, 01:39:04 | Tutti i 92 blocchi correnti. |
| [Sei microcorsi](https://chatgpt.com/space/page_388bf08fe500819198e677d64fd1f76f) | sequenza 8 | 7 dicembre, 07:32:52 | Tutti i 60 blocchi correnti. |
| [Convergenza e incarichi](https://chatgpt.com/space/page_d508e072e97c8191adc5e8ce4573dd8a) | sequenza 3 | 6 dicembre, 01:19:13 | Tutti i 47 blocchi correnti. |
| [Allegato esecutivo](https://chatgpt.com/space/page_1dc67378b45881919ab50b5b3e568270) | sequenza 4 | 6 dicembre, 01:18:55 | Tutti i 24 blocchi correnti. |
| [Dossier strategico](https://chatgpt.com/space/page_92c3f9b591248191a53aef8e18803759) | sequenza 3 | 6 dicembre, 01:37:33 | Tutti i 44 blocchi correnti. |

La ricerca dei file salvati per CRIC/Ardesia dal 5 dicembre ha restituito undici risorse pertinenti e nessun cursore ulteriore. Non prova l'assenza di altri file con nomi diversi o di output non salvati. Il piano storico Markdown è stato ispezionato per struttura e sezioni pertinenti; non viene dichiarata una rilettura integrale di tutti gli allegati. Per i PDF la lettura del testo e delle proprietà è distinta dalla revisione visiva e scientifica.

Le conversazioni originali private non sono state recuperate integralmente. Il connettore `personal_context` non è disponibile al coordinatore in questa sessione: estratti, summa e Pages non sono presentati come trascrizioni complete. La rilettura delle fonti ministeriali e la riconciliazione del repository sono lavori separati del coordinatore e dei collaboratori; i risultati qui non anticipano tali verifiche.

## Delta rispetto a GitHub e conservazione della storia

Il collega incaricato del repository ha osservato `docs/cric-c1-c6-quaderni-20261205` a `ca161046a552e001ab4589b96a9a5b7d896fabdb`, figlio di `c6db7f9`, con data 6 dicembre 01:13:51 UTC. Quel commit aggiunge un riscontro notturno e record documentali; non contiene i nuovi percorsi `c5-native` e `c2-transfer`. La memoria corrente parte da `main@4f1493c8a28daa1ef601902c853c84482073ad61`, che già contiene la consegna iniziale C1–C6 e la summa.

L'archivio `CRIC-C2-riprova-e-grafo.zip`, versione 2 del 6 dicembre 17:10 UTC, conserva un mbox di quattro commit successivi:

| Data dell'evento, Europe/Rome | Incremento conservato |
| --- | --- |
| 6 dicembre 08:29 | Pilota stampa C5 e controlli formato C6. |
| 6 dicembre 11:08 | Candidato nativo C5, font della fixture e stamp circoscritto. |
| 6 dicembre 15:07 | Pratica C2 e ritorno C5 dopo il login. |
| 6 dicembre 18:08 | Matrice dei diritti per 13 fascicoli e confronto dei pin del corpus. |

I quattro patch sono stati applicati in sequenza soltanto in una directory temporanea vuota, limitando l'estrazione ai nuovi file di prova. Da quella ricostruzione sono copiati qui i file nuovi; non vengono importati `graph.json`, `INDEX.md`, `index.html`, record, RUNLOG o NEXT del mbox. Le proiezioni correnti si rigenerano dai record riconciliati. Il manifest conserva hash del mbox, elenco originale dei file modificati e hash dei 32 file aggiunti. L'archivio originale è raggiungibile tramite il proprio ID, senza memorizzare URL firmati. Quattro copie testuali C1 avevano una riga vuota terminale che viola `git diff --check`: è stato rimosso soltanto un LF per file, senza cambiare testo, codice o risultati. Gli [originali byte per byte](original-c1-text-artifacts.zip) e la [provenienza prima/dopo](text-normalization-provenance.json) restano conservati; il manifest distingue i byte correnti dagli originali.

## Artefatti consultabili nella memoria

| Risorsa | Stato e destinazione |
| --- | --- |
| [Pilota C1](../c1-c6-20261205/c1-pilot/README.md) | Famiglia sintetica originale: generatore, 12 input, diagnosi inventate, chiavi e prova JSON. Le chiavi sono per chi controlla; il prompt di revisione cieca indica quali soli input inviare. Nessuna integrazione nel Core. |
| [Pratica C2](../c1-c6-20261205/c2-transfer/README.md) e [HTML](../c1-c6-20261205/c2-transfer/C2-recupero-portate.html) | Prototipo offline con numero e metodo separati, senza account o salvataggio. La nuova biblioteca di revisione conserva l'originale e un adattamento con script esterno. |
| [Pilota nativo C5](../c1-c6-20261205/c5-native/README.md) | Fixture su F5: font, renderer esistente, stamp, accesso e link. Include gli insuccessi iniziali. Non è un modulo da importare nella produzione. |
| [Patch cold-entry](../c1-c6-20261205/c5-native/cold-entry.patch) | Hunk inerte circoscritto a due route C5; mantiene i diritti server. La candidata corrente sviluppa il ritorno composto per materiali e laboratori e richiede prove nuove. |
| [Matrice accessi](../c1-c6-20261205/c5-native/access-matrix-1800.json) | Ricevuta storica su handler loopback, account sintetici e PDF C5 precedente. |
| [Pin del corpus](../c1-c6-20261205/runtime-pins-paired.json) | Stesso test su due SHA, con [log F5](baseline-runtime-evidence-with-lockfile.log) e [log candidato storico](candidate-runtime-evidence.log). Non è un replay browser nuovo. |

Le risorse iniziali R2, matrice di prontezza e PDF illustrato C5 di due pagine sono già in [C1–C6](../c1-c6-20261205/README.md) e non sono duplicate. I PDF nativi completi del prodotto non vengono copiati nella documentazione pubblica della memoria: il manifest ne conserva provenienza e hash; la candidata protetta possiede il materiale destinato alla revisione.

## C5: due edizioni, due perimetri di prova

**Edizione del 7 dicembre:** `CRIC-C5-Quaderno-candidato-07-dicembre.pdf`, 666.162 byte, SHA-256 `601f172db15334a41e02f3d97e10decd12646f139801e302498a1092255082ff`, 25 pagine. Sono stati estratti testo e proprietà di tutte le pagine e letti indice, segnalibri e annotazioni; ispezione visiva delle sole pagine 1 e 13. L'indice separa Unità 4 «Onde meccaniche» da pagina 1 e Unità 7 «Radiazioni e ottica» da pagina 14. Il banco ottico è a pagina 25. È la migliore edizione recuperata per questa maggiore struttura, non una certificazione dell'intero testo.

Tre URI effettivi: syllabus MUR 2026 a pagina 1 e due rimandi a `https://officina-di-fisica.vercel.app/#materiale/C5-L10/C5` e `https://officina-di-fisica.vercel.app/#lab/LAB-C5/C5` a pagina 22. I link conservano l'host storico; l'originale va mantenuto se si genera una variante per la candidata. Mancano la patch sorgente archiviata del nuovo indice e una prova dei byte di questa edizione attraverso l'API nativa. Tag PDF, estrazione del testo e presenza di link non dimostrano accessibilità assistiva.

**Edizione del 6 dicembre:** 24 pagine, SHA-256 `13cf43c03da0135fff20611eb02fded203a1e0daa79921274a6a55f68dd1150c`, stamp `f7c1b128f9cb7bd4a0c036ed`. La matrice riferisce 364 risposte HTTP: tre condizioni × otto ruoli × 13 slot (312), più 52 dopo cambi di diritto. I 12 slot non modificati mantengono hash e diritti. È una ricevuta storica letta, non una nuova esecuzione del curatore e non la verifica del PDF da 25 pagine. La revoca nega download successivi; non ritira file già salvati.

La Page del 7 dicembre riferisce inoltre un banco C5 con 624 combinazioni e riduzione dei casi senza schermo raggiungibile da 519 a zero a livello di modello. Nessuna patch sorgente o ricevuta dettagliata è stata trovata negli archivi recuperati. Il risultato resta **dichiarato nella Page** e da ricostruire/verificare, senza promozione a funzionalità della candidata.

## C1, C2 e corpus: che cosa provano i controlli

La rigenerazione locale C1 ripete il verificatore originale: 12 istanze, 12 traslazioni dell'origine, 60 chiavi alterate respinte, tre invii diagnostici validi e sei invalidi. I cinque payload corrispondono alla ricevuta originale. Il verificatore della famiglia C2 produce 12 casi e respinge 36 mutazioni. La [ricevuta di riproducibilità](reproduction.json) registra la ripetizione sui file copiati. Sono prove del generatore/verificatore, non revisione cieca indipendente, verifica di tutte le schermate o osservazione dell'apprendimento.

La pratica HTML C2 parte da C2-Q044 v1 e risposta 22 mL/s, e distingue il valore dalla scelta del metodo. Due limiti conservati: la dicitura originale «Riprova senza aiuti» è più forte di quanto dimostri l'interazione guidata; dopo dodici casi l'indice torna al primo senza segnalare l'esaurimento. La Page dei corsi del 7 dicembre conferma che il percorso nativo diario/lettore non distingue ancora due ragionamenti errati nei casi riferiti. Il prototipo non dimostra quell'integrazione.

Il confronto dei pin verifica la vecchia ricevuta del banco a F5 `77ce411d` e fallisce a `bd36dc01` con `Bench UI evidence instrument/runtime stale`. Strumento e protocollo coincidono; 24 file runtime cambiano, senza entrate mancanti o nuove. Le dieci prove browser preesistenti sono controllate, **non rieseguite**. Questo identifica un'incompatibilità di quella ricevuta, non spiega automaticamente tutti i 17 failure e 28 errori del run storico e non autorizza a cambiare impronte per far passare il gate.

## Recupero ancora necessario

1. Raccordare sorgenti e stamp della nuova edizione C5, conservando l'originale e verificando i byte distribuiti dalla candidata.
2. Recuperare o ricostruire la patch del banco C5 del 7 dicembre e verificarne l'intervallo reale.
3. Riconciliare la diagnosi C2 nel percorso nativo, con evidenze sul metodo e distinzione dell'aiuto.
4. Concludere integrazione corpus e prove sul candidato effettivo, conservando le ricevute storiche.
5. Ottenere la revisione di Daiana e le decisioni esplicite di Andrea sulla versione consegnata. I test non le sostituiscono.
