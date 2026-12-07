# Candidata di revisione per Daiana — checkpoint del 7 dicembre

[Mandato integrale corrente](../../sources/MANDATO-DAIANA-20261207.md) · [Provenienza e identità del mandato](../dots-recovery-20261207/mandate-provenance.json) · [Stato macchina](checkpoint.json) · [Recupero Dots](../dots-recovery-20261207/README.md)

## Autorità e perimetro

Il titolare autorizza preparazione, modifiche, integrazione, collaudo e pubblicazione Vercel di una candidata reale per la revisione integrale di Daiana. Il mandato del 7 dicembre prevale sulle precedenti sospensioni di pubblicazione **limitatamente a questa candidata**. Non costituisce approvazione scientifico-editoriale di bozze, accettazione di Andrea o Daiana, attivazione degli incassi, nuove spese o autorizzazione a scrivere a terzi. Il prodotto in uso, i dati, i diritti e il ripristino restano vincoli della consegna.

Il perimetro rimane C1–C6 con spiegazioni, quiz, esempi, figure, simulazioni, materiali, quaderno, recupero, ripresa e libertà del tutor. Il mandato originale è copiato integralmente e byte per byte, compreso il suo incipit: nessuna sintesi sostituisce le 18 sezioni. Principi e 37 risultati precedenti restano collegati, con la nuova precedenza operativa esplicita.

## Ripresa verificata nella chat successiva del 7 dicembre

**Candidata pubblicata in preview protetta e collaudo sintetico hosted PASS.** Il ramo `review/cric-daiana-20261207` e il checkout pulito coincidono su `76072e798031e168569f8437b6faaf5e963382e5`; albero root `64d745afd54db93cae04f89e0e66334b0c0cf637`, applicazione `9d355f3ab081b43c69ccecc3055b05cacd2975f7`. Il curatore ha letto autonomamente ref/commit GitHub e stato locale. Il coordinatore ha osservato Vercel **READY** sul deployment `dpl_CFQVA3KgDSKk8pDuxAyZvwvHL5ym`, target preview, e l'alias [ingresso Daiana](https://cric-daiana-andreamarro.vercel.app/daiana/). [Ricevuta di pubblicazione e perimetro](publication-continuation.json).

L'alias anonimo richiede accesso Vercel; il coordinatore ha aperto il percorso protetto nel browser reale con accesso privato temporaneo. Nessun token è conservato nella memoria. Il preflight in sola lettura ha restituito HTTP 200 per health, stato e manifest, SHA frontend/backend esatta, modalità `verifica` e sei corsi; build del `2026-12-07T11:27:24.349358+00:00`. La prova del coordinatore comprende apertura dell'hub, Studio, quaderno sintetico e persistenza dopo reload. Il primo harness remoto ha fallito prima dell'applicazione per trasporto/proxy, senza demo o scritture; la correzione riguarda l'ambiente di prova. Il [report hosted finale](hosted/synthetic/runs/candidate-76072e79-proxy-trust/report.json) è **PASS in 15 gruppi**, con SHA iniziale/finale esatta, zero errori di pagina, zero richieste fallite e nessuna origine esterna. Sono verificati ingressi C1–C6 a 390 px, 13 PDF nativi, i due PDF Dots con SHA-256, sei esempi del corpus in bozza, feedback C2, note/export/ripresa della review, quiz nativo e R1.2 con Core a 390/320 px. Zero partecipanti umani; non è revisione scientifica completa dei contenuti.

