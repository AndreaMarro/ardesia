# Review indipendente della candidata locale: diario e materiali visibili

Registrazione: **2026-12-11T19:18:55.462668+01:00**, Europe/Rome. Revisore: `independent_verification`, distinto dall’autore del cambiamento.

**Esito: GO per il congelamento locale esaminato; nessun blocker individuato.** Questa ricevuta non attesta un commit della candidata, un esito CI, una preview o una pubblicazione live. Il giudizio è legato ai byte sotto indicati.

## Identità e metodo

- Git base osservata del worktree `diario-visibile`: `a3ff6d4d03fee015881963a632b9f07220f0a7bf`. Il nuovo incremento è esaminato prima del commit.
- Base pubblica ricostruita: #432, dossier `scelta-ripasso-20261211`, manifest `cb1b99d56be2abe50e8c0b8f4608ff2465cd1107cc87e7e4cc368bf37838077b`.
- Manifest congelato corrente: **`a93c880a1f30252d23245ef6ecce91040386a01a8c97d6e05508256e0903eef6`**.
- Pacchetto letto: `/workspace/scratch/9b9e7a9605c3/verification/diario-materiali/build-final`.
- Inventario verificato direttamente: **34 file, 1.185.108 byte; 29 file della base immutati, quattro modificati e il solo font italic aggiunto**. I 34 hash coincidono sia con il manifest sia con `qa/browser-report.json`.
- Metodo indipendente: lettura di builder, gate, controprove, parti HTML/JS/CSS, workflow e ricevute; confronto dei byte e visualizzazione locale dei sei screenshot reali con `view_image`. Nessun Browser/CUA aperto, nessuna nuova esecuzione dei percorsi, nessuna chiamata a DB o prodotto remoto e nessuna suite corpus.

| Asset | SHA-256 |
|---|---|
| `index.html` | `a4b7c830fb93072e10ebb699c2ca5569ba0898e2e8d8139f0987193775d8ad31` |
| `assets/offerta.css` | `4e7d1b5f75b970f2a0d5b482d715efe5ed0349df6cef33c1c863c1946cba8440` |
| `assets/vetrina.js` | `b89ccd0788d4f4ad4060d5ef93449adee4eb1614de54c6cfdd3e5fa3a1a2dde1` |
| `assets/quaderno-esempio.js` | `5c796a09b3ac6b09ca65abc9fa19978b3267e91d70f866bfb69162794df4625e` |
| `assets/quaderno-esempio.css` | `0e3d38c6d9afcc0ebf2cb16b92e89b838b852102f8b0ff51672b0d6875f29473` |
| `assets/baskervville0.woff2` | `92a42504be0b5e5493e5dd09d67ca400720a50c1bc5c9fcea8ef83ceae793c23` |

Renderer, stylesheet condiviso e font italic sono stati confrontati con gli oggetti Git della sorgente app **`1c590f56c4977ca36c82d6da89afbb5a7c1e362d`**: byte identici. Il CSS condiviso è immutato; il nuovo adattatore mantiene `example:true` e tutte le righe del sample, con la sola variante C2 di accumulo già pubblica: (30 − 20) mL/s × 3 s = 30 mL.

## Chiusura dei rilievi e confini

Le due microcopy sono corrette: «segui il percorso dello stesso argomento nel tempo» e «Con aiuto, poi una nuova prova», con casi diversi e aiuti registrati espliciti. Non vengono presentati i passaggi successivi come ripetizioni identiche del quesito o come prova certa di assenza di aiuto.

Il controllo dell’adattatore ora ne fissa l’intero SHA-256 `b89ccd0788d4f4ad4060d5ef93449adee4eb1614de54c6cfdd3e5fa3a1a2dde1` **dopo** i controlli specifici di capacità/import e voce locale. La dodicesima controprova inserisce `examples.splice(1)` e la ricevuta ne registra il rifiuto. Questo chiude il precedente controllo insufficiente basato sulle sole stringhe `rows.map` e `mountBook`.

Il gate conserva inventario esatto, divieto di symlink, pin del renderer/CSS/font e dei due ritagli, nove pagine HTML, unico PDF pubblico `estratto-fluidi.pdf`, risoluzione di asset e frammenti, inventario esatto delle destinazioni esterne, script/import ammessi e assenza di caricamenti CSS esterni. Le controprove riportate respingono PDF aggiunto, ritaglio alterato, app privata, secondo script, voce remota, risorsa privata, renderer/font alterati, import privato, CSS esterno, articolo nascosto e diario troncato. **Sono risultati letti dalla ricevuta dell’autore, non controprove rieseguite da questo revisore.**

Il DOM esaminato contiene nove strumenti principali come articoli e le sei domande dei corsi aperte, con le sei soluzioni annidate chiuse. Il ripasso esplicita che la scelta vale soltanto per la dimostrazione. Il codice non introduce un tentativo personale o un salvataggio; la voce richiede una scelta espressa e una voce italiana locale. Le due scene delle onde sono dichiarate anteprime dello stesso istante, non una simulazione 3D ruotabile nella vetrina.

