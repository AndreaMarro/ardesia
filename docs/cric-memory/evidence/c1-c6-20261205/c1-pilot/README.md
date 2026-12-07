# CRIC · C1 · Spostamento e percorso

**Bozza sintetica originale, versione 1 · 5 dicembre 2026.**

Seconda famiglia del pilota parametrico, collegata a **SC-C1-01** e compagna di **EXT-02**, senza aggiungere incarichi o autorità di avanzamento. Il riferimento di coordinamento è la [Page dei piloti](https://chatgpt.com/space/page_1dc67378b45881919ab50b5b3e568270), letta prima della produzione; conserva il pilota C2 e la richiesta di una seconda famiglia.

Il possibile aggancio al percorso C1-Q025 → C1-L003 è una proposta di integrazione successiva, non un collegamento già implementato. Non è stato copiato alcun quesito del corpus.

## Cosa contiene

- `genera.py`: Python 3, sola libreria standard; genera e verifica 12 varianti.
- `input/varianti_cieche.json`: dati, tracce, domanda qualitativa, calcoli richiesti e cambio d'origine; nessuna chiave.
- `input/diagnosi_cieca.json`: otto risposte inventate da classificare in base al ragionamento realmente scritto.
- `input/PROMPT_REVISORE.md`: consegna pronta per un revisore esterno.
- `revisione/chiave_varianti.json` e `chiave_diagnosi.json`: chiavi riservate a chi confronta i risultati.
- `revisione/spiegazione_didattica.md`: esempio svolto e criteri editoriali.
- `revisione/quaderno_sintetico.json`: prova locale di conservazione dell'istanza e del tentativo.
- `revisione/verifica.json`: risultati effettivi e SHA-256 dei dati.

Per una revisione cieca inviare **solo** i due JSON di `input/` e il prompt. Non inviare generatore, spiegazione svolta, chiavi o quaderno: questi contengono elementi della soluzione.

## Esecuzione

Dalla cartella del pilota:

```bash
python3 genera.py
python3 genera.py --submission risposta_revisore.json
```

Il secondo comando verifica esclusivamente la classificazione degli otto casi diagnostici, non valuta testo libero di studenti. Il revisore delle 12 varianti deve consegnare valori e formule da confrontare con l'oracolo; il calcolo locale già confronta due procedimenti diversi.

Tutti i file prodotti sono deterministici. Ogni istanza conserva ID, versione e parametri espliciti. La persistenza dimostrata è scrittura/rilettura JSON su disco, non salvataggio nel Core.

## Che cosa è stato verificato

Esecuzione reale locale di `python3 genera.py`: 12 istanze verificate con aritmetica razionale; 12 traslazioni dell'origine; 60 chiavi alterate respinte; tre invii diagnostici validi accettati e sei errati respinti. Quaderno scritto e riletto senza perdita dei campi.

Il generatore calcola differenza fra estremi e somma delle distanze; la controprova ricostruisce il moto secondo per secondo dalle velocità dei due tratti. Sono calcoli diversi nello stesso processo e dello stesso autore: **non sostituiscono una review indipendente esterna**.

## Criterio di qualità

Non dedurre il procedimento da un numero. La stessa risposta 3 m/s compare sia con una motivazione errata esplicita sia senza motivazione: la prima consente una correzione mirata, la seconda richiede una domanda. Una risposta numerica esatta priva di spiegazione resta distinta da una risposta esatta motivata.

Queste 12 varianti appartengono alla stessa famiglia; cambiarne i numeri, il verso o l'origine non dimostra da solo trasferimento dell'apprendimento. Il modello idealizza l'inversione come istantanea e specifica moto uniforme in ciascun tratto.

**Stato:** pronto per il confronto cieco e la review editoriale; nessun provider eseguito, nessun utente osservato, nessuna integrazione nel lettore, pubblicazione o approvazione del prodotto.
