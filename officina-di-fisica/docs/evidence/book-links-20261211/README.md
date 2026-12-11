# Collegamenti descritti nel libro — candidata verificabile

Data della consegna: 11 dicembre 2026, Europe/Rome. Owner: `content_audit`; coordinamento e integrazione: Astra. Base di prodotto: `b9e34a00a3c29579478288dffd38ece37608d207`.

## Risultato e perimetro

Questa candidata aggiunge una legenda alla pagina 2 del manuale e descrive che cosa aprono tre fonti pubbliche in inglese nelle pagine 72–74. Le stesse tre modifiche sono riportate nell'edizione autonoma C2, pagine 5–7, come richiede la ricetta originale. Le destinazioni web, gli identificatori delle pagine, il contenuto fisico e gli esercizi restano identici alla sorgente.

Il dossier conserva sorgenti complete, patch, PDF compilati, ricevute datate e sette immagini delle pagine cambiate. È una candidata editoriale separata: nessun percorso del prodotto viene sostituito da questa PR e il PDF integrale qui conservato non viene copiato nella landing. La pubblicazione delle sole pagine 72–74 appartiene all'incremento circoscritto della landing.

## Provenienza e riproduzione

Le sorgenti originali provengono dal commit della memoria `45a781a20b51fde3dad9990b24815975cbe2ce18`, archivio `docs/cric-memory/evidence/biblioteca-manuale-20261210/manuale/`. Il manuale è `Fisica_per_Medicina_Semestre_Filtro_2026-27.tex`; C2 è `sorgenti/C2.tex`. Le copie complete e la ricetta originale sono nella cartella `originals/`. Non è stato riscritto l'archivio storico.

| Artefatto | SHA-256 |
| --- | --- |
| Manuale originale | `4c072edcea72e466d35c01c44dfb6b3aa8cb389d99cda39f9bc1ff4b9218f1e8` |
| C2 originale | `b0ca526b295bd45838e650919121959ed4d4162a1adcc61afdeaccaa328dc26c` |
| Manuale candidato TEX | `915ee1c6c695b2c9d0e698e3b97eebae6915c8880bffd7fea68b3daf3e88db27` |
| C2 candidato TEX | `2c1a7b7d0b35f40a10aa758abe26f78ee265806dca052ca2254a953b2bc36f5e` |
| Manuale candidato PDF, 233 pagine | `daaaf53051429530eb7849e30d63f98748efb21478922c43fc60e2a0b4b063fe` |
| C2 candidato PDF, 34 pagine | `8320cf79b09e09652974c8e1c62791de9fbb3395c072ff492ea30664d45b4ea9` |

Dalla radice del dossier, usando una cartella di uscita nuova:

```sh
python3 scripts/reproduce.py /tmp/cric-book-link-source-check
```

Questo comando ricostruisce i due TEX dalla sorgente originale, confronta i byte con i candidati e controlla la patch. Salva una nuova ricevuta e non modifica le prove già registrate. Non visita di nuovo le fonti web. La modalità facoltativa `--compile` esegue anche pdfLaTeX due volte su ciascuna sorgente in cartelle isolate; richiede i file TeX Live già installati nei percorsi Linux descritti nei due script originali. Non installa pacchetti e non scrive nella configurazione di sistema. I PDF possono avere metadati differenti quando cambia la toolchain; la compilazione da sola non sostituisce la verifica delle pagine e dei collegamenti.

L'osservazione originale comprende quattro compilazioni: manuale e C2, prima e dopo la modifica, tutte con due passaggi pdfLaTeX. Mancava il formato locale: è stato generato da TeX Live già installato, con `TEXMFVAR` e `TEXMFCONFIG` isolati. La tipografia del documento non è stata modificata per adattarla al compilatore. L'errore iniziale con Tectonic è conservato in `evidence/initial-build-limitation.json`; `final-build-review-receipt.json` registra il successivo ripristino riuscito.

## Verifiche svolte e loro limite

- Il confronto fra PDF compilati con lo stesso motore individua differenze testuali soltanto alle pagine 2, 72, 73 e 74 del manuale e 5, 6 e 7 di C2; i conteggi restano 233 e 34 pagine. La struttura logica dei collegamenti e dell'indice resta uguale.
- I registri di compilazione non mostrano righe fuori margine, glifi mancanti o riquadri insufficienti. Rimane il medesimo avviso su epstopdf con shell escape disabilitato.
- Una revisione visiva indipendente di `landing_implementation` ha aperto tutte e sette le immagini: nessun taglio, sovrapposizione o testo fuori margine riscontrato. La pagina 73, corrispondente a C2 pagina 6, è la più densa ma la descrizione resta separata dai rimandi.
- L'inventario rileva 266 richiami web e 148 URL distinti. Sono state lette e valutate soltanto le tre destinazioni descritte qui: gli altri 145 URL non sono dichiarati verificati. Non è stato eseguito un collaudo dei clic in un lettore PDF.
- L'estratto pubblico creato dalla landing ha SHA-256 `b14b5c8d264206a90342dc997aefc40776f870532ea057e3928e0efc260a28a9`: tre pagine, testo e pixel identici alle pagine 72–74 della candidata; sei collegamenti interni rimappati e tre URL pubblici; rimossi 27 rimandi verso pagine escluse, nessun file incorporato. La controverifica strutturale indipendente è in `evidence/independent-excerpt-check.json`. Script e consegna dell'estratto appartengono alla PR della landing.

## Significato delle tre fonti

| Pagina | Cosa apre | Uso didattico e accesso |
| --- | --- | --- |
| 72, u2t2 | [College Physics 11.4: pressione e profondità](https://pressbooks.bccampus.ca/collegephysics/chapter/variation-of-pressure-with-depth-in-a-fluid/) | Capitolo pubblico in inglese: confrontare la derivazione della legge con l'equilibrio della colonna. |
| 73, u2t3 | [College Physics 11.6: pressioni e manometri](https://pressbooks.bccampus.ca/collegephysics/chapter/gauge-pressure-absolute-pressure-and-pressure-measurement/) | Capitolo pubblico in inglese: distinguere pressione relativa, assoluta e riferimento atmosferico. |
| 74, u2t4 | [College Physics 11.5: principio di Pascal](https://pressbooks.bccampus.ca/collegephysics/chapter/pascals-principle/) | Capitolo pubblico in inglese: confrontare il rapporto fra forze e aree dei pistoni idraulici. |

## Coordinamento della copertina e soglia di consegna

La #405 / AND-219 ha head `25965bf8da689883f7a1a4ac28bbf629ae65b52a`: il suo PDF integrale incorpora la copertina illustrata approvata. Il suo SHA-256 è `a22be7e263fd68876513b7741323f7a20e56ceb65f77f39bcb2b20dde424da41`. La compilazione di questo dossier parte dalla sorgente tipografica archiviata e conserva quella copertina: non sostituisce il PDF della #405. L'estratto di tre pagine non contiene la copertina e può essere integrato indipendentemente.

Per rendere definitiva l'intera edizione, il responsabile del libro deve applicare il delta delle fonti alla sorgente di riferimento, mantenere la copertina approvata, ricompilare i derivati interessati e verificarne l'identità. Questa PR non dichiara tale integrazione già avvenuta, non certifica l'intero manuale e non autorizza la pubblicazione del volume completo.

`delivery.json` elenca i byte consegnati. Le date nelle ricevute sono quelle delle osservazioni originali; i percorsi assoluti descrivono l'ambiente di esecuzione e non sono requisiti per ricostruire i TEX dalle copie qui incluse.

