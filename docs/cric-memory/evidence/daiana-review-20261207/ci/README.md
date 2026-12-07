# CI candidata, integrazione della memoria e seguito post-merge

[Checkpoint corrente](../checkpoint.json) · [Manifest delle copie](manifest.json) · [RUNLOG](../../../../ops/ARDESIA-RUNLOG.md#sessione-20261207-daiana-ci-postmerge)

## Tre riscontri distinti

| Ambito | Identità e prova | Stato osservato |
| --- | --- | --- |
| Candidata di revisione | `76072e798031e168569f8437b6faaf5e963382e5`; [ricevuta terminale](../hosted/ci-status.json), osservata il 7 dicembre alle 12:10:08 UTC | **29 nomi di check distinti, 30 esecuzioni e otto run tutti SUCCESS**; PR contract compare due volte. Il workflow corpus `47810176802` è concluso con successo. |
| Integrazione documentale | [PR #392](https://github.com/AndreaMarro/ardesia/pull/392), merge `8a2f1a478cbc63d1b065cc296386a11572749d54`; [ricevuta del merge](memory-merge-result.json) | **MERGED** alle 12:06:48 UTC. Sette contesti richiesti superati prima del merge, 11 esecuzioni riuscite e CodeRabbit advisory saltato. Tree remoto identico a quello revisionato. |
| CI di main dopo il merge | [Run 47816708115](https://github.com/AndreaMarro/ardesia/actions/runs/47816708115), [job web 146620624939](https://github.com/AndreaMarro/ardesia/actions/runs/47816708115/job/146620624939) | **FAILURE** nello step `npm run test:web`: 893 test superati, un errore non gestito. Il workflow separato della memoria `47816708025` è **SUCCESS**. Correzione locale verificata nel seguito; nessuna ripresa della CI remota ancora attestata. |

Il controllo HTTPS multipiattaforma della candidata è uno smoke della release pubblica storica `ac3084e0`, con `expectedCommit: null`; non prova la preview privata. La prova della preview rimane il [collaudo hosted in 15 gruppi](../hosted/README.md) sulla SHA esatta. La CI corpus riproduce automaticamente il checkpoint dei 4.606 ID e gli altri step indicati nella ricevuta; non equivale a revisione scientifico-editoriale di ciascun elemento o ad accettazione umana. La PR prodotto #391 resta draft, senza merge.

## Errore conservato e confronto degli antecedenti

Il [verbale del failure](postmerge-web-failure.json) e l'[estratto dei log](postmerge-web-failure-excerpt.log) conservano il test `course-exit-app.test.tsx`, caso «App cancellation preserves view, edition and raw response; accepting exits», e lo stack `ScopedInsights`, `LearningInsights.tsx:27:34`: `TypeError: Cannot read properties of undefined (reading 'map')`. Typecheck riuscito; build e collaudi successivi saltati dopo l'errore.

Sono stati confrontati soltanto tre log completi pertinenti: base `4f1493c8` (run `47593551338`), head della PR (run `47815670610`) e post-merge. I primi due non contengono l'esatto errore e riportano 128 file/893 test riusciti. Il checkout sintetico pre-merge `443245b4` e il merge finale `8a2f1a47` hanno lo stesso tree `8b3ac4c28e1389ecc0842e1467cc90139a1465d8` e gli stessi genitori. Il confronto documenta esiti diversi sullo stesso contenuto tracciato; da solo non identifica la causa né giustifica un rilancio cieco.

## Diagnosi riprodotta e correzione locale verificata

La [ricevuta del fix](course-exit-fix.json) identifica una risposta del mock non conforme: HTTP 200 con `{}` per `/study/learning-insights?editionId=first`, mentre `InsightData` richiede anche `attempts`. Work e LearningInsights si caricano in confini lazy/Suspense indipendenti; attendere soltanto il titolo Work consentiva al test di terminare prima di osservare Insights. La controprova mantiene risposta vecchia e prodotto invariato e aggiunge soltanto l’attesa degli import in `act` e di un marker dipendente dai dati: riproduce lo stesso TypeError alla stessa riga.

La [patch finale](course-exit-fix.patch) modifica soltanto `course-exit-app.test.tsx`: fixture vuota completa e tipizzata `InsightData`, risposta esplicita per l’endpoint e attesa del componente Insights reale prima del cleanup. Componenti prodotto, API, lockfile, timeout e gate restano invariati.

| Prova locale | Risultato e limite |
| --- | --- |
| [Baseline originale](course-exit-baseline.log) | Cinque test PASS. Non osservava ancora il figlio lazy in modo completo. |
| [Controprova con sole attese](course-exit-red.log), [patch RED](course-exit-red.patch) | Un test selezionato FAIL con il TypeError esatto; altri quattro esclusi dal filtro per nome. |
| [Test mirati dopo il fix](course-exit-green.log) | Tutti e cinque PASS. |
| [Typecheck web](web-typecheck.log) | PASS, uscita 0. |
| [Suite web completa](web-full.log) | 128 file/893 test PASS, zero errori non gestiti; una sola esecuzione completa dopo il fix. |

Il curatore ha ispezionato i log e ricontrollato tutti gli otto hash degli allegati e i sei hash dei sorgenti. Il controllo whitespace ha poi richiesto la sola rimozione di righe vuote terminali da quattro copie locali e di spazi finali da dieci righe del log remoto. Gli [originali esatti](original-ci-log-bytes.zip) restano conservati; la [provenienza](log-copy-provenance.json) distingue i loro hash, ancora quelli della ricevuta immutabile, dagli hash delle copie di lettura. Nessuna parola, dato, esito o gate è stato modificato. Copiati soltanto i nove file della allowlist della ricevuta. Il reviewer tecnico indipendente `vercel_continuity` non ha rilevato blocchi nella fixture tipizzata e nelle attese Work/Insights; il coordinatore ha confermato il riscontro. Il reviewer non ha duplicato le suite e questa non è accettazione umana. L’avviso jsdom sulla navigazione compare già nella baseline e rimane nei log verdi: non è stato soppresso.

**Limite remoto:** Node locale 24.22.3, dipendenze esatte del lock; CI remota 26.5.1. La patch locale e le prove non certificano la futura esecuzione remota. Leggere la PR che introduce la correzione, la sua SHA e i check; per i risultati successivi a questo checkpoint usare la [storia corrente del test su main](https://github.com/AndreaMarro/ardesia/commits/main/apps/web/src/__tests__/course-exit-app.test.tsx) e la [CI di main](https://github.com/AndreaMarro/ardesia/actions/workflows/ci.yml?query=branch%3Amain). Non generare ulteriori commit documentali per inseguire ogni cambio di stato dei check.

Il seguito usa un solo worktree isolato: ownership apps/web al collega incaricato, docs al curatore, integrazione al coordinatore. Nessuna nuova modifica Space, variazione della candidata 76072e79 o accettazione umana consegue a questa correzione.

## Verifica della memoria del seguito

La [ricevuta documentale](memory-validation.json) registra validate/build/check dei generati, 33 test memoria, controlli locali dei link e verifica di tutti gli hash. Nessuna suite web è stata duplicata dal curatore; i log del collega conservano il proprio perimetro. I collegamenti remoti non verificati restano tali, senza nuovi sweep generali di rete.

## Seguito della stessa PR #393: runner S19

La [ricevuta S19](s19-failure-16b45b67.json) e il suo [estratto diagnostico di 22 righe](s19-failure-16b45b67-log.txt) conservano il failure del run `47821206492`, job `146635882227`, sulla head iniziale `16b45b67b2100b0fc5cf8b60b3b5a69c2d5de062` della [PR #393](https://github.com/AndreaMarro/ardesia/pull/393). Il checkout testato era il merge sintetico `51b80b6d…`. Questo è uno snapshot di quella head; gli altri risultati parziali non diventano la CI della correzione successiva.

Il runner configurato `ubuntu-latest` ha fornito **Ubuntu 26.04.1** (`ubuntu-26.04`, immagine `20261129.15.1`). Erano già riusciti **49 test scientifici/HTTP**, installazione npm, verifica dei 27 avvisi dei pacchetti e build `--mode test`. Il comando successivo `npx playwright install --with-deps chromium` è terminato con uscita 1: **Playwright 1.60.0 non supporta Chromium su ubuntu26.04-x64**. I tre passaggi di browser reale, build del consumer/prodotto e percorso di revisione successivi sono stati saltati. La verifica degli avvisi dei pacchetti non certifica l’assenza di vulnerabilità; il verbale conserva anche l’output npm non fatale.

La correzione circoscritta nella stessa PR cambia soltanto `runs-on: ubuntu-latest` in **`runs-on: ubuntu-24.04`** nel workflow S19. Confronto byte per byte e revisione tecnica indipendente confermano tutti gli altri byte invariati; nessuna versione, suite, timeout o condizione di errore è stata cambiata. Il pin è **da verificare sul nuovo commit remoto**: non eredita PASS dalla head 16b né dalle prove della candidata CRIC 76072. Per l’esito corrente leggere PR #393 e i check della SHA effettiva, senza aprire un nuovo piano o aggiornare tutti gli snapshot.

I due file sono copie esatte della allowlist del collega. L’estratto dichiara già rimozione ANSI/spazi terminali e singolo LF finale; supera il gate whitespace senza ulteriori normalizzazioni o un nuovo archivio. Non rappresenta il log integrale.

**Esito terminale successivo della sola head 16b:** la [ricevuta distinta](pr393-ci-16b45b67-terminal.json) e il [breve estratto web](pr393-web-16b45b67-log.txt) attestano il job web remoto **SUCCESS** su Node 26.5.1, con 128 file/893 test, cinque test course-exit e successivi build/browser riusciti. La PR su quella head resta in failure per S19; CodeRabbit è skipped. Questo risultato non attesta la CI del pin, che richiede il nuovo commit.
