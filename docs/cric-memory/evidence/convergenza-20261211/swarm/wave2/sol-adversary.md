# Revisione Ardesia–CRIC

Data (Europe/Rome): 2026-12-11T01:09:02+01:00

Modello: gpt-6.1-sol

Stato: rapporto del modello, revisione indipendente richiesta. Nessuna pubblicazione o approvazione umana.

# Rapporto critico — adattività e claim del diario

## Perimetro e giudizio sintetico

Letture effettuate:
- **`review/sol-adversary-1.txt`**, caratteri 0–4900: porzione esatta di `_sources/diario.js`, interrotta durante la costruzione della cronologia.
- **`review/sol-adversary-2.txt`**, caratteri 0–4446: porzione esatta di `_sources/diario.html`, corrispondente ai caratteri 1370–5816 del sorgente.

La prima lettura mostra il rendering frontend del diario; la seconda il markup della sua anteprima nella landing. Non sono stati esaminati backend, contratti dei dati, immagini, video, script dell’anteprima o comportamento nel browser. **L’anteprima è quindi valutata attraverso il suo HTML, non mediante una verifica visiva o interattiva.**

**Esito:** il frontend rappresenta un recupero condizionato dalle evidenze ricevute, ma il campione non dimostra un algoritmo adattivo di apprendimento. La landing presenta correttamente dati inventati, ma la sequenza narrativa rischia di far coincidere ripetizione dello stesso problema, autonomia, trasferimento e riuscita differita: sono evidenze distinte.

## 1. Che cosa è effettivamente rappresentato

| Passaggio | Evidenza leggibile | Limite |
|---|---|---|
| Errore → proposta di recupero | Titolo, categoria, `diagnosis`, risorse e `entry.next.reason` vengono mostrati nella scheda. | La selezione del passaggio e la formazione della diagnosi non compaiono. |
| Recupero → nuovo tentativo | Sono previsti collegamenti a prerequisito, spiegazione e modello; un pulsante di riprova compare con `retryAvailable`. | Non sono visibili né l’esecuzione del tentativo né la scelta del quesito. |
| Aiuto → risposta successiva con supporto | La cronologia usa `assisted`, `hints` e `observed.assistedAfter`. | La definizione e la rilevazione degli aiuti non sono leggibili. |
| Aiuto → invito alla verifica autonoma | `showRetry` considera, fra l’altro, una correttezza assistita senza trasferimento registrato. | L’invito non prova che il tentativo successivo sia autonomo. |
| Stessa famiglia → famiglia diversa | `transferAt` produce la dicitura «Risposta autonoma su una famiglia diversa». | Non sono visibili tassonomia delle famiglie, correttezza richiesta e criteri di classificazione. |
| Ripasso → riuscita differita | `reviewedAt` e `delayedAt` producono messaggi distinti; quest’ultimo parla di un’ulteriore famiglia risolta autonomamente a distanza. | Mancano soglia temporale, evento di riferimento e criterio di riuscita. |
| Esercizio nuovo → già incontrato | `retryFresh` controlla l’avviso «Hai già incontrato questo esercizio». | Non è leggibile come sia determinata la familiarità. |

L’adattività osservabile è dunque **adattamento della presentazione e delle azioni disponibili a campi ricevuti**. Non è possibile attribuire le decisioni a un backend specifico: potrebbero essere prodotte da codice non letto, dati dimostrativi o altro. Non sono dimostrati pianificazione automatica, persistenza o efficacia sperimentale.

## 2. Problemi e interventi

### P1 — La landing confonde ripetizione e trasferimento
**Gravità: alta**, perché può alterare il significato educativo attribuito alla progressione.

**Fonte e porzione:** `review/sol-adversary-2.txt`, didascalia «Quattro tentativi dimostrativi sullo stesso problema», timeline e trascrizione. In confronto, `review/sol-adversary-1.txt`, cronologia con `transferAt` e `delayedAt`, parla di famiglie diverse.

