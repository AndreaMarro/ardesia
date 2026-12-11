# Accesso al diario a due pagine — candidata del 11 dicembre 2026

## Esito e perimetro

La candidata ripristina un pulsante **“Sfoglia il diario a due pagine”** nella sezione diario della landing e nella pagina `/diario/`. Entrambi aprono l'esempio interattivo già esistente: https://quaderni-ardesia-cric.vercel.app/studente.html#quaderno/esempio. Una nota visibile dichiara **dati inventati, senza account** e invita a scegliere una data sulla freccia del tempo. Il collegamento ai quattro tentativi resta disponibile come azione secondaria.

Stato alla consegna: **candidata locale verificata, non pubblicata**. Sono cambiati soltanto `index.html` e `diario/index.html`, fra 27 asset pubblici. I restanti 25 sono identici alla release #425; non cambiano CSS, JavaScript, immagini, prezzi, testo dei quattro tentativi o correzioni scientifiche della #419. Il diario runtime non è modificato.

Il riconoscimento dell'utente — “Sì, era quel diario a due pagine.” — è registrato in [diagnosis.json](evidence/diagnosis.json). Le 11:37:53 CET sono l'ora della ricevuta dopo la comunicazione del coordinatore, non un timestamp attribuito al messaggio originale.

## Origine della perdita di accesso

- **#409**, merge `10e90f9747cf2f1ccf36495e4ffd600138f07dec`, 11 dicembre 01:39:32 CET: il collegamento diretto all'esempio venne rimosso insieme ai collegamenti generici all'app degli studenti. Il README storico esplicita quella scelta. L'immagine del quaderno rimase.
- **#419**, merge `dd440e0016c9de87be4947444d513a4e856f6558`, verificata pubblicamente alle 05:51:10 CET: la presentazione pubblica e le immagini vennero sostituite dalla dimostrazione dei quattro tentativi, per correggere affermazioni eccessive su autonomia e trasferimento. Il diario personale non venne eliminato.
- Alle **11:24:15 CET**, home e `/diario/` rispondevano 200 e non offrivano il collegamento diretto al quaderno. Alle **11:26:46 CET**, i quattro file runtime pertinenti erano byte-identici alla #416. La prova dell'esempio aperto è stata acquisita alle **11:30 CET**.

Il dettaglio di commit, hash, HTTP e fonti è in [diagnosis.json](evidence/diagnosis.json). Il lettore offline è distinto: il file era intatto, ma il vecchio server locale non era raggiungibile; non è stato riavviato né copiato nel sito pubblico.

## Evoluzione esplicita del controllo #409

Il file storico `../offerta-20261211/verify_static.py` resta intatto. Il suo predicato originale, che vieta l'intero host Quaderni, è rigiocato e dà **FAIL sulle due nuove CTA**. La ricevuta lo conserva come tale: non è un PASS della verifica storica completa.

Il requisito attuale, confermato dall'utente, richiede l'accesso all'esempio sintetico. Il nuovo [verify_static.py](verify_static.py) consente quindi una sola occorrenza dell'URL letterale completo, esclusivamente come `a[href]` in ciascuno dei due HTML indicati. Tutti gli altri collegamenti verso quell'host restano vietati. Il controllo vincola anche il testo preesistente, l'insieme dei riferimenti, i 27 file, i 25 asset invariati, il testo che dichiara l'esempio e il collegamento accessibile fra pulsante e descrizione.

La [controprova negativa](evidence/policy-counterexample.json) sostituisce la destinazione con l'URL generico dell'app in una copia temporanea. Il gate la respinge con **student-app-reference-disallowed**, oltre alle differenze di manifest. Non si basa soltanto su un hash diverso.

## Prove conservate

