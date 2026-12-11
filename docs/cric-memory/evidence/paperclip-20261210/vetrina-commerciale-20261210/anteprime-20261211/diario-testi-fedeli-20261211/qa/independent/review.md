# Review indipendente del solo delta testuale

Registrata **2026-12-11T19:59:53.444638+01:00**, Europe/Rome. Revisore `independent_verification`, distinto dall’autore del wrapper.

**GO per la candidata locale esaminata, senza blocker.** Nessuna attestazione di commit, CI o pubblicazione della nuova candidata. Git base osservata del worktree: `77a5ac5733dba740c3cf80046810bb45873856b5`.

Identità: manifest **`42bad5a52a68a6c0f4762c8eab98a345710c2a8b668e01b5ab1feca34bc702f2`**, 34 file / 1.184.984 byte, 32 file della #434 immutati. Cambiano soltanto `index.html` (SHA-256 `1dbe01e3fbb8fc7b64f48fd8b8ac4f1fd6b5c75d8da32780b6044be41008f27d`) e `assets/quaderno-esempio.js` (`a8d9ab41e427211343e46f97be9f6c9e6627a9216fc6abfa91296614afd449c4`).

## Verità del testo e immutabilità della logica

Confermo il rilievo originario: C2 conserva il 6 dicembre 2026 alle 15 UTC e il 9 dicembre alle 09 UTC, intervallo **66 ore**. Gli eventi sintetici riusano lo stesso record e non identificano esercizi distinti per famiglia. Il testo precedente attribuiva quindi più di quanto la fixture dimostrasse; la review iniziale non aveva individuato questa incoerenza.

Le cinque sostituzioni correnti rimuovono l’etichetta «Riuscito a distanza», la durata già compiuta «almeno tre giorni» e i riferimenti a famiglie/casi distinti. Il giorno 9 mostra «Risposta registrata» / «Risposta registrata il 9 dicembre.»; il giorno 6 mostra una risposta corretta registrata nella giornata, senza aiuti registrati. Fallback e riepilogo raccontano risposte successive. L’invito prospettico a provare un caso dopo tre giorni rimane un’istruzione, non un risultato attestato dall’evento del 9 dicembre.

Ho invertito indipendentemente le cinque sostituzioni sui byte del build, usando conteggio esatto delle occorrenze: **si ricostruiscono tutti e 34 gli hash della #434**, manifest base `a93c880a1f30252d23245ef6ecce91040386a01a8c97d6e05508256e0903eef6`. Non cambiano fixture, timestamp, classificazioni interne, logica, struttura DOM, CSS, font o adattatore. Il renderer dell’app e la release storica non vengono modificati. Non sono introdotti overlay o observer.

## Verifiche indipendenti eseguite

Dalla nuova release, sul build fuori Git `/workspace/scratch/9b9e7a9605c3/verification/diario-testi-fedeli/build`:

```sh
python3 -B verify.py /workspace/scratch/9b9e7a9605c3/verification/diario-testi-fedeli/build
python3 -B counterproof.py /workspace/scratch/9b9e7a9605c3/verification/diario-testi-fedeli/build
```

Entrambi exit 0. **Dodici controprove originali con hash ricalcolati e due controprove symlink: tutte 14 respinte** con i controlli previsti. Il gate ispeziona il percorso reale prima di resolve/copy, poi ripristina i testi, richiama i controlli sostanziali della base e richiede infine l’identità di tutti gli hash base. Passare un manifest ricalcolato non autorizza modifiche ulteriori. I symlink di file e della root vengono respinti prima che la copia possa nasconderli. Nessun bypass o controllo della base rimosso; gli alias dei moduli Python sono ripristinati all’uscita.

## Prova mirata attribuita e screenshot visti

Ho letto `qa/browser/report.json`: soltanto Chromium con JavaScript a 320 px sui giorni 6/9 e Chromium senza JavaScript a 390 px sul fallback, entrambi PASS con zero errori di pagina/HTTP, egress e overflow registrati. Il conteggio di cinque option comprende «Tutti gli argomenti» più quattro argomenti. La precedente matrice di sei profili non viene riattribuita alla candidata.

Ho visualizzato personalmente le tre catture locali corrette del solo `.jb-book`: testi del 6 e del 9, etichetta lunga e fallback leggibili; nessun taglio evidente nelle immagini viste. `capture-correction.json` documenta che il nuovo ritaglio corregge solo l’inquadratura, senza ripetere altre funzionalità.

| Immagine vista | SHA-256 |
|---|---|
| `js320-day6.png` | `226004cd7880449dba75aca7d50fd78d76b9a0b15808b3d24555bc0af5d149ec` |
| `js320-day9.png` | `95cb84a871513c217c6aac4c1067ae9470a770dcccfb2ce38179555b9640c774` |
| `nojs390-fallback.png` | `4a35a0d02c84489773ad6ec47797f22a4071d836f21e025516c659e30f5c8e12` |

## Pin delle fonti e limiti

| Fonte | SHA-256 |
|---|---|
| `build.py` | `3f2292fb7815f6ae91499076695e4fc4bbc2ae4043c6974be7ae6547d27a0a56` |
| `verify.py` | `dd04a3cc60fa121e7e336f32ff0e145c48077e47cd10e178e4ec35ef4e649eb8` |
| `counterproof.py` | `9b00e35b2f7fb6c0e6781730e623f6be194208eb175171a1b44de52ae3b025db` |
| `manifest.json` | `42bad5a52a68a6c0f4762c8eab98a345710c2a8b668e01b5ab1feca34bc702f2` |
| `qa/text-delta-report.json` | `f9761c10f9545e04168ff68ed678727a7655508d1a1a6898c6463f2a5f9d8675` |
| `qa/browser/report.json` | `6c69bf0406d37ac5c77e539a88bbb44064a2ac86f6f7c920a4be9952daf45c61` |
| `qa/browser/capture-correction.json` | `c183bf1570e7c3c17660faf43f5580b8b09a77bd0f2ecc6b3cf87e190640c131` |

Questa review chiude il rilievo narrativo pubblico sul sample fissato. Non è verifica del classificatore sui dati reali, nuova accettazione scientifica generale, prova di apprendimento, certificazione WCAG/dispositivi fisici o QA hosted. Nessun Browser, rete, DB, app, storico o workflow toccato dal revisore. Non ho ripetuto i sei profili o il corpus. Unico file scritto: `qa/independent/review.md`.
