# Q071 — review indipendente della revisione tipografica

**PASS nel perimetro esaminato; nessun rilievo aperto.**

Reviewer: `trace_collection_continuity`, 2 dicembre 2026. Confronto in sola lettura fra `review/launch-followthrough-20261202/gold-proposal/` e `review/gold-proposal-reader-adjustment-20261202/`. L’unico file scritto dal reviewer è questa nota.

## Riscontri

- `generate.py`: cambiano soltanto quattro chiamate tipografiche, da 18/19 a 20 unità, e i due campi della stima tipografica nel report. Nessuna modifica alle formule, al campionamento, alle coordinate o alla generazione delle sezioni.
- `q071-pressione.svg`: entrambi i documenti contengono 34 elementi; gli unici delta sono 11 attributi `font-size` di elementi `text` (dieci 18→20 e uno 19→20). Testi, posizioni, curva, guide, punti, colori, viewBox e struttura restano invariati. Il minimo `font-size` del grafico è ora 20 unità SVG.
- `calculation.json`: cambiano esattamente `minimumOrdinaryLabelSizeSvgUnits` e `effectiveMinimumAt284CssWidth`. Rapporti, scenario e calcoli fisici restano identici; CSV e SVG/PNG delle sezioni sono byte-identici alla proposta precedente.
- **Ispezione visiva del nuovo PNG completo:** nessun clipping o collisione visibile. Titolo, formula, etichette degli assi, tacche, annotazione 81/16 e punto (1; 1) restano distinguibili; anche la tacca 1,5 rimane dentro il bordo destro. La guida verde continua a collegare il punto alla relativa annotazione.
- Il README aggiorna soltanto la nota di riproducibilità/leggibilità e la provenienza della correzione; il testo didattico precedente resta invariato. La review matematica precedente è conservata byte-identica e dichiarata riferita alla proposta anteriore alla revisione tipografica.

## Impronte della revisione esaminata

SHA-256 dei file in `gold-proposal-reader-adjustment-20261202/`:

| File | SHA-256 |
|---|---|
| `generate.py` | `aa2d421c413b89f1b88182e8c320c60c929d1a8829793f8c2e2c0bafd3b9c31a` |
| `q071-pressione.svg` | `8bdbc013aeaf3999d4a9af9250550c722f974780cf87afce6438462648c409c5` |
| `q071-pressione.png` | `63bdac1a621d1098b9280162c0c45fbfbea7a7a7f5997aea7c6f2b5c4067c223` |
| `calculation.json` | `a90bdc1579b5a633ee15aeafa422a18805faeccad72015dbdb18832cdc5d2d64` |
| `q071-pressione.csv` — invariato | `0e55b6e61456445ce8ad37009c2ae33e328d0b0dc4fb4898a16e44fc02b02e34` |
| `q071-sezioni.svg` — invariato | `e7a5e7dcd3b275caccaa4eff52b44df6a0b89b07d5edacbc19ca2a482ab13325` |
| `q071-sezioni.png` — invariato | `5b3ab049996b55363ef91dfe8fd92ba438985e22a431b52f25cb3ce018a1dd96` |
| `README.md` | `334091ec7ab594c55c2945877f4042da2c8b688bb07f152d714e9bea3547be08` |
| `review.md` — invariato | `c02966ee7002a8104d6eacc1ca6e3365eccc763294c27e03b16e7f8f60d247a3` |

## Limiti

Questa review verifica il delta dei sorgenti e l’aspetto del PNG fornito. Non esegue il generatore, il modello fisico, browser o test di prodotto. La stima a 284 CSS px è un calcolo di progetto: non costituisce una misura della figura nel lettore a 320/390 px né certifica da sola l’obiettivo locale di 14 CSS px. La prova separata autore → upload → anteprima è svolta dall’altro reviewer e conserva la propria ricevuta. Nessuna nuova approvazione editoriale, edizione adottata, pubblicazione nell’app o verifica pedagogica deriva da questa nota.
