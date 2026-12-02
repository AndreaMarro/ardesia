# CRIC — continuità del caso durante lo studio, 2 dicembre 2026

[Mappa centrale](../../START-HERE-20261202.md) · [Contratto](../../resource-cases.md) · [Lancio](../../LAUNCH-20261202.md) · [Handoff](../../HANDOFF-ASTRA-CLAUDE.md)

## Risultato e stato della consegna

**Correzione locale verificata e codice pubblicato nel branch isolato.**
Il riferimento al caso e alla raccolta accompagna ora il percorso
lezione → esempio → pratica → correzione → recupero, con ritorno allo stato
effettivo del modello. La prova parte dalla raccolta condivisa del docente e
usa il lettore e la pratica nativi, account e database temporanei.

| Identità | Valore |
| --- | --- |
| Branch locale | `fix/cric-collection-continuity-20261202` |
| Base del dossier | `0b1011119cc3816cc65e249e58b78227140046ca` |
| Commit locale del codice e dei test | `2194392c56e5a715b7087272f84b19ea4080a1bc` |
| Commit pubblico con tree identico | [`f997c703d90e0ffcaf539ea479b2de3345c6c0a7`](https://github.com/AndreaMarro/ardesia/commit/f997c703d90e0ffcaf539ea479b2de3345c6c0a7) |
| Tree di implementazione verificato | `e8a5fe01dc7030d9cdd00854079269f292fd726a` |
| Ricevuta e impronte | [manifest.json](manifest.json) |
| Stato remoto ricontrollato | [remote-state.json](remote-state.json), 2 dicembre 2026, 01:28 Europe/Rome |
| PR di prodotto | [#366](https://github.com/AndreaMarro/ardesia/pull/366), DRAFT; prima dell'aggiornamento era `5a590742485335e191dca2ecfbf53381224491bf`, leggere la nuova head e i suoi check |
| Canone osservato | `officina-di-fisica@7c29ccc18ad3b42ceecfca509ef57f786bd2c496` |

Il ramo scientifico resta `review/cric-converged-runtime@4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa`.
Le PR concorrenti #365 e #340 sono ancora aperte DRAFT alle head registrate;
non sono state modificate. Le modifiche non pubblicate nei worktree di altre
sessioni non sono osservabili. Prima del push rileggere head e ownership.

I test sono stati eseguiti sul working tree poi salvato nel commit indicato.
Il manifest lega i file committati alle prove; tutte le impronte runtime della
review indipendente coincidono. Il campo `head` del report nativo era ancora
la base durante l'esecuzione: **quel report non certifica il solo commit di
base**. L'ultimo collegamento della nuova suite al runner di CI ha ricevuto un
controllo sintattico; la CI completa sulla nuova head resta da eseguire.

## Difetto, scelta e comportamento

La raccolta forniva un link semplice alla lezione, senza trasferire il caso
originario. Il lettore funzionava ma non offriva un ritorno alla raccolta; da
quel punto esempio e pratica non potevano ricostruire i parametri preparati
dal tutor. Il [RED browser](red/report.json) riproduce l'assenza del link
«Torna alla raccolta» sulla base iniziale. [Screenshot prima](red/lesson-without-return.png).

Il nuovo [modulo di navigazione](../../../multidiscipline/static/js/risorse-contesto.js)
trasporta lo stato pubblico già definito da `cric.resource-case/1` e la route
facoltativa della raccolta. Il parser continua a passare i segmenti nativi ai
consumer; history e link mantengono il riferimento. La pratica ridisegna il
proprio `main` senza eliminare i due ritorni collocati sopra il contenuto.
Le condizioni vengono acquisite anche dopo modifiche non salvate e quando
si apre la lezione con clic centrale o si richiama il menu del link.

La scelta conserva una sola autorità per account, accessi, edizioni e
tentativi. Il link non concede un acquisto e non registra una competenza.
L'accesso a una lezione o a una run viene ancora deciso dal server. Una
raccolta revocata non si riapre; una copia già ottenuta dei parametri di uno
strumento pubblico mantiene il significato già documentato nel contratto.
L'uscita tramite la navigazione principale e il cambio sessione interrompono
il riferimento. Un caso esplicito sostituisce il precedente; non esiste una
preferenza globale «ultima raccolta» che contamini percorsi successivi.

La composizione aggiunge due hook controllati al checkpoint formativo in
`practice.js`; il modulo nativo rimane identico e `ui.js` ha un'unica istanza.
Gli alberi Git `static`, `content`, `server` ed `editorial` sono identici alla
base. Questo preserva le sorgenti scientifiche, ma non rende superflue le
prove del nuovo consumer composto.

## Verifiche eseguite

| Prova | Esito e perimetro | Evidenza |
| --- | --- | --- |
| JavaScript | 291 test PASS, inclusi 6 nuovi casi di confine del riferimento | [Log](javascript.log) |
| Contratti | TypeScript e 2 test PASS; client MCP ufficiale incluso, senza prova in ChatGPT/Claude/Gemini | [Log](contracts.log) |
| Casi e composizione | 16 test Python PASS: isolamento, revoca, idempotenza, schema, preservazione dati, hook e sintassi su base corrente e due SHA native esatte | [Log](python-resources.log) |
| Percorso raccolta/studio | 9 controlli PASS, 7 audit automatici senza violazioni rilevate, nessun errore JavaScript | [Report](green/report.json), [log](green/browser.log) |
| Compatibilità della pratica nativa | 4 scenari PASS: C1-Q027 formativo e reload, bozza C2-Q071/banco/ritorno, accessi, uscita senza contaminazione del nuovo percorso | [Report](native/report.json) |
| Review indipendente | Due problemi intercettati e risolti; bozza, logout durante lezione e banco, clic centrale verificati su runtime stabile | [Review](review/independent_review.md), [misure](review/current_context_review_report.json) |

Il percorso completo verifica il riferimento dopo ricarica e indietro/avanti
del browser, l'apertura da un'altra scheda, il ritorno al caso modificato e
la revoca della raccolta. Il confronto del ledger distingue la sola
navigazione dal tentativo realmente inviato. La prova nativa parte da zero e
registra **un solo tentativo ufficiale**; il caso Poiseuille in C1 è una fixture
tecnica del riferimento, non una nuova associazione editoriale fra argomenti.
Il recupero formativo locale e la
bozza non inviata non ne aggiungono altri. Gli altri account non ottengono
accesso alla run dal link pubblico.

Il test di compatibilità è ora richiamato da
[browser-architecture.mjs](../../../tests/browser-architecture.mjs), già
eseguito dalla CI di prodotto; non è un controllo manuale lasciato fuori dal
percorso di regressione.

### Revisione visiva circoscritta

Sono stati confrontati lo screenshot iniziale, la
[lezione desktop dopo la correzione](green/lesson-desktop.png) e il
[recupero a 390 px](green/recovery-390.png). I due ritorni sono leggibili,
separati dai materiali e coerenti con carta, inchiostro e tipografia esistenti;
il controllo automatico non rileva overflow. A 390 px entrano sulla stessa
riga. Non è stata introdotta una nuova identità grafica.

Il lettore mobile conserva un indice aperto lungo prima del titolo, e le
etichette interne del diagramma restano piccole: queste osservazioni non
vengono chiuse dal PASS funzionale. Gli audit riportano ancora controlli
`incomplete` di contrasto e/o corrispondenza fra etichetta e nome; non sono una
certificazione WCAG. WebKit, dispositivo fisico e tecnologie assistive non
sono stati provati per questo nuovo incremento. I ritorni sono in testa alla
pagina, senza comportamento sticky.

### Errori conservati e correzioni del collaudo

- Il primo avvio non raggiungeva l'app perché il wrapper Chromium locale era
  privo del binario: [errore d'ambiente](intermediate/browser-environment-failure.json).
  È seguito il RED reale con Chromium 158.0.8127.0. Il runtime di test è stato
  installato separatamente; dipendenze e lockfile del prodotto non cambiano.
- Una run nativa senza indice riprende dal primo quesito non risposto. Il
  primo ampliamento del test presumeva invece il quesito già corretto:
  [esito conservato](intermediate/unindexed-reload-assumption.json). Il test
  ora seleziona il quesito tramite il pager e attende route e rendering
  completati prima di ricaricare; è conservato anche il
  [tentativo con reload prematuro](intermediate/reload-before-routing-completed.json).
- La modifica di un parametro può azzerare il tempo secondo il modello
  nativo. L'ipotesi di un tempo invariato era errata:
  [esito conservato](intermediate/native-clock-reset-assumption.json). Il
  test confronta lo stato reale dei controlli prima e dopo il percorso.
- La review ha riprodotto perdita della bozza con un nuovo pulsante opzionale
  «Chiudi riferimento»: è stato rimosso. La
  [ricevuta del finding](review/close_reference_receipt.md) dichiara l'assenza
  di impronte antecedenti alla rimozione, senza inventarle. Il secondo finding
  sui link con parametri iniziali è risolto con acquisizione dello stato anche
  per clic centrale e menu contestuale.

## Riproduzione

Da `officina-di-fisica/`, con le dipendenze del package e Chromium disponibile:

```sh
npm test
npm run test:contracts
CRIC_COMPOSITION_REFS=7c29ccc18ad3b42ceecfca509ef57f786bd2c496,4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa python3 -m unittest tests.test_resource_cases tests.test_resource_composition -v
ASTRA_CHROME=/percorso/chromium node tests/browser-resources.mjs
ASTRA_CHROME=/percorso/chromium node tests/browser-resource-native-context.mjs
```

Le ref richieste devono essere disponibili nel clone. `ASTRA_RESULTS` può
indicare una directory distinta per ciascuna prova. I due test browser
usano server locali e database temporanei, senza account reali o pagamenti.
I programmi del reviewer sono conservati come provenienza dell'esecuzione
locale, con i percorsi di quell'ambiente; i test del package sono il percorso
portabile per la regressione.

## Ricerca collegata e limiti di rilascio

[Lancio](../../LAUNCH-20261202.md) contiene la riverifica del calendario
istituzionale e una rubrica più precisa per risposta breve, approfondimento,
figure e prove di apprendimento. Il [radar](../../RESEARCH-RADAR-20261202.md)
aggiunge fonti ufficiali OpenAI, Claude e Gemini, cambi di contratti e costi,
oltre a fonti pedagogiche e una scheda commerciale Alpha Test. La
[mappa recupero](../../RECOVERY-MAP-20261202.md) identifica codice concreto di
penna/PDF in Next con SHA, test, licenze e confini. L'
[indice delle fonti AI](research-source-index.json) conserva URL e provenienza
senza trasformare annunci o listini in benchmark CRIC.

**Non sono coperti:** approvazione editoriale, nuova validazione del corpus,
efficacia pedagogica sulle persone, compatibilità con host MCP, checkout reale,
integrazione canonica, deploy e prontezza complessiva del lancio. I quattro
difetti UX residui, il campione eccellente per ogni offerta e il perimetro
commerciale restano nel [piano P0](../../LAUNCH-20261202.md).

## Passaggio a GitHub

Il tentativo iniziale di scrittura tramite Git non disponeva di credenziali e
il POST diretto all'issue aveva ricevuto **401 Requires authentication**.
Durante la stessa sessione è divenuto disponibile il connettore GitHub
autenticato, che ha confermato il permesso di scrittura. Il codice è stato
pubblicato con le API Git: tree remoto `e8a5fe01dc7030d9cdd00854079269f292fd726a`,
identico al locale, commit pubblico `f997c703d90e0ffcaf539ea479b2de3345c6c0a7`.
Le SHA dei commit differiscono per metadati; contenuto e parent di base sono
verificati. Non sono stati trasferiti token o modificate autorizzazioni.

[Aggiornamento GitHub preparato](github-update.md) contiene il testo per #367 e
per continuare #366. Stato finale di commenti, candidata e CI nei rispettivi
thread e nelle ricevute successive: la creazione del branch non equivale a
integrazione canonica o deploy. Riutilizzare la PR di prodotto quando ownership
e head lo consentono; non crearne una copia, non sovrascrivere lavoro concorrente
e non attribuire i PASS storici alla nuova head.

## Aggiornamento: candidata e controllo remoto

La [ricevuta di pubblicazione e CI](CI-PUBLICATION-20261202.md) documenta
l'aggiornamento effettivo della PR #366 e dell'issue #367, i tree equivalenti,
il collegamento dal ramo documentale originario e il primo errore hygiene
su tre spazi finali. La correzione mantiene il controllo e conserva il FAIL.
Per lo stato successivo leggere la head e i run correnti della PR; questo
dossier non attribuisce automaticamente gli esiti di una head alla seguente.
