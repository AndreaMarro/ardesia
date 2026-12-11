# Diario pubblico: rendere visibili gli aiuti registrati

11 dicembre 2026, Europe/Rome. Ripresa del lavoro già iniziato nella precedente sessione; autore dell’integrazione: root. Base commerciale #418, merge `a5e70fc9b53dbc60da2f6a7728b6b7611c88e60b`.

## Problema e risultato

La home era stata corretta nelle frasi, ma la pagina del diario e le immagini conservavano l’etichetta «In autonomia». Quattro tentativi inventati sullo stesso problema non consentono di dedurre autonomia o trasferimento a un problema diverso. La pagina ora rende leggibili errore, suggerimento registrato, assenza di suggerimenti registrati e ripresa dopo tre giorni. Il caso mantiene dati, date e calcoli: 840 mL/min = 14 mL/s, quindi 36 mL/s − 14 mL/s = 22 mL/s. Restano espliciti liquido incomprimibile, regime stazionario e raccordo senza fughe.

La cronologia è HTML semantico, disponibile anche senza JavaScript. Le due immagini della home sono catture di questo componente dimostrativo, con testo e date coerenti; la didascalia ne dichiara la natura. Non sono presentate come fotografie del diario personale. Il collegamento successivo descrive la prova sulla pressione dell’acqua: non finge di misurare il trasferimento della portata.

## Perimetro

Quattro file pubblici cambiano: `diario/index.html`, la didascalia di `index.html` e le due immagini `media/diario-*.webp`. Gli altri 23 file del manifest rimangono byte-identici. Nessun aggiornamento del runtime privato #416, degli archivi degli studenti, delle risposte, dei prezzi, del PDF o dei diritti. Il pacchetto contiene sempre 27 file.

Il [manifest](manifest.json) lega i byte alla precedente ricetta #418. [build.py](build.py) concatena i produttori originali, valida gli overlay e confronta l’intero output. Scegliere una destinazione nuova; nessun file esistente viene sovrascritto dal produttore.

## Prove e revisione

- La ricostruzione dalla ricetta completa produce esattamente i 27 hash attesi, con quattro sole differenze.
- [Browser](evidence/browser.json): 19 osservazioni riuscite, Chromium a 1440/768/390/320 px, WebKit e Firefox a 1440/320 px, più lettura senza JavaScript a due larghezze e controcalcolo indipendente. Percorso da tastiera verso C2 e ritorno al costo del corso; nessuna richiesta esterna o scrittura.
- Nessun overflow del documento o dei paragrafi osservato. Le catture a [320 px](evidence/figure-320.png) e [1440 px](evidence/figure-1440.png) sono state aperte e riviste da root.
- Il revisore indipendente ha chiesto unità esplicite nelle due righe di calcolo e provenienza non ambigua delle nuove immagini; entrambe le correzioni sono applicate prima del rapporto finale.

Il [primo rapporto browser](evidence/initial-browser.json) conserva otto FAIL del verificatore: leggeva l’URL subito dopo Enter, prima che la navigazione fosse conclusa. È stato aggiunto `waitForURL` alla stessa interazione, conservando l’assert sulla destinazione e i controlli del contenuto. Non è stato modificato il comportamento del prodotto per far passare questa prova. Il primo tentativo nel workspace cloud non aveva i browser installati: è rimasto NOT_RUN; i controlli sono stati eseguiti con i browser già presenti sul Mac, senza nuove installazioni.

## Limiti

I tentativi sono inventati e dichiarati come tali. Il collaudo non misura apprendimento, autonomia, risultati su studenti o accessibilità con tecnologie assistive usate da una persona. Dispositivi fisici e contesti personali non sono stati provati. La CI, il merge e la pubblicazione devono essere verificati separatamente sulle rispettive versioni. Il runtime del diario degli iscritti mantiene la propria PR e i propri gate.
