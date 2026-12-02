# Riuso mirato — penna/PDF Next e formule Studio

**2 dicembre 2026 · sola lettura · esperimento NOT_RUN.** Punto di partenza: [RECOVERY-MAP del canone][recovery] `3c31fe930efe7ab6cc62a15d8894df9735bdc234`. Donor già individuati: Next `26e414777970d1eaddedc7069b78d4a9f6f738f2`; Studio `839e009b5fd8a52f9b89afe6eaad814bbaa677ec`. I permalink Studio richiedono accesso al repository privato. [sources.json](sources.json) conserva commit, blob SHA, lock/integrity, fonti upstream e limiti; nessun sorgente privato è ricopiato qui.

## Riscontro operativo

| Candidato | Verificato nei file | Condizione del riuso |
| --- | --- | --- |
| Penna Next | [board-geometry.ts][geometry] importa soltanto un tipo dei contratti e dichiara geometria originale a capsule; nessun import di una libreria di tratto. [Board.tsx][board] aggiunge UI, contratti, callback di recupero e stato. | La geometria è isolabile; il consumer completo porta dipendenze ulteriori. Preact 11.2.0 è fissato dal lock e MIT nei notices. Non si trasferiscono automaticamente persistenza, interazione fisica o latenza Pencil. |
| PDF Next | [pdf-engine.ts][pdf] usa PDF.js legacy 6.5.438, worker emesso dalla build e input in byte. XFA disabilitato; richiesta password distrugge il task. [build.mjs][build] copia interamente CMap, font standard e WASM sotto `/pdf-runtime/`; [render.ts][render] carica il decoder su richiesta e gestisce coda, annullamento, timeout e cleanup. | Stessa versione per engine/worker/supporti e percorsi same-origin funzionanti. Il solo helper non include gli asset, il blob originale o il sistema offline. Non promettere PDF con password. Nessuna distribuzione ricostruita o eseguita in questa lettura. |
| Formule Studio | [MathComposer.tsx][composer] importa MathLive e restituisce LaTeX; [latexToImage.ts][svg] invoca MathJax e serializza SVG con `fontCache:none`. Il lock fissa MathLive 0.110.0 e mathjax-full 3.2.1. | I font sono però caricati da `https://unpkg.com/mathlive/fonts`, senza versione; il renderer da `mathjax@3/es5/tex-svg.js` su jsDelivr. Quest’ultimo non usa il mathjax-full del lock: **il lock non identifica i byte dei due CDN**. |

L’offline PDF di Next ha una parte concreta: [build-offline-shell.mjs][offlinebuild] include gli asset di build e l’intero `/pdf-runtime`; il [worker][offline] precarica la lista, ne verifica gli hash e serve soltanto GET same-origin ammessi. Dipende da installazione completa della shell, cache disponibile e disponibilità del materiale originale. Importare il decoder non trasferisce tale comportamento a CRIC; qui non è stata provata né la prima apertura senza rete né la riapertura di materiali.

In Studio, dalla lettura del loader, un errore dello script lascia `_ready` come promessa rifiutata, senza reset o timeout; anche il rifiuto della promessa di startup non viene inoltrato esplicitamente. [Room.tsx][room] mostra l’errore di inserimento ma lo intercetta senza rilanciarlo: il compositore può quindi chiudersi dopo un inserimento fallito. Sono rilievi sul codice, non nuovi esiti browser. Un SVG già generato e il caricamento iniziale del renderer sono due condizioni differenti.

## Provenienza e licenze effettivamente leggibili

- **Codice di Andrea.** Il [package Next][nextpkg] dichiara `UNLICENSED`; nel tree completo di Studio non è presente un file LICENSE/NOTICE/COPYING e il suo [package][studiopkg] non dichiara una licenza. Questi dati non annullano l’autorizzazione di Andrea al riuso del proprio codice. Non deduco da essi un blocco; i componenti terzi e i materiali importati conservano condizioni proprie.
- **Next e PDF.** Letti [lock][nextlock], [registro][registry], [notices distribuiti][notices], LICENSE PDF.js e LICENSE_CORE_JS. La copia LICENSE PDF.js è byte-identica all’[upstream Mozilla][pdflicense] indicato dai notices. PDF.js dichiara Apache-2.0; core-js 3.51.0 e Preact dichiarano MIT. Sono leggibili anche gli avvisi upstream dei supporti: Adobe CMap, Foxit/PDFium, JBIG2, OpenJPEG, QCMS e QuickJS. Il file [LICENSE_LIBERATION][liberation] contiene GPLv2 con eccezione esplicita per l’incorporamento del font nei documenti e ulteriori condizioni: **non descrivere l’intero insieme di asset come “tutto Apache”**. Conservare file di licenza, attribuzioni e avvisi pertinenti, senza dedurre incompatibilità dal solo nome di una licenza. La copia nelle directory di build è presente nel codice; la sua distribuzione effettiva non è stata rieseguita.
- **Studio e formule.** Il [lock Studio][studiolock] dichiara MathLive MIT e mathjax-full Apache-2.0; letti i testi ufficiali [MathLive 0.110.0][mllicense] e [MathJax 3.2.1][mjlicense]. Il [build MathLive][mlbuild] copia i font e LICENSE.txt. Il tree upstream completo non contiene un ulteriore LICENSE/NOTICE per i font; i loro nomi KaTeX, da soli, non dimostrano un’altra licenza né identità con i font CRIC. Non sono stati recuperati i byte effettivamente serviti dagli URL CDN mobili: versione, impronta e corrispondenza degli asset restano da fissare nell’eventuale adattamento.

