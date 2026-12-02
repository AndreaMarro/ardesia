# Review indipendente — usabilità del banco libero CRIC

**Esito:** nessun blocker residuo nel diff runtime esaminato. I due difetti concreti emersi durante la review sono corretti e hanno controprove mirate. Questo giudizio riguarda la patch locale descritta dalle impronte sotto; non attribuisce risultati CI o approvazioni editoriali a una nuova head.

- Data di chiusura della lettura: **2026-12-02 11:23:35 UTC**.
- Base integrata: `dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e`.
- Branch osservato: `fix/cric-live-bench-20261202`; HEAD ancora sulla base, patch non committata al momento della lettura.
- Writer runtime: coordinatore. Writer del nuovo test e dell'import di orchestrazione: agente dedicato. Reviewer: agente `trace_collection_continuity`, sola lettura del repository.
- L'unico file scritto dal reviewer per questa review è questo documento scratch.

## Ambito e metodo

Lettura del diff rispetto alla base e del nuovo `multidiscipline/static/js/risorse-usabilita.js`; verifica dei consumer nativi e della registrazione degli asset. Lettura del nuovo test browser e dei report prodotti dagli altri agenti. Ispezione visiva dello screenshot mobile a 320 px del secondo tentativo verde. Quell'immagine precede la sola correzione ARIA, senza successivi cambiamenti di layout.

Ho inoltre eseguito una controprova isolata sull'albero di accessibilità Chromium per il secondo finding. Non ho rieseguito la suite di usabilità, la continuità, i test scientifici o la CI; i risultati browser completi sotto sono attribuiti ai relativi report, che ho riletto e riconciliato con i file correnti.

## Finding chiusi

### R1 — Un resize confermava anticipatamente la bozza dell'istante

**Stato: RISOLTO.**

Nella prima patch, `arrange()` ricollocava il gruppo temporale anche quando conteneva il campo attivo. Il distacco dell'antenato causava un evento `change` nativo: il tutor digitava `0.15` mentre la scena era ancora a `0.1`, ridimensionava da 390 a 1280 px e il nuovo istante veniva applicato senza Tab o uscita volontaria dal campo.

Il test author ha riprodotto il difetto in `green-attempt-1/resource-usability-report.json`: 21 controlli riusciti su 22, fallimento «resize emits no premature native change», valore osservato 1 contro 0 atteso. Impronta del vecchio helper: `f679c0c29bfdd2b0d383198245fb1261f663c49c08ea7e40a13519eb4292ed6c`.

La correzione corrente, helper righe 49–70, differisce l'intero riordino quando il focus è dentro uno dei gruppi da spostare. `focusout` accoda la verifica della media corrente; `arrangedForMobile` evita riordini superflui. Non vengono soppressi eventi nativi, copiati valori o sintetizzati `change`.

La pulizia, righe 72–86, non ricolloca più gli input della vista distrutta. Rimuove listener, observer, ancore e ausili aggiunti. Il callback accodato controlla `disposed`, quindi non riordina dopo il dispose.

Nel report finale:

| Passaggio | Testo nel campo | Eventi change | Istante della scena | Focus/nodo |
|---|---|---:|---|---|
| Resize a 1280 px durante la bozza | 0.15 | 0 | 0.1 | Conservati |
| Resize a 390 px durante la bozza | 0.15 | 0 | 0.1 | Conservati |
| Tab volontario | 0.15 | 1 | 0.15 | Conferma nativa singola |

Sono inoltre superati i controlli dell'ordine DOM effettivo dopo l'uscita volontaria dai controlli, anche con Concentrazione aperta. Questo evita un falso PASS basato soltanto sul mantenimento del focus mentre il layout fosse rimasto indefinitamente vecchio.

### R2 — Istruzione di scorrimento ancora annunciata quando nascosta

**Stato: RISOLTO.**

