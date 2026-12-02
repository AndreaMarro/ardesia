# Lettore CRIC: indice responsive e continuità

**Incremento del 2 dicembre 2026**, base canonica
`3c31fe930efe7ab6cc62a15d8894df9735bdc234`, branch
`fix/cric-reader-index-20261202`. Stato remoto e integrazione si leggono
nella [issue #367](https://github.com/AndreaMarro/ardesia/issues/367).
Questo dossier documenta le prove locali sui file identificati dalle impronte;
non assegna quei PASS a una futura SHA o al sito pubblico.

## Problema riprodotto e risultato

Il lettore aveva già un indice nativo richiudibile: chiuso all'arrivo fino a
640 px, aperto da 641 px. Il vecchio screenshot del recupero mobile veniva
prodotto aprendo prima la lezione a 1280 px e restringendo poi a 390 px.
Il default era valutato soltanto nel rendering iniziale. È questo cambio di
larghezza a lasciare l'indice esteso, non ogni apertura da telefono.

Il consumer composto aggiorna **lo stesso indice** quando cambia il layout.
Un'apertura o chiusura esplicita rimane la scelta dell'utente nella pagina
corrente; ricaricare la pagina ripristina il default responsive. Se il focus
è nell'indice, compreso il summary, la chiusura automatica attende che ne esca.
Il ritorno dal banco conserva scelta, DOM, passaggio di lettura e focus,
riattivando il comportamento responsive. Non si aggiungono preferenze,
percorsi obbligatori, stati di apprendimento o un secondo lettore.

| Misura sulla stessa C2-L008 | Base | Correzione |
|---|---:|---:|
| Inizio del titolo dopo resize a 390 px | 771,328 CSS px | 335,422 CSS px |
| Altezza dell'indice a 390 px | 477,906 CSS px | 42 CSS px |
| Inizio del titolo dopo resize a 320 px | 771,328 CSS px | 335,422 CSS px |
| Overflow orizzontale della pagina | 0 | 0 |

Misure locali, con caso pubblico nella query, Chromium **158.0.8127.0** e
viewport alta 844 px. Non misurano comprensione, conversione o prestazioni
su telefoni fisici. Il contenuto e la tipografia della lezione non cambiano.

[Prima a 390 px](baseline/reader-390.png) · [Dopo a 390 px](green/reader-390.png) ·
[Prima a 320 px](baseline/reader-320.png) · [Dopo a 320 px](green/reader-320.png).

## Codice, contratto e prove

- [Helper circoscritto](../../../multidiscipline/static/js/lettore-indice.js):
  scelta associata al DOM in WeakMap, media query, focus differito e disposer.
- [Composizione](../../../multidiscipline/frontend.py): due ancore esatte,
  installazione iniziale e ripristino del fragment; asset nella whitelist
  esistente. `ui.js` rimane condiviso.
- [Contratto del lettore](../../verifica-prodotto/lettura.md#indice-responsive-nel-consumer-cric--2-dicembre-2026).
- [Prova browser](../../../tests/browser-reader-index.mjs): server composto
  e SQLite temporanei, input reali, nessuna risposta HTTP o DOM sostitutivi.
- [Ancore mancanti/ambigue](../../../tests/test_reader_index_composition.py)
  e [composizione/sintassi completa](../../../tests/test_resource_composition.py).
- [Runner CI esistente](../../../tests/browser-architecture.mjs): include la
  nuova prova nel collaudo di prodotto; l'aggiunta non modifica i gate.

**Baseline corretta: 6 PASS, 4 FAIL. GREEN: 10/10 PASS.**
[Baseline](baseline/report.json), [GREEN](green/report.json),
[review indipendente](independent-review.md). Lo stesso script è stato usato
prima e dopo il fix. Copre entrambi i lati del breakpoint, Enter/Space,
focus, scelta esplicita, due ritorni dal banco con il terzo passaggio
conservato, uscita verso il corso, concentrazione e stampa.

La prova confronta anche le impronte dei sorgenti e i registri: zero nuove
letture, tentativi, run o eventi di laboratorio; **991 heads e 991 versions
identici** nella fixture. Le preferenze di concentrazione sono azioni
esplicite del test e non fanno parte del confronto dei registri didattici.

La [regressione nativa](native-regression/report.json) ripete quattro scenari:
C1-Q027 con recupero, bozza numerica C2-Q071 → banco → ritorno, accesso
negato a ospite/altro account, uscita deliberata dal contesto. È una prova
distinta: il primo tentativo errato C1 è intenzionale e registrato dal test;
non attribuire a questa esecuzione lo zero tentativi del test dell'indice.

[Riepilogo degli altri controlli locali](local-checks.json): otto test Python
di composizione/sintassi e 291 test Node superati. Non è il replay del corpus
scientifico. I sottoalberi nativi `static`, `server`, `content`, `editorial`
restano identici alla base; modelli, chiavi e pubblicazione non sono modificati.

## Errori della prima fixture, conservati

Il [primo tentativo](first-test-attempt/report.json) contiene il finding reale
insieme a errori del nuovo test: `goto()` verso lo stesso hash non ricreava il
DOM, il primo link del banco era nascosto nel terzo passaggio e il nome della
modalità concentrazione era errato. È conservato come tentativo non valido
per il conteggio dei difetti di prodotto. La fixture corretta apre una pagina
nuova, sceglie il link realmente visibile e usa l'etichetta effettiva. Anche
l'uscita dal lettore attende il distacco effettivo, non il vecchio `aria-busy`.
Le quattro regressioni responsive rimangono sulla base dopo queste correzioni.

## Decisioni, fonti e limiti

L'alternativa di un secondo indice o di una nuova preferenza persistente è
scartata: il controllo nativo e la scelta locale sono sufficienti. Un solo
listener di media query è attivo nella pagina; il disposer precede il distacco
del fragment e protegge microtask già accodate. Il riattacco è esplicito, non
affidato a un observer globale. Nessun toggle sintetico o scrittura didattica.

Fonti primarie consultate il 2 dicembre: [HTML Standard, details/summary](https://html.spec.whatwg.org/multipage/interactive-elements.html#the-summary-element)
per il controllo nativo e la sua attivazione; [MDN, MediaQueryList change](https://developer.mozilla.org/en-US/docs/Web/API/MediaQueryList/change_event)
per notifiche e listener. La correttezza nel consumer è dimostrata dalle
prove sopra, non dedotta dalla sola documentazione delle API.

Non verificati qui: lettore di schermo, telefono fisico, efficacia pedagogica,
nuove edizioni, offerta reale o distribuzione HTTPS. **«Torna al caso» non è
«Torna al quesito»:** il ritorno esplicito dal recupero alla run e il contenitore
C6 richiedono un incremento successivo con autorizzazione della run e prove
proprie. Questa correzione non aggiunge una run privata alla query pubblica.

Comandi riproducibili, dal package:

```sh
ASTRA_CHROME=/path/to/chromium node tests/browser-reader-index.mjs
ASTRA_CHROME=/path/to/chromium node tests/browser-resource-native-context.mjs
python3 -m unittest tests.test_reader_index_composition tests.test_resource_composition tests.test_commerce_composition -v
npm test
```

Usare una nuova directory `ASTRA_RESULTS` per ogni esecuzione. Il
[manifest](manifest.json) conserva le impronte degli artefatti di questa
consegna; i risultati futuri devono avere ricevute proprie.
