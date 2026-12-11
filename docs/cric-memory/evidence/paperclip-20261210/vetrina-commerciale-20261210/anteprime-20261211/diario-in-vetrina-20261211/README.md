# Il diario nella vetrina

Incremento del 11 dicembre 2026 sulla landing #429, base Git `d694dbfebbe35ef33f123f86c8ebc80d22fc3e83`. Il percorso di prova rimane nella pagina commerciale. Per compilare la consegna completa con onde, grafico e lettura usare il successore [strumenti-in-vetrina](../strumenti-in-vetrina-20261211/README.md).

## Diario e prove pubbliche

La prima azione in apertura porta al diario originale. La linea del tempo confronta il tentativo del 2 dicembre con la correzione assistita del 4 dicembre. Le due pagine distinguono ciò che è accaduto dal ragionamento da riprendere. I dati sono inventati e dichiarati come tali. Senza JavaScript le due giornate restano leggibili e il lettore apre il passaggio del 4 dicembre. Nel caso interattivo l’implementazione del diario e i suoi stili sono quelli effettivi della superficie pubblica dell’Officina.

Il laboratorio, il quiz, il confronto con una fonte, il ripasso e i sei svolgimenti hanno esempi accessibili in pagina. Il lettore conservato dalla #429 mostra copertina e pagine 72–74 e riprende dalla pagina 73 dopo il ricaricamento. Nella vetrina la scelta di rinviare o riprendere il ripasso è un esempio locale esplicitamente in fase di rilascio. La ricerca di un tema filtra i sei programmi. Prezzi e durate sono quelli delle schede già pubbliche.

## Origini

- `giornale.js` e `giornale.css` provengono dai file pubblici dell’Officina (`officina-di-fisica/static/js/giornale.js` e `officina-di-fisica/static/giornale.css`, revisione `bbcac2884df669871c2f19eaed1df1f004d672d0`). L’adattatore seleziona il C2 restituito da `sample()` e le sole due osservazioni pertinenti, poi chiama `mountBook()`. SHA-256 rispettivamente `e79ebe32a57344c6f6853ba479f180b94f3389bf20cf22ec729c030110bb372a` e `0e3d38c6d9afcc0ebf2cb16b92e89b838b852102f8b0ff51672b0d6875f29473`. Le copie servite pubblicamente dalla piattaforma al momento del controllo corrispondevano ai file Git.
- Le sei domande e le soluzioni vengono estratte dalle pagine già pubbliche della landing `prove/c1/`–`prove/c6/`. I tre risultati di portata sono quelli del modello C2 in `officina-di-fisica/static/js/models.js`, con i valori e le ipotesi indicati nell’esempio.
- L’esempio serie/parallelo riprende il pilot C2 documentato in `docs/cric-memory/evidence/convergenza-20261211/percorsi-20261211-0847/notebook/live-pilot-receipt.json`. La parafrasi locale chiarisce la regola di composizione delle portate e delle cadute di pressione. Nessun interrogativo in tempo reale al notebook.
- Prezzi, incontri, condizioni, estratto di tre pagine e contatti provengono dalla build #429. Sono esclusi la banca riservata, i fascicoli completi, le diciotto proposte scientifiche private e qualsiasi dato d’uso individuale.

## Riproduzione

Dalla directory di questo dossier, in un percorso di uscita nuovo:

```sh
python build.py /tmp/cric-diario-test
python verify.py /tmp/cric-diario-test
python counterproof.py /tmp/cric-diario-test
python browser_check.py /tmp/cric-diario-test /tmp/cric-diario-visite --engine chromium
python browser_check.py /tmp/cric-diario-test /tmp/cric-diario-visite --engine firefox
python browser_check.py /tmp/cric-diario-test /tmp/cric-diario-visite --engine webkit
```

Per Chromium è disponibile l’opzione `--executable`. Le visite avviano un server HTTP di loopback su porta libera. Le ricevute in `evidence/` riguardano il solo HTML con SHA-256 `f360c4cf0291ea2af03a081f73124cf7c05c0a737af476f5d78756906674faff`. Manifest `d7fbdf74e88c79b9b866bac350c4113958da92911c69b452f2d591537e7077bd`. In totale 31 file pubblici, di cui 25 identici alla #429. Cambiano HTML home, HTML del vecchio ingresso pubblico al diario e foglio offerta. Si aggiungono modulo e stile del quaderno e l’adattatore della vetrina. Il dossier di lavoro e le immagini dei controlli sono esterni al manifest pubblico.

## Ricevute

Otto profili complessivi, con e senza JavaScript, su Chromium 131, Firefox 153 e WebKit 26.5. Le ricevute registrano 82 gruppi di azioni, nessuna richiesta alla piattaforma, nessun errore di pagina e nessuna eccedenza orizzontale iniziale. Il test copre anche navigazione da tastiera, sei esercizi, PDF, ritorno a pagina 73 e riduzione del movimento. Le sei controprove alterano deliberatamente copie ricontrollate dopo il ricalcolo degli hash. Tutte sono state respinte dal controllo sostanziale. Gli screenshot mostrano il candidato locale e usano il diario originale.