**Difetto:** la landing descrive una ripetizione dello stesso problema. Questo può documentare una prestazione su un esercizio già visto, non il trasferimento a un’altra famiglia. Non è dimostrato che l’esempio e gli stati del prodotto abbiano la stessa semantica.

**Copy proposto, coerente con il materiale leggibile:**
> Quattro tentativi dimostrativi sullo stesso problema. Ripeterlo senza suggerimenti e dopo alcuni giorni descrive queste prestazioni; non dimostra, da solo, di saper risolvere problemi diversi.

Se invece la dimostrazione contiene davvero famiglie diverse, occorre correggere didascalia, timeline e trascrizione, identificando i quesiti effettivi.

**Verifica necessaria:** confrontare ogni tentativo con identificativo, edizione, famiglia, risposta, aiuti e data; controllare anche la coerenza di screenshot e video.

### P2 — «Autonoma» ha una base osservativa non esplicitata
**Gravità: alta**, perché assenza di aiuto registrato e autonomia non sono equivalenti.

**Fonte e porzione:** `review/sol-adversary-1.txt`, array `history`: `entry.assisted ? … : 'Risposta iniziale autonoma.'`; `review/sol-adversary-2.txt`, stato «In autonomia» spiegato con «senza suggerimenti».

**Difetto:** nel rendering, qualsiasi valore falso o mancante di `assisted` conduce alla dichiarazione di autonomia. Anche un dato valido di “nessun suggerimento aperto” non esclude consultazioni precedenti della soluzione o aiuti esterni.

**Intervento preciso:**
- distinguere esplicitamente `true`, `false` e dato assente;
- usare, quando questo è il solo dato disponibile:
  > Nessun aiuto registrato dalla piattaforma in questo tentativo.
- per il dato assente:
  > Informazione sugli aiuti non disponibile.

Nella landing, sostituire «In autonomia» con **«Senza suggerimenti registrati»**, salvo disponibilità di un criterio più completo e dichiarato.

**Verifica necessaria:** provare record con `assisted` vero, falso e assente; tentativi con soluzione già consultata; suggerimenti aperti prima del nuovo tentativo.

### P3 — Il tempo trascorso non dimostra consolidamento né pianificazione
**Gravità: media**, perché il campione non promette esplicitamente efficacia, ma può suggerire una progressione più forte dei dati mostrati.

**Fonte e porzione:** `review/sol-adversary-2.txt`, timeline del 2, 4, 6 e 9 dicembre e voce «Riuscito a distanza»; `review/sol-adversary-1.txt`, messaggi basati su `reviewedAt` e `delayedAt`.

**Difetto:** la landing descrive una ripresa dopo alcuni giorni; il frontend non mostra come sia calcolata la distanza né se siano avvenuti ripassi intermedi. Inoltre `reviewedAt` produce «Ripasso con risposta corretta», senza precisare aiuti e intervallo.

**Copy proposto per l’esempio:**
> **Ripreso dopo tre giorni**
> Nell’esempio il problema viene affrontato di nuovo il 9 dicembre, dopo il tentativo del 6. Questa sequenza illustrativa non misura il mantenimento nel lungo periodo.

Per il prodotto, mostrare separatamente correttezza, aiuti, famiglia e intervallo solo quando disponibili.

**Verifica necessaria:** testare stesso giorno, cambio di giorno a pochi minuti di distanza, intervalli diversi, ripassi intermedi, risposte differite errate o assistite. Non assegnare uno stato differito sulla sola presenza di una data.

### P4 — La diagnosi è cauta nel prodotto, più assertiva nella landing
**Gravità: media**, per il rischio di attribuire una causa cognitiva non accertata.

**Fonte e porzione:** `review/sol-adversary-1.txt`, `entry.diagnosis` e avvertenza «non una causa accertata»; `review/sol-adversary-2.txt`, «Il primo tentativo fa emergere l’errore sulle unità».