Nella versione precedente del helper, l'istruzione era collegata permanentemente tramite `aria-describedby`, mentre `updateHint()` nascondeva il paragrafo quando la tavola entrava nel contenitore. Sul desktop senza overflow la descrizione accessibile continuava quindi a invitare a scorrere.

Una controprova isolata Chromium 158.0.8127.0 ha restituito, per una regione con la stessa relazione ARIA e paragrafo `hidden`:

```json
{
  "role": "region",
  "name": "Tavola del modello",
  "description": "Scorri la tavola per leggere tutte le etichette. Da tastiera, usa le frecce."
}
```

Questo esperimento verifica il comportamento della relazione ARIA; non viene presentato come esecuzione dell'intero consumer.

La correzione corrente è nelle righe 35–39: `updateHint()` rimuove `aria-describedby` quando nasconde l'istruzione e lo ripristina quando esiste overflow. Il test finale verifica sia l'istruzione visibile associata alla regione scorribile, sia l'assenza della relazione quando lo scorrimento orizzontale non serve.

## Invarianti verificate nella lettura

### Un solo modello e gli stessi nodi

Il helper ricolloca i nodi esistenti di viste, proiezione, tempo, letture e parametri. Le ancore conservano la posizione originale desktop. Non clona controlli e non richiama `getState()`, `stop()`, `goStep()`, reset, API o registrazione di evidenze durante un resize.

Le condizioni native dei parametri, i listener, il valore temporale e il drawer restano associati agli stessi oggetti. La modalità Concentrazione continua a spostare l'intero `.bench-work` dentro un dialogo che rimane nella stessa `.bench-room`. La verifica browser copre resize in entrambe le direzioni, identità, valori, focus, applicazione del layout differito ed Escape.

### Lifecycle completo

`resource_frontend.py:38` aggiunge il callback opzionale immediatamente dopo il marcatore nativo `disposed = true`. `risorse.js:74–84` registra il cleanup installato sul banco corrente. Il return resta il disposer nativo: anche il listener nativo `pagehide` raggiunge il cleanup.

Il cleanup è idempotente e rimuove i listener `change` della media e `focusout` della room, disconnette il ResizeObserver e rimuove ancore e ausili. Le microtask già accodate incontrano il controllo `disposed`.

### Tavola e didascalia

Il disegno nativo resta l'unica sorgente delle geometrie. Gli stili circoscritti alle risorse mantengono le dimensioni minime 430×198 più il padding nativo. Scorre il contenitore locale; la pagina continua a rifluire.

L'istruzione vive fuori da `[data-drawing]`, che il renderer sostituisce a ogni refresh. Non contiene valori scientifici duplicati né una live region che ripeta l'annuncio a ogni frame. La didascalia dell'istante raggruppa i nodi esistenti e conserva `[data-clock-unit]`, l'input e il suo listener.

### Percorso libero e percorso guidato

L'hook del contatore mantiene la distinzione dentro `draw()`: «Uso libero · …» soltanto per `options.explore`; la guida nativa conserva le cinque fasi. Il contatore dei disegni di ragionamento e la navigazione fra fasi restano disponibili.

Il nuovo asset è incluso in `frontend.FILES`, quindi nei consumer HTTP e nell'output statico che usa `PUBLIC_ASSETS`. L'orchestrazione aggiunge una sola importazione del nuovo test e il test usa server e dati temporanei propri.

### Confini nativi, continuità e autorità

Il confronto `git diff --name-only dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e -- …` è vuoto per:

- `officina-di-fisica/static`;
- `officina-di-fisica/server`;
- `officina-di-fisica/core`;
- `multidiscipline/resource_cases.py`;
- `multidiscipline/static/js/risorse-contesto.js`;
- `multidiscipline/static/js/risorse-stato.js`.

Non emergono modifiche a autorizzazioni, URL dei casi, origine della raccolta, ledger, scienza o pubblicazione. Il diff runtime non introduce nuove autorità di stato.

