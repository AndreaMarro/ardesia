# Candidata Daiana · prove recuperate del 7 dicembre 2026

Questa cartella conserva le prove **già eseguite nella chat precedente** e recuperate dal checkout `/workspace/scratch/224aa555e908/ardesia`. L'archiviazione non ha eseguito nuove suite, pubblicazioni o verifiche online. La candidata resta distinta dalla sua accettazione scientifica, editoriale e umana.

Il checkout sorgente era sul ramo `review/cric-daiana-20261207`, HEAD `a3e9225f24741769e14b44801882ccdf3c563426`, con modifiche applicative non committate. Il commit comprende il recupero del corpus; **da solo non identifica le modifiche R1.2 e l'hub provati**.

## Prove conservate

| Ambito | Ricevuta | Riscontro letto e limite |
|---|---|---|
| JavaScript | [Log Node](recovered/logs/node-tests.log) | 310 PASS, zero failure e skip. Esecuzione precedente. |
| Python e browser | [Log Python riuscito](recovered/logs/python-tests-with-chromium.log) | 122 test, `OK`, dopo la correzione dell'ambiente Chromium. |
| PDF nativi | [Audit dei 13 PDF](recovered/reports/pdf-audit.md) | Controlli automatici di pagine, indici, font, figure e contenuti. C6 simulazioni: 93 quesiti. Il nuovo quaderno Dots C5 da 25 pagine è un'edizione separata. |
| Galleggiamento R1.2 | [Ricevuta browser](recovered/reports/r12-browser.json) | Due strutture, feedback, Core save/reload/ripresa, colore e forza; 390/320 CSS px. Chromium 153.0.8010.0, zero partecipanti umani. |
| Ingresso Daiana | [Ricevuta hub](recovered/reports/hub-browser.json) | Sei link ai corsi, note, modifica/export, reload, schede concorrenti e storage bloccato; assenza di overflow a 1440/768/390/320 CSS px. 7 dicembre, **11:52:32 Europe/Rome**. |
| Correzioni successive R1.2 | [Ricevuta delle correzioni](recovered/reports/r12-fixes-browser.json) | Figura coerente col calcolo fisso a 900 kg/m³ e ritorno allo slider; figura nascosta per il caso diverso; ripresa della soluzione coerente. **11:52:25 Europe/Rome**. |

I due test di contratto e TypeScript sono riferiti nel checkpoint della precedente sessione; non è stato ritrovato un log autonomo e non sono trasformati qui in una nuova esecuzione osservata.

