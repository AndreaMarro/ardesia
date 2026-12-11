# Process dedicato: esito e riparazione richiesta

## Stato corrente — 2026-12-11T16:18:59+01:00

La [review indipendente della candidata concreta](independent-native-review/README.md) dà GO circoscritto offline e alla successiva verifica in istanza isolata:6testautore più7controprove PASS, patch ricostruita sui due JS pinned, guardworker invariato. Nessuna installazione o nuovo pilot. AND292 resta fallito in sicurezza; perdita del wake prima enqueue è fail-closed con perdita di liveness, non idempotenza generale.

## Cronologia conservata

Registrazione 2026-12-11T15:57:18+01:00, Europe/Rome. Il [pilot AND-292](native-pilot-and292.json) si è fermato in sicurezza alle 15:37:13 CET: due wake collegati a un run. La provenienza del recupero concorrente non soddisfaceva il contratto del worker, che ha respinto prima del claim. Nessuna consegna; agente paused, coda vuota e nessuna richiesta provider osservata. Ledger 3,88542348 USD invariato; eventi senza tariffa da 40 a 41, senza prezzo dedotto.

La review v2 offline e il suo GO restano prove anteriori al pilot, non una conferma del successo nativo. Il modello offline della riparazione dispatch ha quattro test PASS secondo il riscontro root; la vera candidata richiesta non è ancora installata. Non si autorizza un nuovo dispatch dalla sola lettura di questo dossier.
