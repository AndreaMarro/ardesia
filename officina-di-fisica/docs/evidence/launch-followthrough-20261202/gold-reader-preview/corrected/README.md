# Q071 — verifica della revisione tipografica nel lettore

**2 dicembre 2026 · proposta locale, non salvata come edizione e non pubblicata.**

**Esito:** il limite di leggibilità osservato nella baseline è risolto nello stesso percorso di anteprima. I testi minimi del grafico raggiungono **14,555 CSS px a 320 px** e **18,218 CSS px a 390 px**. Nessun overflow orizzontale di pagina, pannello o figure; nessun errore browser. Le catture finali esaminate non mostrano etichette tagliate o sovrapposte.

## Ambito e delta verificato

Canone `3c31fe930efe7ab6cc62a15d8894df9735bdc234`; Chromium **158.0.8127.0**. Stesso script e stesso percorso della baseline, cambiati soltanto le directory degli input e della ricevuta: autore locale → `#autore/modifica/C2-Q071` → aggiunta di due blocchi Figura → upload ordinario → **Anteprima**. Nuovo SQLite effimero e attesa della scomparsa naturale del toast prima delle catture.

Le due figure sono state aggiunte nella copia di lavoro del browser alla spiegazione v1. Non è stato applicato l’intero nuovo testo della proposta. Il consumer è l’anteprima autore del prodotto, con renderer condiviso [blocks()][ui] e [preview reale][editor]; non un DOM costruito per la prova. Il pannello autore non viene equiparato a una futura schermata studente pubblicata.

Il confronto esatto dei file conferma:

- il grafico cambia esclusivamente `font-size="18"` e `font-size="19"` in `font-size="20"`;
- testi, coordinate, curva e punti del grafico restano identici;
- SVG delle sezioni e CSV sono byte-identici;
- in `calculation.json` cambiano soltanto i due metadati tipografici; i dati fisici restano identici;
- gli 11 file runtime/seed hanno le stesse impronte della baseline e non cambiano durante la prova.

SVG corretto: SHA-256 `8bdbc013aeaf3999d4a9af9250550c722f974780cf87afce6438462648c409c5`. Delta e impronte sono registrati in [comparison.json](comparison.json).

## Misure reali

| Viewport | Figura | Box immagine, CSS px | Dimensioni naturali | Testo minimo effettivo |
| --- | --- | --- | --- | --- |
| 320 × 844 | Sezioni | 261,984 × 218,328 | 360 × 300 | **14,555 px** |
| 320 × 844 | Grafico | 261,984 × 259,078 | 360 × 356 | **14,555 px** |
| 390 × 844 | Sezioni | 327,938 × 273,281 | 360 × 300 | **18,219 px** |
| 390 × 844 | Grafico | 327,922 × 324,281 | 360 × 356 | **18,218 px** |

Grafico a 320: la baseline aveva **13,09921875 px**; la revisione raggiunge **14,5546875 px** a parità di geometria del contenitore. Il criterio locale di 14 CSS px è soddisfatto in queste due anteprime, senza attribuirgli valore di certificazione WCAG.

Il [report](report.json) conserva width/height reali e naturali, aspect ratio, `object-fit: fill`, `object-position`, padding/bordi e letterboxing. La SVG è resa come `<img>`: il metodo usa il content box reale, il posizionamento dell’immagine e la trasformazione `viewBox`/`xMidYMid meet`, non un accesso inesistente al DOM interno. Per il grafico a 320 la scala resta **0,727734375** e il letterboxing verticale circa **0,002344 px per lato**. Nessun XML è inserito nel DOM per ottenere la misura.

## Prove e dati preservati

- [Anteprima completa a 320](preview-320.png) e [a 390](preview-390.png).
- [Viewport a 320](viewport-320-graph.png) e [a 390](viewport-390-graph.png).
- [Script riproducibile](preview.mjs), [report completo](report.json), [confronto](comparison.json), [manifest](manifest.json).

Eseguito **una volta**, exit **0**, risultato osservativo `OBSERVED`, nessun finding rispetto al criterio locale delle due figure. La baseline precedente è preservata e le sue impronte sono state ricontrollate.

Q071 rimane **live=1, draft=null**, con un’unica versione e payload SHA-256 `89234011a4e2f83a5ecdfa0f862f4fec72a82e087904ae06b5830293ead22007`. Impronte globali di teste ed edizioni invariate; nessuna chiamata a save/publish/import/restore/withdraw. Due asset caricati esclusivamente nel database temporaneo, verificati byte per byte; tentativi, run, letture e lab_events rimasti a zero. Server, browser e dati effimeri chiusi/rimossi.

**Conclusione circoscritta:** la revisione tipografica risolve il limite rilevato nell’anteprima autore a 320/390 px. Non costituisce adozione della proposta, autorizzazione alla pubblicazione, nuova revisione scientifica, prova di efficacia didattica o audit completo di accessibilità.

[ui]: https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/ui.js
[editor]: https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/editor.js
