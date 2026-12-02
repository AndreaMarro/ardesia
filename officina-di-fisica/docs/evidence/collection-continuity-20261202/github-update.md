# Testi preparati per gli aggiornamenti GitHub

L'accesso GitHub autenticato è diventato disponibile durante la sessione.
Riconciliare le head attuali con [remote-state.json](remote-state.json).
I testi seguenti descrivono
il commit di implementazione `2194392c56e5a715b7087272f84b19ea4080a1bc` e il
dossier nello stesso branch `fix/cric-collection-continuity-20261202`.
Il codice pubblico è `f997c703d90e0ffcaf539ea479b2de3345c6c0a7`, con tree
identico al locale; aggiungere all'invio la head pubblica del dossier.
L'esecuzione degli aggiornamenti va verificata nei thread, non dedotta da
questi testi preparatori. Verificare che i file siano pubblicati prima dei link.
Continuare la PR #366 se il confronto conferma ownership e integrazione
ordinaria; non crearne una copia e non usare force-push.

## Commento per #367

### Incremento P0: continuità fra raccolta, spiegazione e pratica

Riprodotto il difetto in Chromium: dalla raccolta la lezione si apriva senza
ritorno al caso o alla raccolta. La correzione locale è nel commit
`2194392c56e5a715b7087272f84b19ea4080a1bc`.

Il riferimento ora segue **raccolta → lezione → esempio → pratica nativa →
errore → recupero → stesso caso**, conservando parametri effettivi, ricarica,
cronologia e apertura in una nuova scheda. Sono verificati anche bozza non
inviata nel passaggio al banco, checkpoint formativo C1, accessi fra account,
revoca e cambio sessione. La navigazione non crea tentativi o padronanza.

- [Mappa centrale aggiornata](https://github.com/AndreaMarro/ardesia/blob/fix/cric-collection-continuity-20261202/officina-di-fisica/docs/START-HERE-20261202.md).
- [Ricevuta, RED/GREEN, review e limiti](https://github.com/AndreaMarro/ardesia/blob/fix/cric-collection-continuity-20261202/officina-di-fisica/docs/evidence/collection-continuity-20261202/README.md).
- [Contratto di navigazione](https://github.com/AndreaMarro/ardesia/blob/fix/cric-collection-continuity-20261202/officina-di-fisica/docs/resource-cases.md).
- [Ricerca AI/mercato/pedagogia](https://github.com/AndreaMarro/ardesia/blob/fix/cric-collection-continuity-20261202/officina-di-fisica/docs/RESEARCH-RADAR-20261202.md) e [recupero concreto penna/PDF da Next](https://github.com/AndreaMarro/ardesia/blob/fix/cric-collection-continuity-20261202/officina-di-fisica/docs/RECOVERY-MAP-20261202.md).

Prove locali: 291 test JavaScript, TypeScript e 2 contratti, 16 test Python;
9 controlli e 7 audit automatici nel percorso risorse, 4 scenari della pratica
nativa, review indipendente con due finding risolti. Nessun errore JavaScript
osservato. Gli audit `incomplete`, WebKit e la CI sulla nuova head restano
distinti dal risultato locale.

Nessuna modifica a corpus, modelli nativi, autorità del ledger o pubblicazione.
Nessun nuovo credito scientifico, approvazione editoriale o validazione
pedagogica. La continuità ha una correzione verificata; restano integrazione,
quattro difetti UX storici, qualità del perimetro pubblicabile e prova
commerciale completa. La data guida resta il **10 dicembre 2026**, con un'offerta
realmente erogabile e coerente con il secondo appello.

## Sezione da inserire nell'aggiornamento di #366

### Continuità del caso nel percorso di studio — 2 dicembre

Il link dalla raccolta perdeva il caso di origine entrando nella lezione.
Il consumer composto conserva adesso il riferimento nel lettore e nella
pratica nativi, con ritorno al caso effettivo e alla raccolta. La soluzione usa
il contratto pubblico già esistente e le autorità server; non aggiunge
persistenza didattica, grant o dipendenze LLM.

La prova reale copre errore e recupero, ricarica, browser history, apertura in
una nuova scheda, bozze del quesito, revoca e sessione cambiata. La nuova prova
del checkpoint formativo e del ritorno dal banco è inclusa nel runner di
prodotto esistente. Codice verificato localmente:
`2194392c56e5a715b7087272f84b19ea4080a1bc`; esiti e impronte nel dossier
`officina-di-fisica/docs/evidence/collection-continuity-20261202/`.

I check remoti devono essere eseguiti sulla head risultante dopo l'aggiornamento.
Restano separate la revisione scientifica, la qualità pedagogica, l'approvazione
editoriale e la pubblicazione. Le nuove prove Chromium non sono un PASS WebKit
o una certificazione WCAG completa.

### Blocco contratto per la descrizione della PR

Aggiornare l'unico blocco esistente dopo la riconciliazione; non duplicarlo.

<!-- ardesia-pr
{
  "version": 1,
  "owner": "AndreaMarro",
  "acceptance": "Preserve the same resource case and collection through native lesson, example, practice and recovery; keep drafts, history, access isolation and the existing learning ledger intact.",
  "verification": [
    {"command": "npm test", "evidence": "officina-di-fisica/docs/evidence/collection-continuity-20261202/javascript.log; 291 PASS on implementation 2194392c56e5a715b7087272f84b19ea4080a1bc"},
    {"command": "npm run test:contracts", "evidence": "officina-di-fisica/docs/evidence/collection-continuity-20261202/contracts.log; TypeScript and 2 PASS"},
    {"command": "python3 -m unittest tests.test_resource_cases tests.test_resource_composition -v", "evidence": "officina-di-fisica/docs/evidence/collection-continuity-20261202/python-resources.log; 16 PASS, including exact native composition refs recorded in manifest.json"},
    {"command": "node tests/browser-resources.mjs", "evidence": "officina-di-fisica/docs/evidence/collection-continuity-20261202/green/report.json; Chromium, 9 checks, 7 automated audits"},
    {"command": "node tests/browser-resource-native-context.mjs", "evidence": "officina-di-fisica/docs/evidence/collection-continuity-20261202/native/report.json; 4 native compatibility scenarios"}
  ],
  "depends_on": [],
  "risk": "Native source composition remains coupled to unique hooks; official product/scientific CI must run on the resulting head. WebKit for new journeys, full accessibility, editorial approval, pedagogical efficacy and publication are not certified by these local checks. Preserve concurrent branches and the single authoritative ledger."
}
-->
