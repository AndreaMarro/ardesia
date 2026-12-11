# Review indipendente — ritorno al libro dalla prova C2

**11 dicembre 2026, 09:01:16 CET. Reviewer: c2_choice_test. Autore: mobile_journey_test.**

## Esito

**Nessun rilievo bloccante sulla correzione circoscritta.** La candidata conserva apertura e pagina del libro nella sessione del browser. Rispetta la chiusura volontaria e mantiene l'anteprima utilizzabile quando il salvataggio non è disponibile.

Base di integrazione: `b15805900b869be44abea4a886c00eddae567343`.

Runtime esaminato: `assets/anteprima.js`, SHA256 `d9375b6c1c8a7297b3af3f419cdb4857716cfcf58a637264b5721b0ff28005bc`.

## Verifiche svolte

Ho letto il controller completo, il delta dalla baseline `1c195678b7f3368262bc773243673c02fabc4e09639fff98de5fbdea02a27340`, il builder e i manifest. Il confronto dei due siti conferma **27 file**, con il solo `assets/anteprima.js` cambiato. Il build candidato coincide con il manifest.

| Aspetto | Valutazione |
| --- | --- |
| Prima visita pulita | Stato chiuso e nessuna scrittura iniziale. Il report dell'autore lo osserva in entrambi i motori. |
| Chiusura volontaria | Salva `opened:false`; il ritorno e il reload rispettano la scelta. |
| Ritorno C2 → libro e Back | I report dell'autore conservano le pagine 72 e 73, incluso Back e reload. |
| Valore invalido | Tipo booleano, intero e intervallo sono controllati prima del ripristino. Il caso fuori intervallo è provato dall'autore; JSON malformato provato indipendentemente. |
| Storage non disponibile | Le eccezioni sono gestite; i controlli restano utilizzabili. In questo caso il ritorno può perdere la posizione, come dichiara il commento del codice. |
| Separazione dei dati | Nel build la sola chiave utilizzata è `cric-book-preview:v1`, con soli `opened` e `index`. Nessun `clear`, risposta o dato di apprendimento. |
| JavaScript disabilitato | HTML e CSS sono invariati; le tre pagine e il percorso di ritorno restano raggiungibili. |

## Prova indipendente

Una sola controprova browser mirata, **Chromium 148, 390 × 844 px**, eseguita alle **09:00:04–09:00:05 CET**:

1. Impostazione di JSON malformato nella chiave del libro e valori sentinella estranei in sessionStorage e localStorage.
2. Apertura della landing: anteprima chiusa e utilizzabile, nessuna eccezione; il valore malformato non viene sovrascritto dalla sola visita e i valori estranei restano intatti.
3. Apertura del libro, passaggio alla pagina 73, chiusura volontaria e reload.
4. Libro ancora chiuso, `{opened:false,index:1}` salvato e valori estranei invariati.

**Esito PASS**, zero errori di pagina e zero richieste esterne. Protocollo e rapporto sono conservati in questa cartella.

## Ricevute dell'autore

La prima esecuzione conserva **11 PASS su 12 casi** e un FAIL del protocollo nella cattura noJS Chromium: attesa di stabilità dello scroll. Il suo codice originale e il rapporto sono conservati in `verification-first-attempt/`.

La correzione del protocollo usa lo scroll istantaneo per caricare le immagini native e filtri espliciti per eseguire soltanto il caso rimasto. Il follow-up noJS Chromium conclude **1/1 PASS**, con controller candidato invariato. Ho letto il diff dei due protocolli e il rapporto del follow-up; non ho ripetuto i dodici casi.

Non presentare la prima esecuzione come interamente riuscita: il dossier conserva l'errore e la sua risoluzione puntuale.

## Consegna e limiti

`review.json` fissa sedici input mediante percorso, dimensione e SHA256, distinguendo baseline, candidata, protocolli originali/correnti, report e controprova indipendente.

Questa review riguarda codice, build statico e prove browser isolate. Non attesta un telefono fisico, una sessione di abbonato, accettazione umana, integrazione o pubblicazione. Procedere con i gate ordinari e con la verifica dell'asset effettivamente servito dopo il rilascio. Il reviewer non ha modificato il prodotto, integrato o distribuito nulla.

Finalizzazione: 2026-12-11T09:02:55.844917+01:00. Letti anche README, ricevuta e manifest finale dell’autore; tutti i 25 membri del manifest corrispondono ai file presenti.
