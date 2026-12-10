# Verifica circoscritta della messa a fuoco — AND-3

## Esito

La head PR395 dichiarata dal mandato, `4a35df2e6e7cd32c7a6435e7a90884842df827ca`, riproduce un difetto nella classificazione della soglia stretta di messa a fuoco. Sulla griglia UI completa, 143 stati matematicamente al bordo `|q-screen| = 1/20 cm` sono classificati `sharp` invece di `blur`. Le tre riproduzioni richieste eseguite anche come casi discriminanti portano i conteggi del report originale a 146 errori per ciascuna delle categorie `sharp`, `focusState` e `readings`, cioè 438 confronti falliti complessivi. Non ci sono errori in `q`, `m` o `type`.

La candidata modifica soltanto `lente.js` e passa lo stesso test indipendente: zero errori su 1.160.166 stati UI e 17 casi discriminanti/estesi. Passano anche i cinque test Node originali forniti.

Questa conclusione riguarda la copia parziale e la head indicate dal mandato. Non attesta merge tree CI, installazione completa, browser, i 22 casi LAB3D-06..10, deployment o accettazione scientifica/umana.

## Metodo indipendente

`optics-regression.mjs` usa soltanto la libreria standard Node. L'attesa non chiama `models.C5` e non riusa il confronto floating dell'implementazione. Calcola con frazioni ridotte `BigInt` l'intersezione dei raggi

```text
y = -x/p
y = 1-x/f
```

ottenendo `q = fp/(p-f)` e `m = -f/(p-f)`. Il confronto del fuoco è razionale e stretto: `|q-screen| < 1/20`. I valori IEEE-754 dei casi dyadici estesi sono convertiti esattamente in frazioni tramite i bit del `double`.

Sono confrontati separatamente `q`, `m`, `type`, `sharp`, `focusState` e le tre letture. Ogni categoria conserva al massimo 12 esempi nel JSON.

## Griglia e conteggi

La griglia eseguita è:

- `p = 5..50`, passo 1: 46 valori;
- `f = 5..25`, passo 1: 21 valori;
- `screen = k/20`, `k = 100..1300`: 1.201 valori;
- totale: `46 × 21 × 1201 = 1.160.166` stati.

Classificazione razionale attesa, identica nella candidata:

| Stato | Conteggio |
|---|---:|
| `infinite` | 25.221 |
| `virtual` | 252.210 |
| `outside` | 133.311 |
| `sharp` | 1.088 |
| `blur` | 748.336 |

La head originale produce invece 1.231 stati `sharp` e 748.193 `blur`: 143 falsi positivi `sharp`. Il ramo `q < 5` non è stato artificiosamente dichiarato coperto dalla griglia UI; i casi `outside` raggiunti derivano da `q > 65`.

## Riproduzioni numeriche

1. `p=30`, `f=5`: l'oracolo dà esattamente `q=6`. Con `screen=6,05`, la distanza matematica è `1/20`, quindi il contratto stretto richiede `blur`. La head calcola `Math.abs(6 - 6.05) = 0.04999999999999982` e restituisce erroneamente `sharp`.
2. `p=25`, `f=5`: `q=6,25`. Sia `screen=6,20` sia `screen=6,30` sono esattamente sul bordo e devono essere `blur`; la head osserva in entrambi i casi `0.04999999999999982` e restituisce `sharp`.
3. `p=30`, `f=12`: `q=20`. Con `screen=20,05`, la head osserva invece `0.05000000000000071` e restituisce `blur`. Questo caso corretto per arrotondamento opposto dimostra che il problema non è il contratto, ma l'asimmetria della rappresentazione binaria.

Le tacche `p=31`, `f=12`, `screen=19,55` e `19,60` risultano legittimamente `sharp`, mentre `19,65` è `blur`. Sono inoltre verificati i rami reale, virtuale, infinito e fuori corsa; `p=39`, `f=24,375` dà `q=65`, i due lati con variazione focale `2^-20` separano `sharp` da `outside`; `p=12±2^-20`, `f=12` separa `virtual` da `outside` senza confondere questi limiti con la singolarità esatta.

## Correzione candidata

La patch conserva equazioni, domini, ordine e significato degli stati, letture e soglia stretta. Introduce:

