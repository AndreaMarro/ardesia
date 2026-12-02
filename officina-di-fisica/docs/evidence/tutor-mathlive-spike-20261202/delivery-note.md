# Nota della consegna GitHub

Il [README](README.md), il [rapporto](report.json), il [manifest sorgente](manifest.json) e la [review indipendente](independent-review.md) descrivono il pacchetto congelato dell'esperimento. Codice, test, immagini, dati e rapporto non sono stati modificati durante la consegna.

Il controllo `git diff --check` ha segnalato spazi finali presenti nella licenza originale del pacchetto pubblico MathLive. Per conservare gli originali e rispettare il controllo senza cambiarne le regole, la consegna contiene:

- [Licenza leggibile](licenses/MathLive-LICENSE.txt): testo completo con la sola rimozione degli spazi finali di riga.
- [Byte originali e impronta](licenses/MathLive-LICENSE.original.json): copia lossless in base64 del file originale, con percorso, dimensione e SHA-256.
- [Manifest di consegna](delivery-manifest.json): distingue impronta originale e copia leggibile, senza sovrascrivere il manifest dell'esperimento.

Dei 68 file originali, **67 sono identici anche nella copia espansa**. Per la sola licenza, il manifest sorgente verifica i byte decodificati dal JSON, non la copia leggibile normalizzata. La ricostruzione dell'intero pacchetto originale richiede di usare quei byte nel suo percorso originale; farlo in una copia separata, preservando questa consegna.

La modifica è solo di rappresentazione della licenza: nessun testo legale omesso, dipendenza aggiornata, codice rieseguito o nuova proprietà del prototipo dichiarata. La review rimane identica e riferita al pacchetto sorgente che ha effettivamente esaminato.

[Verifica indipendente della rappresentazione](delivery-format-review.json): 67 originali espansi identici, 11 byte di spazio finale rimossi dalla sola copia leggibile, licenza originale di 1.099 byte recuperata integralmente; review e manifest sorgenti invariati.
