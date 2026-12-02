# CRIC — handoff promessa commerciale e ricevuta

## Stato e identità

Implementazione locale completa nel worktree `ardesia-cric-commerce`, branch
`fix/cric-offer-receipt-20261202`. Commit **`fa0905b0733aed2a7617e9114a79e8834801c2b9`**,
tree **`8e5f12d34c3fc55cd92af9354574fc59ba562b05`**, parent `bb19c0e87a8e1514c63c04433ca139cdb6e962c9`.
Nessuna scrittura remota. Il coordinatore integrerà la differenza documentale
della PR #368 e dichiarerà la dipendenza nella seconda PR. La sua modifica a
`docs/RECOVERY-MAP-20261202.md` resta intenzionalmente fuori da questo commit.

## Comportamento consegnato

- Il checkout distingue offerte digitale, combinata e soli incontri. Non
  promette accesso digitale con l’ultima. La conferma è sempre quella manuale
  dell’autorità esistente, senza prenotazione automatica di posti.
- Le ricevute mostrano `snapshot.description` e `snapshot.terms`, preservano
  righe e caratteri e usano l’escaping condiviso. Importo e stato restano i
  valori originari dell’ordine. Le offerte correnti non riscrivono il passato;
  campi storici vuoti non vengono inventati.
- L’inclusione dei percorsi nel checkout deriva da `course.includes` e dai
  titoli del catalogo. Non esiste una regola speciale per C6 nel nuovo codice;
  la ricevuta non ricostruisce retroattivamente quel catalogo.
- Cinque hook contati esattamente una volta nel compositore chiamano un modulo
  di sola presentazione. `static`, `server`, `content` ed `editorial` hanno
  sottoalberi Git identici alla base: un solo account, ordine e ledger.

## Prove e limiti

- `red/commerce-promise-report.json`: sei asserzioni fallite sui tre difetti di
  presentazione; isolamento, conferma manuale e accesso differenziato già PASS.
- `green-final/commerce-promise-report.json`: **11/11 PASS, exit 0**, Chromium
  **158.0.8127.0**. Due account sintetici, ordini e conferma dal browser reale,
  snapshot dopo modifica dell’offerta, escaping, C6 da dati, materiale protetto,
  cambio account nello stesso contesto e layout a 390 px.
- `unit-composition.log`: **6 test PASS**; per ciascuno dei cinque nuovi anchor
  anche sorgente mancante e duplicata rifiutata. Tutti gli asset composti
  compilano. `git diff --cached --check` PASS.
- `manifest.json`: impronte di codice, log e immagini; i file del commit
  coincidono col runtime misurato. Il campo `head` del report browser era ancora
  la base durante la prova: non va letto come un PASS del solo parent.
- `review.md`: review indipendente di `trace_collection_continuity`, conclusa
  senza finding aperti. Il reviewer ha letto il GREEN finale, confrontato le
  impronte, verificato nove file nativi invariati ed eseguito separatamente i
  due test di composizione commerciale con esito PASS. SHA-256 della ricevuta:
  `7e73597e09d1a220ae9770383b11298088223121d5f172ef29e218a7c1e9cff5`.
  La versione descritta come non committata nella ricevuta coincide con i file
  successivamente inclusi in `fa0905b`; il manifest documenta questo confronto.

L'autore ha inoltre esaminato le due catture finali a 390 px: le condizioni
e il payload HTML sono testo leggibile nella ricevuta, e il checkout degli
incontri dichiara che i materiali digitali non sono inclusi. Questa lettura
visiva non estende le prove ad altri browser o dispositivi.

La fixture usa sempre **verifica, 1 € fittizio, nessun IBAN**. Cambiare i prezzi
configurati 39→99 in questa modalità non cambia il prezzo esposto: non è una
prova di pagamento o prezzo reale. Le condizioni sono la frase di verifica
fissata dal server. Non sono stati eseguiti nuovi test scientifici, attivazioni
commerciali, pubblicazioni editoriali o deploy.

## Riproduzione e seguito

Dal package del nuovo worktree:

```sh
python3 -m unittest tests.test_commerce_composition tests.test_resource_composition -v
ASTRA_CHROME=/tmp/chromium ASTRA_RESULTS=/percorso/evidenze node tests/browser-commerce-promise.mjs
```

Le dipendenze di test sono in una directory `node_modules` ignorata, con link
ai pacchetti già installati. Nessun lockfile è cambiato. La suite è importata
una volta dal runner browser esistente; il contratto è in
`officina-di-fisica/docs/commerce-promise.md`.

Prossimi passi del coordinatore: (1) allineare la base documentale con #368
senza alterare la patch, conservando le impronte del runtime già esaminato; (2) pubblicare
la seconda PR, verificare tree e CI sulla SHA reale; (3) completare separatamente
i dati dell’offerta da confermare con l’owner. La correzione della ricevuta non
approva prezzi, calendario, capienza, contenuti DRAFT o prontezza del lancio.
