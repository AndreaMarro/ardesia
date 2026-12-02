# Review indipendente — esperimento tutor MathLive

**Esito: nessun rilievo bloccante nel perimetro del prototipo isolato documentato.** Le ricevute sostengono la conservazione del LaTeX dopo i due errori previsti, il recupero e l’assenza di doppie ricezioni della stessa revisione nella memoria della pagina. Sostengono anche l’uso di asset locali e del renderer CRIC originale. Non costituiscono una prova di integrazione nella lavagna, pubblicazione o utilizzabilità del prodotto da parte di un tutor. Il [README](README.md) distingue correttamente questi ambiti.

## Identità e metodo

Review del 2 dicembre 2026, agente indipendente `reader_continuity_audit`. Ho letto preparazione, prototipo, driver, report, provenienza, tentativi e limiti; confrontato impronte e sorgenti; visionato gli screenshot indicati sotto. **Non ho rieseguito il browser né modificato repository, dossier o stato applicativo.**

| Oggetto congelato | SHA-256 |
| --- | --- |
| [Manifest dei 67 artefatti](manifest.json) | `f6794c91bc4b3c06abe21f45072d3b7e280ddfe98489c77a79dec1d4dfadc3e4` |
| [Report finale](report.json) | `066c0ffc068c2d1dab3267452270650da9dae68cac678e3698f543c99a81647b` |
| [Driver effettivamente eseguito](driver.mjs) | `52bd9a2324be29154b65c26a5a310a8f645548663ead23864f75ddf9f59844f6` |
| [Provenienza degli asset](asset-provenance.json) | `5423568b8089da14eb0603b3c4aa8f52576ab79ff3fedd61d8931d9df1562d1e` |
| [Modulo del prototipo](spike.mjs) | `4347c77b1d0fe0dbb5561d448f93ff551a6b569a015c53055f1f931bc9f66575` |

I 68 file presenti corrispondono ai 67 artefatti più il manifest stesso: nessun file mancante o impronta discordante. Il report identifica esattamente il driver e il provenance correnti; la [ricevuta di pulizia](cleanup.json) identifica lo stesso report. La directory temporanea è effettivamente assente al termine della review. Questa review è separata dai 67 artefatti originariamente congelati.

Prima della pulizia ho verificato direttamente i **66 file nativi** contro Git al commit `3c31fe930efe7ab6cc62a15d8894df9735bdc234` e i **90 asset temporanei** contro il provenance: nessuna differenza. Il provenance è rimasto identico nel run finale, che ne verifica nuovamente tutti gli asset dopo l’esecuzione. MathLive è fissato a `0.110.0`; KaTeX osservato è `0.16.47`. Il run finale usa Playwright `1.60.0` e Chromium `158.0.8127.0`, dalle 17:32:33.169 alle 17:32:34.799 UTC. Questi tempi identificano la ricevuta e non misurano la latenza per un tutor.

## Riscontri

| Aspetto | Evidenza e conclusione circoscritta |
| --- | --- |
| Renderer mancante | `renderer_missing_input_preserved`: testo della textarea e valore MathLive restano identici, zero ricezioni, messaggio esplicito. Il wrapper controlla la disponibilità di KaTeX prima di chiamare `typeset()`, evitando di interpretarne il ritorno silenzioso come successo. |
| Callback rifiutata | `callback_rejected_input_preserved`: formula conservata, zero ricezioni, una resa `.katex`, zero `.katex-error`. Il ricevitore sintetico rifiuta **prima** dell’accettazione; non viene simulato un effetto già eseguito con conferma perduta. |
| Recupero e ripetizione | Dopo la rimozione del guasto, la revisione 1 viene ricevuta una volta; il secondo comando produce `duplicate-prevented`. Dopo la modifica la revisione 3 viene ricevuta una volta, portando il totale a due. Il conteggio non è una garanzia di idempotenza attraverso reload o consumer distribuiti. |
| Editing senza rete dopo il caricamento | Il driver imposta esplicitamente il focus; sono registrati veri eventi `mathfield-input`, LaTeX terminante in `+0`, sincronizzazione della textarea e seconda consegna mentre `navigator.onLine` è falso. Nessuna richiesta viene osservata in questa fase. |
| Asset e resa | 29 richieste locali, 29 risposte 200, 20 font richiesti, nessun errore di rete o JavaScript registrato. Blocco delle origini HTTP esterne installato prima della navigazione. A 980 e 390 CSS px: una formula effettivamente renderizzata e zero overflow di pagina/formula. |
| Renderer CRIC | Il modulo importa realmente `blocks()` e `typeset()` dalla copia byte-identica del file nativo, con i suoi import transitivi. Controlla `.katex`, `.katex-error` e l’annotazione LaTeX. Questo dimostra il riuso della funzione nel contenitore isolato, senza attestare l’applicazione CRIC composta. |

