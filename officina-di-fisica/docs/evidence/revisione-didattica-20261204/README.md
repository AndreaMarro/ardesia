# R1 · una spiegazione completa da provare

**4 dicembre 2026. Accettazione di Andrea pendente.**

**R1.1 — recupero selettivo e continuità del ragionamento:** [incremento corrente e istruzioni di verifica](r1-1/README.md). Il manoscritto e il consumer correnti contengono questo incremento; le schermate, le ricevute e le osservazioni R1 qui sotto descrivono esclusivamente la [candidata storica `4679f883`](https://github.com/AndreaMarro/ardesia/tree/4679f883f55fded6e8dfa83a217f1f8c0444d7aa/officina-di-fisica/preview/revisione), non sono una nuova prova browser di R1.1.

Andrea ha giudicato CRIC disordinato, poco fruibile e insufficiente nella spiegazione degli esempi. La proposta affronta un percorso completo prima di estendere il lavoro. Non pubblica una nuova edizione nel catalogo e non sostituisce il dominio pubblico. Espansione, F6 commerciale e incassi restano sospesi.

## Provarla

Dal clone del ramo `revision/cric-esperienza-didattica-20261204`, con Python 3 disponibile:

```sh
python3 officina-di-fisica/tools/revision_preview.py --open
```

Il browser del computer apre il percorso. Se non si apre automaticamente, usare l'indirizzo locale stampato dal comando. La preview cloud della sessione è già avviata e viene consegnata attraverso il browser condiviso: la sua porta locale non è un URL pubblico.

Premere **Cominciamo**, quindi **Apri il quaderno di prova** se richiesto. Non servono dati personali o credenziali reali. Il launcher crea un archivio separato e rifiuta una directory non vuota che non appartiene alla preview. [Contratto e isolamento](core-adapter.md).

## Confrontare le strutture

Il selettore in alto offre:

- **A · Racconto continuo:** una colonna di lettura. Disegni e comandi entrano nel punto in cui il ragionamento li richiede.
- **B · Spiegazione affiancata:** il filo della spiegazione, il testo e un disegno laterale che segue il passaggio corrente. Su schermo stretto il disegno ritorna dentro il testo. Contenuto, parametri e appunti sono gli stessi di A.
- **Versione attuale:** apre l'esempio C2-E007 nel lettore originale, in una seconda scheda. L'apertura separata conserva la CSP del Core; non usa un iframe o una copia simulata della vecchia UI.

«Informazioni» collega anche le larghezze CSS 320, 390, 768 e 1200. Sono un controllo della disposizione, esplicitamente distinto da un telefono o da Safari reali.

## Il percorso didattico

Il blocco iniziale ha volume 450 cm³ e densità 800 kg/m³; l'acqua ha densità 1000 kg/m³. Il testo chiarisce la domanda, il significato della densità e le due forze, poi deriva il volume immerso e quello emerso senza saltare cancellazioni e unità. Le figure quantitative seguono il rapporto delle densità. La figura iniziale dichiara invece di essere qualitativa e non anticipa la risposta alla previsione.

Il lettore confronta tre posizioni imposte, cambia la densità a volume costante, riconosce tre errori e affronta un nuovo blocco da 500 cm³ a 900 kg/m³. Indizi e soluzione si aprono su richiesta. Il confronto sul raddoppio del volume compare dopo una risposta corretta o la consultazione della soluzione. Un tentativo successivo al feedback è registrato come aiutato anche se non è stato premuto il pulsante degli indizi.

[Manoscritto completo](lesson-content.md) · [Controllo scientifico](scientific-review.md) · [Sorgente strutturato](lesson-content.json).

## Il quaderno è quello del Core

La nuova pagina conserva previsione, parametri, tentativi, aiuti, soluzione consultata, appunto, variante e punto della spiegazione in un documento nativo `cric.resource-case/1`. Riapre il documento dal Core dopo un nuovo caricamento. La nota rimane leggibile anche nella vista originale del caso.

Il salvataggio non assegna voti, non segna materiali come letti e non attribuisce una competenza. Il codice non crea un secondo registro in localStorage. La ricezione del salvataggio viene mostrata soltanto dopo la risposta del Core; una bozza modificata durante la richiesta rimane da salvare. I documenti precedenti non vengono sovrascritti.

Il Core, il solutore, i contenuti canonici, lo schema, le ricevute e le route originali sono invariati rispetto a `77ce411db3b95afd45cb2a3ebe51588cbdded07c`. La proposta risiede in `preview/revisione`, fuori dal pacchetto statico canonico, ed è servita alla stessa origine soltanto dal launcher di prova. I nuovi testi sono file di proposta nella preview: prima della generalizzazione devono attraversare il normale percorso editoriale e di pubblicazione, con i diritti appropriati.

## Prove e iterazioni

La [ricevuta browser](browser-review-receipt.json) identifica file, impronte, immagini, prove osservate e limiti. Le immagini 52–70 sono in [schermi-preview](schermi-preview/). La 58 mostra il riferimento originale; la 55, la 62 e la 64 conservano difetti incontrati e corretti, non rappresentano l'esito finale. Le 68–70 verificano salvataggio, ripresa e apertura del caso nel client originale attraverso il launcher separato.

Il [rapporto Product Design](../../../design-qa.md) confronta la fonte visiva e la proposta. La [review indipendente del codice](findings-review.md) registra tredici rilievi e le correzioni. Fra le correzioni osservate: disegno laterale rimasto sul paragrafo precedente, geometria sommersa, frecce delle forze, rivelazione prematura del problema finale, classificazione degli aiuti, ripresa dell'ultima traccia, protezione delle bozze e cambio account.

Controlli riproducibili, dalla cartella `officina-di-fisica`:

```sh
python3 tools/check_review_adapter.py
node tools/check_review_ui_state.mjs
python3 tools/check_review_preview.py
```

Il primo controlla l'adapter contro il Core reale in un database sintetico; il secondo esercita funzioni di stato reali in un banco minimo senza browser; il terzo controlla l'isolamento del launcher. [Ricevuta Core](core-adapter-receipt.json), [ricevuta stato UI](ui-state-receipt.json), [ricevuta launcher](preview-launcher-receipt.json). Queste prove non attestano qualità didattica.

Per rigenerare il contenuto dopo una revisione editoriale:

```sh
python3 tools/build_review_lesson.py
```

## Valutazione ancora aperta

La proposta è utilizzabile e confrontabile. Non è accettata da Andrea e non è stata provata con studenti reali. Il controllo dello schermo stretto usa colonne CSS, non un dispositivo fisico; non sono stati provati Safari, un lettore di schermo reale, ordini o consegne a destinatari. Le aree autore e amministrative non sono certificate da questa preview.

La prossima decisione consiste nel provare il percorso, indicare dove il ragionamento o l'interfaccia continuano a creare attrito e scegliere quale struttura merita un'altra iterazione. La generalizzazione e il rilascio del nuovo lettore richiedono quella decisione e il successivo inserimento editoriale dei contenuti. La CI non può sostituirla.

## Separazione della preview dal runtime canonico

La prima candidata `006160f923cd3867b452c975dbef90104362b18f` aggiungeva gli otto file della preview a `static/revisione`. Il controllo esteso ha rifiutato correttamente l’impronta modificata dell’installazione: i file canonici erano identici, ma il bundle includeva anche la nuova proposta. Il [job evidence](https://github.com/AndreaMarro/ardesia/actions/runs/47380927568/job/145208512201) conserva il primo esito negativo.

I file sono stati spostati, senza modificarne i byte, in `preview/revisione`. Il launcher locale serve esplicitamente questa sola superficie; il server canonico non la include. La correzione conserva il calcolo originale dell’impronta e i pin delle prove storiche. Le prove della proposta rimangono identificate separatamente dai propri hash, dal contratto dell’adapter e dalla ricevuta browser.