Questa è una ricognizione di dichiarazioni e sorgenti, non una certificazione legale o un audit completo del pacchetto da distribuire.

## Un solo esperimento minimo proposto

**P1 isolato: MathLive → LaTeX → KaTeX già presente in CRIC.** [index.html][index] carica JavaScript/CSS KaTeX locali; [typeset()][ui] usa `trust:false`. Il [controllo editor][editor] è client e restituisce stringa vuota anche quando KaTeX manca: non è un’autorità scientifica/editoriale né una verifica sempre attiva.

Su una formula sintetica di Poiseuille e nel contesto tutor autorizzato, fissare MathLive/font locali e relativo manifest di provenienza; bloccare le richieste esterne **prima del primo utilizzo**. Accettazione: composizione e glifi corretti, LaTeX restituito identico, visualizzazione tramite il renderer CRIC esistente, nessuna dipendenza obbligatoria da CDN. Con font, renderer o callback indisponibili, conservare il LaTeX e mostrare l’indisponibilità, evitando di interpretare l’assenza del controllo come successo. Conservare uniche autorità di contenuti, edizioni, accessi e stato.

L’esportazione SVG MathJax va valutata separatamente soltanto se richiesta dal consumer della lavagna. Questa prova non dimostrerebbe offline completo, compatibilità di tutto LaTeX, prestazioni penna/PDF o correttezza scientifica. **Nessun porting, test, installazione, chiamata provider, modifica repository o pubblicazione eseguiti. Nessuna nuova dipendenza del lancio proposta.**

[recovery]: https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/docs/RECOVERY-MAP-20261202.md
[geometry]: https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/apps/web/src/components/board-geometry.ts
[board]: https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/apps/web/src/components/Board.tsx
[pdf]: https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/apps/web/src/materials/pdf-engine.ts
[build]: https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/tools/build.mjs
[render]: https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/apps/web/src/materials/render.ts
[composer]: https://github.com/AndreaMarro/ardesia-studio/blob/839e009b5fd8a52f9b89afe6eaad814bbaa677ec/src/MathComposer.tsx
[svg]: https://github.com/AndreaMarro/ardesia-studio/blob/839e009b5fd8a52f9b89afe6eaad814bbaa677ec/src/latexToImage.ts
[room]: https://github.com/AndreaMarro/ardesia-studio/blob/839e009b5fd8a52f9b89afe6eaad814bbaa677ec/src/Room.tsx
[offlinebuild]: https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/tools/build-offline-shell.mjs
[offline]: https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/apps/web/offline-worker.js
[nextpkg]: https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/package.json
[studiopkg]: https://github.com/AndreaMarro/ardesia-studio/blob/839e009b5fd8a52f9b89afe6eaad814bbaa677ec/package.json
[nextlock]: https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/package-lock.json
[registry]: https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/docs/sources/dependency-licenses.json
[notices]: https://github.com/AndreaMarro/ardesia-next/blob/26e414777970d1eaddedc7069b78d4a9f6f738f2/apps/web/public/THIRD_PARTY_NOTICES.txt
[pdflicense]: https://github.com/mozilla/pdf.js/blob/0a4153349dc473ba950fc17941c5ca7eda43c1de/LICENSE
[liberation]: https://github.com/mozilla/pdf.js/blob/0a4153349dc473ba950fc17941c5ca7eda43c1de/external/standard_fonts/LICENSE_LIBERATION
[studiolock]: https://github.com/AndreaMarro/ardesia-studio/blob/839e009b5fd8a52f9b89afe6eaad814bbaa677ec/package-lock.json
[mllicense]: https://github.com/arnog/mathlive/blob/b0a4b033997d897970e40da9ad9a0ad90358a198/LICENSE.txt
[mjlicense]: https://github.com/mathjax/MathJax-src/blob/9f588aaf7ed8e7f38bfb636157bf29a94ee4804d/LICENSE
[mlbuild]: https://github.com/arnog/mathlive/blob/b0a4b033997d897970e40da9ad9a0ad90358a198/scripts/build.sh
[index]: https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/index.html
[ui]: https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/ui.js
[editor]: https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/static/js/editor.js
