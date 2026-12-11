# Rilascio #413 — lettura ingrandita dell’anteprima

Registrato: 2026-12-11T03:04:10.144064+01:00. Questa cartella raccoglie una sola copia compatta delle ricevute finali. I 27 asset pubblici non sono duplicati qui.

## Fonte e risultato

La [PR #413](https://github.com/AndreaMarro/ardesia/pull/413) è integrata nel commit `317d8df88b241ba1c406bfbc69b5c82cd4a74fe3`. Il collegamento «Ingrandisci pagina 72/73/74 (PDF)» apre l’estratto di tre pagine con `#page=1/2/3`. Il focus segue la pagina quando si usano le frecce. Le descrizioni, la nota sul numero nel PDF e il contorno di focus restano separati anche a 320 pixel.

Il [dossier originale alla SHA integrata](https://github.com/AndreaMarro/ardesia/tree/317d8df88b241ba1c406bfbc69b5c82cd4a74fe3/docs/cric-memory/evidence/paperclip-20261210/vetrina-commerciale-20261210/anteprime-20261211/ingrandimento-20261211) contiene i tre file modificati, il builder, il protocollo eseguibile, le cinque immagini locali e le revisioni di implementatore, content_audit e coordinatore. Conserva anche l’attribuzione esatta a Dot e la controprova iniziale del focus. Le immagini nominate nel rapporto locale qui copiato si risolvono in quel dossier; non ne viene creata una seconda copia. In questa cartella è presente soltanto la cattura effettiva del sito pubblico a 390 pixel.

## Prove distinte

- [release-receipt.json](release-receipt.json): SHA di sorgente, head verificata, merge, deployment, orari e limiti.
- [public-release-checkpoint.json](public-release-checkpoint.json): il precedente checkpoint datato, quando il sito era già verificato e la CI successiva al merge era ancora in corso. È conservato come storia, non come stato finale.
- [manifest.json](manifest.json): i 27 hash SHA-256 della distribuzione pubblica. Tre file testuali cambiano; PDF, immagini, copertina e altri 24 file sono identici alla #410.
- [premerge-checks.json](premerge-checks.json): dieci check SUCCESS sulla head esatta; CodeRabbit SKIPPED, nessun thread aperto. Le revisioni tecniche sono distinte da una formale approvazione umana.
- [postmerge-ci.json](postmerge-ci.json): esito dei due workflow automatici sul commit integrato. La prova non è ricavata dai soli check della PR.
- [browser/report.json](browser/report.json): otto controlli locali mirati con Chromium nuovo, senza account; 320/390/1440 pixel, reflow equivalente al 200%, no-JS e reduced motion.
- [hosted-http.json](hosted-http.json): 27 risposte con hash esatto su HTTPS anonimo e otto percorsi esclusi con HTTP 404; certificati TLS verificati.
- [hosted/report.json](hosted/report.json): tre controlli browser sull’origine pubblica, inclusa l’attivazione nativa del PDF con Invio.
- [hosted/visual-review.json](hosted/visual-review.json) e [cattura a 390 pixel](hosted/reader-390-page-73.png): osservazione visiva separata dal rapporto automatico.
- [deployment-inventory.json](deployment-inventory.json): inventario Vercel completo di 27 file, nessun extra o elemento mancante, confronto degli identificatori con gli SHA-1 dei byte.
- [rollback-baseline.json](rollback-baseline.json): deployment precedente e protezioni osservate prima della pubblicazione; SSO globale invariato.
- [git-object-receipt.json](git-object-receipt.json): confronto fra manifest/overlay recuperati da GitHub e i byte collaudati.

## Riproduzione e limiti

Il builder e il runner sono nel dossier originale, senza dipendenze aggiunte da questo incremento. `build.py` rifiuta una destinazione esistente, ricostruisce la precedente pubblicazione e controlla i 27 hash. `verify_zoom_browser.mjs SITE MANIFEST OUTPUT local` avvia un server effimero su 127.0.0.1 e un browser nuovo, blocca le richieste esterne e chiude entrambi al termine. La modalità `hosted` verifica l’origine pubblica; va usata soltanto quando serve controllare gli stessi byte pubblicati. Il percorso di un’installazione Playwright già disponibile va fornito con `PLAYWRIGHT_MODULE`.

Il parametro PDF `#page=` dipende dal lettore: il collaudo non certifica l’apertura sul foglio richiesto in ogni browser mobile. La nota nel lettore indica anche pagina 1/2/3 dell’estratto. Il caso 200% emula l’area di reflow con viewport CSS 720×500 e scala 2; non è lo zoom nativo del sistema operativo. Le prove non certificano WCAG, tutti i browser, l’intero manuale o il corpus di esercizi.

La memoria canonica e l’eventuale collegamento di questi file ai record restano in carico al coordinatore. Questa consegna modifica esclusivamente la nuova sottocartella `release-413/`.
