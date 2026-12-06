# CRIC · Riscontro dei rami e nuovo piano operativo

**6 dicembre 2026, 02:13 ora italiana.** Fotografia circoscritta, non attestazione di prontezza. Fonte canonica dei record: questo grafo e il relativo flusso di revisione. Nello Space Ardesia la pagina del precedente V2 è diventata «Piano unico strategico e operativo (V3)»; dossier e piloti esterni sono allegati, non piani concorrenti. Il piano organizza il lavoro, ma non costituisce un rilascio, un acquisto approvato o una prova tecnica.

## GitHub e distribuzione

| Superficie osservata | Esito |
| --- | --- |
| [Main](https://github.com/AndreaMarro/ardesia/commit/e613e3e6128a09fcce68a2db06847db295a7915c) | e613e3e6, memoria introdotta da #388. Nessun aggiornamento rispetto al controllo precedente. |
| [Linea di prodotto](https://github.com/AndreaMarro/ardesia/commit/77ce411db3b95afd45cb2a3ebe51588cbdded07c) | 77ce411d, F5. |
| [Linea storica](https://github.com/AndreaMarro/ardesia/commit/1da56f593f4534449a34d16c51219a82999416d5) | 1da56f59, ingressi #389. |
| [Ramo dei quaderni](https://github.com/AndreaMarro/ardesia/commit/c6db7f9256c7d760bdbf53aca6d0a82c727e3b2e) | c6db7f9 al momento del controllo, base documentale di questo incremento; distinto dal prodotto. |
| [R1.1](https://github.com/AndreaMarro/ardesia/pull/386) | Aperta DRAFT, non integrata, head 8bee65dd. |
| [Health del servizio pubblico](https://officina-di-fisica.vercel.app/api/health) | Il GET ha restituito ac3084e0, edizione 1.1.0; è un riscontro di versione, non una prova autenticata di UI, acquisti o download. |

La ricerca PR nell'intervallo dal 5 dicembre ha restituito #388 e #389. Non dimostra che non esistano rami senza PR o modifiche locali. Non si sono ripetuti i test di prodotto in questo controllo.

## Novità dal lavoro dello Space

- La seconda famiglia C1 e l'esperimento diagnostico C2 sono presenti nell'allegato esecutivo. C1: l'allegato riporta 12 varianti, osservazione rispetto alla traslazione, 60 chiavi alterate respinte e 9 esiti a test diagnostici sintetici. Il riscontro di questa sessione è sulla documentazione, non un retest indipendente di C1. L'aggancio al quesito e al lettore resta proposto.
- C2: prototipo documentato con 12 istanze sintetiche; la prova diagnostica separata contiene 6 risposte inventate e distingue un errore esplicitato dallo stesso risultato senza spiegazione. Nessun provider avviato, nessuna prova con studenti e nessuna integrazione nel lettore. Le chiavi non sono incluse in questa ricevuta.
- Le proposte su strumenti, connettori e investimento non sono decisioni eseguite. Nessuna nuova delega a Codex durante lo stop richiesto, nessuna spesa o attivazione desunta da un piano.
- Restano aperti: PDF nativo C5/accessibilità e prova dei 13 download; riconciliazione del corpus; candidato esatto C1–C6 e revisione umana. C6: distinguere pratica con soluzioni e prova a prima esposizione perché gli ID coincidono sul seed osservato.

## Regola di lavoro del prossimo ciclo

Riconciliare prima ref, CI e writer. Per ogni risultato nuovo lasciare **fonte, revisione, ora, ambiente e ruolo, prova/esito, limite e prima azione successiva**. Usare il record esistente e i tre assi lavoro/prova/accettazione; aggiungere nodi solo per fatti che cambiano la scelta. Conservare i negativi. Prima fetta eseguibile: renderer nativo C5 (anche solo HTML se la build non è disponibile), prova delle famiglie C1/C2 nel normale flusso e classificazione del corpus. Un artefatto verificabile per iterazione vale più di un nuovo rapporto.
