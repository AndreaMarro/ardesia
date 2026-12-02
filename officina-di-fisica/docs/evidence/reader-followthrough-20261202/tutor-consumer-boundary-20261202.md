# Consumer tutor — confine fra CRIC e Studio

**2 dicembre 2026 · verifica statica mirata · nessuna nuova esecuzione.**

## Correzione del prossimo passo

La frase «scegliere il punto di inserimento già esistente nella lavagna» è ambigua: **il package CRIC `officina-di-fisica` non espone il consumer di lavagna libera individuato; lo stesso monorepo contiene invece già quel consumer nell’applicazione separata `apps/studio`.** Non occorre costruire una seconda integrazione MathLive→lavagna prima di rileggere quella esistente.

Fonte corrente: tree Git del canone `AndreaMarro/ardesia@b8ec983453eb553846fbc5d5fe46679c554faf8e`, tree `8780e3540e7571e1d0b87fc2446312fab47dba9f`. I percorsi sotto si riferiscono esattamente a questa SHA, letta con `git show` e `git grep`, non al runtime storico del ramo documentale.

### Indice dei permalink

Collegamenti verificati tramite GitHub il 2 dicembre 2026; i primi sette sono fissati al canone `b8ec983`, il dossier donor allo snapshot documentale pubblicato `f7d8da4`.

