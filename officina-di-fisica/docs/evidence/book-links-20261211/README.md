# Collegamenti descritti nel libro — dossier delle prove pubbliche

Data: 11 dicembre 2026, Europe/Rome. Owner operativo: `content_audit`; coordinamento e integrazione: Astra. Base di prodotto: `b9e34a00a3c29579478288dffd38ece37608d207`.

## Risultato e contenuto effettivo

La candidata aggiunge una legenda alla pagina 2 del manuale e descrive che cosa aprono tre fonti pubbliche in inglese nelle pagine 72–74. Le stesse tre modifiche sono riportate nell'edizione autonoma C2, pagine 5–7, come richiede la ricetta originale. Destinazioni web, identificatori delle pagine, contenuto fisico ed esercizi restano identici alla sorgente.

**Il tree corrente contiene soltanto la patch circoscritta, la ricetta, gli script, hash e ricevute datate e sette render delle pagine cambiate. Non contiene PDF integrali né copie duplicate dei quattro TEX integrali.** Le copie complete di lavoro e i PDF compilati sono conservati localmente; i loro hash restano verificabili nelle ricevute. `delivery.json` elenca i file effettivamente presenti nella consegna.

Il repository è pubblico. Il precedente commit `0e861bc7ab391e20e94c1dbd97ddda004f57673f` aveva incluso anche i documenti completi. La riduzione del tree corrente non riscrive la storia e non promette cancellazione o riservatezza retroattiva. Il gate di accesso dell'app è un confine distinto dalla disponibilità dei byte nella storia Git.

## Provenienza e ricostruzione con originali forniti esplicitamente

Le sorgenti originali osservate provengono dal commit `45a781a20b51fde3dad9990b24815975cbe2ce18`, archivio `docs/cric-memory/evidence/biblioteca-manuale-20261210/manuale/`: `Fisica_per_Medicina_Semestre_Filtro_2026-27.tex` e `sorgenti/C2.tex`. La ricetta originale, breve e senza il corpo del manuale, resta in `originals/LEGGIMI.md`.

| Artefatto osservato | Presenza nella consegna corrente | SHA-256 |
| --- | --- | --- |
| Manuale originale TEX | Originale da fornire localmente | `4c072edcea72e466d35c01c44dfb6b3aa8cb389d99cda39f9bc1ff4b9218f1e8` |
| C2 originale TEX | Originale da fornire localmente | `b0ca526b295bd45838e650919121959ed4d4162a1adcc61afdeaccaa328dc26c` |
| Manuale candidato TEX | Prodotto localmente dalla ricetta | `915ee1c6c695b2c9d0e698e3b97eebae6915c8880bffd7fea68b3daf3e88db27` |
| C2 candidato TEX | Prodotto localmente dalla ricetta | `2c1a7b7d0b35f40a10aa758abe26f78ee265806dca052ca2254a953b2bc36f5e` |
| Manuale candidato PDF, 233 pagine | Copia completa locale; esclusa dal tree | `daaaf53051429530eb7849e30d63f98748efb21478922c43fc60e2a0b4b063fe` |
| C2 candidato PDF, 34 pagine | Copia completa locale; esclusa dal tree | `8320cf79b09e09652974c8e1c62791de9fbb3395c072ff492ea30664d45b4ea9` |
| Patch decodificata | Inclusa in `manuale-link-descritti.patch.base64` | `b64de2e355141091b8c4c6f885cd136bd2c3d795a848d248134da0f44e1f0d82` |

Dalla radice del dossier, con una cartella di uscita nuova e i due originali locali:

```sh
python3 scripts/reproduce.py /tmp/cric-book-link-source-check \
  --manual-source /percorso/locale/manuale-originale.tex \
  --c2-source /percorso/locale/C2-originale.tex
```

Gli script richiedono entrambi gli originali e ne controllano gli hash: non presuppongono file integrali rimossi dal dossier e non li scaricano. La ricostruzione produce i due TEX candidati e la patch, confronta i loro SHA-256 con quelli osservati e confronta i byte della patch con il delta incluso. La codifica base64 preserva gli spazi di contesto della patch senza esenzioni al controllo whitespace. Una nuova ricevuta viene salvata nella cartella di uscita; le prove precedenti restano immutate e le fonti web non vengono visitate nuovamente.

La modalità facoltativa `--compile` esegue pdfLaTeX due volte su ciascuna candidata in cartelle isolate. Richiede i file TeX Live già installati nei percorsi Linux descritti nei due script; non installa pacchetti e non scrive nella configurazione di sistema. Una toolchain diversa può produrre metadati differenti: la compilazione da sola non sostituisce la verifica delle pagine e dei collegamenti.