Il workflow `.github/workflows/cric-vetrina.yml` (SHA-256 `6bd7f60eff9270252d3ac252daf3fe9284feaf850defe118d56e9c2671ad131c`) conserva permessi `contents: read`, checkout fissato a `3d3c42e5aac5ba805825da76410c181273ba90b1`, `persist-credentials: false`, comandi stdlib di build/verify/counterproof e percorso temporaneo shell `$RUNNER_TEMP`. Non contiene deploy o segreti. La validità nativa e il risultato CI restano da osservare sulla futura commit della candidata.

## Prove browser attribuite e immagini viste

`qa/browser-report.json`: SHA-256 `c45f55997959edc0bba0ce088412d5ab111b930da2e529b7ee6a15cedf8ad41e`; osservazione `2026-12-11T18:15:35.329Z`, termine `2026-12-11T18:15:50.311Z`. `qa/counterproof.json`: SHA-256 `16272b57fa9af78c612efc505c4401a0b2c1799770179085f9bf4d1ef1dc8cb7`; dodici rifiuti registrati.

| Motore | Versione | Larghezza CSS | JavaScript | Esito registrato |
|---|---|---|---|---|
| chromium | 131.0.6778.0 | 1440 | attivo | PASS |
| chromium | 131.0.6778.0 | 390 | attivo | PASS |
| chromium | 131.0.6778.0 | 320 | attivo | PASS |
| chromium | non riportata | 390 | disattivato | PASS |
| firefox | 153.0 | 390 | attivo | PASS |
| webkit | 26.5 | 390 | attivo | PASS |

Nei cinque profili con JavaScript la ricevuta riporta zero errori di pagina/HTTP, zero egress, zero overflow e zero immagini rotte; carica il vero corsivo. Registra quattro argomenti/dieci giornate, percorso C2 2→4→6→9, richiamo e ultima attività, nove esempi visibili, quiz, laboratorio, grafico, lettura, ripasso, ricerca, prezzi e ritorno a pagina 73. Il profilo senza JavaScript riporta PASS e geometria senza overflow o immagini rotte; non contiene gli stessi campi di diagnostica degli altri profili e non gli attribuisco metriche assenti.

Ho visualizzato personalmente le sei immagini seguenti; sono acquisizioni Chromium, non screenshot separati Firefox/WebKit.

| Screenshot | Osservazione indipendente | SHA-256 |
|---|---|---|
| `chromium-1440-quaderno.png` | Vista completa: selettori, dieci date, due pagine, quattro passaggi C2, formula, prossimo passo e legenda leggibili. | `7db7b59b2c5e5f6a7ae259fdf493ea67c058dc073ff191072e7ce437085138ec` |
| `chromium-390-quaderno.png` | Pagine impilate e percorso completo leggibili; nessun taglio evidente di testo, formula, rilegatura o pulsante. | `6b6109760006b8139959efd0477944b5c40686ad15f77badb77b823162959b1c` |
| `chromium-320-diario-arrivo.png` | Arrivo e controlli riconoscibili; i valori delle due select native sono abbreviati nella vista chiusa (osservazione minore sotto). | `b1f09f1acd9566820e2715d86e93d300220bbf03de112a3ef81c4927edd7d2d3` |
| `chromium-1440-materiali.png` | Indice e anteprima delle onde visibili, didascalia leggibile, quiz e laboratorio riconoscibili sotto la scena. | `ba9636c2489715e4e351fbb707700bb24ca11841eac3dfdf73b1a7dac0791f41` |
| `chromium-390-materiali.png` | Scena, scelta fra due viste e didascalia leggibili entro la colonna mobile. | `3878ff4c461dd376a2b4ed381b55fde47688985000da30fd681957375e647c11` |
| `chromium-1440-quiz.png` | Scelte e feedback mostrati senza tagli evidenti; passaggi 60 J e 20 W leggibili. | `a5414789fe187039094c7f751ad7cb75e0a45c742488829a47b8765781b8def4` |

Il quaderno conserva la carta a righe/punti, la rilegatura, il segnalibro, il vero corsivo, i selettori e il percorso completo. Il materiale è presentato direttamente nella pagina e il quiz rende leggibili risposta e passaggi. Nelle immagini viste non rilevo testo, formule o figure tagliati in modo sostanziale.

**Osservazione minore a 320 px:** le select native a due colonne abbreviavano il valore visibile («Tutti gli argom…» e data parziale), mentre etichette, bordi e controlli restavano integri. È un limite visivo circoscritto, non overflow della pagina né prova di perdita del valore accessibile. L’immagine mostra inoltre solo la parte iniziale del quaderno nel primo viewport; il controllo del percorso completo è nella ricevuta funzionale attribuita.

## Provenienza e limiti

