# Q071 — anteprime effimere, baseline e revisione

Le prove riguardano **due figure nella copia di lavoro del banco autore**,
con il suo renderer reale. Non sono state create nuove edizioni né applicato
l'intero testo proposto. Il pannello autore non equivale alla futura pagina
studente pubblicata.

- [Baseline congelata](baseline/README.md): grafico a 13,099 CSS px a 320;
  prime catture con toast conservate, catture definitive libere da sovrapposizioni.
- [Revisione verificata](corrected/README.md): soltanto font da 18/19 a 20,
  minimo 14,555 CSS px a 320 e 18,218 a 390. Nessun overflow o clipping osservato.
- [Review tipografica indipendente](../gold-proposal/typography-review.md):
  geometria, testi, CSV e dati fisici invariati; nessun ulteriore browser eseguito.
- [Proposta completa](../gold-proposal/README.md): testo e figure proposti,
  ancora separati dall'adozione e dalla pubblicazione nell'app.

## Per leggere e riprendere senza questa chat

Leggere prima report, screenshot e impronte; non occorre rieseguire la prova
per comprendere l'esito. I due script sono conservati esattamente nella forma
eseguita e contengono i percorsi assoluti del workspace di origine. Non vanno
lanciati dentro queste cartelle di evidenze: scrivono report e immagini nella
propria directory, che deve essere una nuova directory di lavoro.

Per un replay distinto, usare un checkout pulito del prodotto a
`3c31fe930efe7ab6cc62a15d8894df9735bdc234`, con Python 3 e le dipendenze
Playwright del package; indicare un eseguibile Chromium disponibile tramite
`ASTRA_CHROME`. I risultati qui conservati usano Chromium 158.0.8127.0: un
altro ambiente o browser produce una nuova evidenza, non eredita questi esiti.

Copiare lo script in una directory nuova e aggiornare esplicitamente le
costanti `root`, `proposal` e il comando riportato nel suo report. Conservare
la verifica della head, gli hash prima/dopo e i limiti a database effimero,
upload e anteprima, senza save/publish. Registrare la nuova impronta dello
script adattato e non sovrascrivere baseline o revisione esistenti.

Gli input della baseline sono la [proposta immutabile a 8a387e0](https://github.com/AndreaMarro/ardesia/tree/8a387e03bcb8b90099a2bde29e25aeb0a2f909b6/officina-di-fisica/docs/evidence/launch-followthrough-20261202/gold-proposal).
Gli input corretti sono in `../gold-proposal`; il grafico SVG deve avere
SHA-256 `8bdbc013aeaf3999d4a9af9250550c722f974780cf87afce6438462648c409c5`.
Confrontare comunque gli otto input con il report scelto prima di attribuire
un replay alla stessa proposta.

I manifest interni conservano gli hash originali. Se un file pubblicato ha
ricevuto la sola normalizzazione EOF, il [manifest esterno](../manifest.json)
indica la copia normalizzata e l'originale byte-identico nell'archivio raw.
Il criterio locale di 14 CSS px non è una certificazione di accessibilità,
scientifica, pedagogica o editoriale.
