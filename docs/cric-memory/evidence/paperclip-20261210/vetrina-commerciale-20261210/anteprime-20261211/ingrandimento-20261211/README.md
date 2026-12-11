# Ingrandire la pagina del libro che si sta leggendo

Ricevuta dell’11 dicembre 2026, ore 02:44 CET. Stato di questo documento: candidata verificata in locale; integrazione e pubblicazione ancora da eseguire.

## Il problema e il cambiamento

Sul telefono il facsimile del libro serve a riconoscere una pagina, ma il testo è piccolo. Il collegamento al PDF era distante dal punto in cui si sfogliava. Dot ha rilevato questa difficoltà durante la verifica da tastiera dell’origine pubblica alle 02:27–02:29 CET; il coordinatore ha trasmesso il rilievo dalla Page Convergenza, sequenza 48. I blocchi esatti sono `6e734949-c429-4f43-88db-68f13db33112` (prova) e `22544b27-ec4a-48bd-9df3-febc5fc00f38` (proposta), conservati anche nella sequenza 49. [dot-source-receipt.json](dot-source-receipt.json) registra la fonte e la correzione di un prefisso trascritto male. Questa attribuzione riporta la fonte del coordinatore; l’autore di questo incremento non ha ripetuto quella sessione di Dot.

Ogni pagina ha ora un collegamento HTML nativo immediatamente sotto la descrizione. La destinazione è indicata anche come numero di pagina dell’estratto, distinto dal numero stampato sul manuale.

| Pagina stampata | Descrizione breve | Collegamento |
| --- | --- | --- |
| 72 | Pressione in profondità e zero relativo del sensore. | Ingrandisci pagina 72 (PDF) → `/estratto-fluidi.pdf#page=1` |
| 73 | Il dislivello delle colonne rivela una differenza di pressione. | Ingrandisci pagina 73 (PDF) → `/estratto-fluidi.pdf#page=2` |
| 74 | Pistoni con aree diverse, stessa variazione di pressione. | Ingrandisci pagina 74 (PDF) → `/estratto-fluidi.pdf#page=3` |

Il numero dopo `#page=` è un’indicazione al lettore PDF. Alcuni lettori, soprattutto su telefono, possono aprire l’estratto dall’inizio: la nota «Pagina 1/2/3 di 3 del PDF» permette comunque di trovare la pagina. Il collaudo ha verificato l’attivazione nativa da tastiera e la risposta PDF, non l’effetto del frammento in ogni lettore.

La didascalia occupa spazio nel normale flusso della pagina. Il testo può andare a capo senza sovrapporsi ai comandi; il contorno di focus ha un margine dedicato. Se si sfoglia con le frecce mentre il collegamento ha il focus, il focus passa al collegamento della nuova pagina. Senza JavaScript tutte e tre le pagine e i loro link restano presenti.

## Perimetro e provenienza

- Base Git: `4cc39cd3269afba9a8383e699d0d8113e1e0927f`, dopo l’integrazione della #408.
- Base pubblica: #410, merge `f8a475d8d6817bb07bff50072421488d0378b1e8`, deployment `dpl_8EYs8xyZSSVGbQWq82pCoAr4h4NE`.
- Manifest della base: `02fff4da5253279bf6a87258a975b81873637778fd1694722de1500c664eedba`.
- Manifest candidato: `7e0f557f8f9c2113c03bab8cda28fc0c176ce06abaf5897f27db766df29559fc`.
- Tre file pubblici cambiano: `index.html`, `assets/edizione.css`, `assets/anteprima.js`. Gli altri 24 file, inclusi prezzi, prove, diario, PDF, immagini e copertina, sono identici alla #410.
- L’estratto resta di tre pagine, SHA-256 `b14b5c8d264206a90342dc997aefc40776f870532ea057e3928e0efc260a28a9`. Nessun manuale completo viene aggiunto al sito.

Questo dossier contiene solo l’overlay dei tre file e le prove. Il builder richiama il dossier precedente e verifica tutti i 27 hash finali. Non mantiene una seconda copia versionata del sito completo.

La direzione visiva esistente resta riconoscibile: colori, caratteri, ritmi, cover e sfoglio sono quelli del «Quaderno essenziale» già adottato. Il cambiamento applica il principio di utilità verificata a un punto di attrito osservato. HTML descrive contenuti e destinazioni, CSS gestisce spazio e gerarchia, il controller esistente gestisce pagina e focus; non viene introdotto un secondo sistema di navigazione. Non viene dichiarata una scalabilità misurata o una certificazione di accessibilità.

## Verifiche e correzioni

1. **Controprova iniziale.** Con il nuovo link e il controller precedente, `ArrowRight` spostava il focus sul `BODY`. [focus-counterexample/report.json](focus-counterexample/report.json) conserva l’errore osservato. È un caso della candidata iniziale, non un guasto attribuito alla precedente pagina pubblica che non conteneva il nuovo link.
2. **Prima revisione visiva.** Il primo delta funzionale passava i controlli, ma il contorno di focus invadeva la descrizione e la nota. È stato aggiunto spazio verticale e il collaudo verifica ora anche questa distanza. [visual-review.json](visual-review.json) distingue questa osservazione dalla verifica della versione corretta.
3. **Controverifica testuale indipendente.** `content_audit` ha riletto le tre pagine del PDF e confermato il contenuto delle tre descrizioni. La verifica non comprende clic nel browser. [content-review.json](content-review.json).
4. **Chromium 148 isolato, 8/8 controlli mirati superati.** Alle 02:43:56 CET risultano verificati link nativi, attivazione con Invio, focus durante lo sfoglio e ai bordi, chiusura, geometria e assenza di overflow, modalità senza JavaScript e riduzione delle animazioni. Nessun errore di pagina o richiesta esterna. Il server effimero e il browser sono stati chiusi. [browser/report.json](browser/report.json).
5. **Cinque immagini esaminate direttamente.** Pagina 73 a 1440, 390 e 320 pixel, pagina 74 a 1440 pixel e pagina 73 in un’area CSS da 720×500 con scala 2. Quest’ultima emula il reflow di uno schermo da 1440×1000 al 200%; non è una prova dello zoom nativo del sistema operativo. Le immagini corrette non mostrano sovrapposizioni nel campione. I flag `visuallyReviewed: false` del rapporto automatico rimangono intatti; la ricevuta visiva è separata.

Il perimetro non comprende una nuova revisione delle 233 pagine del manuale, test con tecnologie assistive reali o tutti i browser mobili. La verifica locale non equivale alla verifica del rilascio HTTPS.

## Riproduzione e rilascio

Dal checkout del repository, con questo dossier accanto a `rimandi-libro-20261211`:

```bash
python3 build.py /percorso/nuovo/sito
PLAYWRIGHT_MODULE=/percorso/playwright/index.mjs node verify_zoom_browser.mjs /percorso/nuovo/sito manifest.json /percorso/risultati local
```

Non vengono installate dipendenze. Il browser è nuovo, senza account; il server espone solo i file del manifest su `127.0.0.1`. L’argomento `hosted` esegue un controllo pubblico mirato su `https://cric.studio` e va usato dopo la pubblicazione degli stessi byte.

La consegna passa dai gate normali della PR, dalla revisione del coordinatore e dalla pubblicazione dei soli 27 file. Il deployment precedente da registrare per il ripristino è `dpl_8EYs8xyZSSVGbQWq82pCoAr4h4NE`. Le ricevute Git, Vercel e HTTPS successive devono conservare le proprie date, senza trasformare questo checkpoint locale in una prova retroattiva del rilascio.
