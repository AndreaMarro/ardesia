# Posizione del risultato di C3-E003 v1

Lo studente sintetico dispone del diritto su C3 e della ricevuta v1 di C3-E003. Dalla home apre «Riprendi lo studio» con Invio, poi il titolo integrale nel quaderno. Il browser carica i font e misura un DOM Range sui caratteri «0,499 L» nel quarto blocco dello svolgimento. Il primo rilevamento avviene a scorrimento zero. Il framebuffer ha altezza 820 CSS px, densità 1 e movimento ridotto. [Confronto completo](../README.md)

| Lettore integrale a 1280 px | Y iniziale, Chromium / WebKit | Altezza dei caratteri | Pagina giù per vedere tutto il risultato |
|---|---:|---:|---:|
| Base `63fe9b69` | 785 / 786 | 22 px | 0 / 0 |
| Head intermedia `b26d3ec7` con invito su riga autonoma | 823 / 824 | 22 px | 1 / 1 |
| Stessa pagina intermedia con la sola riga nascosta nel DOM | 785 / 786 | 22 px | 0 / 0 |
| Proposta in memoria, invito e metadati con contenitore di paragrafo | 793 / 794 | 22 px | 0 / 0 |
| Head `578c1753`, collegamento diretto nella riga dei metadati | 793 / 793 | 22 px | 0 / 0 |
| Merge `4f17d7b8`, nuovo archivio sintetico | 793 / 793 | 22 px | 0 / 0 |

Alla larghezza di 320 px il testo integrale richiede una pressione in tutti i casi. Con l’invito definitivo i caratteri del risultato cominciano a y=988/989, a fronte di 1000/1001 sulla head intermedia e 962/963 sulla base. Il titolo rimane di circa 7 px più in basso su desktop e 26 px più in basso a 320 rispetto alla base. Il controllo passa da circa 108 × 19 a 108 × 24 px, conserva un contorno di focus solido e Invio apre la selezione v1 dello stesso corso. In stampa il collegamento è nascosto. [Base](63fe9b69.json) · [Intermedia e variazione isolata](b26d3ec7.json) · [Head](578c1753.json)

Le schermate Chromium mostrano l’intero framebuffer. [Base](base-1280.png) · [Intermedia con risultato sotto il bordo](head-1280.png) · [Posizione simulata](riga-meta-1280.png) · [Head del prodotto](riga-definitiva-1280.png)

Sul commit integrato il secondo replay trova lo stesso bordo inferiore a 815 px su entrambi i motori. A 320 px il risultato integrale comincia a y=988/989. Su tutte e quattro le combinazioni il collegamento riceve il focus, Invio apre C3-E003 v1 nello stesso corso e il foglio in modalità stampa nasconde il comando. [Ricevuta sul merge](merge/geometria-invito.json) · [Framebuffer sul merge](merge/riga-definitiva-1280.png)

Il replay crea un archivio temporaneo, assegna il solo diritto C3, apre i due browser e registra le coordinate, il focus, gli hash delle immagini e il commit del checkout. Con la head intermedia esegue anche le due variazioni isolate nel DOM. `APP` è il package di prodotto, `PERCORSI` la cartella che contiene il dossier dei percorsi. Richiede le stesse dipendenze del replay principale. Sulla base usare `prima`, sulle due head usare `dopo`. [Misura ripetibile](misura-posizione.mjs)

```sh
node "$PERCORSI/posizione-e003/misura-posizione.mjs" "$APP" esito-e003 dopo
```
