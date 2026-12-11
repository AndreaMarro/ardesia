# Review indipendente del fix 86a4

Il fix **86a4a798a5bdc8d04d4c5bc2269a6669a523e0bf**, parent **e1f1c1cd3d3eabeacffc0670fe7dde69c6793fa5**, corregge completamente il formato della ricevuta della nuova epoch di recupero. Modifica due soli file: `six-acceptance-closures.json` e il suo checksum diretto in `science-generation.json`, entrambi sotto `editorial/reviews/current/fd7a3e6aee0ccf14e8e2ce4c67a913473be9bd1a9fdf86b83b696fb408c86639/`.

La review è nativa del reviewer `independent_verification`, separata da Paperclip. Non certifica un’identità effettiva del modello non esposta dalle ricevute. Non esegue pubblicazioni, migrazioni di produzione, scritture su studenti reali o adozione editoriale.

## Difetto e correzione

La suite completa sul commit congelato **75779d9d64ea38d7421b256c5a5a80689ba61723** ha eseguito 958 test in 817,334 secondi: 957 passati e un errore `KeyError: priorLedgerPath` in `ReleaseAcceptance.test_six_renewed_closures_retain_each_original_withdrawal`. Il log autentico `epoch-full-corpus-tests.log` e quel commit restano intatti.

Il consumer invariato richiede tutti questi campi: `priorLedgerPath`, `priorLedger.sha256`, `currentLedger`, sei `recordId`, `oldClosureSha256` e `currentClosureSha256`. Il producer storico usa esattamente questo formato. Il fix aggiunge i due riferimenti mancanti e rinomina `priorClosureSha256` nel campo atteso `oldClosureSha256`, conservando gli stessi valori. Non cambia né il test né gli assert.

L’archivio indicato da `priorLedgerPath` è `editorial/reviews/archive/runtime-2b0a-before-recovery-20261211/withdrawals-v1.json`. I suoi byte sono stati confrontati direttamente con Git **bbcac2884df669871c2f19eaed1df1f004d672d0**, stesso path originale `editorial/acceptance/withdrawals-v1.json`: identici, SHA256 **235a2a62d76fdeb28632d65d92dad66c8a2db169f3edcd2156db24182dcad6e6**. Il ledger corrente è invariato, SHA256 **58b82838d668928aa6de500d0c4f86f61bce15d29fa2b8341dc4758d25b33133**.

Per tutti i sei ID, i campi della withdrawal esclusa la closure sono identici; il digest della vecchia closure corrisponde ai byte storici; il digest della closure corrente corrisponde all’audit canonico del ledger attuale. La correzione non rinnova o retrodata una closure e non ritocca prove storiche.

La ricerca dei consumer ha trovato il test esistente come unico lettore della ricevuta. La ricerca di tutti i vecchi digest ha trovato un solo riferimento diretto, in `science-generation.json`; nessun altro pin di quest’ultimo file. È stato aggiornato soltanto quel checksum. Gli oracoli matematici, i report scientifici freschi, la registry e le risposte attese restano invariati.

## Verifiche e limiti

- Intera classe `test_release_science.ReleaseAcceptance`: **2 test PASS**, 0,440 secondi. Comprende anche le controprove che respingono una registry con contenuti cambiati o un riferimento alle withdrawal rimosso.
- Intero modulo `test_release_science`: **7 test PASS**, 13,499 secondi. Comprende il rifiuto di un oracolo modificato e di un runtime diverso, la griglia scientifica dell’app installata, il controllo dell’idrostatica e le osservazioni browser della pressione.
- Runtime invariato: **fd7a3e6aee0ccf14e8e2ce4c67a913473be9bd1a9fdf86b83b696fb408c86639**, **538 input**, manifest identico prima e dopo.
- **1646 file** sotto `editorial/corpus` confrontati byte per byte tra la testa congelata e il fix: tutti identici. Comprendono le generazioni storiche conservate. Il confronto specifico fresh/incrementale già eseguito resta esattamente di **56 file**.
- Nessuna rigenerazione ETL richiesta: `__main__`, `evidence` e `pipeline` non leggono questi due file ausiliari. Registry, science, ledger, source refs, verifiers e output ETL non cambiano. Non sono stati ritoccati checkpoint o marker browser.
- Il replay completo di 958 test sul commit esatto 86a4 è in esecuzione nel log `epoch-full-corpus-tests-after-receipt-fix.log`. La review mirata positiva non è presentata come un PASS completo prima della sua conclusione.

Le prove current fd7a restano distinte dalle prove storiche 2b0a. Il fixture storico ricostruisce i byte dell’installazione Git e mantiene i suoi test e verifier originali; la nuova suite verifica invece l’app realmente installata. I dieci verifier derivati sono stati confrontati da root via AST: sole normalizzazioni di hash, nomi e percorsi epoch, senza mutazioni degli oracoli. Questo esito della review di root è distinto dalle verifiche eseguite qui.

Le ricevute tecniche conservano `humanApproval: NOT_RUN` e `publicationAction: NONE` come traccia di ciò che il reviewer ha eseguito. La successiva approvazione esplicita del titolare delle 18 soluzioni è un evento autonomo, da registrare con i propri oggetti e tempi di adozione; non viene retrodatata dentro queste ricevute.

## Riproduzione e trasporto

Nel checkout esatto 86a4, con le dipendenze già fissate dai lock e dal file requirements:

```sh
python -m tools.corpus_engineering.run_tests test_release_science.ReleaseAcceptance
python -m tools.corpus_engineering.run_tests test_release_science
python -m tools.corpus_engineering.run_tests
```

Il preparatore isolato `repair-recovery-closure-receipt.py` conserva le verifiche di byte Git, campi, sei closure e impronta prima/dopo. Non sostituisce il test canonico.

Bundle incrementale `recovery-closure-receipt-fix.bundle`: **49.815 byte**, SHA256 **6fa92adda5e41ef820bf2b0c74f3aba1e1593eb1d391aaf1c7f3d45b4e5e61e3**; `git bundle verify` PASS. Tree **94f49a414a4006b6873c9555ca2cfbfcddf321b1**. La ricevuta macchina completa è `epoch-closure-fix-receipt.json`.
