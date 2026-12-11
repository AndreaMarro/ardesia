# Controprova scientifica dei quindici casi C1 e C3–C6

**11 dicembre 2026, 14:11–14:16 CET · gruppo prodotto, orchestrazione nativa Codex.** I quindici risultati attesi del kit AND-279 sono coerenti con le soluzioni ricavate in modo indipendente. Sono state aperte 19 occorrenze di riferimenti Git e 15 fonti esterne pubbliche. Il controllo esatto con frazioni razionali riproduce sei calcoli o rapporti. Le nuove domande eseguite in NotebookLM sono **zero**; nessuna citazione privata è stata osservata.

## Accesso e fonte del blocco

Nella sessione cloud erano presenti il diario pubblico CRIC e una scheda vuota. Una sola apertura dell’origine di NotebookLM è stata respinta dall’**automatic approval review** del browser. Secondo il revisore, i messaggi utente riconosciuti come attendibili nel contesto delegato non autorizzavano l’accesso ai notebook privati dell’account. L’azione è stata fermata prima dell’apertura dell’origine. Non si può dedurre lo stato dell’account, delle condivisioni o del servizio Google da questo rifiuto. Sono rimasti a zero invii, import, creazioni, inviti, cambi di condivisione e spese. Gli URL operativi privati restano nella copia riservata già prevista dal progetto.

Per C1, C3, C4, C5 e C6 la [matrice canonica redatta](../matrice-notebook-redatta.json) conserva associazione del corso, data della fonte, revisione del registro e hash dell’URL. Titoli, edizioni dei materiali e permessi effettivi del notebook al momento di questa prova non sono osservati. Per C2 resta la [precedente prova riuscita su una domanda nuova e relativa citazione](../../percorsi-20261211-0847/notebook/live-pilot-receipt.json), distinta dai 18 input del kit.

## Esito utilizzabile per la revisione

| Corso | Casi confrontati | Controcalcolo o discriminante | Criterio da conservare |
|---|---:|---|---|
| C1 | 3 | Dopo 4 s la posizione è 6 m, lo spostamento +4 m e la velocità −1 m/s. | La coppia di forze della terza legge agisce su corpi diversi. Con altre forze presenti, per l’accelerazione conta la risultante. |
| C3 | 3 | Il sistema riceve 240 J e ne cede 80 attraverso il lavoro, per un saldo di +160 J. | Per richiedere ΔU come risposta univoca, esplicitare che le variazioni macroscopiche di energia cinetica e potenziale sono trascurabili. Anche una risposta che esplicita questa condizione è corretta. |
| C4 | 3 | Nel parallelo 6 Ω e 3 Ω si ottengono 2 Ω, correnti di 1,5 A e 3 A, totale 4,5 A. | Raddoppiare la distanza lascia la forza attrattiva per cariche opposte. L’orientazione assoluta del vettore richiede anche quella della congiungente. |
| C5 | 3 | Con p = 36 cm e f = 12 cm risultano q = 18 cm e ingrandimento −½. | A p = f la formula dà 1/q = 0. Valutare il fascio uscente da ciascun punto oggetto e il limite del modello paraxiale. |
| C6 | 3 | Per il riscaldatore, 24 W per 50 s producono 1 200 J; l’incremento è 0,60 K. | Per NB-C6-02 il formulario generale C6 richiama soltanto la scelta del modello. Una citazione che lo apra da sola copre una parte. Occorrono riscontri per la potenza elettrica e per la calorimetria. In Git sono nelle sezioni C4 e C3, la loro disponibilità dentro il notebook C6 resta da verificare. |

Per NB-C6-01 il disegno sperimentale di Butler distingue domande ripetute e nuovi problemi inferenziali. È un riferimento per definire una prova di trasferimento. Per NB-C6-03 il syllabus ministeriale 2026/27 indica minimi di esercitazione all’interno dei CFU delle unità: 20% nell’unità 1 e 25% nell’unità 2. Un conteggio predeterminato dei quesiti d’esame non si ricava da quelle percentuali. [Butler, 2010](https://pubmed.ncbi.nlm.nih.gov/20804289/) · [Syllabus MUR 2026/27, pagina 2](https://www.mur.gov.it/sites/default/files/2026-06/Syllabus_FISICA_%20finale%202026.pdf#page=2)

## Traccia e ripetibilità

- Le [soluzioni indipendenti](soluzioni-indipendenti.md) sono state scritte dai soli quesiti prima del confronto con il campo `expected`. Il confronto completo, con riferimenti Git, SHA dei file, intervalli di righe e collegamento alle fonti pubbliche, è nella [ricevuta del lotto](receipt.json).
- Il [registro delle 15 fonti pubbliche](fonti-pubbliche.json) associa a ogni caso un capitolo, un’edizione o un documento datato, l’URL e la proposizione controllata. Per i manuali web, edizione e numero di sezione identificano la versione consultata; in assenza di una data d’edizione esplicita vale la data di osservazione.
- La [verifica addizionale del trasporto](verifica-trasporto-pubblico.json) riporta 14 HTTP 200 e un HTTP 203 sul resolver PubMed. L’abstract originale di Butler è stato aperto mediante consultazione web separata. Il digest della risposta HTTP 203 non identifica il testo dell’articolo. Nessun PDF scientifico esterno è stato importato o ridistribuito.
- Il comando `python3 verify_sources.py`, eseguito da questa directory, riproduce la prova locale sul commit Git `3036e588f33219c2eecfea0062080ac4b346814a`, confronta i risultati con la ricevuta e non richiede rete. Il confronto fisico e semantico rimane una revisione tecnica umana o sintetica, distinta dal solo controllo di hash.
