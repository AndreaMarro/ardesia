# Diario completo e materiali visibili — 11 dicembre 2026

## Motivo e comportamento

Andrea ha chiesto «metti il diario bello», «spiega meglio» e di mostrare materiali 3D, quiz e tutte le funzionalità senza mandare il visitatore nell’app. La vetrina #432 mostrava due sole date, nascondeva filtri e legenda e lasciava chiuse quasi tutte le anteprime. Il quaderno originale indicato da Andrea contiene invece quattro argomenti e dieci giornate.

Questa release riproduce il pacchetto pubblico #432 e cambia solo la presentazione pubblica:

- Il diario conserva tutte le giornate, gli argomenti, la freccia del tempo, gli aiuti registrati e i richiami dell’esempio. Carta rigata, pagina puntinata, rilegatura e segnalibro provengono dal componente originale. Il vero corsivo locale sostituisce quello sintetizzato dal browser.
- I nove esempi di strumenti sono articoli visibili: onde 3D, quiz, laboratorio dei fluidi, esercizi, formule e grafici, lettura, notebook e fonti, libro e PDF, lezioni. Le due viste del banco delle onde restano immagini reali già approvate; la pagina le presenta come anteprima, senza promettere rotazione libera della scena.
- Le sei domande dei microcorsi sono aperte; indizi e soluzioni rimangono da svelare. Navigazione, prezzi e spiegazioni rendono esplicita l’offerta.
- Il manuale pubblico resta l’estratto di tre pagine. Nessun materiale riservato o link di ingresso nell’app viene aggiunto.

## Provenienza e perimetro

Base Git `a3ff6d4d03fee015881963a632b9f07220f0a7bf`. Il builder ricostruisce la release `scelta-ripasso-20261211`, il cui manifest SHA-256 è `cb1b99d56be2abe50e8c0b8f4608ff2465cd1107cc87e7e4cc368bf37838077b`.

Manifest pubblicato: `a93c880a1f30252d23245ef6ecce91040386a01a8c97d6e05508256e0903eef6`. Il pacchetto contiene **34 file e 1.185.108 byte**: 29 file precedenti invariati, quattro modificati e un font aggiunto. I quattro file modificati sono `index.html`, `assets/offerta.css`, `assets/vetrina.js`, `assets/quaderno-esempio.js`.

Renderer, stile del quaderno e corsivo sono confrontati con il commit già rilasciato dell’app `1c590f56c4977ca36c82d6da89afbb5a7c1e362d`, rispettivamente `officina-di-fisica/static/js/giornale.js`, `static/giornale.css` e `static/type/baskervville0.woff2`. I loro SHA-256 sono fissati nel verificatore. Il renderer resta byte-identico. Il piccolo adattatore pubblico conserva la variante C2 già approvata: accumulo di `(30 − 20) mL/s × 3 s = 30 mL`, senza perdere eventi o argomenti. La licenza Baskervville già presente accompagna anche il corsivo.

La presentazione distingue una risposta senza aiuti registrati da una dichiarazione di padronanza. I dati del diario sono inventati; il rinvio è soltanto dimostrativo. La lettura vocale richiede un clic e una voce italiana locale disponibile sul dispositivo.

## Verifiche proporzionate

- `build.py` ricostruisce la cronologia fissata; `verify.py` controlla manifest, inventario, un solo PDF, origini, destinazioni, riferimenti locali, pin del renderer e dell’adattatore, import JS, risorse CSS e vincolo della voce locale.
- `qa/counterproof.json`: dodici modifiche respinte anche ricalcolandone gli hash, compresa l’eliminazione di tre argomenti dal diario. Le sei controprove della release precedente rimangono attive.
- `qa/browser-report.json`, concluso alle **19:15:50 Europe/Rome**: Chromium a 1440, 390 e 320 px; Firefox e WebKit a 390 px; Chromium senza JS a 390 px. Sei profili riusciti. Verificati diario 2→4→6→9, filtri, richiamo, ultimo evento, variante C2, due viste delle onde, quiz corretto/errato, laboratorio, formula inversa, lettura, rinvio, ricerca, prezzi e pagina 73. Nei cinque profili con JavaScript: zero richieste esterne, errori runtime/HTTP, overflow e immagini rotte. Il sesto profilo senza JavaScript verifica geometria e fruizione; non registra gli stessi campi di rete/runtime.
- Il primo controllo Chromium 390 px controllava un’immagine lazy prima della decodifica: il test è stato corretto con `decode()` e il lotto finale ripetuto. Non è stato dedotto un difetto del prodotto da quel fallimento.

