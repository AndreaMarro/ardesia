# Revisione Ardesia–CRIC

Data (Europe/Rome): 2026-12-11T00:37:39+01:00

Modello: gpt-6-luna

Stato: rapporto del modello, revisione indipendente richiesta. Nessuna pubblicazione o approvazione umana.

# Rapporto di revisione parziale — collegamenti e comprensibilità

## Ambito e prove raccolte

Ho letto `index.html` dall’offset 0 per 5.000 caratteri. La lettura **può essere parziale**: comprende l’head e una porzione iniziale del body, ma si interrompe all’inizio della sezione con `id="diario"`.

- **File letto:** `index.html`
- **SHA256:** `4df337e8b4cf84cafc0327dd57ad555c91ed0fa3722c7a5d30bc6cfd83b1cdf5`
- **Controllo automatico pertinente:** `preview-integrity` ha riportato esito positivo, con 65 collegamenti per `index.html` e nessun riferimento interno mancante rilevato. È un controllo deterministico dei riferimenti, non una verifica editoriale o della destinazione nel browser.

## Fatti osservati

Nella porzione letta, la navigazione principale contiene collegamenti a `#programma`, `/diario/`, `#recensioni` e `#contatti`. La sezione introduttiva delle anteprime ha `id="anteprime"` e presenta sei schede: manuale, esercizi e simulazioni, diario, strumenti didattici, notebook e fonti, incontri di gruppo.

Il pulsante «Scopri le sei anteprime» e alcune schede puntano a `#programma`; altre puntano a `#libro`, `#metodo`, `#notebook`, `#contatti` o `/diario/`. Il controllo automatico non ha segnalato ancore interne mancanti nelle pagine controllate.

## Criticità e proposte

1. **Possibile disallineamento tra promessa e destinazione del pulsante.** Nella sezione hero, «Scopri le sei anteprime» punta a `#programma`, mentre l’elenco che nel testo introduce le anteprime è la sezione `#anteprime`. La destinazione esiste secondo il controllo automatico, ma dalla porzione letta non è possibile stabilire se corrisponda all’aspettativa generata dal pulsante. **Conseguenza possibile:** chi cerca le sei schede potrebbe non arrivare direttamente all’elenco appena descritto. **Proposta:** verificare la destinazione nel resto della pagina e, se non conduce alle anteprime, puntare il pulsante a `#anteprime` oppure rendere più specifica l’etichetta.

2. **Possibile ambiguità su che cosa siano i “sei microcorsi”.** Titolo e testo iniziale presentano sei microcorsi, ma le sei schede viste descrivono anche materiali e servizi — per esempio il manuale, il diario, il notebook e gli incontri — non soltanto corsi. **Conseguenza possibile:** il lettore può interpretare le schede come i sei corsi, anziché come sei componenti o esempi dell’offerta. **Proposta:** chiarire se le schede sono “sei percorsi”, “sei risorse” o i sei microcorsi; se i microcorsi sono elencati altrove, indicare esplicitamente dove trovarli.

## Limiti

Non ho esaminato il resto del body di `index.html`, inclusi i contenuti successivi alla porzione letta e le destinazioni delle relative ancore; non è quindi un audit completo della landing. **QR, HTTPS, PDF e altre pagine non letti non sono verificati.** Il risultato positivo del controllo automatico non dimostra che i collegamenti siano comprensibili, che le destinazioni funzionino nell’uso reale o che i contenuti siano corretti. Questo rapporto non costituisce approvazione umana o scientifica dell’intero corpus.
