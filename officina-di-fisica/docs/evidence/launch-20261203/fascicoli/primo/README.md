# C6 · confronto indipendente della rigenerazione Linux

| Documento | Pagine A4 | Caratteri con spazi normalizzati | Titoli C6 | Record di font | Meno in apice nel testo estratto |
|---|---:|---:|---:|---:|---:|
| Linux prima | 3 | 0 | 0/12 | 0 | 0 |
| Linux dopo | 8 | 15.944 | 12/12 | 28 | 0 |
| Confezionato | 8 | 15.923 | 12/12 | 48 | 4 |

La normalizzazione usa `pdftotext -layout` e comprime soltanto il whitespace. Linux dopo conserva titolo, indice, dodici titoli e le sei destinazioni nominate, tutte sulle stesse pagine del PDF confezionato. Il corpo è ripaginato parzialmente e l'estrazione divide qualche parola. Gli incorporati includono Work Sans, Baskervville e le quattro facce KaTeX in entrambi i PDF leggibili. Linux aggiunge Open Sans dove l'artefatto confezionato ha font di sistema diversi. I conteggi della tabella sono record PDF, comprendono sottogruppi ripetuti e non sono conteggi di famiglie distinte. [Misure complete](receipt.json).

**Esito visuale con rilevanza scientifica.** Linux dopo mostra un riquadro barrato al posto del meno in apice nella prosa dei quattro esempi alle pagine 2, 4, 7 e 8 (`10⁻⁹`, `10⁻³`, `10⁻⁴`, `10⁻³`). Il meno è visibile nel PDF confezionato. Le formule KaTeX adiacenti conservano segno e apice. Il diagramma della pompa (p.4) e il grafico energia–tempo (p.5) sono leggibili e conservano frecce, linea, assi e annotazioni. [Confronto dei glifi](confronto-ritagli.png), [grafico Linux](linux-5-grafico.png), [grafico confezionato](package-5-grafico.png).

Il recupero del testo rispetto al prima è verificato. Il difetto dei glifi impedisce di accettare questa rigenerazione come documento scientificamente equivalente. Il riscontro riguarda il PDF rigenerato in fixture e resta distinto dal percorso di consegna del PDF canonico.
