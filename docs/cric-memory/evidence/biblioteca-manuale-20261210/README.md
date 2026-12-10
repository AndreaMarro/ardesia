# CRIC — Biblioteca, manuale e copertine · 10 dicembre 2026

**Archivio documentale richiesto da Andrea.** Il presente dossier è parte della memoria Ardesia (C1–C6), non una nuova roadmap e non un rilascio del prodotto. I materiali sono candidati editoriali; nessuna accettazione scientifica umana o commerciale è implicita.

[Pagina nello Space e archivio integrale](https://chatgpt.com/space/page_b7dad1da3e748191aacb8c35f755c412) · [Manifest e impronte](MANIFEST.json) · [Programma MUR Fisica 2026/27](https://www.mur.gov.it/sites/default/files/2026-06/Syllabus_FISICA_%20finale%202026.pdf).

## Identità visiva

| Copertina | File |
|---|---|
| Principale, ARDESIA-CRIC, fondo blu e disegno giallo, Cric senza volto con stetoscopio a terra, due colori piatti | [WebP originale](copertine/ARDESIA-CRIC-blu-giallo.webp) |
| Variante ARDESIA | [WebP originale](copertine/ARDESIA-blu-giallo.webp) |

La prima è la scelta di riferimento per la prossima composizione; la seconda è conservata come variante. Il PDF esistente e i sorgenti corrispondenti conservano la copertina tipografica precedente. Le due immagini non sono ancora incorporate nel PDF o nei singoli quaderni. Non attribuire una modifica non effettuata.

## Manuale e risorse

- [PDF integrale, 233 pagine](manuale/Fisica_per_Medicina_Semestre_Filtro_2026-27.pdf)
- [Sorgente integrale LaTeX/TikZ](manuale/Fisica_per_Medicina_Semestre_Filtro_2026-27.tex), autonomo per pdfLaTeX
- [Sorgenti completi, sei volumi, BibTeX e prova](manuale/Sorgenti_LaTeX_TikZ_Semestre_Filtro.zip) · [Sorgenti separati](manuale/sorgenti/)
- [Quaderni PDF C1–C6 e guide NotebookLM](manuale/Quaderni_Semestre_Filtro_C1-C6.zip) · [Guide individuali](manuale/quaderni-guide/)
- [Simulazione d'esame originale senza soluzioni](manuale/Prova.pdf) · [Mappa MUR alle pagine del manuale](manuale/sorgenti/Mappa_MUR.csv)
- [Bibliografia del manuale](manuale/sorgenti/Bibliografia.bib)

## Ricerca: due incrementi distinti

- [Biblioteca v0.1, catalogo di 79 schede esterne](ricerca/01-biblioteca-v0.1/04_catalogo.csv) · [JSON](ricerca/01-biblioteca-v0.1/04_catalogo.json) · [matrice MUR (51 temi, versione pubblica senza chiavi e riferimenti interni)](ricerca/01-biblioteca-v0.1/03_matrice_copertura.csv)
- [Relazione, criteri, lacune](ricerca/01-biblioteca-v0.1/02_rapporto_e_priorita.md) · [Licenze](ricerca/01-biblioteca-v0.1/05_diritti.csv) · [Simulazioni](ricerca/01-biblioteca-v0.1/06_atlante_simulazioni.csv) · [BibTeX](ricerca/01-biblioteca-v0.1/11_fonti.bib)
- [Pacchetti per C1–C6](ricerca/01-biblioteca-v0.1/notebooklm/), documenti e manifest di fonti: non attestano un'importazione effettiva.
- [Relazione della seconda ricerca](ricerca/02-ricerca-parallela/relazione.md): riferisce 109 record e 33 competenze. I sette allegati separati con URL di sessione non sono stati recuperati; la relazione è conservata senza i collegamenti temporanei. Non sommare i conteggi delle due ricerche senza deduplicazione.
- [Perimetro delle copie pubbliche, esclusioni e hash](ricerca/PERIMETRO-PUBBLICO.json). Il repository è pubblico: archivio v0.1 integrale (95 file), inventario interno, sezioni docente, chiavi e link privati dei notebook rimangono nello Space.

## Copie leggibili e conservazione degli originali

La correzione tecnica della PR #401 elimina 560 terminatori CRLF nei 12 CSV e un solo spazio terminale nel LEGGIMI dei quaderni. Le celle e le righe CSV sono identiche; nessun contenuto scientifico è cambiato. I sette artefatti esatti del manifest, compresi PDF, LaTeX, ZIP e copertine, rimangono byte per byte invariati.

Gli [originali dei 13 file](originali-prima-normalizzazione.zip) sono conservati con i loro byte e hash precedenti. La [ricevuta di normalizzazione](NORMALIZZAZIONE.json) collega ogni copia leggibile al membro ZIP originale e alle due impronte SHA-256. I due manifest originali sono conservati nello stesso ZIP. `MANIFEST.json` mantiene immutate le impronte dei sette artefatti esatti e aggiunge il rinvio alla normalizzazione; `ricerca/PERIMETRO-PUBBLICO.json` descrive gli hash dei file leggibili correnti. La ricevuta conserva tutte le coppie di hash precedenti e attuali. Il controllo whitespace mantiene le proprie regole.

## Raccordo e limiti

Per prima cosa recuperare il [progetto studente](../../projects/2026-12-08-studente/README.md), il [programma comune](../../README.md) e il [piano V4](https://chatgpt.com/space/page_6bc21ec3547c8191b5f109cf64959fed). Conservare la priorità C1–C6 e il metodo senza calcolatrice. Integrare solo dopo il confronto dei contenuti con il syllabus, la verifica delle licenze, la revisione scientifico-editoriale umana, il controllo dei link e delle prove. Separare pratica con soluzioni e valutazione realmente inedita. Nessun deployment o cambiamento del codice. Il dossier è un riferimento navigabile; le relazioni della biblioteca v0.1 restano proposte nell'archivio privato e non costituiscono nodi già integrati nel grafo generato.
