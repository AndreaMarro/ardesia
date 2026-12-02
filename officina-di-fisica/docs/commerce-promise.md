# Promessa dell’offerta e ricevuta — 2 dicembre 2026

Il checkout composto distingue l’acquisto di materiali, incontri e combinazioni;
il quaderno mostra inclusioni e condizioni registrate nell’ordine. Il percorso
commerciale rimane quello descritto in [guida-autore](guida-autore.md): stessa
configurazione, transazione, conferma manuale e concessione degli accessi.

## Invarianti del consumer

- `server/application/orders.py` rimane l’autorità. Solo digitale e combinata
  concedono accesso ai materiali dopo la conferma; incontri registra l’ordine
  confermato per gli incontri descritti. Nessuna prenotazione automatica di posti
  o calendario viene introdotta.
- Importo e stato della ricevuta restano `o.cents`, `o.mode` e `o.state`.
  Inclusioni e condizioni vengono esclusivamente da `o.snapshot.description`
  e `o.snapshot.terms`, con escaping tramite il modulo `/js/ui.js` condiviso.
  Le righe originali restano leggibili; campi storici vuoti non vengono
  ricostruiti dall’offerta corrente.
- Nel checkout, le inclusioni fra corsi vengono da `course.includes` e dai
  titoli del catalogo corrente. Per C6 questi sono C1–C5, ma il componente non
  contiene una regola speciale per C6. Tale riepilogo è visibile soltanto con
  offerte digitali o combinate. La ricevuta non aggiunge retroattivamente
  inclusioni prese dal catalogo corrente, perché non fanno parte dello snapshot.
- Il client scientifico in `static/`, prezzi, default, server, pubblicazione e
  ledger rimangono invariati. [frontend.py](../multidiscipline/frontend.py)
  applica ogni nuovo hook una sola volta e rifiuta una sorgente cambiata o
  ambigua. [commerce-promise.js](../multidiscipline/static/js/commerce-promise.js)
  contiene soltanto presentazione, senza sessione o stato commerciale propri.

## Prova e riproduzione

[browser-commerce-promise.mjs](../tests/browser-commerce-promise.mjs) usa il vero
server composto, SQLite temporaneo e due account personali sintetici. Parte dal
checkout, crea ordini di verifica, cambia la descrizione corrente, legge la
ricevuta originale, conferma gli ordini attraverso il banco autore e verifica
l’accesso al materiale protetto solo per l’offerta combinata. Controlla testo
HTML mostrato letteralmente, layout a 390 px, isolamento e cambio account nello
stesso browser. È richiamato dal runner browser già in CI.

La fixture usa **sempre modalità verifica e 1 € fittizio**, senza coordinate
bancarie. La variazione dei valori configurati 39→99 non modifica il prezzo
esposto in questa modalità: la prova attesta conservazione dell’importo fittizio
e dello snapshot, non un checkout o un accredito bancario reale. Le condizioni
visualizzate sono esattamente quelle fittizie fissate dal server.

```sh
python3 -m unittest tests.test_commerce_composition tests.test_resource_composition -v
ASTRA_CHROME=/percorso/chromium ASTRA_RESULTS=/percorso/evidenze node tests/browser-commerce-promise.mjs
```

Il RED riproduce omissione della ricevuta e promessa indistinta. Esiti, impronte,
ambiente e limiti della singola esecuzione devono accompagnare la candidata;
nessun PASS si trasferisce automaticamente a una SHA successiva. Questo
incremento non conferma prezzi, calendario, capienza, prontezza commerciale
complessiva o approvazione delle bozze scientifiche: valgono il
[mandato di lancio](LAUNCH-20261202.md) e le relative autorità.

Dal 3 dicembre il checkout composto usa la modalità restituita con le offerte e invia i dati del riepilogo accettato. Il server confronta modalità, prezzo, titolo, tipo, inclusioni e condizioni con la ricevuta nella stessa transazione dell’ordine. Una difformità risponde 409 prima del commit. Anche il riuso di un ordine precedente passa dal confronto. Le integrazioni preesistenti possono continuare a omettere il campo opzionale `reviewedOffer`. Per i corsi chiusi la pagina conserva l’anteprima disponibile. [Collaudo del checkout](../tests/browser-commerce-promise.mjs) · [Scheda di lancio](COMMERCIAL-READINESS-20261202.md).
