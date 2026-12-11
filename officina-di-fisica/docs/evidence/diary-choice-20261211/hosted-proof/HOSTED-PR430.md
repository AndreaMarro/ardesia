# Collaudo hosted del Diario C2 · PR 430

L'11 dicembre 2026 la preview protetta Quaderni ha superato la prova API alle 14:47 CET e la prova browser alle 14:53 CET. L'endpoint di stato ha confermato il commit `04043e590496cd072a81ea57d34317e1be5b9c31` sul deployment `dpl_ASLsXMPX2sYEVUnxSadX4umG6fZE`. La pipeline ha confrontato 609 file con Git e contato 232 asset pubblici. I soli utenti usati nelle prove erano due profili sintetici C2 in modalità verifica sul ramo Neon `collaudo`. [Preview protetta](https://quaderni-ardesia-cric-ap9rxcv8y-andreas-projects-6d4e9791.vercel.app) · [Manifest sorgente](preview-source-binding.json) · [Ricevuta profili](synthetic-grants.json)

| Prova | Risultato osservato |
|---|---|
| Browser Chrome su HTTPS | Il comando **Riprendi più tardi** ha nascosto le azioni di recupero. Il rinvio è ricomparso dopo ricarica e nuovo accesso dalla UI in un contesto browser indipendente. Il comando **Riprendi adesso** ha riattivato le azioni e la ricarica successiva ha mantenuto lo stato. Zero errori della pagina. |
| Diario C2 via API | Rinvio e ripresa persistenti. La ripetizione del salvataggio ha conservato il timestamp. C2-Q044 e il nuovo tentativo C2-Q041 sono rimasti distinti. I dati del tentativo originale e le risposte v1/v2 sono rimasti identici, escluso il campo orario `now`. |
| Rifiuti via API | Anonimo 401, sessione precedente 409, voce di un altro profilo sintetico 404, stato sconosciuto 400. La seconda identità non vede la voce della prima. |
| Migrazione di collaudo | Backup privato della revisione 61 prima dello schema 5 → 6. Revisione 62 riletta con 22 tabelle preesistenti e marker seed identici. Nuova tabella `diary_recovery_choices`. |
| Rollback applicativo su copia | Il precedente codice pubblico `bbcac2884df669871c2f19eaed1df1f004d672d0` ha servito health, sessione C2, diario v1 e diario v2 con HTTP 200 tramite il suo effettivo entry point Vercel, avviato localmente su copia immutabile dello schema 6. Zero inizializzazioni e scritture. |
| Rilettura di produzione | Dopo il collaudo la lettura Neon rileva ancora revisione 292, 15.355.904 byte, SHA-256 `29c0435537f49850bd61eb9272d77d69bae34c0dacf1c61fa4a3ad99eb10ab28`. |

[Ricevuta API](hosted-c2-receipt.json) · [Ricevuta browser](hosted-c2-browser-receipt.json) · [Ricevuta migrazione](reviewed-migration.json) · [Ricevuta rollback applicativo](rollback-compatibility-receipt.json) · [Rilettura produzione](production-invariant.json)

## Evidenze browser

- [Diario rinviato dopo ricarica](diario-rinviato-dopo-ricarica.jpg)
- [Diario rinviato dopo nuovo accesso](diario-rinviato-dopo-nuovo-accesso.jpg)
- [Diario ripreso dopo ricarica](diario-ripreso-dopo-ricarica.jpg)

Le immagini riportano soltanto il pannello del Diario. I file privati restano nel Mac operatore. Il primo confronto API includeva l'orario generato dal server e ha richiesto la correzione del confronto. Il primo avvio browser è scaduto durante la preparazione. Le ricevute documentano l'esecuzione completata con il timestamp dinamico escluso e un nuovo accesso autorizzato alla preview.

## Gate di release

Queste prove valgono per la SHA riportata. Alla prossima candidata serve una preview della sua SHA esatta con confronto dei sorgenti applicativi e degli asset, health e rilettura della scelta sintetica dall'archivio di collaudo attraverso il nuovo deployment. Per la produzione si applica [il percorso di rilascio 006](../PUBBLICAZIONE-006.md#pubblicazione-dopo-i-gate-della-candidata) dopo CI, review e approvazione della release. La prova applicativa sullo schema 6 supporta il ritorno al deployment precedente conservando le nuove scelte nel database.
