# Diario: aiuti registrati, informazioni mancanti e date

Consegna preparata l’11 dicembre 2026, dopo le prove concluse alle **03:59:57 CET**. Owner di questo incremento: `/root/science_quality`, per delega del coordinatore. **Ramo locale separato; nessun push, integrazione o rilascio.**

## Modifica pronta per la revisione

Base integrata: `a5863eda94381b11ddfb1f9ac002904c17cb6dff`, indicata dall’owner della convergenza come runtime H37f. Commit del codice e dei test: **`a4f67b7a8882fd3871efff0610acf553dbaf7272`**, ramo `fix/diary-evidence-20261211`.

L’unico file di prodotto modificato è `officina-di-fisica/static/js/diario.js`. `percorso.js`, backend, schemi, contenuti didattici, selettore del retest, accessi e ledger restano identici alla base. La candidata di convergenza e le sue prove H37f non sono state modificate. Questo incremento ha byte di runtime nuovi: le prove H37f non diventano automaticamente prove della futura versione.

Il dato `assisted: false` significa che la piattaforma non ha registrato aiuti per quel tentativo. Non misura gli aiuti ricevuti altrove. La presentazione ora rispetta questa distinzione:

| Dato | Presentazione |
| --- | --- |
| `assisted: true` | «Risposta iniziale con supporto.» |
| `assisted: false` | «Nessun aiuto registrato per la risposta iniziale.» |
| `assisted` assente, `null` o di un tipo diverso | «Aiuti nella risposta iniziale: informazione non disponibile.» |
| Osservazione valida su un’altra famiglia | «Risposta senza aiuti registrati su una famiglia diversa…» |
| Osservazione differita valida | «Un’ulteriore famiglia risolta senza aiuti registrati a distanza…» |

Le istruzioni che invitano a provare autonomamente restano istruzioni, distinte dalle affermazioni sui risultati già osservati.

Le date vengono presentate solo se sono secondi interi non negativi e rappresentabili da `Date`. Non vengono convertiti stringhe, valori mancanti o `null` nella data zero. Lo zero intero rimane invece una data valida del contratto, coperta da un controllo positivo.

- `reviewedAt: null` conserva il significato nativo di ripasso non osservato: si mostra la scadenza valida, oppure «Data del prossimo ripasso non disponibile».
- `reviewedAt` assente o non valido produce «Informazioni sul ripasso non disponibili». Non usa la scadenza futura per dichiarare che il ripasso è già avvenuto.
- Una data del tentativo non disponibile riceve un testo locale alla scheda. Le altre schede restano leggibili.
- Una data di trasferimento o verifica differita non valida non produce una falsa osservazione: compare un avviso circoscritto sulle date mancanti.
- Il retest aggiuntivo usa le osservazioni valide e il `null` esplicito previsto dal contratto. Un campo mancante non viene trattato come prova dell’assenza di un’osservazione. L’azione principale continua a provenire dalla raccomandazione nativa.

## Prove eseguite sulla revisione del codice

| Verifica | Esito e perimetro |
| --- | --- |
| Regressioni native, 03:57:59 CET | **6 test PASS**: aiuti, stessa famiglia, trasferimento e richiamo distinti, risorse delle domande, edizioni, isolamento, retest idempotente, revoca ed esami non ancora consegnati. |
| Controprova composta, 03:58:09 CET | **18 osservazioni native**, **10 controlli degli schemi**, **26 casi browser PASS** su backend composto reale, SQLite temporaneo e account sintetici. |
| Composizione dei 26 casi browser | **4 controlli su risposte native** e **22 iniezioni dichiarate**: flag mancanti/null, date mancanti/non valide/fuori intervallo e controllo positivo della data zero, nei due ingressi legacy e studente. Non sono 22 difetti osservati nel backend. |
| Percorso browser esistente, 03:59:57 CET | **5 configurazioni PASS**, Chromium e WebKit, larghezze 320, 390, 640 e 1440; zoom 2× nella configurazione da 640. **15 scansioni axe**, nessuna violazione rilevata nei criteri eseguiti. Risposta, retest, riapertura, focus e logout verificati. |
| Controprove integrate nel percorso browser | Gli stessi 12 casi della fixture sono eseguiti anche nella configurazione Chromium desktop. Non vengono conteggiati come ulteriori scenari indipendenti. |
| Ispezione visiva | Letto lo screenshot originale `chromium-320-errore-pagina.png`: etichetta leggibile, a capo dentro la scheda; nessuna sovrapposizione osservata in quella vista. Gli altri screenshot sono prove registrate, non tutti riesaminati visivamente. |

