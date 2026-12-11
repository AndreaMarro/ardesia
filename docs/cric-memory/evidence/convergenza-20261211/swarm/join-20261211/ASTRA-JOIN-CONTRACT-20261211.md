# Contratto del join Astra — 2026-12-11T01:22:22+01:00

## Oggetto e stato

Candidato **preparato e non avviato** per AND-287, agente esistente `74efe95f-3bea-40c2-b62e-eaf4a204bbe1`, modello richiesto `gpt-6.2-astra`. Il join è una pre-revisione dello snapshot pubblico `08227b5b959fa33e3adceae7f7d6e151e0d5991f`. Non sostituisce i gate finali AND-280–283 e non copre il nuovo incremento di copy/prezzi su cric.studio.

Il modello leggerà **10.647 caratteri di estratti verbatim**, selezionati dagli otto rapporti originali e accompagnati da contesto del coordinatore esplicitamente attribuito. Il coordinatore root ha dichiarato di aver letto tutti gli originali; questo non significa che Astra API li leggerà integralmente. Gli otto originali restano nel pacchetto di provenienza, con ID, hash, intervalli di caratteri e stato nativo.

## Evidenza ammessa

- Tutti gli otto rapporti hanno tre risposte provider complete e due letture effettive degli input pinnati.
- Quattro run nativi sono `succeeded`.
- Quattro run nativi sono **`failed`**: i rapporti modello erano completi e l'errore successivo era soltanto HTTP 400 del hook di consegna, causato da `commentClientRequestId` non UUID. Gli stati originali rimangono invariati.
- Le quattro ricevute di recupero attestano la consegna successiva del coordinatore a `in_review`, con owner lead, zero nuove richieste provider, report/hash originali e costi conteggiati una volta.
- Il join rifiuta altri fallimenti, report mancanti o alterati, risposte incomplete, recovery discordanti, richieste provider aggiuntive nella recovery e selezioni non verbatim.
- Il totale originale degli otto run nella contabilità nativa è **0.117083400 USD**, stato `estimated`. Non è una fattura; il recupero non genera una seconda voce di costo modello.

## Approvazione interna richiesta prima del modello

`astra_entrypoint.py` richiede `root-join-review.json` creato dal coordinatore root. Deve contenere decisione `approved_for_synthesis`, revisore `Astra / root`, otto originali letti, data con fuso, gli hash esatti sotto e i quattro record recovery esatti. Il file `root-join-review-template.json` è intenzionalmente **non approvato**: il suo valore pending viene rifiutato. Nessuna nuova conferma dell'utente è richiesta o prevista.

| Oggetto | SHA-256 |
|---|---|
| Manifest join | `97d751bd758d83c71d1c0830aa0398f93433c2adb23d4d4fce57621e04a7b8db` |
| Selezione | `7d5d91326841c6f47c008f8e8d34df098b9bd4f0369372f544a5f9267dee2400` |
| Configurazione | `087c60e5d2b3a6d8285fd1e13815208c9d71ba13eac9d7dd7c7e6b42ab6a4493` |
| Entry point | `71b67077bd3400bc8ecece2a19995b47fccb9af637baf7b6a8e82c8bed784601` |
| Hook v3 | `b1c30e42e1fa0a7ed4dfa876e0b3c2af24c55f1b3f686d008a38fefe6293eeef` |

## Limiti di esecuzione e consegna

Il runner conserva ammissione nativa, hard stop, policy unpriced e riserva storica di incertezza. Prima del dispatch il coordinatore rilegge il budget; a ogni richiesta il runner verifica l'ammissione nativa. Nessuna ipotesi sul saldo dei 50 euro. Riserva massima Astra **2,40960 USD**, cap del run **2,50 USD**, due POST, massimo 50.000 token di input riservati per POST e limite serializzato 24.000 byte; output 2.048 poi 8.192. La disponibilità dell'esatto modello viene verificata via GET al runtime. Nessun retry automatico di POST, shell generata dal modello o modifica al prodotto.

Il wrapper esegue il hook v3 solo dopo un rapporto validato. Il hook PATCHa esclusivamente la propria issue a `in_review` con commento correlato e UUIDv5 valido; lascia l'assegnazione invariata durante il processo per non cancellare il run. Nel caso Astra il worker e il lead coincidono. A terminale, il coordinatore verifica l'esito e disabilita wake/timer. Mai convertire una consegna fallita in native succeeded né rilanciare per ricreare un rapporto già completo.

## Prove eseguite

Il 11 dicembre 2026: 27 test distinti nuovi PASS, sia in cloud sia sul Mac: 16 su raccolta/recupero/estratti e 11 sull'approvazione esatta; nessuna chiamata provider nei test. Il gruppo v3 separato ha già eseguito 43 test distinti PASS, comprendendo i 28 core del runner; non va sommato a riesecuzioni precedenti per gonfiare il conteggio. Le GET reali dei run durante la preparazione hanno restituito i quattro succeeded e i quattro failed attesi. Il preparatore non ha cambiato l'adapter né inviato richieste provider.

Il nuovo hook v3 è coperto da test e da verifica dello schema UUID effettivamente installato; **non è ancora dichiarato riuscito in un run modello reale**. La recovery board autorizzata ha già usato UUID validi ed è stata accettata, ma non sostituisce l'osservazione della prossima consegna gestita.

## Riferimenti locali

`prepared-astra-join.json`, `inputs-join/manifest-join.json`, `inputs-join/astra-join.txt`, `join-selection.json`, `astra_entrypoint.py`, `native_handoff_v3.py`, `test_prepare_join.py`, `test_astra_entrypoint.py`, `root-join-review-template.json`.
