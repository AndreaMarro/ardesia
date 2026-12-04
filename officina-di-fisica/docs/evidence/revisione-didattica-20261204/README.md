# Revisione didattica CRIC · R1

**Stato: preview implementata, verificata nel perimetro dichiarato e consegnata alla valutazione; non accettata da Andrea.** L’espansione funzionale, la precedente F6 e gli incassi restano sospesi. Il [mandato operativo vigente](../../REVISIONE-DIDATTICA-20261204.md) dà priorità alla comprensibilità e alla continuità del percorso di studio.

## Consegna da valutare

Il percorso pilota riprende E007, «La parte che emerge»: un blocco di 450 cm³ e densità 800 kg/m³ galleggia in acqua a 1000 kg/m³. La nuova spiegazione accompagna domanda, densità, equilibrio, calcolo, variazione, errori tipici, problema nuovo e appunto nel quaderno.

Sono disponibili due strutture funzionanti sullo stesso contenuto:

- **A · Racconto continuo:** spiegazione e strumenti inseriti nella lettura.
- **B · Spiegazione affiancata:** spiegazione accompagnata dalla rappresentazione del passaggio corrente.

Il selettore apre anche **il lettore attuale del canone** in una nuova scheda per il confronto, rispettando la CSP esistente. Non sono tre nuove edizioni pubblicate: le due alternative sono una proposta editoriale separata, mentre il riferimento legge E007 attraverso i diritti nativi.

