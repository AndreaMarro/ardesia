# Formato d’esame 2026/27: controllo prima del marketing

**Osservazione:** 11 dicembre 2026, 00:27 CET (`Europe/Rome`).
**Esito:** nessuna discrepanza fra il formato richiesto per il 2026/27 e i contenuti correnti esaminati. Il posizionamento commerciale può essere aggiornato al secondo appello senza correggere il motore delle simulazioni.

## Fonte ufficiale e confronto

Il [comunicato MUR del 13 luglio 2026](https://www.mur.gov.it/it/news/lunedi-13072026/medicina-al-le-iscrizioni-al-semestre-aperto), aperto durante questo controllo, indica il primo appello il **10 dicembre 2026** e il secondo l’**11 gennaio 2027**. Il formato prevede 31 domande: 21 a risposta multipla e 10 a completamento, in 50 minuti. Il punteggio è +1 per una risposta corretta, −0,1 per una errata e 0 per un’omissione. La pagina rimanda al D.M. 941/2026 e al D.D. 249/2026.

Il controllo è limitato a questi parametri e al calendario. Non costituisce una verifica di tutte le procedure d’esame o delle regole amministrative.

## Versioni effettivamente controllate

- **Prodotto e candidata libro:** commit `25965bf8da689883f7a1a4ac28bbf629ae65b52a` della PR #405. Sono stati recuperati 14 file pertinenti da GitHub; i byte delle copie locali corrispondono ai rispettivi blob Git. Percorsi e hash sono registrati in `evidence.json`.
- **Landing candidata:** commit `e847732ee5e87dfd5f3c134f9fe3a8bd0b1ac3dd` della PR #406. Tutti i 39 file assemblati corrispondono al manifest della candidata.
- **Libro:** `officina-di-fisica/static/manuale/fisica-per-medicina.pdf`, SHA256 `a22be7e263fd68876513b7741323f7a20e56ceb65f77f39bcb2b20dde424da41`, 233 pagine. Il controllo del formato è stato eseguito sul testo estratto dal PDF effettivo.

Non viene dichiarato che queste versioni siano quelle effettivamente servite da ogni ambiente di produzione: l’identità del deploy non è stata verificata in questo incarico.

## Riscontri nel prodotto

| File alla SHA indicata | Evidenza | Esito |
|---|---|---|
| `officina-di-fisica/policies/exams.json` | C6: `choices: 21`, `completions: 10`, `options: 5`, `minutes: [50,65,75]`, `wrongPenalty: 0.1` | Coerente con il formato corrente. |
| `officina-di-fisica/content/C6.json` | Conteggio indipendente dei tre fascicoli: ciascuno contiene 31 quesiti, 21 a scelta fra cinque opzioni e 10 completamenti | Coerente per tutti e tre i fascicoli. |
| `officina-di-fisica/static/js/practice.js`, funzione `trainPage` | Testi, numero di domande e penalità derivano dalla policy. Il menu presenta 50 minuti come durata ordinaria; 65 e 75 sono etichettati come allenamento | Le durate aggiuntive non sono spacciate per durata ministeriale. |
| `officina-di-fisica/server/application/study.py`, funzione `choose` | Verifica che il fascicolo abbia il numero richiesto di domande, scelte con cinque opzioni e completamenti | Nessun conteggio fisso 15+16 individuato in questo percorso. |
| `officina-di-fisica/server/application/study.py`, funzione `start` | La durata viene letta dalla policy; la scadenza è calcolata come istante iniziale più minuti × 60 | Il valore ordinario è 50 minuti. |
| `officina-di-fisica/server/application/study.py`, calcolo dell’esito | Il punteggio sottrae `wrongPenalty × wrong` dalle risposte corrette | La penalità proviene dalla policy corrente, pari a 0,1. |
| `officina-di-fisica/static/js/app.js`, funzione `sources` | La pagina «Programma e fonti» è riferita al 2026/27 e descrive 21+10, 50 minuti e −0,1, con collegamento al D.M. 941/2026 | Testo coerente con i parametri verificati. |

Il controllo comprende la lettura del codice e il conteggio dei dati; non comprende l’avvio di una sessione reale, il trascorrere del timer o un collaudo nel browser.

## Riscontri nel libro

La pagina **196** indica 21 scelte multiple e 10 completamenti da svolgere in 50 minuti. Nella stessa pagina il punteggio sottrae un decimo per errore; l’esempio con 24 risposte esatte, 5 errate e 2 omesse dà correttamente 23,5 punti.

La pagina **211** avvia la prova di 50 minuti per tutti i 31 quesiti. Le pagine **211–217** presentano i quesiti a scelta multipla da 1 a 21; le pagine **218–219** i completamenti da 22 a 31. Il riferimento a una prova da 50 minuti è ripetuto nella navigazione del ripasso.

Non è stata individuata un’istruzione corrente che prescriva 45 minuti, 15 scelte multiple e 16 completamenti o penalità di 0,25. La ricerca nel testo non estende a tutte le 233 pagine il precedente audit visivo di 16 pagine.

## Riscontri nella landing

Sono stati cercati riferimenti al formato e alle date nei testi HTML/JavaScript, nei sottotitoli disponibili e nei PDF `estratto-fluidi.pdf`, `presentazione.pdf`, `stampa/diario-a4.pdf` e `stampa/manuale-a4.pdf`.

**La candidata non menziona una data d’appello e non contiene un formato d’esame incompatibile fra i testi esaminati. L’assenza di una data non è un errore.** La data del 10 dicembre accanto alle recensioni identifica la verifica del dato Superprof, non una scadenza di preparazione.

Sono stati letti anche `officina-di-fisica/static/scopri/index.html`, `static/manuale.html`, `static/index.html` e il testo dello spazio studente alla SHA del prodotto: nessuna discrepanza relativa ai parametri richiesti è emersa nei file esaminati. I video non sono stati riascoltati o controllati fotogramma per fotogramma.

## Distinzione dai materiali storici e dai falsi positivi

Il controllo ha riguardato le versioni correnti sopra identificate. Non è stato eseguito un censimento integrale degli snapshot storici 2025 del repository e non è proposta una sostituzione indiscriminata dei numeri nei vecchi archivi.

Le occorrenze di `0,25` nei dati di problemi fisici, nelle grandezze o negli intervalli dei controlli interattivi non sono penalità d’esame. Anche «lancio 10 dicembre 2026» nel README è una direttiva interna datata: non costituisce da sola una falsa promessa commerciale per un appello futuro.

## Posizionamento proposto per il marketing

Alla data di questo controllo il primo appello è trascorso. La comunicazione nuova può concentrarsi sul ripasso verso l’**11 gennaio 2027**, mantenendo l’accesso pubblico alle sole anteprime.

Proposta di richiamo breve, da valutare insieme al resto della pagina:

> **Verso l’11 gennaio: riparti dai passaggi da chiarire.**
>
> Esplora il manuale di Fisica, sfoglia tre pagine reali e prova la demo del diario. Scopri come riprendere un errore e tornare all’esercizio con una spiegazione.

È una proposta editoriale, non una modifica applicata. Non contiene promesse di risultato, nuovi prezzi o funzionalità ulteriori rispetto alle anteprime già predisposte.

## Decisione operativa

**Nessuna correzione del formato è necessaria nei percorsi esaminati.** Prima del marketing rimangono da risolvere i problemi già documentati di accesso alla preview e da completare il collaudo dell’esperienza. L’aggiornamento della comunicazione al secondo appello è utile, ma non va presentato come rimedio a una regola d’esame sbagliata nella candidata.

Sono stati prodotti soltanto questo rapporto e le evidenze locali. Nessuna modifica a prodotto, landing, PDF, memoria canonica o produzione.