## Evidenza browser finale riconciliata

Report: `green-final/resource-usability-report.json`.

- Esecuzione del test author: **11:22:12.421–11:22:16.612 UTC**.
- Browser: **Chromium 158.0.8127.0**.
- **26/26 controlli PASS**, nessun errore JavaScript.
- Impronte runtime prima/dopo identiche.
- Tutte le impronte del report finale coincidono con i file correnti riletti dal reviewer.
- SHA-256 del report: `a05269bade107fddb206ddca51b8acb03d6dcb228fd55a9dbcfee68be15dc22a`.

| Consumer | Larghezza | Distanza scena → controllo | Font SVG effettivo minimo | Righe didascalia Istante | Overflow pagina |
|---|---:|---:|---:|---:|---:|
| Poiseuille LAB3D-04 | 320 px | 399.5 px | 14 px | 1 | 0 px |
| Poiseuille LAB3D-04 | 390 px | 375.03125 px | 14 px | 1 | 0 px |
| Piano LAB3D-01 | 390 px | 176.734375 px | 14 px | Non esposta in questa prova | 0 px |

Le distanze rispettano il criterio di prodotto concordato prima delle modifiche: massimo 422 px dopo la scena e scena più primo parametro effettivo entro gli 844 px del viewport. Il font è misurato con la trasformazione SVG, non soltanto con `getComputedStyle().fontSize`.

Ho riletto anche i report prodotti dal coordinatore:

- `resources/report.json`: PASS, 9 controlli e 7 audit; il solo tentativo registrato è quello della pratica esplicita, mentre le impronte finali del ledger coincidono con quelle immediatamente successive alla pratica.
- `native/report.json`: PASS, 4 controlli su recupero formativo, bozza nativa, autorizzazioni e uscita esplicita dal contesto.

Questi ultimi due percorsi precedono la sola correzione ARIA del helper. Non li qualifico come rieseguiti su tale ultima modifica. Il report finale di usabilità include invece il helper corrente.

## Impronte della patch esaminata

Percorsi relativi a `officina-di-fisica/`, SHA-256:

| File | SHA-256 |
|---|---|
| `multidiscipline/frontend.py` | `cabc50f30989b8c02325e0e01e07c5ca46783ed52040af725201a1135a2f2a30` |
| `multidiscipline/resource_frontend.py` | `6220a97ef36a6f390db133ce6a56a868ae3212d65f14a136408045ce931d078c` |
| `multidiscipline/static/js/risorse.js` | `0af6058d097c5be9d9bef2177f105b9152359ce872bf79d2f09e4ae811ac3086` |
| `multidiscipline/static/js/risorse-usabilita.js` | `09f666f1f7c8e99e5243d375a59463a28e2ae1551498650570a37362071dd751` |
| `multidiscipline/static/risorse.css` | `34546f88d5f44ae29863031b0b9a9ef2324e4c3621c4ce994150bc5a4ed7790b` |
| `tests/browser-resource-usability.mjs` | `8495ecd85aef95e97ed79c7bf27bee703dc38cc65dae40ea21444e4decc2832e` |
| `tests/browser-architecture.mjs` | `40f32a216571ae5fc9af852b5bdbbce73f810accb969f5c4b3ce37b061e9676c` |

## Limiti del giudizio

La prova mirata riguarda i consumer e le dimensioni dichiarate, non tutti i dispositivi né una sessione manuale con lettore di schermo. La controprova AX riguarda il secondo finding specifico. Il comportamento di dispose/pagehide è stato seguito nel codice; non dichiaro una nuova prova indipendente completa di BFCache o memoria.

La review non aggiunge credito scientifico, approvazione umana dei materiali o esito remoto alla patch. Per l'eventuale pubblicazione fanno fede la futura head effettiva e i suoi controlli. Non ho individuato altri difetti concreti da bloccare nella patch corrente.