La controprova originaria del **02:32:46 CET**, commit `f7629793f417707272de58e77a8653552690fcda`, è conservata con il suo manifest. Prima della correzione mostrava l’etichetta «autonoma» anche con flag assente/null, la sostituzione impropria della data mancante e la scomparsa del diario con `Invalid time value`. Quella prova resta storica; non è stata riscritta attribuendole i byte nuovi.

Il nuovo test riusa la stessa preparazione nativa e le richieste del dossier precedente. Verifica ancora che un aiuto aperto non sia cancellato da un `assisted: false` inviato dal client e che un tentativo dopo la lettura del riscontro resti assistito anche senza nuovi indizi. Il server produce date valide. La correzione riguarda la presentazione e la tolleranza a risposte incomplete; non dimostra un nuovo difetto del backend.

## Preparazione e tentativi conservati

Il primo avvio della verifica composta si è fermato perché nel nuovo checkout sparso mancava `migrations/001_initial.sql`. Il primo avvio del percorso browser si è fermato sul controllo di accesso della fixture: `C1.json` non era stato estratto, quindi rispondeva 404 invece del 403 atteso. Sono state aggiunte al checkout soltanto quelle dipendenze tracciate. **Nessuna asserzione, schema o regola di accesso è stata allentata.** Entrambi i log precedenti sono conservati; i PASS descrivono gli avvii successivi.

La verifica iniziale di titolarità ha trovato AND-277 bloccato sul coordinatore, senza run in esecuzione e con l’ultima assegnazione esplicitamente in sola lettura. L’owner della convergenza ha confermato l’assenza di un altro writer sul delta. Nessuna assegnazione, policy, timer o budget Paperclip è stata modificata.

## File e riproduzione

- `review.patch.b64`: byte originali della diff di prodotto e test, codificati per conservare gli spazi di contesto senza violare il controllo whitespace. Decodificare con base64; hash e dimensione originali sono nel manifest. Il manifest precedente resta in `manifest-original.json.b64`.
- `evidence/after/counterproof.json`: risposte osservate, controlli, date e hash dei sei sorgenti coinvolti.
- `evidence/native-regressions.json`: comando e risultato dei sei test nativi.
- `evidence/browser-workflow/diario.json` e `result.json`: rapporto del consumer completo e ricevuta di processo.
- `evidence/browser-workflow/screenshots.json`: hash dei 19 PNG originali. Tutti sono conservati nel dossier del ramo locale; uno è anche disponibile nella copia di lavoro per la consultazione immediata.
- `evidence/baseline/`: ricevuta originaria e manifest byte-identici.
- `verification/verify_diary.py` e `verify_diary.mjs`: riproduzione del controllo mirato; il JavaScript riusa `tests/diary-evidence-fixtures.mjs` dalla candidata.
- `evidence/ownership.json` e `manifest.json`: perimetro, responsabilità e impronte di questa consegna.

Nel checkout completo con le dipendenze di test installate:

```sh
cd officina-di-fisica
python3 -m unittest -v tests.test_error_diary \
  tests.test_workflows.Workflows.test_error_diary_across_courses_and_editions \
  tests.test_workflows.Workflows.test_error_diary_excludes_sealed_exam_until_delivery
node tests/browser-diario.mjs
```

Il runner mirato accetta, nell’ordine, percorso dell’app, cartella di output, binario Node e percorso dell’entrypoint Playwright. Usa soltanto loopback e dati temporanei; la fixture di autorizzazione rifiuta un database persistente o un sito remoto.

## Limiti e passaggio successivo

Non sono stati misurati apprendimento, efficacia del calendario o trasferimento fuori dal corpus. Non è una revisione generale dell’adattività né una certificazione di accessibilità. Il consumer resta dipendente dal contratto per la struttura della risposta: questo delta gestisce i campi sugli aiuti e le date, non inventa dati mancanti in oggetti arbitrariamente corrotti.

**Provider chiamati: 0. Account reali modificati: 0. Merge e pubblicazioni: 0.** Non è stata chiesta una nuova inferenza per una correzione deterministica.

1. Il coordinatore rivede il diff e le prove; il codice è pronto come incremento successivo separato.
2. Dopo la convergenza corrente, integrare sulla base effettiva e rieseguire i gate richiesti sul tree risultante, con il nuovo fingerprint di runtime. Non sostituire le prove storiche H37f.
3. Verificare il consumer sulla revisione eventualmente distribuita prima di attribuire questi risultati alla produzione. La pubblicazione non fa parte di questa consegna.