## Verifiche svolte

L'osservazione originale comprende quattro compilazioni: manuale e C2, prima e dopo la modifica, tutte con due passaggi pdfLaTeX. Mancava il formato locale: è stato generato da TeX Live già installato, con configurazione isolata. La tipografia non è stata modificata per adattarla al compilatore. L'errore iniziale con Tectonic resta in `evidence/initial-build-limitation.json`; `final-build-review-receipt.json` registra il successivo ripristino riuscito.

- Il confronto fra PDF compilati con lo stesso motore individua differenze testuali soltanto alle pagine 2, 72, 73 e 74 del manuale e 5, 6 e 7 di C2; i conteggi restano 233 e 34 pagine. Struttura logica dei collegamenti e indice restano uguali.
- I registri non mostrano righe fuori margine, glifi mancanti o riquadri insufficienti. Rimane il medesimo avviso su epstopdf con shell escape disabilitato.
- Una revisione visiva indipendente di `landing_implementation` ha aperto tutte e sette le immagini: nessun taglio, sovrapposizione o testo fuori margine riscontrato. La pagina 73, corrispondente a C2 pagina 6, è la più densa ma la descrizione resta separata dai rimandi.
- La ricostruzione con i due originali forniti esplicitamente è stata eseguita dopo la riduzione del dossier: entrambi i TEX mantengono gli hash osservati e la patch è identica byte per byte.
- L'inventario rileva 266 richiami web e 148 URL distinti. Sono state lette e valutate soltanto le tre destinazioni descritte qui: gli altri 145 URL non sono dichiarati verificati. Non è stato eseguito un collaudo dei clic in un lettore PDF.

Le date nelle ricevute sono quelle delle osservazioni. I percorsi assoluti descrivono gli ambienti di esecuzione; eventuali elenchi di file in ricevute precedenti documentano quello stadio e non sono collegamenti a file presenti nel tree corrente. La riduzione pubblica e le copie locali conservate sono registrate in `evidence/reduced-public-scope.json`.

## Le tre fonti e la prova pubblica

| Pagina | Cosa apre | Uso didattico e accesso |
| --- | --- | --- |
| 72, u2t2 | [College Physics 11.4: pressione e profondità](https://pressbooks.bccampus.ca/collegephysics/chapter/variation-of-pressure-with-depth-in-a-fluid/) | Capitolo pubblico in inglese: confrontare la derivazione della legge con l'equilibrio della colonna. |
| 73, u2t3 | [College Physics 11.6: pressioni e manometri](https://pressbooks.bccampus.ca/collegephysics/chapter/gauge-pressure-absolute-pressure-and-pressure-measurement/) | Capitolo pubblico in inglese: distinguere pressione relativa, assoluta e riferimento atmosferico. |
| 74, u2t4 | [College Physics 11.5: principio di Pascal](https://pressbooks.bccampus.ca/collegephysics/chapter/pascals-principle/) | Capitolo pubblico in inglese: confrontare il rapporto fra forze e aree dei pistoni idraulici. |

L'estratto pubblico della landing, consegnato separatamente nella #410, ha SHA-256 `b14b5c8d264206a90342dc997aefc40776f870532ea057e3928e0efc260a28a9`: tre pagine, testo e pixel identici alle pagine 72–74 della candidata; sei collegamenti interni rimappati e tre URL pubblici; rimossi 27 rimandi verso pagine escluse, nessun file incorporato. La controverifica strutturale indipendente è in `evidence/independent-excerpt-check.json`. Script, PDF dell'estratto e consegna web appartengono alla PR della landing.

## Coordinamento della copertina e soglia di consegna

La #405 / AND-219 ha head osservata `25965bf8da689883f7a1a4ac28bbf629ae65b52a`: il suo PDF integrale incorpora la copertina illustrata approvata, con SHA-256 `a22be7e263fd68876513b7741323f7a20e56ceb65f77f39bcb2b20dde424da41`. La compilazione di questo dossier parte dalla sorgente tipografica archiviata e conserva quella copertina. Non sostituisce il PDF della #405 e non cambia i percorsi serviti dall'app.

Per rendere definitiva l'intera edizione, il responsabile del libro deve applicare il delta delle fonti alla sorgente di riferimento, mantenere la copertina approvata, ricompilare i derivati interessati e verificarne l'identità. Questa PR non dichiara tale integrazione già avvenuta, non certifica l'intero manuale e non autorizza la pubblicazione del volume completo.
