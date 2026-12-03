# C6 · verifica della nuova rigenerazione Linux

SHA-256 del PDF esaminato: `74ab978b9b5cf327d59db0ed37dbb0ad4dbc19ee7fbc67dc88c4bc7ecbcb9e75`.

| Documento | Pagine A4 | Caratteri con spazi normalizzati | Titoli C6 | Record di font | Meno in apice estratti |
|---|---:|---:|---:|---:|---:|
| Linux prima | 3 | 0 | 0/12 | 0 | 0 |
| Linux con fallback DejaVu | 8 | 15.944 | 12/12 | 29 | 4 |
| Confezionato | 8 | 15.923 | 12/12 | 48 | 4 |

Tutti i font del nuovo PDF sono incorporati. In aggiunta a Work Sans, Baskervville, KaTeX e Open Sans è presente DejaVu Sans. I quattro segni in apice sono visibili e corretti alle pagine 2, 4, 7 e 8. Le formule KaTeX verificate rimangono leggibili. Il diagramma della pompa (p.4) e il grafico energia–tempo (p.5) conservano frecce, tracciati, assi e annotazioni. [Ritagli dei segni](confronto-ritagli.png), [diagramma](linux-4.png), [grafico](linux-5.png).

Le sei destinazioni di indice puntano alle stesse pagine del PDF confezionato. Restano differenze di paginazione e alcuni spezzamenti di parole nell'estrazione con Poppler. Non sono emersi altri difetti che cambino l'accettazione nei controlli richiesti. La verifica riguarda il singolo PDF della dispensa C6. [Ricevuta e misure](receipt.json).
