# CRIC: audit scientifico-editoriale dei sei quesiti v2

**Osservazione:** 2026-12-11 13:52 CET. **Perimetro:** lettura dei sei record JSON in `AndreaMarro/ardesia`, ref `bbcac2884df669871c2f19eaed1df1f004d672d0` (rilascio prodotto), senza modifiche a sorgenti o archivio. **Confronto:** audit indipendente già presente in `docs/cric-memory/evidence/convergenza-20261211/content/AUDIT-QUALITA-20261211.md` e dossier `.../percorsi-20261211-0847/README.md`. Il primo audit aveva già formulato sei proposte; questo passaggio verifica il contenuto v2 effettivamente committato e cerca solo residui scientifici/editoriali, senza duplicare il report.

## Esito

Nessun nuovo errore scientifico, numerico, di unità o di ipotesi è emerso nei sei record esaminati. I passaggi v2 sono generalmente chiari e adatti a svolgimento senza calcolatrice; le operazioni richieste sono conversioni e rapporti semplici. Due microcorrezioni già individuate nell'audit storico risultano ancora applicabili a C3-Q051 e C4-Q051. Quindi non serve riaprire l'intero audit, ma la revisione editoriale dei sei target non è priva di residui.

## Riscontro per quesito

| Target | Controllo scientifico e didattico | Esito |
| --- | --- | --- |
| C1-Q009 | 1,25 m/s × 3600 s/h ÷ 1000 m/km = 4,5 km/h. Unità cancellate esplicitamente; controllo inverso ÷3,6; distingue valore numerico e velocità fisica. | Corretto, autosufficiente, nessuna correzione ulteriore. |
| C2-Q051 | Continuità per fluido incomprimibile, stazionario, senza rami; A₂<A₁ implica v₂>v₁ sotto uniformità per sezione. Bernoulli nel tubo orizzontale ideale implica p₂<p₁. Distrattori sono legati ai bilanci. Limiti del vaso reale esplicitati. | Corretto. Assunzioni ora dichiarate; nessuna correzione ulteriore. |
| C3-Q051 | ΔV=0,5 L; 120 kPa·L = 120 J; lavoro dal gas +60 J; Q entrante +35 J; ΔU=Q−W=−25 J. Verifica inversa corretta. | Calcolo e unità corretti. Resta ambigua la frase sull'errore «ignorando il segno del lavoro»; vedi patch esatta sotto. |
| C4-Q051 | 30 Ω ∥ 60 Ω = 20 Ω; in serie con 10 Ω = 30 Ω; 9 V/30 Ω=0,30 A. Verifica indipendente: 3 V sul resistore da 10 Ω, 6 V sui rami, 0,20+0,10=0,30 A. | Calcolo corretto. Manca una riga che ricavi la regola del parallelo da Vₚ comune e somma delle correnti; vedi inserto. |
| C5-Q051 | La luce è elettromagnetica e può propagarsi nel vuoto; acqua, suono e fune richiedono un mezzo materiale. Il criterio distingue il tipo d'onda dall'intensità. | Corretto e adeguato alla difficoltà definitoria; nessuna correzione ulteriore. |
| C6-Q053 | p+q=64 cm; immagine reale e |m|=q/p=1 comportano p=q=32 cm; legge sottile dà f=16 cm; controllo a 2f. | Corretto. Distingue chiaramente 64, 32 e 16 cm e usa il modulo dell'altezza; nessuna correzione ulteriore. |

## Due patch già segnalate nell'audit esistente

**C3-Q051 — sostituire la frase**

Prima:

> Errore frequente: scrivere +25 J ignorando il segno del lavoro.

Dopo:

> Se ottieni +25 J, controlla l’ordine: hai fatto 60 − 35, cioè lavoro meno calore. Qui il saldo è ciò che entra meno ciò che esce: 35 − 60 = −25 J. Se invece sommi 35 e 60 ottieni +95 J e stai contando il lavoro uscente come entrante.

Il testo attuale spiega la convenzione, ma «ignorare il segno» non identifica l'operazione che produce +25 J; l'esempio esplicito lega l'errore al conto sbagliato.

**C4-Q051 — inserire dopo «Le correnti dei due rami si sommano.»**

> Chiamiamo Vₚ la tensione comune ai rami: I = Vₚ/30 + Vₚ/60, mentre per il resistore equivalente I = Vₚ/Rₚ. Perciò 1/Rₚ = 1/30 + 1/60.

La soluzione poi svolge correttamente l'aritmetica, quindi non va sostituita. L'inserto rende visibile il passaggio concettuale che giustifica la formula.

Queste sono riprese puntuali delle due microcorrezioni indicate in `AUDIT-QUALITA-20261211.md`; non sono nuove scoperte e non vanno conteggiate come un secondo audit completo.

## Condizioni per futura adozione versionata

1. Il titolare editoriale conferma i due ritocchi e rivede i sei record completi, inclusi prompt, figure, risposte, opzioni e metadati associati.
2. Una revisione indipendente verifica le formule renderizzate e la corrispondenza tra risposta corretta e spiegazione; prova il client effettivo.
3. L'operazione di adozione usa la base versione massima corrente e aggiunge una nuova edizione (conservando v1 e la v2 sorgente immutabili); mai re-inizializzare l'archivio o sovrascrivere tentativi/progressi. Se si integrano i due micro-ritocchi alla v2, la nuova proposta diventa v3 rispetto alla v2 sorgente, previa conferma delle regole del modello dati.
4. Il fingerprint/receipt dimostra quali versioni sono state servite nell'archivio dopo l'adozione; il solo commit dei JSON o una preview non basta. Mantenere separato il controllo da studente autenticato, ancora non attestato.

**Limiti:** verifica testuale dei record v2 al ref indicato, con ricalcoli manuali delle relazioni numeriche; nessun rendering browser delle formule, prova con studenti, nuova lettura database, approvazione editoriale o mutazione eseguita.
