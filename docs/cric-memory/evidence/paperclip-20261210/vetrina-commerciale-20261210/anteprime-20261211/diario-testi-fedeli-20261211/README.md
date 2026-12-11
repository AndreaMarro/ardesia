# Diario pubblico: testi fedeli alla dimostrazione

**Candidata testuale, non pubblicata.** Registrazione 2026-12-11T19:56:29+01:00, Europe/Rome. Fonte: landing #434 e manifest `a93c880a1f30252d23245ef6ecce91040386a01a8c97d6e05508256e0903eef6`. Il campione pubblico conserva un evento il 6 dicembre alle 15 UTC e uno il 9 dicembre alle 09 UTC: passano **66 ore**, non almeno 72. Inoltre questi eventi della fixture riusano lo stesso record; non documentano esercizi di famiglie differenti. La cronologia viene mantenuta: si corregge soltanto ciò che il testo può affermare.

La build riproduce prima la #434 e sostituisce **tre costanti JavaScript e due frasi HTML**, con conteggio esatto di una occorrenza per ciascuna. L’etichetta del giorno 9 diventa «Risposta registrata»; il testo recita «Risposta registrata il 9 dicembre.». Il giorno 6 descrive una risposta corretta senza aiuti registrati. Il fallback del giorno 9 e il riepilogo raccontano le risposte successive senza attribuire loro prove su casi diversi. La frase prospettica che invita a provare un caso diverso resta un invito, non un risultato già registrato.

Non cambiano logica del renderer, fixture, timestamp, status interni, DOM, CSS, font o controlli. Non sono aggiunti overlay, observer o correzioni del testo dopo il rendering. Il risultato contiene gli stessi **34 file**, **32 invariati**; cambiano soltanto `index.html` e `assets/quaderno-esempio.js`. Dimensione: **1184984 byte**. Manifest candidato: `42bad5a52a68a6c0f4762c8eab98a345710c2a8b668e01b5ab1feca34bc702f2`.

## Build e verifica

Dalla directory della release:

```bash
python3 -B build.py /percorso/nuovo-output
python3 -B verify.py /percorso/nuovo-output
python3 -B counterproof.py /percorso/nuovo-output
```

Il verificatore controlla i symlink reali prima di risolvere o copiare il percorso, rifiuta file aggiunti/rimossi, inverte le cinque sostituzioni e richiama il verificatore della #434 sull’output ripristinato. La verifica finale pretende tutti gli hash originali della base, oltre al manifest della candidata: una nuova impronta fornita dal chiamante non autorizza altre modifiche. I dodici casi di confine della #434 sono eseguiti senza cambiarli; due casi ulteriori verificano link simbolici nel sito e sul percorso radice. Il testo UTF-8 è trasformato con conteggi esatti, senza normalizzare altro.

[Delta e ricostruzione byte-identica](qa/text-delta-report.json) · [Dodici confini e due symlink](qa/counterproof.json).

## Prova mirata del consumer

Sono stati eseguiti soltanto due profili Chromium: **JavaScript a 320 px**, con giorni 6 e 9, etichetta lunga e controllo overflow; **senza JavaScript a 390 px**, con il fallback dei due giorni. Entrambi PASS. Si controllano anche dieci date, quattro argomenti, nove strumenti visibili, sei domande aperte con risposte chiuse e le scelte locali di ripresa. Errori di pagina, HTTP e richieste fuori origine: zero nei due profili. Non viene ripetuta o riattribuita la precedente matrice di sei profili.

Comando usando la dipendenza Playwright già disponibile nel progetto, senza installare pacchetti:

```bash
NODE_PATH=/percorso/node_modules node audit.cjs /percorso/nuovo-output qa/browser
```

[Rapporto mirato](qa/browser/report.json). Le immagini sono catture del solo `.jb-book`, per mostrare direttamente frase ed etichetta dei giorni 6 e 9 e il fallback. La [correzione di inquadratura](qa/browser/capture-correction.json) non ripete gli altri controlli funzionali. La build usata per la prova è conservata fuori Git in `/workspace/scratch/9b9e7a9605c3/verification/diario-testi-fedeli/build`; i 34 file non sono duplicati in questa release. Nessun account o dato privato, nessuna modifica dell’app o dei file della release #434. Questa verifica non è un risultato di apprendimento, un test su dispositivo fisico o un rilascio.


## Review e stato del rilascio

[Review indipendente](qa/independent/review.md): GO registrato alle **19:59:53 CET**, con inversione separata di tutte le sostituzioni e quattordici controprove riuscite. [Catture corrette](qa/browser/capture-correction.json): inquadratura del quaderno nei giorni 6 e 9 e del fallback, senza cambiare il pacchetto. [Preview](qa/preview-readback.json): READY senza alias pubblici, sorgente esatto più toolbar del provider; non è il confronto integrale di produzione.

Questo documento conserva lo stato della candidata prima del commit. L’esito successivo di integrazione e pubblicazione viene registrato nella PR del ramo `fix/diario-testi-fedeli-20261211` e nella [pagina canonica di convergenza](https://chatgpt.com/space/page_d508e072e97c8191adc5e8ce4573dd8a), senza creare una nuova chiusura ricorsiva.