Fonti dei riscontri: [driver](driver.mjs), [stati del report](report.json), [prototipo](spike.mjs). Ho visionato il [recupero a 390 px](recovered-390.png), la [modifica successiva alla perdita di rete](offline-edited-390.png) e il [renderer mancante](renderer-missing.png): formula, input conservato e messaggi sono leggibili. Le immagini del run finale sono byte-identiche alle corrispondenti immagini del precedente run riuscito già visionate.

Ho inoltre verificato il confronto dei **20 font WOFF2 corrispondenti**: tutte le coppie hanno la stessa impronta nel [provenance](asset-provenance.json) e nel [confronto dei font](font-comparison.json). È coerente con la condivisione osservata dei font già caricati. Non autorizza a considerare esercitati tutti gli asset presenti o equivalenti altre versioni. Le [fonti e licenze](sources.json) sono conservate; non è stata svolta una revisione legale generale.

## Limiti da conservare nel passaggio di consegne

- **Non sono provati** font mancanti, CSS mancante, formule non supportate, prima apertura completamente offline o PWA. La preparazione iniziale scarica il pacchetto pubblico fissato; la successiva prova browser usa il server locale.
- **Non sono provati** il singolo tap su dispositivo touch, la tastiera virtuale, lo stilo, le prestazioni o la scorrevolezza di una lezione reale. Il focus esplicito del driver non può diventare una promessa di interazione immediata.
- **Non sono coinvolti** canvas, export, persistenza/riapertura, autenticazione, accessi, edizioni o pubblicazione CRIC. Non sono state validate scientificamente o pedagogicamente le formule; `+0` serve soltanto a osservare una modifica.
- La protezione dai duplicati riguarda la stessa revisione in memoria. Un consumer reale dovrà definire l’esito di accettazione e la gestione del fallimento dopo effetti già eseguiti prima di estendere questa proprietà.

Il dossier conserva tre tentativi `ERROR` e il precedente `OBSERVED`: due assunzioni errate del driver sulle richieste dei font, un editing non ancora osservato con il primo copione e il run riuscito precedente alla parametrizzazione delle dipendenze. Il [README](README.md) ne descrive i limiti senza trasformarli in difetti accertati del prodotto. Il disallineamento temporaneo tra script aggiornato e ricevuta precedente è risolto dal nuovo run, non da una modifica retroattiva del suo hash.

**Conclusione operativa:** il dossier può essere conservato come evidenza di fattibilità locale del passaggio MathLive → LaTeX → renderer CRIC e della gestione dei due errori osservati. Rimane distinto dall’adozione del componente nel prodotto e dall’autorizzazione alla pubblicazione.

## Provenienza e collocazione della review

Originale locale: `/workspace/scratch/4b0b9a73354c/review/tutor-mathlive-independent-review-20261202.md`.

Dossier esaminato: `/workspace/scratch/4b0b9a73354c/review/tutor-mathlive-spike-20261202`.

I collegamenti relativi sono predisposti per la copia in `officina-di-fisica/docs/evidence/tutor-mathlive-spike-20261202/independent-review.md`, senza riscrivere il dossier congelato o il suo manifest. L’impronta di questa review va registrata separatamente al momento della consegna.
