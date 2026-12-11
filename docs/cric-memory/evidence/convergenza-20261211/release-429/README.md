# Rilascio della nuova apertura commerciale · 11 dicembre 2026

**Registrazione: 2026-12-11T14:38:08+01:00. Responsabile: root; verifica indipendente: Sol 6.1 nativo della sessione.** La nuova landing è pubblicata su [cric.studio](https://cric.studio/). L’alias è stato aggiornato alle 14:31:08.906 CET; la verifica pubblica anonima è terminata alle 14:33:37.744 CET. Non è stato inviato alcun messaggio commerciale né acquistata pubblicità.

## Cosa vede il visitatore

L’apertura presenta i microcorsi di Fisica per il semestre filtro e consente di provare direttamente un esercizio sui fluidi. Prezzi e durata sono leggibili subito: C1–C5 a 39 € ciascuno, quattro incontri da 90 minuti; C6 a 55 €, sei incontri da 90 minuti. Le lezioni sono online in diretta e i materiali sono inclusi. Calendari, risultati e disponibilità non sono stati inventati.

Il libro conserva copertina e tre pagine pubbliche dell’estratto. Il collegamento alla pagina 73 conduce alla prova C2 e il ritorno conserva la pagina. Il diario usa un’immagine autentica dell’esempio sintetico e mantiene raggiungibile [l’esempio originale a due pagine](https://quaderni-ardesia-cric.vercel.app/studente.html#quaderno/esempio). Le scelte di layout, la tastiera e la riduzione del movimento sono documentate nella [candidata](../../paperclip-20261210/vetrina-commerciale-20261210/anteprime-20261211/apertura-editoriale-20261211/README.md).

## Identità della distribuzione

| Oggetto | Identità verificata |
| --- | --- |
| PR | [#429](https://github.com/AndreaMarro/ardesia/pull/429), integrata con merge ordinario |
| Head verificata | `39088e063dfd903c751bf842f499225f9e9a3d29` |
| Merge su main | `d694dbfebbe35ef33f123f86c8ebc80d22fc3e83` |
| Albero Git comune | `6d13ba68d8d60057baf4dd33c5102f95836f7b58` |
| Manifest SHA-256 | `f52e71c95af8de6191750f48b3e72dec2c47387037b8e34b6c3142f202aefaf4` |
| Preview verificata | `dpl_2YYpwpAXqSQwszjMv3odKH9UPFNi` |
| Produzione | `dpl_HRHg6APehRdi5oWrCRoubGiDRtdn`, `READY`, target `production` |
| Alias verificati dal provider | `cric.studio`, `ardesia-cric-medicina.vercel.app` |
| Precedente rilascio conservato | `dpl_3SSJoUh4k3ULgqCnec7Hmq8pABAy`, corrispondente alla #428 |

Il provider conserva la SHA della head: l’equivalenza con il merge è provata dall’identità dell’intero albero Git, non dedotta dal titolo della PR. Il primo tentativo di promuovere direttamente la preview ha restituito HTTP 422 `INVALID_ARGUMENT`, perché quell’operazione richiede un deployment di produzione. La distribuzione effettiva è stata creata dal deployment verificato con `withLatestCommit=false` e target `production`; non è stata selezionata una nuova revisione implicita.

## Prove e limiti

- I quattro workflow sulla head sono riusciti. Dopo il merge, [ci](https://github.com/AndreaMarro/ardesia/actions/runs/48791311480) e [CRIC memory](https://github.com/AndreaMarro/ardesia/actions/runs/48791311536) sono entrambi `completed/success`; i sette job del primo sono riusciti. La [ricevuta GitHub](github-receipt.json) conserva gli identificativi.
- La preview ha superato il confronto dei 28 file, otto esclusioni e due percorsi. La verifica pubblica è una prova separata, anonima, sul dominio effettivo: [rapporto completo](report.json), 28/28 SHA-256 identici, 8/8 risposte 404 per le destinazioni escluse, 2/2 percorsi a 390 e 1440 px, zero errori di pagina o HTTP nei percorsi.
- La matrice locale precedente copre Chromium, Firefox e WebKit, ciascuno a nove larghezze da 320 a 1920 px, oltre a tastiera, assenza di JavaScript e preferenze di movimento. Le prove sono eseguite in browser reali con viewport emulate; non certificano telefoni fisici o prestazioni di campo.
- Le esclusioni non equivalgono a una privatizzazione della storia Git. Il manuale completo e le nuove proposte editoriali non fanno parte dei 28 file distribuiti. La funzione di rinvio persistente del diario appartiene alla candidata distinta [#430](https://github.com/AndreaMarro/ardesia/pull/430).
- I contatti dei sei corsi sono stati verificati senza attivarne l’invio. Il prezzo pubblicato conserva la decisione di Andrea; il rilascio tecnico non costituisce approvazione umana dei materiali didattici.

Le immagini `390-hero.png`, `1440-hero.png` e i due ritorni alla pagina 73 provengono dal sito pubblico. Nessun token, cookie, URL con accesso privato o dato di studente è incluso nel dossier.
