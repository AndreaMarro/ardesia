# Dispense di rilascio e rigenerazione Linux

## Che cosa riceve lo studente

Sulla candidata `6aebfec3f607015420bbe0d4a70a41d4a44aa9ae`, tutti i 13 fascicoli scaricati tramite l’app in HTTPS coincidono byte per byte con l’edizione di Git. La dispensa C6 autorizzata ha SHA-256 `0abb08b41e1669cd4e7fb8a4a94b9b53e0164ca6b453f36ba03344f8d49afaed`. Un ospite che richiede la dispensa C2 riceve 403, così come il lettore sintetico che richiede il banco autore. La revoca e l’edizione modificata sono state provate in HTTP locale sullo stesso codice. Per un’edizione aggiornata il download restituisce 409 fino alla disponibilità del fascicolo corrispondente. [Tredici richieste](fascicoli.json) · [Regressioni](regressioni.json) · [Diff #373](https://github.com/AndreaMarro/ardesia/pull/373/files)

Il download usa i controlli del Core e lo stamp dell’edizione pubblicata. Quando lo stamp coincide, consegna il PDF confezionato con il rilascio anche se una vecchia generazione con lo stesso fingerprint era già nella cache. Gli altri download continuano a usare l’edizione durevole corrente. La cache temporanea può ancora riscaldarsi durante la ricerca del Core. Nessun blob è stato sovrascritto per correggere il file.

## Come stampa un’edizione aggiornata

Il Chromium ospitato estrae i font in una directory diversa da quella indicata nella configurazione predefinita dell’archivio. Una fixture di preview ha caricato lo stesso Chromium fissato (153.0.0) e il seed C6, in una directory SQLite temporanea senza credenziali durevoli. La prima riproduzione ha restituito tre pagine e zero caratteri. Con Fontconfig il testo è riapparso, ma il segno meno in apice delle pagine 2, 4, 7 e 8 era un quadrato barrato. Il file conteneva già otto pagine e dodici titoli. [Prima verifica e ritagli](primo/README.md)

Con DejaVu Sans completo, distribuito con la licenza del progetto, tutte e quattro le potenze riportano il segno corretto. La verifica indipendente ha controllato le formule adiacenti, il diagramma della pompa, il grafico energia–tempo e le sei destinazioni dell’indice. Il file generato conta 8 pagine A4 e 15.944 caratteri con spazi normalizzati. Il confezionato ne conta 15.923, con una diversa composizione tipografica. [Verifica finale e ritagli](finale/README.md) · [Fontconfig](https://fontconfig.pages.freedesktop.org/fontconfig/fontconfig-user.html) · [Origine del font](https://github.com/dejavu-fonts/dejavu-fonts/releases/tag/version_2_37)

La [fixture riproducibile](fixture-stampa.py) si usa come unico `api/index.py` in una copia temporanea del pacchetto della candidata, con i file Fontconfig e DejaVu della candidata. Il runner accetta due prove POST fisse su un deployment privato con `VERCEL_ENV=preview` e database configurato con valori inerti. Il processo di stampa usa esclusivamente il seed. La route `/api/before` seleziona l’ambiente originario e `/api/after` la configurazione aggiornata. Per confrontare i file usare `pdftotext -layout`, `pdffonts`, `pdfinfo -dests` e i ritagli visivi delle pagine. Questa fixture si distribuisce separatamente dall’app. [Ricevuta Vercel](rigenerazione-serverless.json) · [Prima iterazione](primo-rigenerazione-serverless.json)

## Preview del prodotto

Il deployment della candidata è `dpl_7ySKb59PYA6dufqTrbVaiVFpSgNY`. Il manifest di 484 sorgenti corrisponde all’inventario di upload. I percorsi statici e il browser fissano la SHA servita. [Sorgenti Git](manifest-sorgenti.json) · [Upload Vercel](upload.json) · [190 route statiche](statici.json) · [Chromium](darwin-chromium-1440-banco.json) · [Firefox](darwin-firefox-820-tavola.json) · [WebKit](darwin-webkit-320-tavola.json)

Il ritorno C6, il passaggio 2, l’ordine fittizio annullato e le edizioni C2 sono stati ripercorsi su questa preview. La demo pubblica verificata in precedenza espone ancora la versione originaria e il fascicolo C6 senza testo. [Run C6](c6-ordinary.json) · [Passaggio C6](c6-worked.json) · [Ordine e accesso](ordine.json) · [Catalogo C2](edizioni.json) · [Differenza sul dominio pubblico](../dispensa-c6-destinazioni.json)

La navigazione Indietro da un altro documento HTTPS ha riaperto la stessa risposta e il secondo passaggio su tre motori. In questi browser nessuna transizione ha generato un evento reale `pageshow.persisted`. Il percorso di ripresa dalla cache resta documentato dal controllo sintetico del gestore. [Chromium](cronologia-chromium.json) · [Firefox](cronologia-firefox.json) · [WebKit](cronologia-webkit.json)