```js
const focusDelta = Math.abs(s.q - p.screen);
const focusRoundingGuard =
  Number.EPSILON * Math.max(1, Math.abs(s.q), Math.abs(p.screen));
```

e richiede `focusDelta + focusRoundingGuard < 0.05`. La guardia è scalata alla grandezza degli operandi: impedisce che un bordo matematico entri in `sharp` per un errore di sottrazione, senza trasformare `<` in `<=` e senza aumentare la tolleranza. Nel dominio UI la distanza tra stati distinti è molto maggiore della guardia; l'intera griglia conferma che non vengono persi casi realmente interni.

Limite: per ingressi programmatici arbitrari, non appartenenti alla griglia dichiarata, che cadessero a meno di circa un'ULP dal bordo, la candidata sceglie conservativamente `blur`. Non è un modello di profondità di campo e non amplia la validazione oltre i domini dichiarati.

Le copie di `models.js`, `misure.js`, `lab-models.json` e `package.json` sotto `outputs/candidate/` servono soltanto a risolvere gli import; i loro hash coincidono con gli input.

## Comandi ed exit code

| Comando | Exit | Risultato |
|---|---:|---|
| `node --check outputs/optics-regression.mjs` | 0 | sintassi valida |
| `node outputs/optics-regression.mjs input/head/officina-di-fisica/static/js/banchi/modelli/lente.js outputs/original-verification.json` | 1 | FAIL atteso: difetto riprodotto |
| `node outputs/optics-regression.mjs outputs/candidate/static/js/banchi/modelli/lente.js outputs/candidate-verification.json` | 0 | PASS, zero errori |
| `node --test input/head/officina-di-fisica/tests/models.test.js` | 0 | 5 test PASS |
| `patch -p1 -d .tmp/patch-check < outputs/lente-focus.patch` seguito da `cmp` con la candidata | 0 | diff applicabile e byte risultanti identici |
| `openssl dgst -sha256 ...` | 0 | hash registrati sotto |

Due comandi ausiliari dell'ambiente non erano utilizzabili e non sono stati nascosti:

- `git status --short && git rev-parse HEAD` è uscito 1 perché `xcrun` segnala Command Line Tools mancanti. La revisione è quindi quella attestata da `README.md` e `manifest.json`, non una nuova lettura Git locale.
- `shasum -a 256 ...` è terminato con errore loader (`libperl.dylib` bloccata dal sandbox); gli stessi hash sono stati calcolati con `openssl dgst -sha256`.

Runtime delle due verifiche: Node `v22.14.0`, Darwin arm64.

## Hash SHA-256

| Artefatto | SHA-256 |
|---|---|
| lente originale | `9ce9d6c7c459583a64b288100673fcdf97d45cd647f08969de87604fa4c07baa` |
| lente candidata | `507968894afce56c49b0305e2c9719780f2b3987493ddd2aea3dc572bff51cf6` |
| test indipendente | `e8baaacd4932fcccc4bb8ede36514db909a382c36b17eb315c41585bbf133def` |
| ricevuta originale | `8b05901539a48a1dffbfddd2b826e4f96bf1b37d9304c41419a66ad54765a7bd` |
| ricevuta candidata | `47557ab4e866c0752e0d42c8a06955663abd1f519231fff146fe46a5c06b576d` |
| patch | `963c14f2244e67f3a6b9be88ca832fde2f6f5d0091d2b867a5034c3fa48bf48f` |
| test Node originale | `422127d1f0aa32a0802f9175b67fd654c6bd150180240f7ed0165402f8ca4278` |
| copia `models.js` | `525733758bad90ae00913d497d0916ff683168370fc9a1e320dd16e0c7a9faa6` |
| copia `misure.js` | `46c769f22651529e439b1396e59a017d2c429310b7ae59e2a9717b2ced93c66d` |
| copia `lab-models.json` | `2e4397ef2dc7e63ad2a75eae804228221ca74506d43f1cc73ef2de78ed1b6b27` |
| copia `package.json` | `1ceaf4e9313cebcd296324a6ee48eeb0dfd858e20fe0ff8efb4d97d0e90f76f9` |

## Artefatti

- `outputs/optics-regression.mjs`
- `outputs/original-verification.json`
- `outputs/candidate-verification.json`
- `outputs/lente-focus.patch`
- `outputs/candidate/`
