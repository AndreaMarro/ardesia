# Prova C2: scelta, conservazione del tentativo e nuovo ragionamento

**Registrazione: 11 dicembre 2026, 08:55 CET. Responsabile: c2_choice_test; integratore: root.**

## Esito e perimetro

Due percorsi browser riusciti: **Chromium 148 a 320 × 740 px** e **WebKit a 390 × 844 px**, sul runtime pubblicato `bbcac2884df669871c2f19eaed1df1f004d672d0`. La prova usa un server localhost e utenti sintetici. Non costituisce una sessione di abbonato reale o un test con una persona.

Il browser ha usato il consumer studente `studente.html`, la normale API, il diario v2 e la persistenza SQLite esistente. Nessun mock HTTP. Il codice non è stato modificato. La #424 è estranea a questi risultati.

| Criterio richiesto | Osservazione |
| --- | --- |
| Il consiglio spiega perché compare | La scheda conserva quesito, versione e risposta errata; a 5 minuti spiega di ricostruire il passaggio, a 15 minuti propone un nuovo caso dello stesso livello. La categoria è esplicitamente presentata come indicazione del quesito, non causa accertata del singolo errore. |
| Lo studente può scegliere | I tre aiuti C2 sono facoltativi. Il test non ne sceglie nessuno, torna al quaderno e riapre il diario. |
| Lasciare il recupero non cancella il tentativo | Dopo il ritorno e il reload, hash di run e tentativo originale identici, inclusi risposta, versione, aiuti e timestamp. |
| Il nuovo problema cambia ragionamento | Il diario seleziona Q041 dopo Q044: da portata di un ramo senza accumulo a volume accumulato nel tempo. |
| Anche il nuovo tentativo può essere lasciato e ripreso | Apertura del retest, ritorno al quaderno, reload e riapertura mantengono sia la run nuova senza risposta sia il tentativo originale. |
| La risposta successiva non riscrive l'errore | Risposta corretta 3 L al retest; Q044 con risposta errata 18 resta identico e presente nel diario. |

**Limite dell'interfaccia:** non esiste un comando chiamato «Salta per ora». La libertà di non seguire il consiglio è stata verificata usando **Torna al quaderno**. Questo non memorizza una preferenza di rinvio né nasconde il consiglio.

## Il confronto didattico

| | Q044 v1 — Un ramo laterale non misurato | Q041 v1 — Un recipiente si riempie |
| --- | --- | --- |
| Dati | Ingresso 36 mL/s; prima uscita 840 mL/min | Ingresso 9 L/min; uscita 5 L/min; intervallo 45 s |
| Incognita | Portata della seconda uscita | Volume accumulato |
| Modello | Bilancio del raccordo in regime stazionario, senza accumulo | Bilancio di volume con accumulo e portate costanti |
| Passaggi | 840/60 = 14 mL/s; Q₂ = 36 − 14 = 22 mL/s | Qnetta = 9 − 5 = 4 L/min; 45 s = 0,75 min; ΔV = 4 × 0,75 = 3 L |
| Cosa cambia | Si trova una portata imponendo accumulo nullo | Si calcola l'accumulo moltiplicando la portata netta per il tempo |

Il test invia deliberatamente **18** al primo problema; questo numero non dimostra quale ragionamento abbia fatto lo studente. La UI presenta le alternative «Le unità di misura», «La ripartizione fra i rami» e «Non so ancora», senza ricavare una diagnosi certa dal numero.

La distinzione tra famiglie è verificata nel contenuto di questi due problemi, non dedotta soltanto dagli ID. Il filtro del motore usa il campo `family`; questa prova singola non certifica la diversità didattica di ogni coppia nel catalogo.

## Provenienza e integrità

La fixture è stata creata in una cartella temporanea vuota con lo schema SQL del commit e le sole tabelle **heads** e **versions.id/v/payload** del backup storico verificato delle 04:50. Non sono stati copiati utenti, sessioni, risposte o ordini reali. Nessun `initialize`, nessun `--provision`, nessuna scrittura in produzione.

I due payload coincidono, byte per byte, con la snapshot di produzione letta dall'incaricato subscriber_content_audit alle **08:49 CET**; il suo confronto è registrato alle **08:50:55 CET**. Questo raccorda il contenuto, non gli account.

| Payload | SHA256 |
| --- | --- |
| C2-Q044 v1 | `f77b6f9e93d611a9bf24b2f0eb9c9f8d6da0c82c8d5c814b3aaffe1d2c102a14` |
| C2-Q041 v1 | `db454922d8ac95993eb8a58291ba0161511903c18fda0ea01e5b99c3bec10183` |

La ricevuta di chiusura delle **08:52:20 CET** conferma **991 heads e 991 versioni invariati**, tanto nella copia del contenuto quanto nel backup sorgente. SHA256 del backup prima e dopo: `1ea749038b218494425fd1747cc88aa3562cf748cc43ea21930a40bd48f10c4e`.

## Prove conservate

- `behavior-test.mjs`: protocollo browser, con vera navigazione, invio risposta e confronto delle righe persistite.
- `behavior-report.json`: risultati completi dei due profili, motivazioni visibili, tentativi e limiti.
- `fixture-receipt.json`: origine del contenuto e nove file runtime confrontati col commit.
- `closure-receipt.json`: integrità finale, due PASS, zero errori di pagina e zero richieste esterne.
- `c2-content-binding.json`: confronto con i due hash della snapshot live corrente.
- Sei screenshot finali, tre per profilo: errore, consiglio e nuovo ragionamento.
- `first-attempt-stale-access/`: primo FAIL del protocollo, mantenuto integralmente. Dopo il grant sintetico esterno al frontend, la SPA conservava lo stato precedente e mostrava l'anteprima. La prova corretta ricarica lo stato dopo il grant; non è stato necessario modificare il prodotto.

I timestamp grezzi ISO nei report browser sono UTC; le date esposte in questa nota sono Europe/Rome. Il server temporaneo è stato arrestato dopo la chiusura.

## Limiti interpretativi

La risposta successiva corretta produce nel modello un'osservazione su una famiglia diversa senza aiuti registrati. **Non dimostra autonomia generale, comprensione duratura o trasferimento dell'apprendimento.** Non sono stati provati studenti reali, altri dispositivi fisici o tutte le famiglie C2. Le etichette della shell `studente-model.js` che parlano di «da solo» restano un tema distinto dalla #424.

## Fonti del codice

- [Diario applicativo](https://github.com/AndreaMarro/ardesia/blob/bbcac2884df669871c2f19eaed1df1f004d672d0/officina-di-fisica/server/application/error_diary.py)
- [Selezione del retest e motivazioni](https://github.com/AndreaMarro/ardesia/blob/bbcac2884df669871c2f19eaed1df1f004d672d0/officina-di-fisica/server/domain/error_diary.py)
- [Interfaccia del diario](https://github.com/AndreaMarro/ardesia/blob/bbcac2884df669871c2f19eaed1df1f004d672d0/officina-di-fisica/static/js/diario.js)
- [Risposta e persistenza delle attività](https://github.com/AndreaMarro/ardesia/blob/bbcac2884df669871c2f19eaed1df1f004d672d0/officina-di-fisica/static/js/practice.js)
- [Aiuti facoltativi C2](https://github.com/AndreaMarro/ardesia/blob/bbcac2884df669871c2f19eaed1df1f004d672d0/officina-di-fisica/static/js/c2-aiuti.js)
