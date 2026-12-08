# Daiana · revisione guidata, annotazioni e guida operativa

## Chiusura locale · ricevute archiviate, nuova pubblicazione pendente

**Stato: LOCAL_VERIFIED_REMOTE_PENDING.** Il working tree successivo alla base `76072e798031e168569f8437b6faaf5e963382e5` è accompagnato dal [riepilogo delle prove locali](local-checks.json), dalle [impronte dei 25 file nuovi o modificati](sources-sha256.json), dalla [provenienza delle copie](provenance.json) e dalla [storia delle esecuzioni](execution-history.json). Gli hash dichiarati nella review distinta e nel modulo annotazioni coincidono con questo snapshot. Gli hash raccolti all’archiviazione non vengono presentati come impronte retroattive dell’istante di ogni esecuzione.

| Prova osservata | Risultato e ricevuta |
| --- | --- |
| Suite Node completa | **323/323**, zero failure e skip: [log originale compresso](npm-test.log.gz). Comprende i sei test del modulo e i sette del questionario; non sommare quei sottoinsiemi al totale. |
| Python mirato | **7/7**, exit 0: [log diretto](python-packaging.log), bootstrap delle pagine e pacchetto hosted. |
| Percorso completo della revisione | **5 gruppi**, zero errori di pagina: [session-final-2](session-final-2/report.json). Primo sguardo, pagina nativa, segni e immagine, export HTML/JSON, import su seconda origine vuota, dati precedenti e 390/320 CSS px. |
| Annotazioni | **8 gruppi**, zero errori di pagina: [run-6](annotations/run-6/report.json); [ricevuta del modulo](annotations/module-verification.json). Selezione, disegni, PNG reale, ripresa, conflitti, import e pannello mobile. |
| Bootstrap delle pagine native | **5 gruppi**, zero errori e zero scritture didattiche: [ricevuta finale](bootstrap-runtime-2026-12-07T13-29-58-105Z.json). Attivazione esplicita, permanenza nella scheda, arresto e CSP originale. |
| Contratti indipendenti | **4 import legacy + 4 storage/import**: [legacy finale](review-data-contracts.json), [storage finale](review-storage-import-contracts-2026-12-07T13-32-53-817Z.json). I rispettivi RED sono conservati. |
| Review distinta | [independent-review.json](independent-review.json): rilievi risolti e verifiche al momento della pubblicazione ancora pendenti. Nessuna approvazione umana attribuita. |
| Guida PDF | [Ricevuta completa](guide-pdf-check.json): otto pagine A4, testo e link di tutte le pagine controllati, due render ispezionati. |

Le prove browser sono locali e sintetiche. La fixture Chromium condivide lo storage fra alcuni contesti: il restore finale verifica un archivio vuoto su **una seconda origine locale**, non una generica promessa di isolamento fra profili. I segni di pagina e quelli su immagine restano evidenze differenti. Nessun partecipante umano e nessuna efficacia didattica o validità scientifica sono dedotti da questi risultati.

Gli arresti precedenti rimangono nella storia: trasporto locale, upload del file, stato del protocollo/export, attesa dell’arresto asincrono, navigazione mobile collassata e teardown della fixture. La review ha inoltre corretto importazioni legacy che perdevano varianti, record illeggibili sovrascritti e salvataggi misti che nascondevano dati ancora volatili. I RED/GREEN dei contratti sono inclusi; i riepiloghi storici dichiarano quali report precedenti sono conservati soltanto nell’ambiente locale.

Il pacchetto conserva ricevute piccole e log, senza screenshot grandi, backup completi, preflight di accesso, grant, cookie o dati privati. Il log npm è gzip deterministico senza modificare il testo; `provenance.json` riporta anche hash e dimensione dell’originale. I riferimenti a immagini o preflight dentro le ricevute originali restano riferimenti alla loro provenienza e non affermano che quei file siano inclusi qui.

