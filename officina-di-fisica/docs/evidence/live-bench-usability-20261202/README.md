# Banco libero CRIC — ricevuta di usabilità, 2 dicembre 2026

**Quattro difetti UX riprodotti e corretti nel consumer libero**, con 26 controlli browser finali superati e review indipendente senza blocker residui. La patch parte dalla base integrata **dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e**, sul branch **fix/cric-live-bench-20261202**.

**Stato alla preparazione della ricevuta:** incremento locale non ancora pubblicato; non ha qui una nuova head remota, una PR associata o un esito CI. Per il successivo stato di pubblicazione seguire [issue #367](https://github.com/AndreaMarro/ardesia/issues/367) e la PR che verrà collegata. Le prove sono vincolate ai file e alle impronte del [manifest](manifest.json), non al solo campo `head` dei report: durante i test HEAD era la base dc54 e il runtime modificato era nel working tree.

## Risultato e scelte

| Difetto storico | Correzione nel consumer | Prova mirata |
|---|---|---|
| Parametri lontani dalla scena sul telefono | Gli stessi nodi di viste e tempo precedono la scena; letture e parametri seguono didascalia/avviso, prima della spiegazione. Le ancore ripristinano l'ordine desktop. | Poiseuille a 320/390 px e secondo banco a 390 px; geometria, tastiera, identità dei nodi, resize e Concentrazione. |
| Etichette della tavola troppo piccole | Il disegno nativo conserva scala almeno 1, con scorrimento locale accessibile e istruzione visibile quando serve. | Font effettivo misurato tramite trasformazione SVG: 14 px; pan da tastiera; overflow della pagina 0. |
| «Istante (s)» spezzato e nome accessibile incoerente | La didascalia raggruppa i nodi esistenti, conservando l'unità e l'input nativi. | Nome accessibile esatto «Istante (s)», una riga visiva e conferma temporale nativa. |
| «Esplora · 3/5» nell'uso libero | Il contatore diventa «Uso libero · …» a ogni ridisegno. Passaggi e disegni di ragionamento restano raggiungibili. | Navigazione libera e modifica dei parametri; il banco guidato conserva previsione e cinque fasi. |

Lo scorrimento locale rende leggibili le etichette senza cambiare la geometria scientifica: sul telefono una parte della tavola richiede un gesto orizzontale o le frecce. Quando un controllo ha il focus, il riordino fra mobile e desktop viene **differito fino all'uscita volontaria dal gruppo**; questo preserva ciò che il docente sta digitando. Le soglie di prova sono criteri di prodotto concordati prima delle modifiche, non una certificazione complessiva di accessibilità.

| Poiseuille | Baseline: distanza scena → raggio | Finale | Font effettivo prima → dopo |
|---|---:|---:|---:|
| 320 × 844 px | 1.213,19 px | 399,50 px | 9,05 → 14 px |
| 390 × 844 px | 1.131,23 px | 375,03 px | 11,20 → 14 px |

Il limite concordato è 422 px dopo la scena; scena e primo parametro effettivo devono inoltre rientrare negli 844 px del viewport. Il secondo banco, LAB3D-01 a 390 px, passa da 594,72 a 176,73 px. [Baseline](red/resource-usability-report.json), [report finale](green/resource-usability-report.json), [sintesi finale](green/summary.json).

## Due finding della review, entrambi chiusi

1. **Conferma anticipata dell'istante durante il resize.** La prima patch ricollocava il gruppo temporale mentre il campo era attivo e provocava un `change` nativo. Il [FAIL intermedio](intermediate/premature-instant-change/resource-usability-report.json) conserva il difetto. Il riordino differito ora mantiene la bozza 0,15 e la scena a 0,1 durante entrambi i resize; Tab conferma una sola volta. Il test verifica anche l'applicazione effettiva del layout dopo l'uscita dai controlli.
2. **Istruzione nascosta ancora nella descrizione accessibile.** Una controprova isolata sull'albero AX Chromium ha confermato che il paragrafo nascosto restava una descrizione tramite `aria-describedby`. Ora visibilità e relazione ARIA vengono aggiornate insieme. Il test finale copre overflow mobile e tavola desktop che entra nel contenitore.

La [review indipendente](review.md) conserva cause, righe, impronte, metodo e limiti. La copia leggibile normalizza soltanto la riga vuota finale; la versione originale byte-identica è nell’[archivio raw](raw-before-eof-normalization.zip). I nomi scratch storici `green-final` e `green-attempt-1` corrispondono qui rispettivamente a `green/` e `intermediate/premature-instant-change/`.

### Correzione hygiene e conservazione degli originali

Prima della pubblicazione, il controllo locale `git diff --cached --check` ha segnalato una nuova riga vuota finale in quattro documenti: questo README, i due snapshot `integration/pr366-before-merge.json` e `integration/pr366-post-merge.json`, e `review.md`. Il FAIL è stato riprodotto confrontando la base dc54 con il commit locale **bb19c0e87a8e1514c63c04433ca139cdb6e962c9**, non pubblicato al momento della correzione.

Gli originali sono conservati **byte per byte** nello [ZIP raw riproducibile](raw-before-eof-normalization.zip), sotto `originals/`; il [manifest](manifest.json) registra hash, provenienza e parametri di riproduzione. Nei due snapshot e nella review è rimossa soltanto la riga vuota finale. Il README applica la stessa normalizzazione e aggiunge questa dichiarazione. Risultati, dati dei report e impronte del runtime non cambiano. Il controllo finale riguarda l’intero diff contro dc54, senza esclusioni o indebolimenti del gate.

## Prove e provenienza

| Verifica | Esito registrato | Provenienza e perimetro |
|---|---|---|
| Baseline dei difetti | FAIL atteso | Report raw conservato; 2 dicembre, 11:12:47–11:12:52 UTC. |
| Prima patch | 21/22 PASS, bozza istante FAIL | Report raw intermedio conservato; non sostituito dal verde successivo. |
| Usabilità finale | **26/26 PASS**, nessun errore JS | Test author indipendente dal writer runtime; Chromium 158.0.8127.0, **11:22:12–11:22:16 UTC**. Impronte runtime prima/dopo stabili e riconciliate dal reviewer con i file correnti. |
| Risorse, casi, raccolte e studio | **9 controlli / 7 audit PASS** | [Report raw](resources/report.json) eseguito dal coordinatore prima della sola correzione ARIA finale. Il ledger registra soltanto la pratica esplicita. |
| Recupero e bozza nel consumer nativo | **4 controlli PASS** | [Report raw](native/report.json) eseguito dal coordinatore prima della sola correzione ARIA finale. Include autorizzazioni e uscita esplicita dal contesto. |
| JavaScript | **291 test PASS** | Esecuzione `npm test` riferita dal coordinatore; nessun log raw di questa suite incluso nel dossier. |
| Contratti | **Compilazione TypeScript e 2 test PASS** | Esecuzione riferita dal coordinatore; nessun log raw incluso. |
| Python risorse/composizione | **16 test PASS** | Esecuzione riferita dal coordinatore, inclusi hook/sintassi sulle fonti fissate 7c29ccc… e 4e9a37e…; nessun log raw incluso. |

Le verifiche di composizione sulle fonti scientifiche avanzate **non sono un collaudo del loro runtime e non trasferiscono PASS scientifici**. Il reviewer ha letto codice, report e impronte e svolto la sola controprova AX specifica; non ha rieseguito queste suite. Il manifest mantiene distinti report raw, osservazioni del reviewer e riscontri riferiti dal coordinatore.

Le cinque immagini finali documentano [Poiseuille 320](green/resource-usability-LAB3D-04-320.png), [Poiseuille 390](green/resource-usability-LAB3D-04-390.png), [secondo banco](green/resource-usability-LAB3D-01-390.png), [desktop](green/resource-usability-desktop.png) e [Concentrazione](green/resource-usability-concentration-390.png). La sintesi originale conserva anche impronte e percorsi scratch di log non copiati: il manifest elenca soltanto gli artefatti effettivamente presenti.

## Invarianti e codice

Il nuovo [helper](../../../multidiscipline/static/js/risorse-usabilita.js) riusa input e handler; non chiama snapshot, reset, avanzamento di fase o API durante il resize. Il [compositore](../../../multidiscipline/resource_frontend.py) conserva hook esatti e collega il cleanup al disposer nativo, compreso `pagehide`. [Consumer](../../../multidiscipline/static/js/risorse.js), [stili](../../../multidiscipline/static/risorse.css) e [registrazione asset](../../../multidiscipline/frontend.py) completano l'incremento.

Restano invariati al confronto con dc54 gli alberi nativi static/server/core e i moduli del caso e del contesto. Un solo modello, renderer, ledger e autorità di accesso; nessuna modifica a URL condivisi, origine della raccolta, edizioni o pubblicazione. Il tutor mantiene l'uso libero senza previsione obbligatoria. Il [test mirato](../../../tests/browser-resource-usability.mjs) è richiamato una volta dall'orchestrazione browser.

Per riprodurre il consumer, con i prerequisiti del progetto, da `officina-di-fisica/`:

```sh
node tests/browser-resource-usability.mjs
```

Usare `ASTRA_CHROME` se serve un eseguibile esplicito e `ASTRA_RESULTS` per una destinazione distinta delle prove. Il test crea e rimuove server e dati temporanei.

## Integrazione precedente e stato remoto datato

La [verifica precedente al merge](integration/pr366-before-merge.json), delle **10:58:22 UTC**, riguarda la vecchia head c3c6250. La [ricevuta successiva](integration/pr366-post-merge.json), delle **11:19:56 UTC**, registra #366 integrata alle 11:05 nel canone officina-di-fisica a **dc54a9ab1b00d9f638d8bd4362f7e3a4a930463e**, tree **3f28f19adb5af444fcb5e692262116294ffd1dff**.

Per quella base integrata, la rilevazione conserva:

- [Prodotto, run 46867655518](https://github.com/AndreaMarro/ardesia/actions/runs/46867655518): **SUCCESS, 13/13 job**.
- [HTTPS, run 46867655002](https://github.com/AndreaMarro/ardesia/actions/runs/46867655002): **FAILURE**; il sito serviva **5d1dc8dc7b601aef959d10d564c75462be74708d**, mentre il controllo richiedeva dc54a9ab…. Il gate fallisce prima di collaudare la distribuzione attesa; il risultato non dimostra da solo una regressione del nuovo albero.
- [Corpus, run 46867655223](https://github.com/AndreaMarro/ardesia/actions/runs/46867655223): **IN PROGRESS**, conclusione null, alla rilevazione indicata.

Questi esiti appartengono alla base dc54, non all'incremento locale di usabilità. Nessun deploy o rerun è implicito nella ricevuta.

## Limiti e seguito

Le misure coprono i consumer, i browser e i viewport dichiarati; non costituiscono una prova con persone, un audit completo con tecnologie assistive o una nuova validazione scientifica. La review segue il cleanup/pagehide nel codice, senza dichiarare una nuova prova completa di BFCache o memoria. Nessuna approvazione umana dei DRAFT né pubblicazione editoriale è prodotta da questo lavoro.

Al momento della pubblicazione associare la nuova head e la PR a questo dossier, poi registrare i loro controlli reali senza riscrivere gli snapshot. Mappa, contratti, radar e handoff centrali restano gestiti dal coordinatore.
