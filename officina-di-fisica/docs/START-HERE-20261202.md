# START HERE — CRIC: continua dal canone di prodotto


## Prosecuzione corrente — lettore, HTTPS e campione completo

Il [raccordo aggiornato](evidence/reader-followthrough-20261202/README.md) collega [#370](https://github.com/AndreaMarro/ardesia/pull/370), [#371](https://github.com/AndreaMarro/ardesia/pull/371), prove e limiti. In questo snapshot le PR sono ancora aperte. Dopo una partenza ritardata, per #371 sono comparsi due gruppi di esecuzioni sulla stessa head: distinguere i run correnti da quelli annullati dalla concorrenza. La candidata non è ancora dichiarata integrata. [Mappa della candidata](https://github.com/AndreaMarro/ardesia/blob/f4e43d92f2568f452ea17f3b9a4c81f31f5f7dbc/officina-di-fisica/docs/START-HERE-20261202.md).

La [proposta Q071 completa](evidence/gold-complete-20261202/README.md) ha ora anche una [prova del consumer studente](evidence/gold-student-consumer-20261202/README.md) successiva e distinta: nove passaggi, nove formule, due figure e due limiti concreti del ritorno. Importazione/promozione solo nella fixture temporanea; nessuna nuova edizione reale o approvazione umana. [Review](evidence/gold-student-consumer-20261202/independent-review.md), [mappa del futuro ritorno run/C6](evidence/reader-followthrough-20261202/recovery-return-plan-20261202.md).

Il canone osservato resta 3c31fe9…; #366/#368/#369 sono integrate. Le sezioni seguenti documentano la precedente consegna e non assegnano gli esiti ai nuovi commit. I riepiloghi pertinenti delle chat recenti sono stati recuperati; non sono trascrizioni integrali e non approvano le ipotesi commerciali. Il runtime di questo ramo documentale resta storico.

**Apri la [mappa del branch `officina-di-fisica`](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/docs/START-HERE-20261202.md) e il [coordinamento in #367](https://github.com/AndreaMarro/ardesia/issues/367).** Sono i punti di ingresso per riprendere il lavoro. Questo ramo `docs/cric-launch-radar-20261202` conserva uno snapshot storico: non usarne il runtime come base per nuove implementazioni o attribuirgli le prove dei successori.

Per le prove terminali d’integrazione, il campione Q071, il confronto con le piattaforme e l’inventario delle capacità MCP effettive, leggere anche il [dossier di raccordo del 2 dicembre](evidence/launch-followthrough-20261202/README.md). Le proposte editoriali lì raccolte non sono nuove edizioni già pubblicate nell’app.

## Dove leggere adesso

| Ambito | Riferimento |
|---|---|
| Prodotto integrato, direttiva del 2 dicembre e ordine di lettura | [Mappa canonica](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/docs/START-HERE-20261202.md), [mandato di lancio](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/docs/LAUNCH-20261202.md) e [istruzioni del package](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/AGENTS.md). Il canone CRIC è `officina-di-fisica`, non `main`. |
| Continuità caso → studio → pratica → ritorno | [PR #366](https://github.com/AndreaMarro/ardesia/pull/366) e relativo dossier, raggiungibile dalla mappa canonica. |
| Fruizione dei banchi live su mobile | [PR #368](https://github.com/AndreaMarro/ardesia/pull/368): head effettiva, diff, review e controlli. La [ricevuta a `4153d7a`](https://github.com/AndreaMarro/ardesia/blob/4153d7a7f080d4bbe9f3d74205a5ee208006a0be/officina-di-fisica/docs/evidence/live-bench-usability-20261202/README.md) identifica la prima candidata pubblicata. |
| Promessa dell’offerta, ricevuta e recupero Studio/MathLive | [PR #369 integrata](https://github.com/AndreaMarro/ardesia/pull/369), che include #368; [mappa della candidata baefdfd](https://github.com/AndreaMarro/ardesia/blob/baefdfd46e10d04e9a1d5b15006659140b038643/officina-di-fisica/docs/START-HERE-20261202.md) e [dossier commerciale](https://github.com/AndreaMarro/ardesia/blob/baefdfd46e10d04e9a1d5b15006659140b038643/officina-di-fisica/docs/evidence/commerce-promise-20261202/README.md). Le prove del primo incremento non certificano queste modifiche successive. |
| MCP e provider effettivamente presenti | [Ricognizione del codice](evidence/launch-followthrough-20261202/current-interop/README.md): 18 file con impronte; adapter editoriale stdio, sorgenti seed/snapshot, autorità e limiti. Nessuna nuova integrazione o prova di provider. |
| Ricerca su mercato, AI, e-learning e progetti precedenti | [Radar](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/docs/RESEARCH-RADAR-20261202.md) e [mappa dei recuperi](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/docs/RECOVERY-MAP-20261202.md). Gli addendum ancora in PR vanno letti dalla revisione indicata nel coordinamento. |

Prima di scrivere, verificare head, attività concorrenti, ownership e dipendenze delle PR. Un risultato appartiene alla SHA e al tree documentati: integrazione tecnica, distribuzione online, valutazione pedagogica e approvazione/pubblicazione dei contenuti restano verifiche distinte. Conservare una sola autorità per stato, accessi e pubblicazione, il funzionamento essenziale ZERO-LLM, la libertà dei tutor e i contratti interoperabili già esistenti.

## Consegna finale — 2 dicembre 2026

Il canone è `3c31fe930efe7ab6cc62a15d8894df9735bdc234`, tree
`fc7400d470f627c650d76eb1bfd7a9bc25f14171`. #369 è MERGED con merge
ordinario; #368 è MERGED indirettamente. Le due head sono antenate del
canone effettivo e non vanno reintegrate.

**CI post-merge terminale, riletta alle 14:37 Europe/Rome: 14/14 check
SUCCESS, nessun pendente o failure nei due workflow avviati.**
La [ricevuta finale](evidence/launch-followthrough-20261202/ci/pr369-post-merge-final.json)
legge nei log della nuova SHA 26/26 controlli usability e 11/11 commerciali
PASS; il corpus ha renderizzato 219/219 anteprime senza errori. I 991
pubblicati restano invariati, humanApproval è NOT_RUN e newlyPublished è 0;
nessun sorgente o figura DRAFT nel pacchetto. Ricevute pre-merge e iniziali
restano congelate e distinte.

**HTTPS NOT_RUN sulla nuova SHA per i filtri di percorso.** Il dispatch
attuale lascia vuota la SHA attesa: la prova della distribuzione dovrà
vincolare `OFFICINA_COMMIT_ATTESO` e registrare la versione servita.
Il precedente FAIL HTTPS #366 è storico. Nessun deploy o pagamento reale
è stato eseguito.

**Qualità del campione:** [testo e figure proposti per Q071](evidence/launch-followthrough-20261202/gold-proposal/README.md),
con [baseline e revisione nell’anteprima autore reale](evidence/launch-followthrough-20261202/gold-reader-preview/README.md).
La misura del grafico a 320 px passa da 13,099 a 14,555 CSS px; a 390
raggiunge 18,218. Il delta è solo tipografico, con review indipendente.
La prova riguarda le due figure nella copia di lavoro, non l’intero testo
nuovo o una pagina studente pubblicata; v1 ed edizioni restano invariate.

**Riuso concreto:** [MCP/provider già presenti](evidence/launch-followthrough-20261202/current-interop/README.md)
e [Next/Studio: fonti, licenze dichiarate e dipendenze operative](evidence/launch-followthrough-20261202/reuse-provenance/README.md).
Un solo esperimento proposto: MathLive con asset locali → LaTeX → KaTeX
CRIC esistente; nessun porting o nuova dipendenza di lancio già adottati.

Per riprendere: [dossier e cinque priorità](evidence/launch-followthrough-20261202/README.md),
[NEXT](../../docs/ops/NEXT-SESSION-PROMPT.md), ultima voce del
[RUNLOG](../../docs/ops/ARDESIA-RUNLOG.md) e [#367](https://github.com/AndreaMarro/ardesia/issues/367).
Riconciliare i ref prima di scrivere. Alla rilevazione finale resta aperta
soltanto #340 DRAFT; il ramo scientifico avanzato è ancora a `4e9a37e…`.
Questo ramo è documentale: il nuovo lavoro applicativo parte dal canone,
non dal suo runtime storico.

## Archivio di questo ingresso

Il [testo storico a `7f816f0`](https://github.com/AndreaMarro/ardesia/blob/7f816f01176d511f75e3c788e712177534661c62/officina-di-fisica/docs/START-HERE-20261202.md) resta consultabile, insieme allo [snapshot CI delle 02:05:59 del 2 dicembre, Europe/Rome](https://github.com/AndreaMarro/ardesia/blob/7f816f01176d511f75e3c788e712177534661c62/officina-di-fisica/docs/evidence/collection-continuity-20261202/ci/final-handoff-20261202.json). I riferimenti a candidata congelata, PR DRAFT e controlli in corso descrivono quella rilevazione; non assegnano il lavoro odierno.

## Prompt per una nuova chat

«Continua CRIC in AndreaMarro/ardesia. Leggi `officina-di-fisica/docs/START-HERE-20261202.md` dal branch canonico `officina-di-fisica`, la issue #367 e le PR pertinenti, incluse #368 e #369. Riconcilia head, writer, dipendenze e prove prima di scegliere la base. Segui il mandato del 2 dicembre: microcorsi acquistabili con promessa mantenibile al lancio, spiegazioni eccellenti, interfaccia semplice, libertà dei tutor, interoperabilità e sostenibilità. Lavora su un incremento verificabile senza duplicare autorità o attività; aggiorna mappa e handoff con fonti, SHA, esiti e limiti. Non ripartire dal runtime del ramo documentale storico.»