**Restano da osservare:** nuova SHA/tree, CI remota e distribuzione HTTPS di questo incremento. Il punto dinamico per i risultati successivi è la [draft PR #391](https://github.com/AndreaMarro/ardesia/pull/391), con i suoi check e le ricevute di deployment della SHA effettiva. Questo pacchetto non dichiara che la nuova versione sia già pubblicata e non eredita la CI della base. Il seguito è congelare e pubblicare lo stesso tree, osservare i gate, verificare accesso/identità/percorsi/download sulla preview e poi usare gli episodi di Daiana per scegliere poche prove di miglioramento.

## Checkpoint iniziale di preparazione (storico)

**7 dicembre 2026 · bozza locale del dossier, pubblicazione dell’incremento pendente.** La base applicativa osservata è `76072e798031e168569f8437b6faaf5e963382e5`; la nuova revisione è il working tree successivo, da fissare e verificare su una nuova SHA. Il contenitore resta la [draft PR #391](https://github.com/AndreaMarro/ardesia/pull/391). La chiusura della memoria e delle correzioni CI su `main` (`ab563…`, riscontro del coordinatore) è storia del lavoro precedente, non la base runtime di questo incremento.

La candidata precedente aveva una propria consegna e proprie ricevute. Non trasferire i suoi risultati a questi nuovi file. Il [dossier precedente](../README.md) conserva recupero, correzioni e provenienze; i suoi passaggi ancora formulati come azioni da fare sono snapshot storici, da leggere insieme alla memoria integrata nelle PR [#392](https://github.com/AndreaMarro/ardesia/pull/392) e [#393](https://github.com/AndreaMarro/ardesia/pull/393).

**Da completare dal coordinatore:** SHA/tree della nuova candidata, inventario finale, ricevute UI e contratti, revisione distinta, stato reale dei gate, nuovo deployment e prova HTTPS. Queste voci sono pendenti in questo checkpoint, anche quando una prova locale è già disponibile altrove e deve ancora essere archiviata e raccordata.

## Nuovo mandato e scelte

Andrea ha richiesto un questionario approfondito, possibilità di selezionare e disegnare sulle pagine e negli appunti, e una guida operativa per Daiana, massimizzando utilità ed efficienza. Questo è il seguito della candidata di revisione già preparata, non la riapertura di un recupero completato.

Il percorso usa obiettivi realistici, un primo sguardo prima della visione, poche risposte essenziali per compito e approfondimenti facoltativi. Le proposte sul tutor seguono l’esperienza attuale. Tutte le risposte possono essere lasciate vuote; una revisione parziale non viene classificata come fallimento.

Per conservare il comportamento delle pagine originali, il questionario apre il prodotto in una nuova scheda e aggiunge il pannello di annotazione. L’ipotesi di incorporarvi il prodotto in un iframe è stata scartata: la soluzione scelta rispetta la policy esistente e non richiede di allentarla. La revisione usa dati locali e file esportati; non introduce un secondo ledger del lavoro didattico, un servizio di raccolta o invii automatici.

## Contenuto e percorsi

| Elemento | Sorgente | Ambito |
| --- | --- | --- |
| Protocollo | [percorso.json](../../../../preview/daiana/percorso.json) | Versione `2026-12-07.1`; 16 passaggi, 13 essenziali e 3 facoltativi; 70 minuti indicativi in tre blocchi da 22, 22 e 26 minuti. |
| Compilazione | [sessione.html](../../../../preview/daiana/sessione.html), [sessione.js](../../../../preview/daiana/sessione.js), [quaderno.js](../../../../preview/daiana/quaderno.js) | Passaggi, ripresa, risposte, approfondimenti, ordine A/B persistente e collegamenti alle pagine native. |
| Annotazione | [pagina.js](../../../../preview/daiana/pagina.js), [annotazioni.js](../../../../preview/daiana/annotazioni.js) | Selezione testuale, area, pennarello, punto, osservato/atteso/effetto/idea, contesto pagina e compito. |
| Consegna | [dossier.js](../../../../preview/daiana/dossier.js) | HTML leggibile, backup JSON e importazione; appunti precedenti mantenuti, nessun invio automatico. |
| Guida | [HTML stampabile](../../../../preview/daiana/guida.html), [Markdown](../../../../preview/daiana/guida.md), [PDF](../../../../preview/daiana/guida-daiana.pdf) | Istruzioni pratiche, pause, ripresa, annotazioni, documenti, confronto e consegna. |

Il nucleo comprende primo sguardo, contesto e familiarità, un compito per ciascuno di C1–C6, ritorno e conservazione del lavoro, confronto R1.2, schermo piccolo, sintesi e consegna. La compilazione di un corso richiede tre risposte principali: esito con aiuti/non provato, facilità 1–7 con N/O, episodio concreto. Domande aggiuntive sono sotto `detail:true`. Il futuro tutor, il ciclo riscontro/riprova e una deviazione durante una spiegazione sono approfondimenti a scelta.

Il confronto R1.2 conserva l’ordine A→B o B→A e chiede l’ordine effettivo. La seconda lettura beneficia della conoscenza del caso: rapidità e successo successivi non sono una misura causale della disposizione. Il ruolo di collaboratrice esperta resta distinto da quello di una persona che studia per sé.

### Confini delle annotazioni e del dossier

- Un segno sulla pagina registra coordinate e contesto; non congela il DOM né fotografa automaticamente la schermata. Per documentare l’aspetto si carica volontariamente uno screenshot e lo si annota su un piano separato.
- Il PNG singolo richiede l’immagine allegata; i segni sulla pagina e i segni sull’immagine rimangono distinguibili. Per un PDF esterno al pannello, l’appunto deve dichiarare documento e pagina, perché il contesto automatico è quello della pagina CRIC usata per allegarlo.
- `Libera la pagina per disegnare` nasconde il pannello mantenendo lo strumento scelto; `Riapri gli appunti` lo riporta. Esc e la chiusura ordinaria riportano a Naviga.
- I dati restano nel browser fino all’esportazione. Il backup e il dossier sono azioni esplicite; l’importazione deve conservare i dati presenti e rendere riconoscibili le differenze. La verifica di queste proprietà appartiene alle ricevute della nuova UI.
- I vecchi allegati conservati soltanto come riferimenti e gli eventuali video non diventano retroattivamente file incorporati. Il dossier li distingue dalle nuove immagini effettivamente caricate.

## Guida PDF: prova effettivamente eseguita

Generata il **7 dicembre 2026 alle 14:33:05 Europe/Rome** con Chromium `153.0.8010.0` e il Playwright già disponibile. Nessuna nuova dipendenza e nessuna richiesta di rete. Una copia temporanea dell’HTML ha trasformato soltanto gli `href` relativi nell’origine `https://cric-daiana-andreamarro.vercel.app`, senza parametri di accesso; HTML sorgente, regole dei font e stile restano intatti. L’intestazione automatica è vuota; il piè di pagina contiene CRIC e numero pagina/totale.

| Riscontro | Esito osservato |
| --- | --- |
| PDF | 8 pagine A4, 71.914 byte. |
| Testo | Estratto da tutte le pagine; 2.604 token del contenuto principale ritrovati in ordine. |
| Link | Sei link nel PDF: questionario, Studio e quattro fonti primarie; tutti HTTPS, nessun token o host locale. |
| Resa | Pagine 1 e 3 renderizzate e ispezionate: testo e tabella leggibili, nessuna sovrapposizione o troncamento osservato; primo sguardo su pagina autonoma. |
| Provenienza | HTML sorgente SHA-256 `5b3eadce460f7d36af67d96d96d626dbe95455700198bba81c385901f3ce4dd5`, invariato dopo la generazione. |
| Artefatto | PDF SHA-256 `c5143f88a5e4e3b8f823ba715148f0c42529f7feaf99b9ae928eefdef4db9c17`. |

La [ricevuta PDF](guide-pdf-check.json) è ora archiviata nel dossier. Script, testo estratto e due render rimangono nel pacchetto locale `review-v2-pdf-checks`; le immagini non sono incluse in questa allowlist compatta. Questo controllo è sul PDF locale; non dimostra ancora che il nuovo file sia servito sulla candidata HTTPS.

## Come trasformare le risposte in decisioni

### Conservare la provenienza dell’episodio

Per ogni osservazione mantenere insieme compito, pagina o documento, versione disponibile, contesto, aiuti usati, esito dichiarato e riferimento all’immagine o al testo selezionato. Il primo sguardo precedente resta una testimonianza del suo momento, senza riscriverlo dopo la spiegazione del progetto. Ruolo, familiarità, ordine di lettura e dispositivo aiutano a interpretare il riscontro; non sono pesi automatici per svalutarlo.

Distinguere quattro livelli: **fatto osservato**, **interpretazione**, **bisogno** e **proposta**. Un appunto può essere completo senza una soluzione. Una citazione della persona va mantenuta riconoscibile rispetto alla sintesi di chi la analizza. Una barriera di accesso, un problema di contenuto e una scelta di presentazione possono richiedere interventi diversi.

### Leggere insieme risultati e limiti

| Riscontro ricevuto | Decisione possibile | Prova successiva utile |
| --- | --- | --- |
| Un passaggio sostiene il ragionamento | Conservarne la funzione durante le modifiche. | Verificare che il comportamento utile resti raggiungibile dopo la correzione. |
| Un ostacolo concreto è riproducibile | Isolare causa e intervento minimo, collegandoli all’appunto. | Ripetere lo stesso obiettivo sulla nuova versione e controllare il ritorno al contesto. |
| Testo o rappresentazione sono interpretati in modi diversi | Formulare l’ambiguità prima di scegliere una riscrittura. | Osservare una nuova lettura e quale passaggio cambia la comprensione. |
| Un bisogno non è soddisfatto o una risorsa non è stata trovata | Distinguere assenza, reperibilità e incompatibilità con lo scopo. | Provare il percorso pertinente o un prototipo circoscritto. |
| Una proposta riguarda il tutor futuro | Trattarla come ipotesi e collegarla a una situazione reale. | Definire chi farà che cosa, su quale caso e quale differenza osservabile cercherà. |
| Un dubbio riguarda la correttezza scientifica | Aprire la verifica disciplinare nel processo già esistente. | Controcalcolo, fonti ed edizione precise; nessuna approvazione derivata dalla preferenza UI. |

Le tre priorità di Daiana sono un contributo ordinato per effetto percepito; non costituiscono da sole il backlog approvato. La sintesi deve includere anche ciò che va preservato, i punti non osservati e le ragioni dei passaggi saltati. N/O, vuoti e “non provato” non vanno convertiti in punteggi bassi. Non usare tempi orientativi o percentuali di completamento come benchmark delle persone.

Per la prima priorità, preparare una decisione verificabile: **episodio di origine → bisogno → cambiamento o domanda → criterio di accettazione → prossima prova**. Indicare il grado di certezza e chi dovrebbe provare il risultato. Una review esperta singola non stima la frequenza dei problemi fra studenti, non misura l’apprendimento e non sostituisce la loro osservazione diretta.

Il dossier ricevuto è materiale di revisione da usare nel contesto concordato, non una pubblicazione automatica di risposte o immagini personali nel repository. Le prove tecniche che accompagnano il codice devono mantenere la propria provenienza sintetica.

## Fonti metodologiche

Le fonti sostengono obiettivi realistici, osservazione concreta e formulazione neutrale. La revisione autonoma, le durate, la scala e la selezione dei compiti sono adattamenti locali, non uno strumento validato attribuito alle fonti.

- [GOV.UK — Using moderated usability testing](https://www.gov.uk/service-manual/user-research/using-moderated-usability-testing).
- [GOV.UK — Taking notes and recording user research sessions](https://www.gov.uk/service-manual/user-research/taking-notes-and-recording-user-research-sessions).
- [Nielsen Norman Group — Avoid Leading Questions to Get Better Insights from Participants](https://www.nngroup.com/articles/leading-questions/).
- [Nielsen Norman Group — Turn User Goals into Task Scenarios for Usability Testing](https://www.nngroup.com/articles/task-scenarios-usability-testing/).

## Sequenza pianificata nel checkpoint iniziale

1. **Consolidare il working tree.** Il coordinatore confronta ownership e impronte, raccoglie le ricevute locali esatte e fissa SHA/tree della nuova candidata. Accettazione: protocollo, UI, annotazioni, export/import e guida appartengono allo stesso incremento; errori precedenti conservati e distinti dal run riuscito.
2. **Chiudere le verifiche proporzionate.** Collegare contratti e prova browser di percorso essenziale/facoltativo, A/B persistente, pausa/ripresa, annotazioni, export HTML/JSON, import, concorrenza, storage non disponibile e mobile. Accettazione: ricevute con ambiente, file provati e limiti; nessuna eredità automatica dei PASS di `76072e79`.
3. **Pubblicare e verificare la candidata autorizzata.** Proseguire nella stessa draft PR #391, osservare i gate e il deployment, quindi controllare identità, accesso e percorso sulla destinazione reale. Includere il download del nuovo PDF e mantenere il ripristino della preview precedente; nessuna accettazione editoriale implicita.
4. **Usare la revisione per scegliere il seguito.** Dopo i riscontri di Daiana, conservare gli episodi e formulare poche decisioni con prove di accettazione. Separare le correzioni riproducibili dalle ipotesi da provare con chi studia e dalle verifiche scientifiche. Questi suggerimenti non autorizzano contatti a terzi o nuove pubblicazioni dei contenuti.
