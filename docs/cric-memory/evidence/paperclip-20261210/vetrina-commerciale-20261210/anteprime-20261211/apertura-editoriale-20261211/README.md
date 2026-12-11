# Apertura editoriale della vetrina CRIC

**11 dicembre 2026, Europe/Rome.** Candidata commerciale costruita da `main` al commit `3036e588f33219c2eecfea0062080ac4b346814a`, dopo il ripristino degli ingressi al diario. La valutazione è tecnica e redazionale. Il gruppo prodotto ha lavorato tramite orchestrazione nativa Codex. Questo dossier accompagna il passaggio al coordinatore per l’integrazione.

## Dalla vetrina al primo esercizio

Sulla landing pubblicata il primo pulsante portava all’elenco dei corsi. Per leggere un esercizio serviva scegliere una seconda volta. Il metodo presentava tre tappe, ciascuna con un argomento o una destinazione differente. L’ingresso al vero diario funzionava già dopo la #428. La sua anteprima illustrava i quattro tentativi commentati.

1. L’apertura mette in primo piano la prova gratuita sui fluidi. Il collegamento arriva alla domanda, che si può affrontare subito. L’alternativa porta ai sei corsi. Sono espliciti semestre filtro, docente, diretta, entrambi i prezzi, durata degli incontri e inclusione dei materiali.
2. Una sola domanda accompagna il lettore dal disegno delle sonde al confronto delle pressioni. Lo schema distingue il dislivello verticale dalla profondità assoluta. La risposta nativa si apre anche da tastiera e senza JavaScript. Il calcolo usa le stesse condizioni e gli stessi valori della prova pubblica C2.
3. La copertina originale e la vera pagina 73 introducono le tre pagine pubbliche. L’azione di focus o passaggio del puntatore separa leggermente i due fogli se il dispositivo consente il passaggio del puntatore e la preferenza di movimento lo permette. Il lettore, i suoi controlli, l’estratto e il salvataggio della pagina della #425 conservano i byte della release di partenza.
4. La fotografia dello schermo mostra il diario originale aperto su dati inventati. Un solo collegamento comprende l’immagine e il pulsante. Le quattro tappe commentate restano raggiungibili separatamente. La navigazione su telefono conserva tutte e quattro le destinazioni in un’unica fila, con testo a capo e bersagli alti almeno 44 px.

## Due aperture sullo stesso contenuto

![Due direzioni confrontate allo stesso viewport](evidence/due-aperture.webp)

| Direzione | Composizione | Considerazione per la scelta |
|---|---|---|
| A, la prova e il manuale | Domanda e azione a sinistra, copertina e pagina originale affiancate a destra | Porta subito a un’esperienza concreta e mantiene il confronto fra i corsi come seconda azione. |
| B, il programma in primo piano | Tavola del libro a sinistra, testi a destra, azione principale verso il programma | Privilegia chi vuole scorrere tutte le materie. Prima di leggere un esercizio occorre scegliere una scheda. |

Il coordinatore ha scelto A dopo il confronto visivo. La decisione riguarda la candidata. Non sono state misurate conversioni o preferenze di utenti reali. Lo [standard Quaderno essenziale](../../../../convergenza-20261211/ui-ux/standard-visivo-20261209.md) fornisce carta, caratteri, cobalto e gerarchia di lettura. Il giallo riprende la copertina approvata.

## Prove e provenienza

- [Landing pubblicata, schermata del browser](evidence/landing-pubblicata.jpg) e [diario originale realmente aperto](evidence/diario-pubblicato.jpg). È stata percorsa la sequenza programma → prova C2 → pagina Diario → diario a due pagine. Nessun contatto è stato inviato.
- [Prima e dopo su desktop, 1280 × 840](evidence/prima-dopo-desktop.webp) e [su telefono emulato, 390 × 844](evidence/prima-dopo-telefono.webp). I due termini di ciascun confronto usano lo stesso Chromium headless, i font propri del sito, il movimento ridotto e lo stesso viewport. La versione di partenza è la #428 ricostruita e verificata contro il manifest pubblico. A 390 px il bordo superiore del primo pulsante passa da 661 a 457 px.
- [Il caso di studio con risposta aperta](evidence/il-metodo.webp) e [l’anteprima del diario nella candidata](evidence/anteprima-diario.webp). L’anteprima deriva dal ritaglio `(90, 299, 1242, 839)` della schermata originale 1348 × 926 del solo esempio sintetico. La compressione WebP produce 31 740 byte. Il clic apre il quaderno funzionante e consente di scegliere una data.
- [Tre controprove statiche](evidence/controprove.json) e [prova del percorso da tastiera con JavaScript disattivato](evidence/verifica-fallback.json). Le copie temporanee alterate sono state respinte anche aggiornandone appositamente i checksum, così da esercitare le verifiche di contenuto. Le tre famiglie di browser sono state provate in laboratorio.

## Compilazione e verifiche

Dalla directory di questo dossier, con Python 3 e una destinazione nuova:

```bash
python3 build.py /tmp/cric-vetrina-candidata
python3 verify.py /tmp/cric-vetrina-candidata
python3 counterproof.py /tmp/cric-vetrina-candidata
```

Il builder ricostruisce la [release di base #428](../accesso-diario-20261211/README.md), esegue i suoi gate storici, incorpora i tre frammenti HTML e le regole CSS, quindi confronta il risultato con il [manifest della candidata](manifest.json). I file finali sono 28. Ventiquattro file della base restano identici. Le tre modifiche interessano `index.html`, `prove/c2/index.html` e `assets/offerta.css`. Si aggiunge esclusivamente `media/diario-aperto.webp`. L’unico PDF è l’estratto di tre pagine. Il pacchetto pubblicabile contiene soltanto i file della directory generata.

Il gate verifica i riferimenti locali e le ancore delle nove pagine, i riferimenti esterni della landing, la destinazione precisa del diario, le note sui dati inventati e gli asset ammessi. Le controprove introducono separatamente una falsa aggiunta PDF, un collegamento generico al diario personale e un’ancora di esercizio inesistente. Il collaudo non ha usato dati di studenti. Le funzionalità riservate, l’efficacia didattica e le prestazioni sul campo richiedono riscontri distinti. La promozione pubblica richiede la ricevuta della distribuzione effettiva.