**Fatto positivo:** il prodotto distingue esplicitamente indicazione associata al quesito e causa dell’errore. È una cautela da preservare.

**Difetto:** il campione non mostra la risposta iniziale dell’esempio: non consente di verificare se essa sostenga davvero l’attribuzione alle unità.

**Copy proposto:**
> Il primo tentativo non è corretto. Il diario propone di controllare la conversione delle unità: è un passaggio da verificare, non una causa accertata dell’errore.

**Verifica necessaria:** usare risposte errate dovute a sottrazione, bilancio delle portate, omissioni e conversione; verificare che non ricevano tutte una diagnosi causale sulle unità.

### P5 — Dati incompleti possono generare messaggi incoerenti
**Gravità: media, come rischio di robustezza; non è un guasto runtime accertato.**

**Fonte e porzione:** `review/sol-adversary-1.txt`, controlli `!== null` nella cronologia, `Number.isFinite(...)` in `showRetry` e accessi diretti a `entry.observed` e `entry.next`.

**Difetto potenziale:** un timestamp assente o non numerico può superare `!== null` ma fallire `Number.isFinite`, producendo rami incoerenti. Il contratto dei dati e la funzione `date` non sono stati letti.

**Intervento preciso:** validare i dati prima del rendering e adottare un solo criterio per timestamp validi; trattare separatamente dato mancante, stato non raggiunto e dato invalido. Non convertire assenze in risultati positivi.

**Verifica necessaria:** fixture con `null`, campo omesso, stringa, numero non valido e oggetti obbligatori mancanti; confrontare cronologia e azioni mostrate.

## 3. Controprove prioritarie

1. **Stesso quesito, corretto subito dopo la soluzione:** non deve diventare prova di trasferimento o mantenimento.
2. **Quesito diverso, stessa famiglia:** deve restare distinto dal trasferimento tra famiglie.
3. **Famiglia diversa, risposta errata senza aiuti:** la diversità non basta a documentare una riuscita.
4. **Risposta corretta dopo giorni, con indizi:** deve restare una riuscita assistita, non autonoma.
5. **Esercizio già visto:** l’avviso di familiarità deve comparire ovunque venga proposta la riprova, senza presentarla come verifica su materiale nuovo.
6. **Errore risolto con un solo aiuto:** verificare se `entry.next` cambi davvero e secondo quale regola nel codice non letto. Il renderer, da solo, non lo dimostra.

## 4. Qualità del codice e limiti conclusivi

Nel campione frontend sono leggibili funzioni separate per destinazioni, azioni e schede, oltre a numerosi usi di `esc`. La funzione `card` concentra però rendering e condizioni di presentazione: estrarre decisioni pure, verificabili con fixture, faciliterebbe il controllo delle transizioni. Non è una certificazione di SOLID, sicurezza, architettura o scalabilità dell’applicazione.

Nella **landing** sono presenti markup per salto al contenuto, navigazione etichettata, sottotitoli e trascrizione. Non ne sono verificati funzionamento, completezza o accessibilità runtime. La **lavagna** non è inclusa nelle letture e non viene valutata.

La correzione prioritaria è rendere esplicito **che cosa è stato osservato e che cosa non ne segue**: aiuti registrati non equivalgono ad autonomia, ripetizione non equivale a trasferimento, intervallo temporale non equivale a consolidamento, risposta errata non equivale a diagnosi causale.

## Ricevuta delle letture effettive

- review/sol-adversary-1.txt — SHA256 `9927e37c9bd95c7756bb9f82c14f5ba97a10c6b845783d5d70444f8efcc643bf`; offset 0, caratteri 4900.
- review/sol-adversary-2.txt — SHA256 `cb01d5ba7d8232ec4dd36793006c3530c3998992f7c027b534054629b685e2e8`; offset 0, caratteri 4446.
