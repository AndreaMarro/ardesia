# Verifica mirata · candidata 6aebfec

Fixture locale SQLite, commit `6aebfec3f607015420bbe0d4a70a41d4a44aa9ae`. Chromium 148.0.7778.96 a 320, 390 e 1280 px. WebKit 26.4 e Firefox 150.0.2 a 320 e 390 px sui blocchi formula. La preferenza di movimento ridotto era attiva nei viewport mobili. Il desktop usava la preferenza predefinita. Il campione non include screen reader, dispositivi fisici o una convalida WCAG completa.

## Riscontro che blocca la lettura da tastiera in WebKit

I blocchi hanno `overflow-x:auto`, MathML nel DOM e nessun `tabindex` esplicito. Nella verifica WebKit non ricevono il focus dopo 50 Tab né dopo 50 Option+Tab a partire dal contenuto. Otto frecce a destra producono uno spostamento orizzontale di 0 px. La presenza di MathML non rende visibile il tratto fuori viewport a chi usa la tastiera.

| Percorso | Viewport | Larghezza visibile → totale (WebKit) | Chromium, scorrimento effettivo | Firefox, scorrimento effettivo | WebKit |
|---|---:|---:|---:|---:|---:|
| Anteprima C2, formula | 320 | 294 → 464 | +170 | +170 | 0 |
| Anteprima C2, formula | 390 | 360 → 464 | +104 | +104 | 0 |
| Soluzione Q056, prima formula | 320 | 294 → 350 | +55¹ | +56 | 0 |
| Soluzione Q056, seconda formula | 320 | 294 → 301 | —² | +7 | 0 |

¹ In Chromium la formula ha larghezza totale di 349 px. ² La seconda formula non rientrava nei tre nodi segnalati da axe in Chromium. I delta positivi arrivano al bordo destro. [WebKit](webkit/report.json), [Firefox](firefox/report.json), [Chromium](report.json).

## Altre verifiche del campione

- L’indice ha nome leggibile e risponde a Invio. È chiuso all’apertura a 320/390 px e aperto a 1280 px. Il focus resta sul controllo dopo la scelta.
- «Torna al quesito» si raggiunge con tre Tab dal contenuto a tutte e tre le larghezze. L’anello del focus è visibile e continuo, spesso 3 px. Invio apre la stessa attività e mette il focus sull’attuale pulsante del selettore dei quesiti. [320 px](return-focus-320.png), [390 px](return-focus-390.png), [desktop](return-focus-1280.png).
- Il testo della chiusura dell’offerta C2 è visibile. Il checkout non contiene un form d’ordine e Tab raggiunge «Percorsi». Contrasto calcolato della notifica 12,47:1. [Scheda a 320 px](closed-320.png).
- Gli incompleti axe di contrasto campionati riguardano soprattutto glifi di formule e frecce decorative. Il rapporto calcolato tra i colori CSS e il primo sfondo opaco è almeno 13,99:1 nel campione. I testi di indice e ritorno misurano 10,15:1 e 15,07:1. Nessuna eccedenza orizzontale dell’intera pagina nei dodici snapshot Chromium. [Dati e nodi](report.json).

Per ripetere dallo stesso workspace, usare `node work/sol-evidence/accessibilita-umana/check.mjs`, poi ripeterlo con `CRIC_A11Y_ENGINE=webkit` e `CRIC_A11Y_ENGINE=firefox`. Il runner usa i browser Playwright del package e si ferma se la SHA non inizia per `6aebfec`.
