# Q071 — baseline delle figure nell’anteprima autore reale

**2 dicembre 2026 · proposta locale, non salvata come edizione e non pubblicata.**

**Esito:** il normale percorso autore permette l’anteprima delle due figure. A **320 CSS px il grafico scende a 13,099 CSS px** per i testi da 18 unità SVG, sotto il criterio locale di 14 CSS px. La figura delle sezioni e entrambe le figure a 390 px superano quel criterio. Nessun overflow orizzontale di pagina, pannello o figure. Il criterio di 14 px è una scelta locale di leggibilità, non una certificazione WCAG.

## Percorso effettivamente usato

Canone `3c31fe930efe7ab6cc62a15d8894df9735bdc234`, Chromium **158.0.8127.0**, viewport 320×844 e 390×844, lingua italiana. Server composto `multidiscipline.web.Handler` su loopback, SQLite effimero sotto questa cartella e autore sintetico locale tramite il ticket previsto dal prodotto.

`#autore/modifica/C2-Q071` → aggiunta di due blocchi **Figura** mediante i controlli reali → upload dei due SVG originali con `/api/author/upload` → pulsante **Anteprima**. Le figure sono aggiunte alla spiegazione v1 soltanto nella copia di lavoro del browser. Non è stato inserito l’intero nuovo testo della proposta: questa verifica riguarda le due figure nel contenitore reale.

La [preview dell’editor][editor] usa il renderer [blocks()][ui] e i CSS di prodotto; le immagini sono normali `<img>` servite dagli asset caricati. Non sono stati sostituiti DOM, risposte HTTP, CSS o contratti. Il quesito non attiva la lettura per passaggi, coerentemente con [lettura.js][lettura]. L’anteprima autore ha il proprio pannello: il risultato non viene esteso a una futura schermata studente pubblicata.

## Misure osservate

| Viewport | Figura | Box reale immagine, CSS px | Dimensioni naturali | Testo minimo effettivo | Criterio locale |
| --- | --- | --- | --- | --- | --- |
| 320 | Sezioni | 261,984 × 218,328 | 360 × 300 | **14,555 px** | Raggiunto |
| 320 | Grafico | 261,984 × 259,078 | 360 × 356 | **13,099 px** | Non raggiunto |
| 390 | Sezioni | 327,938 × 273,281 | 360 × 300 | **18,219 px** | Raggiunto |
| 390 | Grafico | 327,922 × 324,281 | 360 × 356 | **16,396 px** | Raggiunto |

Per tutte le immagini: `object-fit: fill`, `object-position: 50% 50%`, `aspect-ratio: auto`, nessun bordo/padding dell’immagine, dimensioni naturali lette dal browser. Il rapporto d’aspetto misurato e quello intrinseco sono registrati in [report.json](report.json).

**Metodo:** il DOM interno di una SVG caricata come `<img>` non espone `getScreenCTM()` al documento. Si è quindi misurato il content box reale, applicato `object-fit` e poi la trasformazione `viewBox` con `preserveAspectRatio="xMidYMid meet"`. I file hanno font espliciti e nessuna trasformazione che cambi scala; la sola rotazione dell’etichetta verticale non cambia la grandezza. Font effettivo = font SVG × scala effettiva. Nessun XML è stato inserito nel DOM per fabbricare la misura.

Per il grafico a 320: scala **0,727734375**, area dipinta 261,984375 × 259,0734375 px; letterboxing verticale circa **0,002344 px per lato**, orizzontale zero. Quindi 18 × 0,727734375 = **13,09921875 px**. La precedente stima standalone a 284 px non descrive questo contenitore. Per raggiungere 14 px a questa larghezza servirebbero almeno 19,238 unità SVG; è un dato per la revisione tipografica separata, non una modifica già adottata.

## Prove e conservazione

- [Anteprima completa a 320](preview-320.png) e [a 390](preview-390.png); [viewport a 320](viewport-320-graph.png) e [a 390](viewport-390-graph.png). Catture finali esaminate dopo la scomparsa naturale del toast.
- [Script riproducibile](preview.mjs), [report completo](report.json) e [manifest delle impronte](manifest.json).
- Un solo scenario funzionale, ripetuto una volta perché il toast di upload copriva le prime catture. Il primo report/script e le immagini restano in [first-capture](first-capture/report.json); medesime misure, nessuna modifica a input o prodotto.

Entrambe le esecuzioni sono terminate con exit **0**, senza errori browser. L’esito osservativo resta `OBSERVED_WITH_READABILITY_FINDING`, non “grafico approvato”.

Prima/dopo: **live=1, draft=null**, un’unica versione Q071; payload SHA-256 `89234011a4e2f83a5ecdfa0f862f4fec72a82e087904ae06b5830293ead22007`. Impronte di tutte le edizioni e delle teste identiche; 11 file runtime/seed e 8 input della proposta identici. Nessuna chiamata a save/publish/import/restore/withdraw. Due asset temporanei caricati, verificati byte per byte; tentativi, run, letture e lab_events rimasti a zero. Server, browser e dati effimeri chiusi/rimossi.

Questa baseline è congelata. La prova non attesta correttezza scientifica ulteriore, efficacia pedagogica, accessibilità completa o autorizzazione alla pubblicazione.

[editor]: https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/editor.js
[ui]: https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/ui.js
[lettura]: https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/lettura.js