Sono conservati anche il [tentativo Python precedente](recovered/logs/python-tests-before-chromium.log) e il [log d'installazione Chromium](recovered/logs/chromium-install.log). Documentano i problemi dell'ambiente incontrati prima del run riuscito; non sono risultati della candidata finale.

## Schermate e strumenti originali

[Hub desktop](recovered/screens/hub-desktop.png) · [Hub a 390 px](recovered/screens/hub-mobile-390.png) · [Figura del calcolo fisso](recovered/screens/r12-fixed-calculation.png).

Le immagini rappresentano la copia locale sintetica, non Vercel o dispositivi fisici. Gli script [hub](recovered/scripts/hub-browser.cjs), [correzioni R1.2](recovered/scripts/r12-fixes-browser.cjs) e [adapter Chromium](recovered/scripts/chromium-fixture.py) sono conservati byte per byte. I primi due hanno percorsi assoluti della precedente sessione; l'adapter dipende dalla propria posizione nel progetto. Per provarli su una nuova candidata, adattare una **copia** al checkout e alla destinazione delle nuove ricevute, lasciando intatti questi originali.

## Identità e provenienza

Il [manifest](manifest.json) riporta SHA-256, dimensioni, percorsi originari e orari disponibili di ogni artefatto. Gli orari interni delle ricevute sono distinti dai tempi di modifica dei file. Il [riepilogo del working tree](recovered/source-working-tree.json) conserva HEAD, branch, modifiche e impronte di 27 file applicativi pertinenti: al momento dell'archiviazione coincidevano con la copia recuperata nel nuovo checkout.

**Limite della corrispondenza:** queste impronte sono state calcolate durante il recupero, dopo l'esecuzione originaria. I log storici non registravano le impronte del codice eseguito. Le impronte attuali rendono verificabile la continuità del recupero, ma non costituiscono una ricostruzione retroattiva dei byte al momento dei test. La verifica della candidata finale deve avere una ricevuta propria.

Per controllare l'integrità dell'archivio, dalla cartella `officina-di-fisica`:

```sh
python3 - <<'PY'
import hashlib, json
from pathlib import Path
archive = Path('docs/evidence/daiana-20261207')
manifest = json.loads((archive / 'manifest.json').read_text())
for item in manifest['files']:
    payload = (archive / item['path']).read_bytes()
    assert len(payload) == item['bytes'], item['path']
    assert hashlib.sha256(payload).hexdigest() == item['sha256'], item['path']
print('Archivio integro:', len(manifest['files']), 'file')
PY
```

## Ripresa e verifiche residue

Alla data di questo recupero non era presente una ricevuta di nuovo deployment: il manifest dell'hub aveva ancora SHA e URL null. Il corpus recuperato contiene 4.606 quesiti sorgente, 302 attività e cinque casi supplementari C6, in stato DRAFT. Il loro censimento e le prove locali non attestano una revisione scientifica completa.

Comandi del progetto, dalla cartella `officina-di-fisica`, da usare soltanto per i controlli richiesti dalle modifiche effettive e dai gate. Le prove browser e PDF richiedono un Chromium funzionante, indicabile tramite `ASTRA_CHROME`:

```sh
npm test
npm run test:contracts
python3 -m unittest discover -s tests -v
node tests/browser-review-r11.mjs
python3 tools/verifica_pdf.py
```

Per la consegna restano da identificare la revisione finale e il manifest dei contenuti, completare i controlli pertinenti, pubblicare l'ambiente di revisione autorizzato e provarne accesso, sei corsi, percorsi, quiz, Core, download e resa responsive sull'URL reale. Registrare deployment, versioni frontend/backend e ripristino in una nuova ricevuta, senza riscrivere le prove recuperate.

Le istruzioni [root](../../../../AGENTS.md) e [CRIC](../../../AGENTS.md) richiedono stato tecnico generato, ownership, conservazione di Core/diritti/ricevute e aggiornamento di RUNLOG/NEXT. Il mandato attuale del 7 dicembre autorizza la candidata di revisione; non attribuisce accettazione delle bozze, avvio degli incassi o nuove spese. Gli aggiornamenti della memoria canonica restano in carico al coordinatore.

## Ripresa della chat del 7 dicembre

La candidata conserva integralmente il lavoro precedente nel nuovo checkout isolato. Gli originali delle ricevute restano conservati; la sola copia testuale dell’audit PDF ha la normalizzazione documentata sotto; i nuovi controlli sono in [continuation/checks.json](continuation/checks.json). TypeScript e i due contratti sono stati rieseguiti con [log completo](continuation/contracts-typescript.log). I controlli mirati del pacchetto ospitato e della lezione sono passati; il nuovo controllo browser sarà riferito alla destinazione distribuita.

Il formato C6 del prodotto è già 21 domande a scelta e 10 a completamento, 50 minuti nel profilo ordinario, penalità 0,1. L’attribuzione nell’ingresso è stata collegata al comunicato MUR del 13 luglio 2026. Non sono stati modificati i quesiti o l’edizione degli esami.

Il mandato dell’utente autorizza la candidata di revisione su Vercel. Il deployment è un passo distinto, da registrare con SHA e ricevuta dopo l’esecuzione. La valutazione umana e l’approvazione scientifico-editoriale delle bozze restano aperte.

## Primo tentativo Vercel e correzione del pacchetto

La candidata remota `621b25a87bb7a2d887244852661a33913be3b9f0` è nella [draft PR #391](https://github.com/AndreaMarro/ardesia/pull/391), con lo stesso tree della composizione locale. Il [primo deployment](continuation/deployment-attempt-1.json) è fallito con `LAMBDA_SIZE_EXCEEDED`: 895,61 MB rispetto al limite di 500 MB. Non è un URL utilizzabile.

La [correzione del pacchetto](continuation/packaging-fix.json) esclude gli archivi di lavoro dalla funzione Python e conserva runtime, font, contenuti, figure autorizzate e materiali. Le sorgenti statiche della revisione restano disponibili alla build. La misura sull'intero inventario Git passa da 973.017.775 a 21.559.779 byte di sorgenti; la dimensione finale con dipendenze sarà verificata nella nuova build. [Quattro test mirati passano](continuation/hosted-package-tests.txt); i due nuovi controlli fallivano prima della correzione.

## Copie testuali e originali delle ricevute

La CI della prima head ha segnalato una riga vuota terminale in due file di testo. È stato rimosso soltanto un byte LF dalla copia di consultazione dell’audit PDF e dal Markdown sorgente C1. Gli **originali completi e i loro hash restano conservati**, sia nel commit `621b25a8` sia nello [ZIP originale](continuation/original-text-artifacts.zip); la [provenienza prima/dopo](continuation/text-normalization-provenance.json) identifica i due membri e le trasformazioni. Nessun contenuto, esito di prova o criterio è stato cambiato. Gli hash delle copie correnti sono distinti da quelli originali, e il manifest li dichiara come copie normalizzate. `git diff --check` sull’intera differenza dalla base della PR passa.
