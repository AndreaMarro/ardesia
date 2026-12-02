# CRIC — raccordo di lettore, HTTPS e qualità della spiegazione

Snapshot del 2 dicembre 2026. **Le PR #370 e #371 sono ancora aperte** in questa rilevazione; il canone osservato resta 3c31fe930efe7ab6cc62a15d8894df9735bdc234. Leggere [#367](https://github.com/AndreaMarro/ardesia/issues/367) e le ricevute più recenti prima di assumere integrazione o distribuzione.

## Candidate e prove

- [#370](https://github.com/AndreaMarro/ardesia/pull/370), head d2e51e1e336a0af14afbd055e80656a8ac400e98, tree 4bfcb13bee22d75336120231415dae8d779d0301: contratto di verifica HTTPS. [Prima rilevazione indipendente](pr370-ci-readonly-20261202.json), [prodotto terminale](pr370-product-terminal-20261202.json). Quest'ultima non è ancora l'esito terminale del corpus.
- [#371](https://github.com/AndreaMarro/ardesia/pull/371), head f4e43d92f2568f452ea17f3b9a4c81f31f5f7dbc, tree 8780e3540e7571e1d0b87fc2446312fab47dba9f, parent diretto d2e51e1: lettore responsive e mappa. [Dossier della candidata](https://github.com/AndreaMarro/ardesia/blob/f4e43d92f2568f452ea17f3b9a4c81f31f5f7dbc/officina-di-fisica/docs/evidence/reader-index-20261202/README.md).
- [Controlli della composizione locale](local-composition-checks.json): nuova esecuzione 8 Python e 310 Node sulla composizione; i test browser restano quelli dei relativi file identificati dalle impronte. Non è CI remota e non copre il sito pubblico.

## Spiegazione completa, anche nel consumer studente

La [proposta autore](../gold-complete-20261202/README.md) e la [review distinta](../gold-complete-20261202/independent-review.md) restano congelate. Si aggiunge la [verifica del consumer studente](../gold-student-consumer-20261202/README.md), con [nuova review indipendente](../gold-student-consumer-20261202/independent-review.md): stessa candidata, 29 blocchi, nove formule, due figure, risposta breve e nove passaggi nativi. A 320/390 le formule e le figure sono leggibili nelle misure/screenshot; a 320 l'attraversamento copre tutti i 29 blocchi una volta.

La proposta è stata importata e promossa soltanto nel DB temporaneo di una fixture. Il rapporto enumera esplicitamente salvataggio, pubblicazione locale, account, run, tentativo e preferenze. Non è un'adozione editoriale né una pubblicazione reale. I 28 file del nuovo pacchetto e i 47 precedenti restano identici ai propri manifest. La nuova prova supera lo stato storico NOT_RUN del consumer studente senza riscrivere il rapporto precedente.

Osservati due limiti: nessun comando esplicito dalla lezione alla pratica; Back conserva il tentativo e la modalità, ma sposta il lettore dal passaggio 2 al 1. Il reload successivo prova 1→1, non un secondo reset indipendente da 2. È una run C2 di un solo quesito, non una verifica di run C6 multiple o efficacia pedagogica.

## Prossimo incremento dei contenitori

[Mappa dei consumer, delle autorità e dei cinque scenari](recovery-return-plan-20261202.md). Conservare run.course, rotta id/idx effettiva, edizione e GET autorizzata; gestire anche il giro annidato spiegazione→banco. La mappa contiene controesempi statici, distinti dai due finding UI sopra. Non è una patch già implementata. [Originale prima della correzione di due URL locali](recovery-return-plan-20261202.original-ae25a726.md): snapshot di provenienza, non indice operativo. La mappa corrente usa il commit pubblico con tree identico.

## Mancata partenza dei controlli, rilevata e trattata separatamente

Su f4e43d9 le API e la pagina Checks hanno inizialmente mostrato zero controlli Actions, senza una richiesta di approvazione. I trigger e il diff di 37 file non presentavano una causa di esclusione identificata. [Un ciclo ordinario via connettore](pr371-reopen-receipt.json) ha mantenuto invariati head e base ma non ha prodotto run osservabili. Un [secondo ciclo tramite UI autenticata](pr371-ui-reopen-receipt.json) ha fatto comparire CodeRabbit SKIPPED; il suo esito e la dicitura UI All checks have passed non sono accettati come collaudo.

La successiva vista Actions filtrata per branch mostrava 0 workflow run results. Nessuna modifica di workflow, permessi, criteri o deployment; nessun workflow dispatch. La [documentazione ufficiale](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request) descrive reopened tra gli eventi previsti. La consultazione dello [stato GitHub](https://www.githubstatus.com/?date=now) non ha trovato incidenti dichiarati per il 2 dicembre: non dimostra l'assenza di un problema locale, né ne identifica la causa. Prima dell'integrazione occorrono i gate reali della head corrente; zero controlli resta UNKNOWN.

## Aggiornamento: workflow osservati sulla candidata immutata

Dopo le precedenti rilevazioni sono comparsi due gruppi di esecuzioni, creati alle 16:59:53 e 17:00:46 UTC, sulla stessa head f4e43d9. [Snapshot con i metadati di tutti i check restituiti](pr371-two-wave-snapshot-20261202.json). I workflow con concurrency e cancel-in-progress hanno annullato la prima esecuzione quando è arrivata la successiva. Le cancellazioni rimangono nel registro; non sono successi né errori del prodotto. I run privi di quella policy possono coesistere. Prima del merge ricostruire il run corrente per ogni workflow e verificarne l'esito terminale: non sommare indistintamente questi check e non dedurre quale riapertura abbia prodotto ogni gruppo senza evidenza dell'evento.

## Ripresa

Leggere [START HERE](../../START-HERE-20261202.md), [NEXT](../../../../docs/ops/NEXT-SESSION-PROMPT.md) e #367. Le priorità restano: gate/incremento esatto, offerta erogabile con dati confermati, riconciliazione editoriale Q071, distribuzione autorizzata e continuità del recupero, un riuso tutor/MCP isolato. Nessun prezzo, calendario, capienza, risultato pedagogico o compatibilità provider dedotto da queste prove.