| Prova | Esito | Ricevuta |
|---|---|---|
| Build e gate statico, 11:48:25 CET | PASS; 27 file, 2 modificati, 25 invariati; testo esistente conservato | [static-report.json](evidence/static-report.json) |
| Collegamento generico vietato, 11:49:47 CET | PASS della controprova; candidata alterata respinta | [policy-counterexample.json](evidence/policy-counterexample.json) |
| Chromium desktop 1280 × 900 | Entrambi gli ingressi, quaderno aperto e ritorno; data 2 → 3 dicembre | [report.json](evidence/browser/report.json) |
| WebKit mobile 390 × 844 | Entrambi gli ingressi, quaderno aperto e ritorno; data 2 → 3 dicembre | [report.json](evidence/browser/report.json) |

La prova browser è terminata alle **11:50:09 CET**. Quattro percorsi completati, nessun errore di pagina o console, nessuna eccedenza orizzontale, nessuna richiesta bloccata o tentativo non GET/HEAD. Sono stati usati contesti anonimi isolati, senza cookie preesistenti. Il server temporaneo della candidata è stato chiuso.

Le schermate in [evidence/before](evidence/before/manifest.json) mostrano il diario live riconosciuto dall'utente: due pagine affiancate su desktop, in **sequenza verticale su mobile**. Le quattro schermate in [evidence/browser](evidence/browser/manifest.json) documentano i nuovi ingressi. Restano nel dossier Git e non entrano nei 27 asset distribuiti.

**Limiti:** la prova va dalla candidata locale all'esempio pubblico esistente. Non certifica un nuovo rilascio, l'accesso di un iscritto al diario personale o un telefono fisico. I dati dell'esempio sono inventati. La presente correzione non rivaluta le etichette del runtime.

## Build riproducibile

Base Git: `fef2104e9a3dfef3ef192777d3e720fdf36c0d46` (#427).
Baseline pubblica: #425, merge `b8dd41d8d1c19555565e5803d464a38cc6ccb47f`.

Dal repository, scegliere una directory di output nuova:

```bash
python3 docs/cric-memory/evidence/paperclip-20261210/vetrina-commerciale-20261210/anteprime-20261211/accesso-diario-20261211/build.py /percorso/assoluto/nuovo-output
```

Il builder ricostruisce la ricetta precedente, applica i due overlay, confronta il manifest ed esegue il gate attivo. Scrive il report accanto all'output, come `nuovo-output-static.json`, senza aggiungerlo ai file pubblici. Rifiuta una directory già esistente.

Output della prova corrente:
`/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211/diary-entry-current/candidate-site`.

Sorgenti dei controlli: [check_policy.py](check_policy.py) e [check_journey.cjs](check_journey.cjs). Il controllo browser riceve due argomenti: directory statica e nuova directory delle ricevute; usa Playwright disponibile tramite `PLAYWRIGHT_PATH`. La singola esecuzione acquisita è sufficiente per questa candidata.

[manifest.json](manifest.json) identifica i 27 asset e distingue la generazione attuale dai metadati storici, conservati in `priorManifestMetadata`. SHA-256 del manifest: `07865987a195fd4c449f105abda70697998ddff658d801dc4c2407b2a56ff625`. [artifact-manifest.json](artifact-manifest.json) identifica sorgenti e prove del dossier; esclude soltanto sé stesso e gli eventuali cache Python.

## Consegna al coordinatore e rilascio

Worktree:
`/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211/diary-entry-current/repo`.

Ramo: `fix/cric-diario-ingresso-20261211`. Il writer non ha eseguito commit, PR o deploy; il coordinatore integra il raccordo canonico e prepara un unico commit.

Il flusso Vercel già usato è documentato in `docs/cric-memory/evidence/convergenza-20261211/release-425/`, soprattutto `README.md`, `preparation-receipt.json`, `stage-receipt.json` e `promotion-receipt.json`. Non è un nuovo workflow GitHub. Il punto da riusare è lo **staging con skipDomain** dopo la build del merge esatto, poi confronto dei 27 file presso il provider e promozione una sola volta. Dopo la promozione vanno osservati alias, 27 hash pubblici, 8 esclusioni private già previste e i due ingressi.

La dist locale di questa prova non sostituisce la build del merge definitivo né le ricevute della futura pubblicazione.