Le immagini in `qa/` sono catture del pacchetto verificato. Il confronto visivo riguarda desktop e telefoni simulati; non certifica dispositivi fisici, tecnologie assistive o prestazioni sul campo. Il collaudo ha osservato la voce italiana locale indisponibile e ha verificato che l’interfaccia lo dica; non attesta qualità di riproduzione vocale.

## Scalabilità e rilascio

Gli esempi sono statici e funzionano senza backend o chiamate a modelli. Un solo componente del diario serve tutti e quattro gli argomenti. Immagini e caratteri restano locali, le immagini fuori schermo sono lazy, e l’incremento conserva la distribuzione statica esistente. Questo riduce lavoro e costi per visita; non costituisce una prova di carico dell’app riservata.

Per riprodurre, da questa directory:

```sh
python3 build.py /tmp/cric-diario-materiali
python3 build.py --verify /tmp/cric-diario-materiali
python3 counterproof.py /tmp/cric-diario-materiali
node audit.cjs /tmp/cric-diario-materiali /tmp/cric-diario-materiali-qa
```

`audit.cjs` usa Playwright già disponibile; i percorsi dei browser possono essere indicati con `CRIC_CHROMIUM`, `CRIC_FIREFOX`, `CRIC_WEBKIT`. Nessun installer viene eseguito dal builder o dal workflow.

Stato della release: **pubblicata e verificata** su [cric.studio](https://cric.studio/#diario). La [PR #434](https://github.com/AndreaMarro/ardesia/pull/434), head `2b09b788ad28d7139d91733a3f3e4de9de4baa28`, è stata integrata con merge normale `a0afaa4f299430101e7fdc5c2adfb6a543354e7c` alle **19:28:07 Europe/Rome**. Le cinque famiglie di controlli PR e tutti e tre i workflow post-merge sono riusciti. Il tree di sorgente e merge è identico: `5eb47d3c3dadf0dce84e970ba1831490971885e5`.

La produzione `dpl_A2jnmyZrLDQehUquVk9kb5FzLr6x` è READY e serve entrambi gli alias della landing. Alle **19:35:46 Europe/Rome** il readback anonimo ha verificato **34/34 file identici per byte e SHA-256 e 8/8 percorsi riservati HTTP 404**, senza normalizzazione né redirect. Ricevute: `qa/release-receipt.json` e `qa/public-readback.json`. La precedente preview aveva un toolbar Vercel in coda alla homepage: la ricevuta lo distingue esplicitamente dal confronto integrale riuscito in produzione.

Il controllo visivo della pagina pubblicata ha confermato il quaderno a dieci giornate, le viste delle onde e la risposta spiegata del quiz; le immagini `qa/live-*.jpg` provengono dal sito pubblico. Non equivalgono a una prova autenticata del percorso di uno studente.

La successiva chiusura documentale aggiunge le ricevute e una sola riga al verificatore: canonicalizza la radice con `Path(site).resolve()`. Corregge il falso negativo macOS `/var` → `/private/var`, conserva il rifiuto dei symlink interni e tutte le dodici controprove. `qa/canonical-path-check.json` e l’addendum della review indipendente documentano il controllo. Il pacchetto pubblico resta invariato; non serve un altro deployment.

Il rollback pubblico resta `dpl_5nFqdWV6YD3whx67ULBAZn63x4Zm`; l’app e il database non rientrano nella modifica.
