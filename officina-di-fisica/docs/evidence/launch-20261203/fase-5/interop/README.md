# Un caso dal quaderno, una lezione dall’esportazione

Dal risultato «Archimede» il client stdio legge C2-L004 v1, *Guardare il volume spostato*, dalla biblioteca C2 esportata. L’host MCP Apps carica la risorsa della risposta reale e negozia l’azione di apertura tramite il ponte ufficiale. L’host testuale rende il collegamento restituito dallo stesso server. Il destinatario apre CRIC con la propria sessione, seleziona l’istruzione ricevuta e il caso. A 900 kg/m³ e 450 cm³ ritrova 405 cm³ immersi, 45 emersi e la tavola. L’esportazione iniziale non forniva il raccordo. [Base](base/mcp.json) · [Head](head/mcp.json) · [Merge](merge/mcp.json)

Il replay usa due processi stdio, due origini HTTP distinte, il vero Handler del prodotto e una directory SQLite nuova. Il ponte host riceve il risultato di `tools/call` e la risorsa HTML da `resources/read`. L’iframe ha il solo permesso di eseguire script. Lo strumento legge una biblioteca di dieci lezioni pubblicate. URL personale, ricevuta, note, titoli e identità del destinatario non sono esportati. Lo stesso collegamento apre per ciascun utente il proprio quaderno sul Core. Il secondo client HTTP usa una nuova login e confronta l’intero documento ed entrambe le rappresentazioni con la prima sessione. [Ponte del banco di prova](host/ponte.mjs) · [Script principale](prova.mjs) · [Secondo host del revisore](../review/mcp.mjs) · [Protocollo MCP Apps](https://github.com/modelcontextprotocol/ext-apps/blob/main/specification/2026-01-26/apps.mdx)

Nel test di indisponibilità si spegne davvero il server dell’host di prova. Il socket rifiuta la connessione, mentre la pagina del banco aperta nel browser ricarica dal Core e i registri restano identici. Spegnendo invece il Core, un nuovo processo stdio legge ancora la stessa lezione esportata. Il test indipendente include anche il client che negozia la scheda ma non dispone di `openLinks`. In quel caso si legge l’indirizzo per aprirlo nel browser. La compatibilità osservata riguarda l’SDK ufficiale e i due host sintetici riproducibili. Non è stato impiegato un account di un host commerciale. [Verifica distinta su quattro identità](../review/merge/mcp-identita.json)

Per ripetere su un checkout pulito installare le dipendenze del prodotto e di questa fixture. La variabile `APP` indica la directory `officina-di-fisica`, `DOSSIER` la directory F5 e `ESITO` una directory di lavoro separata.

```sh
npm ci --prefix "$APP"
(cd "$APP" && npx --no-install playwright install chromium webkit)
npm ci --prefix "$DOSSIER/interop/host"
node "$DOSSIER/interop/prova.mjs" "$APP" "$(git -C "$APP" rev-parse HEAD)" merge "$ESITO"
```

Per osservare la base usare la SHA di ingresso e l’argomento `base`. Il percorso richiede Python 3 e Node 22 o successivi. La scheda non richiede librerie esterne nel prodotto; le dipendenze versionate sotto `host` servono alla riproduzione.