| File sorgente della candidata | SHA-256 |
|---|---|
| `build.py` | `251762c69aba14c4b69d519db20bf3f35ee6f5b41a8fadafdaffc765da25fa2e` |
| `verify.py` | `d0d0a9513334516c0f3feb8e79588c8f08475495ba9c48aae4b834f8ad3f23aa` |
| `counterproof.py` | `55ce39177879b817c2fa91732fc57910e638cc2595a033234c8037c44f462212` |
| `parti/diario.html` | `217aaef917866e6a41fd3c824037de96251cc69ef0e6d4c9760b924816d23a72` |
| `parti/diario.js` | `ca211597bb34610dc2a76ebb0dbd9f98c3e64607eb97a2eced0c36d99ec36c6b` |
| `parti/visibili.css` | `b20ab22bae6a4f8df14fddfcf462deb2699cb89a09d7945aea80b879402d23c8` |
| `parti/strumenti-intro.html` | `44cdaf2a4386c99fc1b9e4c091975895151d7962e8e3ffd756d199b5ad3b6756` |

- L’autore riferisce che il primo audit si era fermato prima del caricamento differito di una scena; il suo harness è stato corretto con attesa `decode()` e il giro finale è stato ripetuto. Questa review usa il report e le immagini finali e non riclassifica il primo errore come prova riuscita.
- La disponibilità sonora italiana locale è zero nei profili registrati: è verificato il fallback testuale, non un ascolto reale della voce italiana in questa sessione.
- Review circoscritta a sorgente, confini e immagini elencate: nessuna nuova certificazione scientifica complessiva, WCAG completa, dispositivo fisico, field performance/INP, capacità hosted o prova di carico.
- Nessuna verifica HTTPS/live o journey studente reale. Prima di dichiarare pubblicazione occorrono commit esatto, CI pertinente, deployment e readback pubblico con la stessa identità dei file.
- Nessun file del prodotto, gate, workflow o altra prova è stato modificato dal revisore. Unico file scritto: `qa/independent-review.md`.


## Addendum — root canonica del verifier, 2026-12-11T19:32:26.596844+01:00

**Disposizione: GO per il solo delta del harness; nessun blocker.** La review del prodotto e tutti i suoi limiti sopra restano invariati. Base Git osservata: `a0afaa4f299430101e7fdc5c2adfb6a543354e7c`. Non sono stati verificati nuovi esiti CI o un rilascio live in questo addendum.

Il confronto diretto con `HEAD` conferma una sola riga aggiunta all’ingresso di `verify(site, manifest=None)`: `site = Path(site).resolve()`. Il problema macOS documentato nasceva dal confronto tra una risorsa risolta sotto `/private/var` e la root ancora indicata attraverso l’alias `/var`. Canonicalizzare una volta la root allinea entrambi i lati di `is_relative_to` e non cambia i file ammessi.

Il divieto esistente di symlink interni, `require(not any(p.is_symlink() for p in site.rglob('*')), 'Symlink')`, rimane invariato. Anche i target vengono ancora risolti e devono appartenere alla root canonica, oltre a esistere. Restano invariati inventario, pin, manifest, destinazioni e controlli degli script/CSS. Una root raggiunta attraverso un alias legittimo viene normalizzata; un asset o una directory symlink dentro il pacchetto resta soggetto al rifiuto.

Ho letto `qa/canonical-path-check.json`, osservata `2026-12-11T19:31:06.988691+01:00`: root alias accettata, asset symlink interno respinto con `Symlink`, dodici controprove con hash ricalcolati respinte e manifest pubblico immutato. Sono prove eseguite dal coordinatore e qui riesaminate, senza riesecuzione indipendente. La nota macOS di runtime conferma l’alias temporaneo e il fatto che il precedente passaggio con TMPDIR canonico non aveva cambiato codice o byte pubblicati; non riporto il percorso personale della directory temporanea.

| Fonte | SHA-256 |
|---|---|
| `verify.py` prima di questo delta, in base `a0afaa4` | `d0d0a9513334516c0f3feb8e79588c8f08475495ba9c48aae4b834f8ad3f23aa` |
| `verify.py` con la sola normalizzazione della root | `ea553e490f9b0d2df66dd1ffaa0cab8903bd563ab8000f41cd817882a11b7c3b` |
| `qa/canonical-path-check.json` | `e0e38332be26449dcca077d8f189786a5be18e3cb7724ba6d7701a333a7e1e43` |
| `verification/cric-diario-materiali-mac-counterproof-temp-path-note.json` | `eb9a706d1ad4291bc28423ea8c866e291dc4062ee51a7e4889d06a45ef353868` |
| Manifest pubblico, invariato | `a93c880a1f30252d23245ef6ecce91040386a01a8c97d6e05508256e0903eef6` |

Nessun UI retest, Browser, lettura di protezioni, rete o modifica di altri file. Questo addendum corregge il falso negativo ambientale del gate e non assegna nuovi PASS a prodotto, CI o produzione. I 10.009 byte della review precedente sono conservati come prefisso byte-identico, SHA-256 `3202ce69916da836a72d431ab7e31994c6356b6f3b8f9ccbb44753b5c332e3a0`.
