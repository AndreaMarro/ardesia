# R1.1 — Recupero scientifico mirato, senza estensione del prodotto

**Stato: DRAFT / BLOCKED_HUMAN_DECISION.** La revisione resta circoscritta al percorso E007. Nessun contenuto è promosso, nessun incasso o rilascio, nessuna modifica al Core, ai permessi o al registro scientifico.

## Provenienza e selezione

- Base prodotto `77ce411db3b95afd45cb2a3ebe51588cbdded07c`; R1 `4679f883f55fded6e8dfa83a217f1f8c0444d7aa`. I workflow di R1 [corpus](https://github.com/AndreaMarro/ardesia/actions/runs/47384756546) e [collaudo](https://github.com/AndreaMarro/ardesia/actions/runs/47384756684) risultano success sulla sua head; non sono attribuiti a R1.1.
- Ramo scientifico `4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa`, [registro](https://github.com/AndreaMarro/ardesia/blob/4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa/officina-di-fisica/editorial/batches/registry.json), [stato per ID](https://github.com/AndreaMarro/ardesia/blob/4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa/officina-di-fisica/editorial/reviews/full-corpus-work-status-20261126.json). 4606 quesiti e 302 attività registrati, integrazione piena pendente, 83 attività aperte. I materiali `floating-fraction-085`, `archimedes-force-084`, `density-075` e `examples-c2-revisions-035` risultano byte-identici fra i rami; non sono lavoro nuovo da importare.
- Il [pacchetto C2-L004](https://github.com/AndreaMarro/ardesia/blob/4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa/officina-di-fisica/editorial/batches/cric-c2-l004.json) (blob `8db62be08e5ae904d4faf6b67520140a36ba295b`) e i [binding](https://github.com/AndreaMarro/ardesia/blob/4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa/officina-di-fisica/editorial/batches/cric-c2-l004-bindings.json) (blob `461f8a3f6aaa0dba7328b335dd5493e5ee517af4`) sono invece aggiunte sul ramo avanzato rispetto al prodotto. C2-Q032/Q033/Q034 sono v2 con sorgente v1 da `5d1dc8dc7b601aef959d10d564c75462be74708d`, stato ROOT_ACCEPTED_DRAFT_PENDING_FULL_INTEGRATION. Il binding d'autore conserva independentReview e humanApproval NOT_RUN; non sostituiamo le ricevute individuali né affermiamo approvazione umana.
- [CI storica fallita](https://github.com/AndreaMarro/ardesia/actions/runs/45980368706/job/140442436391): le controprove scientifiche/import falliscono; passi successivi saltati. Le famiglie da risolvere per l'integrazione generale sono identità runtime/prove, pin dei manifesti, sorgenti/fixture storiche, coesistenza e replay. Non si può trasferire una ricevuta su byte diversi. R1.1 **non importa il pacchetto**, ma riusa esplicitamente il ragionamento matematico come proposta di lettura. Non richiede una nuova versione del solutore, un asset protetto o l'adozione del registro avanzato. La CI storica resta irrisolta come campagna complessiva.

| Fonte | Candidate SHA256 nel binding | Recupero | Beneficio e controllo |
|---|---|---|---|
| C2-Q032 | `65e5ceeef22c7e0e85520049e5681c2783f5636f1bc18ca70a3c6fd37fe8b25d` | Approfondimento esistente sulle pressioni | Pressione locale ≠ risultante. Per un prisma immerso, differenza delle pressioni × area; traslazione in profondità lascia la differenza invariata. |
| C2-Q033 | `d34d8912df5521475c5b68d84034a82bd779344b33a901c5a2fae2df640689f2` | Caso scritto facoltativo, distinto dal blocco guida | Forze orientate e vincolo: S=2 N, P=1,2 N, F=0,8 N verso il basso. |
| C2-Q034 | `123303dfb61cb4c298d258c62bbb787b8f4119ab00b2904053a7216443c69dee` | Confronto facoltativo dopo il banco, adattamento numerico dichiarato | Stesso blocco da 450 cm³ e 800 kg/m³ in due liquidi da 1000 e 900 kg/m³: 360→400 immersi, 90→50 emersi; il cursore del banco non cambia il liquido. |

Nessuna copia dei record, nessun nuovo credito di accettazione. L'approfondimento delle pressioni è riformulato con l'ipotesi atmosferica esplicita, per distinguere il prisma parzialmente emerso da quello completamente immerso.

## Criterio di fruibilità

R1 inseriva il banco delle forze dopo i primi due paragrafi, prima della definizione di acqua spostata. Il disegno numerico di dieci fasce precedeva i passaggi del calcolo. R1.1 introduce due transizioni editoriali controllate dal builder: forze **dopo** la definizione e l'equilibrio; figura del risultato **dopo** la derivazione, prima del controllo visivo. La frazione 0,80 × 450 è svolta per calcolo mentale. Il confronto finale distingue le due risposte errate invece di restituire lo stesso messaggio. Gli approfondimenti chiusi non sono nuovi passaggi obbligatori, nuovi menu o nuovi dati persistenti. I quattro casi Core, gli otto ID di sezione e le regole del quaderno non cambiano. R1.1 non viene generalizzata.

## Verifiche e riproduzione

**Eseguito in questa sessione:** lettura dei file e binding; confronto delle directory dei due rami; riproduzione strutturale esatta del JSON compilato R1 con un renderer equivalente in JavaScript prima delle modifiche; allineamento degli otto testi al manoscritto aggiornato; calcoli indipendenti sui tre casi; esecuzione delle funzioni reali renderSections e renderVolumeFeedback con un DOM minimo (ordine e tre risposte). I blob dei tre asset cambiati sono fissati in [asset-pins.json](asset-pins.json). La verifica del launcher mantiene il controllo storico byte per byte e le guardie canoniche; i tre nuovi asset sono verificati con pin propri. Nessuna ricevuta storica è stata riscritta.

**Da eseguire sul nuovo commit:** compilatore Python effettivo, test unitari, browser con Core reale sintetico, quaderno e ripresa, verifica del launcher con un clone che contenga i due commit storici. I test sono aggiunti al collaudo esistente via unittest; nessun PASS preventivo. Il browser automatizzato non è una prova con uno studente o una review visiva umana. Nessun browser o server Core eseguito in questa sessione. Le ricevute R1 restano nel dossier storico.

Da `officina-di-fisica` nel clone della PR #386:

```sh
python3 -m unittest discover -s tests -p test_review_r11.py -v
node tests/browser-review-r11.mjs
python3 tools/check_review_adapter.py
node tools/check_review_ui_state.mjs
python3 tools/check_review_preview.py
python3 tools/revision_preview.py --open
```

Per il browser servono le dipendenze Playwright/Chromium del progetto; con Chromium di sistema usare ASTRA_CHROME. Per il launcher check storico serve la storia Git dei commit R1 e del packaging (clone completo o fetch esplicito di entrambi). Le ricevute dei controlli UI/launcher R1.1 vengono scritte in questa cartella; la ricevuta dell'adapter resta quella R1 perché l'adapter è invariato (il comando storico può rigenerarla in un clone di prova: non committare quella riscrittura).

## Criteri prima di estendere

1. Andrea prova A e B, indica il primo passaggio opaco e sceglie se la spiegazione continua è più convincente; osservare anche un principiante consenziente, senza guidarlo.
2. Verificare nella candidata esatta: spinta nei tre stati, nessun salto al calcolo, tre feedback, ripresa nel Core; controllare nuovi blocchi a 320/390 px e confronto reale della pagina.
3. Solo dopo l'accettazione, trasferire il modello a una seconda famiglia con ragionamento differente; misurare il costo di revisione per famiglia e copertura del materiale promesso. Non trasformare 4606/385 in un nuovo obiettivo di espansione.
4. Registrare decisione e prove in #386, #367 e START HERE. Se il giudizio rimane negativo, correggere lo stesso percorso. F6 e incassi restano sospesi.

[Manoscritto corrente](../lesson-content.md) · [Sorgente](../lesson-content.json) · [Dossier R1 storico](../README.md) · [Mandato vigente](https://github.com/AndreaMarro/ardesia/blob/docs/cric-launch-radar-20261202/officina-di-fisica/docs/REVISIONE-DIDATTICA-20261204.md)
