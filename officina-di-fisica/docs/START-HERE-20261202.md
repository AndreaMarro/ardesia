# START HERE — CRIC: continua dal canone di prodotto

**Apri la [mappa del branch `officina-di-fisica`](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/docs/START-HERE-20261202.md) e il [coordinamento in #367](https://github.com/AndreaMarro/ardesia/issues/367).** Sono i punti di ingresso per riprendere il lavoro. Questo ramo `docs/cric-launch-radar-20261202` conserva uno snapshot storico: non usarne il runtime come base per nuove implementazioni o attribuirgli le prove dei successori.

Per le prove terminali d’integrazione, il campione Q071 e i confronti con le piattaforme, leggere anche il [dossier di raccordo del 2 dicembre](evidence/launch-followthrough-20261202/README.md). Le proposte editoriali lì raccolte non sono nuove edizioni già pubblicate nell’app.

## Dove leggere adesso

| Ambito | Riferimento |
|---|---|
| Prodotto integrato, direttiva del 2 dicembre e ordine di lettura | [Mappa canonica](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/docs/START-HERE-20261202.md), [mandato di lancio](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/docs/LAUNCH-20261202.md) e [istruzioni del package](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/AGENTS.md). Il canone CRIC è `officina-di-fisica`, non `main`. |
| Continuità caso → studio → pratica → ritorno | [PR #366](https://github.com/AndreaMarro/ardesia/pull/366) e relativo dossier, raggiungibile dalla mappa canonica. |
| Fruizione dei banchi live su mobile | [PR #368](https://github.com/AndreaMarro/ardesia/pull/368): head effettiva, diff, review e controlli. La [ricevuta a `4153d7a`](https://github.com/AndreaMarro/ardesia/blob/4153d7a7f080d4bbe9f3d74205a5ee208006a0be/officina-di-fisica/docs/evidence/live-bench-usability-20261202/README.md) identifica la prima candidata pubblicata. |
| Promessa dell’offerta, ricevuta e recupero Studio/MathLive | [PR #369](https://github.com/AndreaMarro/ardesia/pull/369), dipendente da #368; [mappa della candidata baefdfd](https://github.com/AndreaMarro/ardesia/blob/baefdfd46e10d04e9a1d5b15006659140b038643/officina-di-fisica/docs/START-HERE-20261202.md) e [dossier commerciale](https://github.com/AndreaMarro/ardesia/blob/baefdfd46e10d04e9a1d5b15006659140b038643/officina-di-fisica/docs/evidence/commerce-promise-20261202/README.md). Le prove del primo incremento non certificano queste modifiche successive. |
| Ricerca su mercato, AI, e-learning e progetti precedenti | [Radar](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/docs/RESEARCH-RADAR-20261202.md) e [mappa dei recuperi](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/docs/RECOVERY-MAP-20261202.md). Gli addendum ancora in PR vanno letti dalla revisione indicata nel coordinamento. |

Prima di scrivere, verificare head, attività concorrenti, ownership e dipendenze delle PR. Un risultato appartiene alla SHA e al tree documentati: integrazione tecnica, distribuzione online, valutazione pedagogica e approvazione/pubblicazione dei contenuti restano verifiche distinte. Conservare una sola autorità per stato, accessi e pubblicazione, il funzionamento essenziale ZERO-LLM, la libertà dei tutor e i contratti interoperabili già esistenti.

## Ultima rilevazione di integrazione — 2 dicembre, 13:20 Europe/Rome

Il canone è `dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e` dopo il merge ordinario
di #366. [Prodotto](https://github.com/AndreaMarro/ardesia/actions/runs/46867655518)
e [corpus post-merge](https://github.com/AndreaMarro/ardesia/actions/runs/46867655223)
sono SUCCESS; il [controllo HTTPS](https://github.com/AndreaMarro/ardesia/actions/runs/46867655002)
è FAILURE perché il sito osservato serviva ancora `5d1dc8d…`. Nessun deploy
o indebolimento del controllo della versione è stato eseguito.

#368 e #369 sono PR aperte con verifiche remote in corso; le loro head
pubblicate sono rispettivamente `4153d7a7…` e `baefdfd4…`. Questo paragrafo
è una rilevazione datata, non uno stato live né un permesso di rilascio.
Prima di riprendere leggere i risultati correnti e i commenti in #367.

## Archivio di questo ingresso

Il [testo storico a `7f816f0`](https://github.com/AndreaMarro/ardesia/blob/7f816f01176d511f75e3c788e712177534661c62/officina-di-fisica/docs/START-HERE-20261202.md) resta consultabile, insieme allo [snapshot CI delle 02:05:59 del 2 dicembre, Europe/Rome](https://github.com/AndreaMarro/ardesia/blob/7f816f01176d511f75e3c788e712177534661c62/officina-di-fisica/docs/evidence/collection-continuity-20261202/ci/final-handoff-20261202.json). I riferimenti a candidata congelata, PR DRAFT e controlli in corso descrivono quella rilevazione; non assegnano il lavoro odierno.

## Prompt per una nuova chat

«Continua CRIC in AndreaMarro/ardesia. Leggi `officina-di-fisica/docs/START-HERE-20261202.md` dal branch canonico `officina-di-fisica`, la issue #367 e le PR pertinenti, incluse #368 e #369. Riconcilia head, writer, dipendenze e prove prima di scegliere la base. Segui il mandato del 2 dicembre: microcorsi acquistabili con promessa mantenibile al lancio, spiegazioni eccellenti, interfaccia semplice, libertà dei tutor, interoperabilità e sostenibilità. Lavora su un incremento verificabile senza duplicare autorità o attività; aggiorna mappa e handoff con fonti, SHA, esiti e limiti. Non ripartire dal runtime del ramo documentale storico.»
