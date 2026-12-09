# Quaderno essenziale — recupero e pubblicazione Git, 9 dicembre 2026

[Commit prodotto recuperato](https://github.com/AndreaMarro/ardesia/commit/dfbe0210f012910be740b96a985e5b1c2c993874) · [ramo prodotto](https://github.com/AndreaMarro/ardesia/tree/feat/cric-quaderno-essenziale-20261209) · [provenienza](reconstruction.json).

## Decisione visiva e comportamento

Andrea ha delegato la scelta fra i tre concept e autorizzato l'applicazione alla UI. Quaderno essenziale è il sistema comune: carta chiara, inchiostro scuro, cobalto, titoli serif compatti, spiegazioni continue e aiuti facoltativi. Banco del problema è un'impaginazione quando figura e lavoro beneficiano dell'affiancamento; Ripresa quotidiana organizza Oggi. Unica navigazione Oggi / Microcorsi / Il mio quaderno. Il salvataggio, la correttezza e l'uso degli aiuti sono distinti; l'errore di invio non equivale a successo. [Progetto e concept](../../projects/2026-12-08-studente/04_estetica_e_design.md).

## Provenienza e limiti

Il 9 dicembre il titolare ha autorizzato esplicitamente il push. I due oggetti Git locali storicamente dichiarati (prodotto d5e5ee3 e memoria 1500bed) non sono recuperabili nell'ambiente corrente; non fingere che coincidano con le nuove SHA. Sul Mac erano presenti baseline e candidata, ciascuna con 476 file corrispondenti al relativo manifest. Ricostruzione dalla base canonica 77ce411d: 28 file nel primo commit 7bc8978d, sette nel secondo dfbe0210 (29 percorsi distinti rispetto alla base). 475 file runtime identici byte per byte alla candidata, un solo file Python con una riga vuota terminale rimossa e AST invariato. Tutti gli altri percorsi del repository restano dalla base canonica. Non sono stati copiati database, sessioni o credenziali. Il push è stato verificato sul ramo remoto; main e officina-di-fisica non modificati. La memoria originale non è stata recuperata integralmente: questo documento ricostruisce solo i risultati supportati dalle prove disponibili e conserva i precedenti documenti.

## Prove osservate

[Manifest baseline](baseline-runtime-manifest.json) · [manifest candidata](candidate-runtime-manifest.json) · [ricevuta di ricostruzione](reconstruction.json) · [ricevuta browser](student-browser-receipt.json) · [CSS finale](final-css-receipt.json).

La ricevuta Mac riguarda la candidata prima della normalizzazione del solo LF: 12 gruppi browser PASS in Chrome 158, 1280/390/320 CSS px, zero errori di pagina, sessioni sintetiche, ritorno al quaderno e ripresa, separazione sessioni, errore di salvataggio e retry. La ricevuta CSS deriva da quella stessa esecuzione (non una prova aggiuntiva). Il prodotto ricostruito deve avere check CI propri: non si trasferiscono esiti a una SHA differente. Nessuna osservazione con studenti reali, certificazione scientifica del corpus, integrazione esterna verificata o test su dispositivo fisico. Nessun merge, deploy, lancio commerciale o accettazione umana impliciti nel push.

## Schermate sintetiche recuperate

Tutte le 19 PNG del manifest sono state verificate per SHA-256 e dimensione; sono della candidata Mac, non del futuro deployment. [Manifest](screenshots-manifest.json).

- [student-courses-320.png](student-courses-320.png)
- [student-exercise-1280.png](student-exercise-1280.png)
- [student-exercise-320.png](student-exercise-320.png)
- [student-exercise-390.png](student-exercise-390.png)
- [student-feedback-1280.png](student-feedback-1280.png)
- [student-feedback-320.png](student-feedback-320.png)
- [student-feedback-390.png](student-feedback-390.png)
- [student-method-1280.png](student-method-1280.png)
- [student-method-320.png](student-method-320.png)
- [student-method-390.png](student-method-390.png)
- [student-notebook-1280-viewport-middle.png](student-notebook-1280-viewport-middle.png)
- [student-notebook-1280-viewport-top.png](student-notebook-1280-viewport-top.png)
- [student-notebook-1280.png](student-notebook-1280.png)
- [student-notebook-320.png](student-notebook-320.png)
- [student-notebook-390.png](student-notebook-390.png)
- [student-save-error-320.png](student-save-error-320.png)
- [student-welcome-1280.png](student-welcome-1280.png)
- [student-welcome-320.png](student-welcome-320.png)
- [student-welcome-390.png](student-welcome-390.png)
