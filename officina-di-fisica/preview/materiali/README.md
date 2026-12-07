# Materiali Dots per la revisione del 7 dicembre 2026

Questa cartella raccoglie quattro risorse recuperate, con provenienza e stadi distinti in [manifest.json](manifest.json). È una biblioteca di revisione separata dalle edizioni native. Non cambia download, diritti, stamp, quiz pubblicati o progresso dello studente.

| Risorsa | Documento da aprire | Stato |
| --- | --- | --- |
| C5 · Onde, ottica e radiazioni | [Quaderno 7 dicembre, 25 pagine](c5-quaderno-20261207.pdf) | Candidata di revisione, originale recuperato senza cambi ai byte. |
| C5 · Lenti sottili | [Campione 5 dicembre, 2 pagine](c5-ottica-pilota-20261205.pdf) | Alternativa editoriale storica per confronto. |
| C2 · Continuità e unità | [Prototipo delle portate](c2-riprova-20261206.html) | Prototipo isolato, senza salvataggio nel diario. |
| C1 · Spostamento e percorso | [Spiegazione del pilota](c1-spostamento-20261205.html) | Trasposizione leggibile di una bozza originale, senza logica nuova. |

## Integrazione e accessi

La copia dei file non li distribuisce automaticamente. L'ingresso di revisione deve esporre soltanto i file previsti nell'ambiente protetto autorizzato; non aggiungerli indiscriminatamente alla build pubblica. Il PDF completo C5 rimane materiale della revisione: la sua presenza qui non concede diritti ai download nativi e non aggiorna l'edizione del corso.

Il prototipo C2 originale è conservato in `c2-riprova-originale-20261206.html`. La copia apribile separa lo stesso script in un file locale per rispettare `default-src 'self'`; non richiede CSP più permissive. Testo, dati e comportamento sono invariati. L'etichetta interna originale «riprova senza aiuti» non dimostra autonomia: la scelta del metodo è guidata. Dopo il dodicesimo caso si ricomincia dal primo. Questi limiti sono descritti nel manifest e vanno presentati come aspetti da valutare.

C1 conserva il Markdown originale. L'HTML cambia soltanto la presentazione. `c1-varianti-20261205.json` contiene gli input della famiglia, non costituisce un nuovo percorso integrato.

## PDF del 7 dicembre

SHA-256: `601f172db15334a41e02f3d97e10decd12646f139801e302498a1092255082ff`; 666.162 byte; 25 pagine. Indice e segnalibri includono Onde meccaniche e Radiazioni e ottica. Le annotazioni URI sono tre: syllabus MUR, lezione C5-L10 e banco LAB-C5. I due link applicativi puntano alla produzione storica `officina-di-fisica.vercel.app`.

La ricevuta Dots delle 364 risposte HTTP del 6 dicembre riguarda un diverso candidato C5 di 24 pagine, SHA-256 `13cf43c03da0135fff20611eb02fded203a1e0daa79921274a6a55f68dd1150c`. Non attesta distribuzione o permessi di questo file più recente. Nessuno stamp nativo è stato alterato per accettarlo.

## Verifiche di preparazione

- Byte e SHA-256 dei file originali copiati confrontati con le fonti recuperate.
- Nove file e quattro risorse nel manifest: percorsi, dipendenze e digest verificati.
- C2: script esterno sintatticamente valido; ricostruendo il tag inline si ottiene esattamente il testo originale.
- C1: generatore originario rieseguito in una directory temporanea separata, 12 istanze e 60 controprove; i cinque payload conservano le SHA della ricevuta. È riproducibilità, non revisione cieca.
- PDF: struttura/indice/URI letti e pagine 1 e 13 ispezionate visivamente; revisione scientifica completa, accessibilità assistiva e adozione editoriale restano pendenti.

Il collaudo del consumer pubblicato e della protezione dell'ambiente spetta alla candidata effettiva. Nessun commit, push o deployment è eseguito da questa preparazione.