| Riferimento | Stato |
|---|---|
| Canone usato come base | `77ce411db3b95afd45cb2a3ebe51588cbdded07c`, ramo `officina-di-fisica` |
| Ramo della proposta applicativa | `revision/cric-esperienza-didattica-20261204` |
| Ramo di questa memoria | `docs/cric-esperienza-didattica-20261204`, derivato da `a7225d867f1c26065bfa3f7512c0465d7eee9b90` |
| PR prodotto | [#386, bozza](https://github.com/AndreaMarro/ardesia/pull/386), head `4679f883f55fded6e8dfa83a217f1f8c0444d7aa`; `BLOCKED_HUMAN_DECISION` |
| Preview della sessione | Servizio locale nell’ambiente cloud, porta 4173; non è un URL pubblico o un deployment di produzione |
| Accettazione di Andrea | Pendente; R1 non accettata |

La versione pubblica documentata resta `ac3084e0` in modalità verifica. Durante l’audit sono state aperte schermate del dominio pubblico, ma la sua SHA non è stata riletta con health: distinguere la ricevuta storica dall’osservazione visiva corrente.

## Riproduzione da un clone del ramo prodotto

Il runtime non va avviato da questo ramo documentale, che contiene uno snapshot storico. Da un clone pulito del repository, per provare esattamente la candidata consegnata:

```sh
git fetch origin revision/cric-esperienza-didattica-20261204
git switch --detach 4679f883f55fded6e8dfa83a217f1f8c0444d7aa
python3 officina-di-fisica/tools/revision_preview.py --open
```

Il launcher avvia il Core originale e apre `/revisione/index.html` sulla porta 4173 del computer che lo esegue. Usa un archivio sintetico dedicato in `officina-di-fisica/var/revisione-didattica-20261204`, separato dalla produzione. Non crea credenziali: nella pagina scegliere **Apri il quaderno di prova**. `--port` permette un’altra porta; `--data-dir` una nuova cartella vuota; `--check` verifica isolamento e modalità senza avviare il server. Non riutilizzare un database reale per questa prova.

Il codice è in [preview/revisione](https://github.com/AndreaMarro/ardesia/tree/4679f883f55fded6e8dfa83a217f1f8c0444d7aa/officina-di-fisica/preview/revisione), con il [launcher](https://github.com/AndreaMarro/ardesia/blob/4679f883f55fded6e8dfa83a217f1f8c0444d7aa/officina-di-fisica/tools/revision_preview.py). I riferimenti puntano alla SHA esatta della candidata consegnata. Il browser cloud della sessione non rende `127.0.0.1` un collegamento condivisibile con chi legge GitHub.

## Correzione del confezionamento della preview

La prima candidata `006160f923cd3867b452c975dbef90104362b18f` aggiungeva gli otto file a `static/revisione` e cambiava così l’impronta dell’installazione canonica. Il controllo corpus ha rifiutato correttamente le prove fissate sulla versione precedente. I file originali del Core e del client erano identici.

La candidata consegnata sposta gli otto asset, senza cambiarne i byte, in `preview/revisione`. Il launcher locale li espone alla stessa origine mediante un elenco di nomi consentiti; il normale server di prodotto non monta la preview. Il calcolo del fingerprint e i pin delle prove storiche restano invariati. La ricevuta del launcher distingue l’identità canonica dal manifesto separato della proposta e dichiara le dipendenze usate per ricostruire il confronto storico. La verifica browser è stata ripetuta nel nuovo avvio.

## Che cosa conserva il Core

La preview usa sessione, diritti e API del Core esistente. Modelli matematici ed edizioni native restano le autorità. Il salvataggio produce un caso `cric.resource-case/1` con parametri e appunto leggibile: previsione, nota, passaggio e traccia della prova proposta. La riapertura richiede nuovamente i diritti sulla risorsa.

La traccia del percorso **non** è un tentativo valutato dal Core, una ricevuta di lettura o una competenza acquisita. Un appunto modificato produce un nuovo documento nativo immutabile. Non viene creato un quaderno parallelo in localStorage e non vengono inviate raccolte o comunicazioni a studenti.

Il contratto, le prove di integrità e i limiti sono nel [dossier dell’adapter](https://github.com/AndreaMarro/ardesia/blob/4679f883f55fded6e8dfa83a217f1f8c0444d7aa/officina-di-fisica/docs/evidence/revisione-didattica-20261204/core-adapter.md). Le ricevute applicative restano nel ramo prodotto per non duplicare snapshot che potrebbero divergere.

## Audit del riferimento

[Analisi dell’esperienza](AUDIT-REALE.md) · [Inventario delle 34 famiglie](INVENTARIO-SCHERMATE.md) · [Manifest delle 51 catture](audit-manifest.json) · [Schermate](schermi/)

Le immagini 02–08 provengono dal dominio pubblico; 01 e 09–51 dal canone locale. Il manifest conserva la provenienza e la route osservata. Gli URL locali nel manifest documentano la cattura e non sono link di preview pubblica.

L’audit ha osservato ricerca, ingressi e tab C2, lezioni/esempi, lettore, strumenti e banchi, caso e raccolta, allenamento, diario, C6 e fonti. L’area autore è stata raggiunta soltanto fino al gate. Amministrazione ed edizioni interne, autenticazione reale, ordini, consegna a destinatario, guasti e mobile della base non sono dichiarati verificati. Le 51 immagini non equivalgono a 51 prove di accettazione.

## Prove della proposta e limiti di significato

Il ramo prodotto raccoglie [revisione scientifica](https://github.com/AndreaMarro/ardesia/blob/4679f883f55fded6e8dfa83a217f1f8c0444d7aa/officina-di-fisica/docs/evidence/revisione-didattica-20261204/scientific-review.md), [ricalcolo](https://github.com/AndreaMarro/ardesia/blob/4679f883f55fded6e8dfa83a217f1f8c0444d7aa/officina-di-fisica/docs/evidence/revisione-didattica-20261204/lesson-scientific-check.json), [finding e correzioni](https://github.com/AndreaMarro/ardesia/blob/4679f883f55fded6e8dfa83a217f1f8c0444d7aa/officina-di-fisica/docs/evidence/revisione-didattica-20261204/findings-review.md) e ricevute per [adapter](https://github.com/AndreaMarro/ardesia/blob/4679f883f55fded6e8dfa83a217f1f8c0444d7aa/officina-di-fisica/docs/evidence/revisione-didattica-20261204/core-adapter-receipt.json), [stato della UI](https://github.com/AndreaMarro/ardesia/blob/4679f883f55fded6e8dfa83a217f1f8c0444d7aa/officina-di-fisica/docs/evidence/revisione-didattica-20261204/ui-state-receipt.json) e [launcher](https://github.com/AndreaMarro/ardesia/blob/4679f883f55fded6e8dfa83a217f1f8c0444d7aa/officina-di-fisica/docs/evidence/revisione-didattica-20261204/preview-launcher-receipt.json). Una ricevuta tecnica vale per il codice e il perimetro che identifica. I test di stato senza browser non sostituiscono le prove visive.

La [ricevuta browser](https://github.com/AndreaMarro/ardesia/blob/4679f883f55fded6e8dfa83a217f1f8c0444d7aa/officina-di-fisica/docs/evidence/revisione-didattica-20261204/browser-review-receipt.json) e la [review Product Design](https://github.com/AndreaMarro/ardesia/blob/4679f883f55fded6e8dfa83a217f1f8c0444d7aa/officina-di-fisica/design-qa.md) documentano la candidata consegnata: lettura nelle due strutture, figure e variazioni, errore e aiuti, problema nuovo, salvataggio nel Core e ripresa, cambio di account e controllo con tastiera. Le catture 52–67 appartengono alla prima verifica della proposta sui medesimi otto asset. Le 68–70 registrano salvataggio, ripresa dopo reload e apertura del caso nativo attraverso il launcher separato, con un nuovo archivio sintetico.

Sono state provate anche colonne da 320, 390, 768 e 1200 CSS px nella fixture di confronto. Queste colonne non equivalgono a dispositivi mobili reali. Non sono stati verificati Safari, lettori di schermo o studenti reali. La review tecnica e visiva è passata nel proprio perimetro; restano due osservazioni minori sulla sovrapposizione temporanea della conferma e sulla ripetizione di valori nella struttura B. La comprensibilità per Andrea e l'efficacia didattica restano da valutare.

## Valutazione di Andrea

La consegna chiede di provare il medesimo compito nel riferimento attuale e nelle due alternative: trovare l’inizio, seguire il perché delle forze e dei passaggi, formulare una previsione, cambiare una grandezza, risolvere il problema nuovo, salvare e riaprire il proprio appunto.

Registrare la versione provata, dove la lettura rimane faticosa, quali passaggi richiedono spiegazioni ulteriori, se l’interazione aiuta e quale struttura consente di mantenere il ragionamento. **L’esito attuale è pendente.** Nessun confronto con studenti reali è stato eseguito da questo audit, e la prova personale di Andrea non costituisce da sola una misura di efficacia su una popolazione.

Solo dopo il riferimento accettato si definiscono generalizzazione, revisione del catalogo e priorità successive. I precedenti stati tecnici o editoriali `APPROVED` conservano il loro oggetto; non valgono come accettazione didattica della nuova R1 e non vengono cancellati retroattivamente.

## Controllo della memoria dopo il cambio di mandato

Il verificatore storico della consegna richiedeva ancora un prompt operativo per F6. Sul nuovo tree si interrompeva con «Prompt autonomo di fase 6 mancante», perché il titolare ne ha sospeso l’avvio e ha imposto la revisione didattica.

La correzione di [verifica-handoff.py](../launch-20261203/verifica-handoff.py) riconosce la nuova direttiva soltanto quando il mandato vigente è presente. Richiede il dossier R1, la sospensione esplicita di F6, l’accettazione personale ancora pendente, il confronto fra alternative e canone, il comando di riproduzione, la provenienza e l’integrità delle 51 catture e i collegamenti dagli ingressi correnti. Senza il nuovo mandato continua a richiedere il prompt della fase successiva previsto dalla sequenza storica.

Tutti i controlli precedenti su byte del mandato integrale, matrice dei 37 risultati, prove F1–F5 e destinazioni locali restano attivi. Questo adeguamento segue la direttiva di Andrea: non elimina un controllo per dichiarare conclusa R1 e non misura la qualità delle spiegazioni.

Sulla candidata documentale preparata il controllo ha verificato 749 collegamenti locali, 37/37 risultati raccordati, tutte le prove storiche richieste e le 51 catture R1. Lo stesso script sulla baseline F5 ha verificato 753 collegamenti e conservato la richiesta del prompt F6. Due controprove su tree temporanei, senza modificare il worktree, sono state respinte correttamente: collegamento al nuovo mandato rimosso da START HERE e cattura alterata rispetto al manifest. Il controllo va eseguito anche sulla SHA documentale effettivamente pubblicata; il suo esito verifica la memoria, senza accettare il prodotto.
