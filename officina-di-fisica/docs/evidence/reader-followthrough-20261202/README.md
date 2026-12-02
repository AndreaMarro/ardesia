# CRIC — raccordo di lettore, HTTPS e qualità della spiegazione

Aggiornamento del 2 dicembre 2026, dopo le 18:44 Europe/Rome. **#371 è MERGED ordinariamente e #370 è MERGED indirettamente.** Il canone remoto è b8ec983453eb553846fbc5d5fe46679c554faf8e, tree 8780e3540e7571e1d0b87fc2446312fab47dba9f. [Ricevuta del merge](pr371-merge-receipt.json), [verifica del coordinatore prima del merge](pr371-root-premerge.json), [#367](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7353608976). Le sezioni sulle mancate partenze e sulle due ondate conservano le rilevazioni precedenti.

La [ricevuta della consegna documentale](reader-document-delivery-20261202.json) registra il commit remoto 0b5e0c4, il tree identico alla copia verificata e i 97 file consegnati. Il successivo aggiornamento degli esiti push mantiene congelato questo snapshot. [Commento di raccordo in #367](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7353978572).

## Gate terminali e verifica del canone

Le [ricevute #370](pr370-ci-terminal-20261202.json) e [#371](pr371-ci-terminal-20261202.json) attestano ciascuna sette workflow correnti SUCCESS e 29 check Actions SUCCESS. CodeRabbit SKIPPED e suite esterne senza check non sono contati come review o collaudi riusciti. Per #371 i nove successi e le venti cancellazioni della prima ondata sono nella [ricevuta precedente](pr371-ci-superseded-terminal-20261202.json), distinta dal risultato corrente.

Il [prodotto della candidata completa](pr371-product-terminal-20261202.json) ha eseguito il checkout bb9ecdd81fec34406dfc5a639a7f005040b000ce: 310 test JavaScript, 106 Python, dieci scenari del lettore, 26 controlli usability e 11 commerce, oltre alle dodici simulazioni. Corpus: 924 unitari, 36 controlli di ripresa e 219/219 anteprime; 991 pubblicati invariati, humanApproval NOT_RUN e newlyPublished 0, nessun sorgente/figura DRAFT nel pacchetto. Il successivo virtuale 731fb7c e il merge canonico hanno stesso tree e parent pertinenti; non sono il commit materialmente eseguito nei log pre-merge.

**[Prodotto push SUCCESS sulla nuova SHA](canonical-b8ec983-product-terminal-20261202.json):** [run 46934411212](https://github.com/AndreaMarro/ardesia/actions/runs/46934411212), concluso alle 18:57:07 Europe/Rome, checkout effettivo b8ec983. Nuova esecuzione: 310 test JavaScript, 106 Python, due contratti, 10 scenari del lettore, 26 usability, 11 commerce e tutte le dodici simulazioni riuscite. Anche il [corpus 46934411202](https://github.com/AndreaMarro/ardesia/actions/runs/46934411202) è terminale SUCCESS, concluso alle 19:26:21 Europe/Rome. La [rilettura indipendente del coordinatore](canonical-b8ec983-root-terminal-20261202.json) conferma 19 check totali: 14 SUCCESS, cinque FAILURE HTTPS, zero pendenti o cancellazioni. Gli esiti pre-merge non si trasferiscono alla nuova esecuzione.

La [ricevuta terminale dettagliata del push](canonical-b8ec983-ci-terminal-20261202.json) conserva i tre run, i 19 check e i log del corpus: 924 unitari, 36 controlli di ripresa e 219/219 anteprime renderizzate; 991 pubblicati invariati, humanApproval NOT_RUN e newlyPublished 0, nessun sorgente/figura DRAFT nel pacchetto. Il listing dei job aveva temporaneamente step non aggiornati: la successiva lettura dedicata e il log finale confermano il completamento, senza cancellare la discrepanza osservata. Digest degli artifact dichiarati dal provider, non ricalcolati dopo un download indipendente.

**[HTTPS push terminale FAILURE](canonical-b8ec983-https-terminal-20261202.json)**, run [46934411194](https://github.com/AndreaMarro/ardesia/actions/runs/46934411194), concluso alle 18:50:28 Europe/Rome. Tutti e cinque i profili leggono `expectedCommit=testCommit=b8ec983…`, mentre health dichiara `first=beforePath=5d1dc8d…`; `afterPath=null` perché il percorso demo non viene avviato. È uno scarto reale rispetto alla versione attesa, non un PASS e non un errore osservato nel percorso che non è stato eseguito. I cinque verbali negativi, gli hash dei test e gli artifact sono conservati. La lettura della SHA dichiarata non certifica individualmente tutti gli asset. Nessun deploy o rerun per trasformare l'esito in verde.

La [lettura dei ruleset](branch-rulesets-readonly-20261202.json) non sostituisce l'accesso alle classic branch protection, ancora limitato da 403. Il merge ha usato l'API ordinaria, senza bypass, force o cambi di regole.

Il [confronto Git locale successivo al fetch](pr371-local-integration.json) verifica entrambe le head antenate del canone e i subtree nativi invariati. Configurazione HTTPS assente o malformata è fermata prima dell'import dei driver; una SHA valida ma diversa viene confrontata con health in un browser/context già aperto, prima dell'apertura del quaderno demo e del percorso. Non descrivere entrambi i casi come mancato avvio di qualsiasi browser.

## Candidate e prove

- [#370](https://github.com/AndreaMarro/ardesia/pull/370), head d2e51e1e336a0af14afbd055e80656a8ac400e98, tree 4bfcb13bee22d75336120231415dae8d779d0301: contratto di verifica HTTPS. [Prima rilevazione indipendente](pr370-ci-readonly-20261202.json), [prodotto terminale](pr370-product-terminal-20261202.json). Quest'ultima non è ancora l'esito terminale del corpus.
- [#371](https://github.com/AndreaMarro/ardesia/pull/371), head f4e43d92f2568f452ea17f3b9a4c81f31f5f7dbc, tree 8780e3540e7571e1d0b87fc2446312fab47dba9f, parent diretto d2e51e1: lettore responsive e mappa. [Dossier della candidata](https://github.com/AndreaMarro/ardesia/blob/f4e43d92f2568f452ea17f3b9a4c81f31f5f7dbc/officina-di-fisica/docs/evidence/reader-index-20261202/README.md).
- [Controlli della composizione locale](local-composition-checks.json): nuova esecuzione 8 Python e 310 Node sulla composizione; i test browser restano quelli dei relativi file identificati dalle impronte. Non è CI remota e non copre il sito pubblico.

## Spiegazione completa, anche nel consumer studente

La [proposta autore](../gold-complete-20261202/README.md) e la [review distinta](../gold-complete-20261202/independent-review.md) restano congelate. Si aggiunge la [verifica del consumer studente](../gold-student-consumer-20261202/README.md), con [nuova review indipendente](../gold-student-consumer-20261202/independent-review.md): stessa candidata, 29 blocchi, nove formule, due figure, risposta breve e nove passaggi nativi. A 320/390 le formule e le figure sono leggibili nelle misure/screenshot; a 320 l'attraversamento copre tutti i 29 blocchi una volta.

La proposta è stata importata e promossa soltanto nel DB temporaneo di una fixture. Il rapporto enumera esplicitamente salvataggio, pubblicazione locale, account, run, tentativo e preferenze. Non è un'adozione editoriale né una pubblicazione reale. I 28 file del nuovo pacchetto e i 47 precedenti restano identici ai propri manifest. La nuova prova supera lo stato storico NOT_RUN del consumer studente senza riscrivere il rapporto precedente.

Osservati due limiti: nessun comando esplicito dalla lezione alla pratica; Back conserva il tentativo e la modalità, ma sposta il lettore dal passaggio 2 al 1. Il reload successivo prova 1→1, non un secondo reset indipendente da 2. È una run C2 di un solo quesito, non una verifica di run C6 multiple o efficacia pedagogica.

## Prossimo incremento dei contenitori

[Mappa dei consumer, delle autorità e dei cinque scenari](recovery-return-plan-20261202.md). Conservare run.course, rotta id/idx effettiva, edizione e GET autorizzata; gestire anche il giro annidato spiegazione→banco. La mappa contiene controesempi statici, distinti dai due finding UI sopra. Non è una patch già implementata. [Originale prima della correzione di due URL locali](recovery-return-plan-20261202.original-ae25a726.md): snapshot di provenienza, non indice operativo. La mappa corrente usa il commit pubblico con tree identico.

## Mancata partenza dei controlli, rilevata e trattata separatamente

Su f4e43d9 le API e la pagina Checks hanno inizialmente mostrato zero controlli Actions, senza una richiesta di approvazione. I trigger e il diff di 37 file non presentavano una causa di esclusione identificata. [Un ciclo ordinario via connettore](pr371-reopen-receipt.json) ha mantenuto invariati head e base ma non ha prodotto run osservabili. Un [secondo ciclo tramite UI autenticata](pr371-ui-reopen-receipt.json) ha fatto comparire CodeRabbit SKIPPED; il suo esito e la dicitura UI All checks have passed non sono accettati come collaudo.

La successiva vista Actions filtrata per branch mostrava 0 workflow run results. Nessuna modifica di workflow, permessi, criteri o deployment; nessun workflow dispatch. La [documentazione ufficiale](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request) descrive reopened tra gli eventi previsti. La consultazione dello [stato GitHub](https://www.githubstatus.com/?date=now) non ha trovato incidenti dichiarati per il 2 dicembre: non dimostra l'assenza di un problema locale, né ne identifica la causa. Prima dell'integrazione occorrono i gate reali della head corrente; zero controlli resta UNKNOWN.

## Aggiornamento: workflow osservati sulla candidata immutata

Dopo le precedenti rilevazioni sono comparsi due gruppi di esecuzioni, creati alle 16:59:53 e 17:00:46 UTC, sulla stessa head f4e43d9. [Snapshot con i metadati di tutti i check restituiti](pr371-two-wave-snapshot-20261202.json). I workflow con concurrency e cancel-in-progress hanno annullato la prima esecuzione quando è arrivata la successiva. Le cancellazioni rimangono nel registro; non sono successi né errori del prodotto. I run privi di quella policy possono coesistere. Prima del merge ricostruire il run corrente per ogni workflow e verificarne l'esito terminale: non sommare indistintamente questi check e non dedurre quale riapertura abbia prodotto ogni gruppo senza evidenza dell'evento.

## Ricerca commerciale collegata alle decisioni esistenti

[Benchmark italiano: campione, spiegazioni e supporto](italian-offer-benchmark-20261202.md), con [indice delle quattro fonti](italian-offer-benchmark-20261202.sources.json). Integra il [confronto Lessonspace, Maven e UWorld](../launch-followthrough-20261202/platform-benchmark/README.md); nessun contenuto dei pacchetti precedenti viene riscritto. Le tre raccomandazioni riguardano il campione rappresentativo, le inclusioni del servizio e la mappa programma/contenuti/edizione. Non sono prove di vendite o confronti sperimentali di apprendimento.

La [readiness commerciale già adottata](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/docs/COMMERCIAL-READINESS-20261202.md), sezioni 5–6, resta l'autorità sulle decisioni e sui dati da confermare. Il riepilogo e la ricevuta sono già corretti da #369: questa ricerca non riapre quel lavoro. Individuale, gruppo e registrazioni sono descrizioni delle inclusioni, non nuovi tipi di offerta; gli incontri da soli non concedono materiali. C6 resta Fisica completa con C1–C5. La proposta di copertura non crea un secondo schema o accessi retroattivi.

## Riuso tutor verificato in ambiente isolato

Il primo [esperimento MathLive → LaTeX → renderer nativo CRIC](../tutor-mathlive-spike-20261202/README.md) è ora **OBSERVED nel prototipo isolato**, con [review indipendente](../tutor-mathlive-spike-20261202/independent-review.md). Input conservato con renderer mancante e callback rifiutata prima dell'accettazione; recupero e assenza di doppia ricezione della stessa revisione nella memoria della pagina. Un input da tastiera automatizzato modifica la formula dopo la perdita di rete; il renderer nativo la visualizza senza ulteriori richieste. Tutte le 29 richieste iniziali sono locali.

Questo risultato supera il precedente NOT_RUN del solo esperimento minimo, senza trasferire il risultato a lavagna, canvas o applicazione composta. Avvio completamente offline, persistenza/reload, callback fallita dopo effetti, tastiera touch e scorrevolezza per il tutor restano NOT_RUN. Nessun sorgente privato Studio copiato, nessuna dipendenza o autorità di stato introdotta nel prodotto. Pacchetto di 68 file originale, review e manifest di consegna restano distinti. La [nota di consegna](../tutor-mathlive-spike-20261202/delivery-note.md) documenta la sola normalizzazione degli spazi finali nella copia leggibile della licenza: i suoi byte originali sono conservati in base64, gli altri 67 file sono identici.

**Consumer live da rileggere prima di un adattatore:** la [mappa CRIC/Studio](tutor-consumer-boundary-20261202.md) identifica la lavagna già presente in `apps/studio` a b8ec983, con MathComposer→Room, renderer locale, scena, WorkspaceStore e journal. Non è il consumer editoriale CRIC e non è il donor privato archiviato. Il prossimo passo deve scegliere superficie e autorità; non ricreare l’integrazione esistente né attribuire al codice corrente i difetti della vecchia versione. Sola lettura, nessun nuovo PASS browser.

La [ricerca mirata su JEV e Timestral](unresolved-names-check-20261202.md) conserva anche la successiva rilettura riuscita di riepiloghi delle chat pertinenti. I due nomi restano NOT_IDENTIFIED; nessuna capacità viene attribuita per somiglianza del nome.

## Ripresa

Leggere [START HERE](../../START-HERE-20261202.md), [NEXT](../../../../docs/ops/NEXT-SESSION-PROMPT.md) e #367. Le priorità successive sono quelle esplicitate in NEXT: offerta erogabile con dati confermati, ritorno dalla lezione alla run/C6, riconciliazione editoriale Q071, distribuzione autorizzata della versione verificata e riuso del consumer Studio già presente. Riconciliare di nuovo ref e writer prima di un incremento. Nessun prezzo, calendario, capienza, risultato pedagogico o compatibilità provider dedotto da queste prove.
