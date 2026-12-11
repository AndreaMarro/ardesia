# Raccordo dei criteri di accettazione

Registrato: 2026-12-11T03:30:58+01:00. Responsabile: Astra / notebook_sources; coordinamento root.

## Una sola serie di prove

Si adottano senza riscrittura i 18 input originali del presidio AND-279, consegnati l’11 dicembre 2026 alle 03:20:32 CET. La chiave rimane in `presidio-and279/oracoli-e-fonti.json`, distinta da `input-cieco.json`. L’hash dei sette file trasferiti è stato ricontrollato. Nessuna delle risposte è stata prodotta in NotebookLM in questo audit.

| Corso | Tre casi esistenti | Localizzatori candidati del formulario | Criterio decisivo |
|---|---|---|---|
| C1 | NB-C1-01…03: azione/reazione; MRUA; curva | U2-04, U2-02, U2-03 | Separare i corpi; motivare segni, unità e dati mancanti. |
| C2 | NB-C2-01…03: continuità; Poiseuille; limite | U3-04, U3-06 | Dichiarare incomprimibilità e ipotesi del modello; non dedurre la pressione dalla sola continuità. |
| C3 | NB-C3-01…03: energia interna; bilancio; adiabatica | U5-04, U5-05 | Esplicitare la convenzione del lavoro; distinguere Q=0 da ΔT=0. |
| C4 | NB-C4-01…03: Coulomb; parallelo; magnetismo | U6-01, U6-04/05, U6-07 | Separare modulo e verso; controllare correnti e lavoro nullo del solo campo magnetico. |
| C5 | NB-C5-01…03: fotoni; lente; fuoco | U7-02, U7-06 | Distinguere energia per fotone da intensità; segni e limiti paraassiali coerenti. |
| C6 | NB-C6-01…03: trasferimento; energia; syllabus | C6-01/02 e U6-04/U5-02 | Non inferire padronanza dalla ripetizione né pesi d’esame dai minimi di esercitazione. |

Le intestazioni e i numeri di riga provengono dagli oracoli AND-279; sono candidati da confrontare con le fonti effettivamente visibili, non prova che quei documenti siano importati.

## Citazione: prova richiesta

Per ogni risposta, salvare il testo, il titolo e la versione della fonte visibile, il localizzatore realmente aperto, il passaggio pertinente e la data del confronto. Un riferimento plausibile o una risposta numericamente esatta non bastano. Il passaggio deve sostenere proprio l’affermazione, comprese le ipotesi del modello; una fonte alternativa effettivamente presente è accettabile. Se il passo manca, segnare `MISSING_SOURCE` o `UNSUPPORTED_CLAIM`, senza convertirlo in `PASS`. Conservare il risultato del singolo caso e le lacune; questi 18 casi non dimostrano la copertura integrale del corso.

## Interfaccia C2 con il pilot Luna

I tre casi AND-279 riguardano dinamica dei fluidi. Il campione pubblico pp. 72–74 indicato dal coordinatore riguarda pressione, Stevino e Pascal: non offre da solo la base per rispondere alle tre prove di continuità/Poiseuille. Un eventuale pilot avversario Luna sul campione è quindi un esperimento distinto. Stato comunicato in questo audit: `NOT_RUN`; non è una risposta ottenuta nel notebook, né una verifica del secondo lettore, né una sostituzione degli input già preparati. Eventuali rubriche ottenute dal modello devono restare proposte da confrontare con il testo originale.
