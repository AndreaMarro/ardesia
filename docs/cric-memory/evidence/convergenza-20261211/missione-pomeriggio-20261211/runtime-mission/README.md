# Diagnosi Paperclip e controprova indipendente

Acquisizione nel dossier Git: 11 dicembre 2026, 14:46 CET. Responsabile del raccordo: root. Le osservazioni native conservano gli orari delle rispettive ricevute, fino alle 14:12 CET; la copia in Git non rinnova quelle osservazioni.

- [Diagnosi e contabilità](export/PAPERCLIP-20261211.md): chiamata nativa al catalogo riuscita, tentativi duplicati respinti prima del provider, saldo storico distinto dal saldo attuale.
- [Revisione indipendente](review/README.md): due ripristini prematuri riprodotti. La patch esportata è una candidata respinta, non una correzione installabile o un’autorizzazione ad avviare inferenze.
- [Snapshot nativo redatto](export/native-state-20261211.json) e [contratti dei pilot proposti](export/AND-273-pilot-contracts.json): risultati osservati e lavoro ancora condizionato restano distinti.

Le copie in `export/` e `review/` conservano i byte ricevuti. Per ripetere i test offline, usare come directory corrente `docs/cric-memory/evidence/convergenza-20261211/missione-pomeriggio-20261211` e poi i comandi relativi `runtime-mission/...` indicati nella revisione. Non avviare gli script di controllo nativo: il replay documentato usa soltanto fixture locali e mock. I file elencati dai pin del runtime installato identificano le versioni osservate; non sono una nuova distribuzione dei pacchetti in esecuzione.

L’ammissione a nuove inferenze rimane a zero finché non sono riconciliati credito corrente, limite residuo autorizzato e isolamento dell’esecutore. Il lavoro degli agenti nativi della chat continua nel proprio contesto e non viene conteggiato come esecuzione Paperclip.