- Studio: [Room.tsx](https://github.com/AndreaMarro/ardesia/blob/b8ec983453eb553846fbc5d5fe46679c554faf8e/apps/studio/src/Room.tsx), [MathComposer.tsx](https://github.com/AndreaMarro/ardesia/blob/b8ec983453eb553846fbc5d5fe46679c554faf8e/apps/studio/src/MathComposer.tsx), [latexToImage.ts](https://github.com/AndreaMarro/ardesia/blob/b8ec983453eb553846fbc5d5fe46679c554faf8e/apps/studio/src/latexToImage.ts) e [WorkspaceStore.ts](https://github.com/AndreaMarro/ardesia/blob/b8ec983453eb553846fbc5d5fe46679c554faf8e/apps/studio/src/store/WorkspaceStore.ts).
- CRIC: [editor.js](https://github.com/AndreaMarro/ardesia/blob/b8ec983453eb553846fbc5d5fe46679c554faf8e/officina-di-fisica/static/js/editor.js), [server/web.py](https://github.com/AndreaMarro/ardesia/blob/b8ec983453eb553846fbc5d5fe46679c554faf8e/officina-di-fisica/server/web.py) e [resource_cases.py](https://github.com/AndreaMarro/ardesia/blob/b8ec983453eb553846fbc5d5fe46679c554faf8e/officina-di-fisica/multidiscipline/resource_cases.py).
- Provenienza storica: [dossier Next/Studio già pubblicato](https://github.com/AndreaMarro/ardesia/blob/f7d8da4ad21161af299565cb665bf387a2802b70/officina-di-fisica/docs/evidence/launch-followthrough-20261202/reuse-provenance/README.md).

## Consumer e autorità effettivi

| Superficie | Riscontro nel codice | Stato e salvataggio |
| --- | --- | --- |
| Lavagna Studio del monorepo | `apps/studio/src/MathComposer.tsx` → callback `onInsert` → `apps/studio/src/Room.tsx::insertMath()` → `latexToImage()` → inserimento SVG nella scena Excalidraw. | `Room` usa `actualStore = store ?? workspaceStore`. `persist()` e `queueSceneWrite()` mantengono la coda della scena e chiamano `WorkspaceStore.saveScene(room, serialized)`; `JournalRecorder.recordMathInsert(latex)` registra l’inserimento. Il lifecycle coinvolge la sessione LessonOS esistente. |
| Storage Studio | `apps/studio/src/store/WorkspaceStore.ts`: driver e metodi `init()`, `saveScene()`. | Cartella File System Access o bundle `.lesson` come sorgente dichiarata; localStorage come cache/fallback, usato anche all’avvio silenzioso. La scelta del driver e i contratti della lezione non sono il DB editoriale CRIC. Questa lettura non prova export, riapertura, disponibilità remota o integrazione fra le due applicazioni. |
| Editor autore CRIC | `officina-di-fisica/static/js/editor.js::blockEditor()` modifica `type: formula` nel campo `.text`; `save()` invia record e `base` a `/api/author/save`. | `officina-di-fisica/server/web.py::route()` richiede `need_author` per `/api/author/*`. Il salvataggio della bozza è distinto da `/api/author/publish`. È un consumer editoriale già esistente, **non una lavagna live del tutor**. Non giustifica assegnare permessi autore a tutti i tutor. |
| Banchi e casi CRIC | `officina-di-fisica/static/js/banchi/banco.js`, `scena.js`, `aula.js`; `multidiscipline/static/js/risorse.js::tool()`. | I canvas sono scene dei modelli fisici e relative viste. La risorsa Poiseuille salva uno snapshot validato tramite `/api/v1/resource-cases/cases`; `multidiscipline/resource_cases.py::save_case()` usa `need_user`, ownership e idempotenza `(user, request_id)` nella tabella `resource_case_documents`. Le raccolte usano `resource_collections`. Non emerge un comando per inserire una formula arbitraria come oggetto di lavagna. |

In Studio corrente `MathComposer.insert()` attende `onInsert`, mantiene il campo quando riceve un errore e blocca gli invii pendenti; `Room.insertMath()` verifica canvas/journal, protegge l’inserimento concorrente e rilancia l’errore. Sono proprietà lette nel sorgente, non nuovi PASS browser.

## Distinzione dai donor già archiviati

Il dossier `officina-di-fisica/docs/evidence/launch-followthrough-20261202/reuse-provenance/README.md` e il suo `sources.json` identificano:

- `AndreaMarro/ardesia-next@26e414777970d1eaddedc7069b78d4a9f6f738f2`, `apps/web/src/components/Board.tsx`: altro consumer, con UI, stato e callback proprie.
- Il donor privato `AndreaMarro/ardesia-studio@839e009b5fd8a52f9b89afe6eaad814bbaa677ec`, `src/MathComposer.tsx`, `src/Room.tsx`, `src/latexToImage.ts`: fonte storica della ricognizione, non versione attuale di `apps/studio` nel monorepo.

**Non trasferire al consumer corrente i rilievi storici su CDN mobili, promessa del loader non ripristinata e catch senza rilancio.** A `b8ec983`, `apps/studio/src/MathComposer.tsx` configura i font locali; `apps/studio/src/latexToImage.ts` usa MathJax locale e consente il recupero del caricamento; `Room.insertMath()` rilancia l’errore. Il consumer Studio esiste già con una propria integrazione. Lo spike MathLive→KaTeX dimostra un percorso isolato differente, non la necessità di ricreare quello Studio.

## Primo passo realistico da mettere in NEXT

> Rileggere il percorso MathComposer→Room già esistente in `apps/studio` alla SHA canonica e valutarne riuso o collegamento a CRIC. Scegliere esplicitamente se il bisogno riguarda l’authoring di blocchi formula in CRIC oppure l’uso live della lavagna Studio, esterna al package CRIC ma già presente nel monorepo. Identificare host, contratto di accettazione, autorità di salvataggio, accessi e ritorno al corso prima di progettare un adattatore. Preservare la libertà operativa del tutor, senza trasformarla in un obbligo di permessi autore e senza duplicare compositore, scena, journal o ledger.

Per il percorso live, la prima attività è quindi il confronto con le funzionalità Studio già presenti e la definizione del confine fra applicazioni. Il riuso rientra nel mandato del proprietario. In questa ricognizione non sono implementati o verificati un porting, un nuovo ponte di identità o un trasferimento automatico di contenuti. La rilettura corrente non certifica equivalenza fra gli accessi CRIC e le modalità docente/studente Studio; implementazione e verifica tecnica restano distinte dalla pubblicazione dei contenuti.

**Limiti:** sola lettura dei consumer immediati e delle provenienze già raccolte. Nessun browser, test, nuova ricerca esterna, codice applicativo o stato modificato; nessun esito scientifico, pedagogico o di pubblicazione aggiunto. Questa nota può correggere i prefissi operativi correnti conservando le ricognizioni storiche con le loro SHA e date.
