# Pubblicazione e correzione del controllo CI — 2 dicembre 2026

Questa ricevuta segue il [manifest dell'incremento](manifest.json). Le
osservazioni GitHub sono datate; per proseguire leggere sempre la head e i
check della [PR #366](https://github.com/AndreaMarro/ardesia/pull/366).

## Pubblicazione effettivamente verificata

Il codice e il dossier sono raggiungibili su GitHub. È stata aggiornata la
PR esistente, rimasta DRAFT, senza aprirne una concorrente. I due branch
`fix/cric-collection-continuity-20261202` e
`feat/cric-resource-learning-20261127` sono stati avanzati ordinariamente a
`bd5609b04835ba4bf3599e5a54b776f5dfc51bb3`, verificando la head precedente e
senza force push. La base canonica resta
`7c29ccc18ad3b42ceecfca509ef57f786bd2c496`.

| Contenuto | Commit locale | Commit pubblico | Tree identico |
|---|---|---|---|
| Codice verificato | `2194392c56e5a715b7087272f84b19ea4080a1bc` | `f997c703d90e0ffcaf539ea479b2de3345c6c0a7` | `e8a5fe01dc7030d9cdd00854079269f292fd726a` |
| Dossier e prove | `76564212912689666b2dccf152654b21bff6802d` | `bd5609b04835ba4bf3599e5a54b776f5dfc51bb3` | `a90ef493aff4793573869b5b2dff43dab65b58f0` |

Il [commento #367 del primo aggiornamento](https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7330971701)
e il corpo della PR sono stati riletti dopo la scrittura e corrispondono al
testo inviato. Il ramo documentale originario
`docs/cric-launch-radar-20261202` ha ricevuto soltanto un collegamento alla
nuova mappa, al dossier e all'issue; non contiene per questo il nuovo runtime.
Nessun merge nel canone o deploy è stato eseguito.

## Primo controllo remoto: errore conservato

Il workflow [ci 46781693121](https://github.com/AndreaMarro/ardesia/actions/runs/46781693121)
ha eseguito il merge checkout
`ae3665bebc6ba46d295adcc9b74b267a2cd79d29` della head `bd5609b…` nella base
canonica. Il job hygiene è fallito allo step 19, `git diff --check`, exit 2:

- `officina-di-fisica/AGENTS.md`, riga 3;
- `officina-di-fisica/docs/RECOVERY-MAP-20261202.md`, riga 17;
- `officina-di-fisica/docs/RESEARCH-RADAR-20261202.md`, riga 55.

Le tre righe contenevano spazi finali ereditati dal dossier. La
[ricevuta indipendente](ci/ci46781693121-whitespace-failure.json) conserva
head, merge SHA, step, estratti dei log e riproduzione locale. Il controllo
locale iniziale riguardava le modifiche correnti: non copriva l'intera
variazione della PR rispetto alla base canonica. Questa differenza di
perimetro spiega il mancato rilievo locale; il FAIL remoto resta tale.

La correzione elimina soltanto gli spazi finali delle tre righe e aggiorna
le ricevute e il passaggio di consegne. Non modifica runtime, workflow, test,
soglie, contenuti scientifici o condizioni di pubblicazione.

## Stato degli altri controlli sulla prima head

Alla lettura delle **01:53 del 2 dicembre 2026, Europe/Rome**, le dodici
simulazioni C1–C6 su Chromium e WebKit erano SUCCESS. Il collaudo complessivo
del prodotto e il workflow corpus erano ancora in corso, senza conclusione
finale. La [ricevuta puntuale](ci/old-head-long-runs-once.json) conserva run,
job e step; la ricevuta hygiene registra gli altri check già riusciti.
Questi risultati appartengono alla head `bd5609b…` e al suo merge checkout.

## Proseguimento e criterio per la nuova head

1. Confrontare l'intera variazione verso la base canonica, compresi i nuovi
   documenti: `git diff --check 7c29ccc18ad3b42ceecfca509ef57f786bd2c496 HEAD -- .`.
2. Pubblicare il successore ordinario con controllo della head attesa e
   verificare che il tree remoto coincida con quello locale.
3. Leggere i nuovi run, identificare head e merge checkout effettivo; non
   trasferire i SUCCESS precedenti alla nuova head e non rilanciare la
   vecchia versione per nascondere il FAIL.
4. Registrare l'esito nel thread della PR e in #367; conservare i riferimenti
   dalla [mappa centrale](../../START-HERE-20261202.md) e dal
   [passaggio di consegne](../../../../docs/ops/NEXT-SESSION-PROMPT.md).

La ricevuta locale della correzione e l'ultimo commento della PR/issue
identificano il successore pubblicato e gli esiti osservati dopo questo
snapshot. La CI tecnica non concede approvazione scientifica aggiuntiva,
efficacia pedagogica misurata, approvazione editoriale, pubblicazione dei
DRAFT o prontezza commerciale.
