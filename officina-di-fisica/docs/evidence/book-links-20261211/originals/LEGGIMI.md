# Fisica per Medicina — Semestre filtro · sorgenti LaTeX e TikZ

Apri Fisica_per_Medicina.tex per il manuale integrale. C1.tex fino a C6.tex sono edizioni indipendenti. Prova.tex è la copia senza soluzioni. Ogni file si compila da solo con pdfLaTeX e una distribuzione TeX Live completa recente. Su Overleaf scegli il documento principale e il compilatore pdfLaTeX.

Esegui due passaggi per fissare la posizione della copertina e i collegamenti.

    pdflatex -interaction=nonstopmode -halt-on-error Fisica_per_Medicina.tex
    pdflatex -interaction=nonstopmode -halt-on-error Fisica_per_Medicina.tex

Le figure sono nel sorgente, fra i comandi \fig. Il comando \matter regola corpo, interlinea e distanza fra i paragrafi della singola lezione. Dopo cambi estesi ricontrolla che ogni lezione resti su una pagina. Cerca \markpage per le destinazioni, \jump per i rimandi e \web per le risorse esterne. In u2t15 il 2 indica C2 e il 15 la scheda. La lettera l al posto di t identifica il laboratorio.

Le edizioni sono sorgenti autonomi. Se cambi una lezione, riporta la modifica anche nell'edizione separata. La bibliografia commentata è già composta in LaTeX. Il BibTeX allegato è un repertorio aggiuntivo delle risorse web e non richiede un passaggio BibTeX per compilare il volume. Alcune voci hanno titoli descrittivi o abbreviati. La mappa CSV riporta i numeri di pagina di questa edizione.

Revisione: copertine tipografiche, metadati PDF e collegamenti della copertina; corpo didattico invariato.