| Passaggio | Identità e risultato |
| --- | --- |
| Ripresa | `a3e9225f` più modifiche di lavoro, preservate dalla chat precedente. |
| Consolidamento locale | `8bc27464`, albero root `2b04b74d`; [ricevuta](local-consolidation.json). |
| Prima pubblicazione Git | `621b25a8`, albero identico al locale; [ricevuta del ramo](remote-branch-result.json). |
| Primo deployment | `dpl_3KsuaeWkRyQGE9sdAF27RDHb1aLS`, **FAILED**: `LAMBDA_SIZE_EXCEEDED`, 895,61 MB > 500 MB. La sua URL non è una candidata utilizzabile. |
| Correzione del packaging | `includeFiles` era additivo. Esclusioni della sola funzione API riducono le sorgenti trattenute a 546 file/21.559.779 byte, conservando runtime e materiali CDN. Quattro test PASS. Il numero non comprende dipendenze/bytecode. |
| Preview corrente | `76072e79`, deployment `dpl_CFQVA3KgDSKk8pDuxAyZvwvHL5ym` **READY**; accesso, preflight e 15 gruppi hosted PASS. |
| Review del codice | [Draft PR #391](https://github.com/AndreaMarro/ardesia/pull/391) verso `officina-di-fisica`, nessun merge. [CI terminale](hosted/ci-status.json) osservata alle 12:10:08 UTC: 29 nomi distinti/30 esecuzioni e otto run SUCCESS, corpus incluso. Lo snapshot precedente 27/29 resta conservato nel checkpoint. |
| Memoria e seguito | [PR #392](https://github.com/AndreaMarro/ardesia/pull/392) MERGED su main 8a2f; workflow memoria SUCCESS. Il job web della CI post-merge fallisce con un TypeError non gestito; [diagnosi e ricevute separate](ci/README.md); fix della sola fixture verificato localmente, CI e integrazione remote ancora da osservare. |

Il primo fallimento resta nel [checkpoint](checkpoint.json). Nessuna promozione produzione, modifica del database di produzione, attivazione degli incassi o accettazione scientifico-editoriale è dedotta dal deployment. La build locale precedente era riuscita nel proprio perimetro e non attestava la dimensione della funzione Git distribuita.

Andrea ha precisato «hai già fatto alcune cose nella scorsa chat»: il lavoro effettivo è stato recuperato. Il [verbale di continuità](continuity-recovery.json) identifica la copia, le prove precedenti e i limiti. Memoria isolata in `/workspace/scratch/85e1051e6e7d/ardesia-memory`, detached da `4f1493c8`: diff binario precedente e 41 file non tracciati trasferiti integralmente, con confronto positivo e checkout sorgente immutato. Il preflight storico leggeva `main@4f1493c8` e non trovava ancora ramo/PR documentali. La [ricevuta del merge](ci/memory-merge-result.json) documenta ora PR392 MERGED su main 8a2f dopo i gate richiesti e la review del tree. La CI successiva del merge ha un failure web conservato nel [verbale](ci/postmerge-web-failure.json), distinto dal workflow memoria riuscito e dalla candidata 76072e79. La [diagnosi e correzione locale](ci/course-exit-fix.json) sono verificate con controprova RED,5 test mirati, typecheck e893 test web PASS. Nessuna ripresa della CI remota è ancora dichiarata. L’applicazione rimane di responsabilità del coordinatore.

Le [sei Pages rilette](../dots-recovery-20261207/continuation-space-reread.json) coincidono con gli snapshot già recuperati per sequenza, data, numero di blocchi e caratteri. Gli ultimi allegati citati — C5 da 25 pagine e archivio C2/riprova/grafo — sono già presenti, senza nuovi download. Lo stato documentale precede i lavori successivi della candidata: una lacuna nella Page non equivale a un nuovo fallimento del codice corrente. Dopo la pubblicazione un [seguito mirato](../dots-recovery-20261207/space-current-followup.json) rileva e conserva il nuovo intervento Dot sul banco esteso LAB3D-09, quindi aggiorna i soli due blocchi assegnati con le prove effettive. Il riscontro locale dichiarato senza patch non viene trasferito nel codice né nel PASS hosted.

Sono state lette sei ricevute reali della scorsa chat: log Node **310 pass, zero failure/skip**; log Python **122 test, OK**; report del percorso di revisione; report delle tre correzioni R1.2 successive; verbale browser R1.2; audit dei **13 PDF nativi**. Il verbale conserva percorsi, dimensioni e SHA-256. Queste prove sono recuperate e ispezionate, non rieseguite dal curatore né trasferite automaticamente a modifiche successive. Il PDF nativo C5 dell'audit è ancora quello da 24 pagine, distinto dal candidato Dots da 25. Due copie testuali applicative sono state normalizzate di un solo LF terminale; originali preservati in ZIP, provenienza e confronto dei byte verificati dal curatore nella [ricevuta corrente](publication-continuation.json).

Le ricevute nuove del coordinatore riportano TypeScript e **2 contratti PASS**, **2 test del pacchetto PASS** prima della correzione (poi **4 PASS**), **2 test del manoscritto PASS e 1 browser wrapper saltato**, conservando separatamente il browser precedente. Ispezionati [build locale](local-build-check.json) e [manifest sorgenti](source-package-summary.json) di `8bc27464`: 941 file/49.693.895 byte sorgente, 639 file/33.016.396 byte pubblici, 22 link statici risolti. La build locale non sostituisce le prove sul deployment corrente.

Il generatore di stato è stato eseguito nel worktree: repository misurato, PR e required checks tramite `gh` non disponibili perché la CLI non è autenticata. Il connettore GitHub consente letture e pubblicazione separatamente. La misura di deploy generica del generatore riguarda Ardesia Lavagna, non certifica la candidata CRIC. Il coordinatore ha recuperato estratti della chat precedente tramite il contesto personale; resta assente una lettura integrale delle conversazioni private.

Le sezioni seguenti conservano il checkpoint iniziale e il seguito della precedente chat. Gli stati qui sopra precisano la ripresa corrente senza cancellare la provenienza delle prove.

## Stato riferito dal coordinatore alla preparazione del checkpoint

| Ambito | Stato osservato o riferito | Prova ancora richiesta |
| --- | --- | --- |
| Memoria | Checkout separato `docs/cric-daiana-memory-20261207` da `main@4f1493c8`. [Generatore stato eseguito con --print](../dots-recovery-20261207/project-state-summary.json). | Commit, PR e verifiche remote gestiti dal coordinatore. |
| Candidata applicativa | Ramo `review/cric-daiana-20261207` preparato da R1.1 `8bee65dd`, con base F5 `77ce411d`. Lavoro in corso. | SHA finale e manifest coerenti col deployment. |
| R1.2 | In preparazione: controllo dichiaratamente numerico, reset dello stile d'errore, persistenza di `forceFraction`, B contestuale, termini definiti nel punto d'uso e richiamo della previsione. | Prove nuove sui quattro ID di lavoro R1.1 e confronto della lezione sulla stessa versione. |
| Ritorno dopo login | In preparazione nel frontend composto per materiali e laboratori, preservando i diritti delle API. | Accesso, ritorno, reload, cronologia e diniego per ruoli senza diritto. |
| Ingresso della revisione | Hub, guida, compiti e raccolta osservazioni in preparazione. | Percorso reale comprensibile e prima impressione separata dagli audit precedenti. |
| Materiali | Biblioteca locale preparata: C5 originale da 25 pagine, campione C5 da due pagine, C1 e C2 con stato di prototipo e provenienza. | Pubblicazione protetta, link e download reali. |
| Corpus | Patrimonio 4.606 in riconciliazione. I vecchi conteggi restano fotografie di registri diversi. | Inventario sul candidato; classificazione e nuova esecuzione dei controlli pertinenti. |
| Deployment | **Non eseguito al momento di questo checkpoint.** | URL, ID deployment, SHA distribuita, prova hosted e ripristino. |
| Test nuovi dell'app | **Nessun esito finale ricevuto al momento di questo checkpoint.** | Ricevute del coordinatore sulla candidata, senza trasferire esiti vecchi. |
| Revisione umana | Daiana e Andrea non hanno ancora accettato questa candidata. | Osservazioni originali, versione, decisione e successivo ciclo di correzione. |

Questa sezione non annuncia attività future in background. Descrive soltanto i lavori assegnati nella sessione attiva; il checkpoint deve essere aggiornato quando arrivano prove reali.

## Seguito del coordinatore: controlli locali riferiti

Prima del deployment il coordinatore ha comunicato esiti misurati: **310/310 test Node, 2/2 contratti più TypeScript e 122/122 Python, zero skip e browser reale incluso**. Audit dei 13 PDF nativi riuscito per pagine, indici, font e figure; il nuovo C5 da 25 pagine rimane separato. R1.2 nel browser a 1200/390/320 px: entrambi i layout, assenza di overflow, soppressione della figura estranea nel caso immerso, salvataggio/ripresa di forza e colore e continuità Core. Una revisione incrociata ha individuato altri due stati visivi, corretti e ricontrollati con esito riferito positivo.

La prima esecuzione ha richiesto la correzione dell'adapter locale Chromium 153: wrapper di sistema mancante e CDN Playwright con403. Il dettaglio è un limite dell'ambiente risolto, non una prova di indisponibilità del prodotto. Gli esiti sono registrati nel checkpoint come **riscontro del coordinatore in attesa del verbale con hash e revisione**; non sono un'esecuzione separata del curatore. Hub, corpus e deployment restano in corso. Il deployment non è ancora avvenuto.

## Accessi e limiti al checkpoint iniziale

Letture di GitHub/Space e degli allegati, modifica dei file, esecuzione locale e browser funzionano nella sessione, con responsabilità separate. La CLI `gh` del generatore non è autenticata: PR e required checks sono `UNAVAILABLE` per quel metodo, non sono dichiarati rossi. Le letture GitHub via connettore sono una capacità distinta. Il coordinatore ha incontrato HTTP 403 sui metadati degli ambienti Vercel; questo non prova da solo l'impossibilità del deployment, che resta da eseguire e osservare. Non sono state lette o pubblicate credenziali.

`personal_context` non è disponibile; le conversazioni originali non sono dichiarate integralmente ricostruite. Le sei Pages Dots sono invece state lette integralmente nelle revisioni indicate dal manifest. Le attestazioni Dots restano diverse dai controlli ripetuti in questa sessione.

## Prossimo passaggio concreto

La candidata 76072e79 è pubblicata, collaudata nel perimetro sintetico e con CI terminale riuscita; la memoria è integrata con PR392. Leggere la PR effettiva della correzione della fixture e i check della sua SHA prima di dichiarare la ripresa remota. Riproduzione, patch e prove locali sono conservate nel dossier; se già integrata, non ripubblicarla. Consegnare l’accesso ad Andrea e raccogliere osservazioni originali di Daiana sulla versione. Review prodotto e mandato complessivo C1–C6 restano aperti fino alle decisioni e alle prove mancanti.
