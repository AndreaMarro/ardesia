# Dal quaderno alla spiegazione

Il compito del tutor era ritrovare «La parte che emerge» oppure «Volume di un campione gassoso», leggere il risultato e poter giustificare il modello. Nel quaderno la riga mostra ID, titolo ed edizione segnata. Il titolo apre la lettura integrale. Per i due svolti v1 è disponibile «In breve». Il collegamento specifico per C6 mantiene il corso completo nella navigazione. [Criteri di F2](../../../../RESEARCH-RADAR-20261202.md#decisioni-operative-per-le-fasi-37) · [Rubrica F3](../../fase-3/README.md) · [Dossier F4](../README.md) · [PR prodotto](https://github.com/AndreaMarro/ardesia/pull/381)

## Compito e scelte del tutor

1. Dalla home, «Riprendi lo studio» apre il quaderno personale. In un quaderno vuoto la sezione mostra zero letture e zero collegamenti a letture segnate. Quando la più recente è C3-E003 e la consegna chiede E007, si sceglie la riga di E007. L’ultima lettura, da sola, porterebbe all’esempio sul gas. [Home](prima/chromium-320-C2-E007-integrale-home.png) · [Quaderno prima](prima/chromium-320-C2-E007-integrale-quaderno.png) · [Quaderno dopo](head/chromium-320-C2-E007-integrale-quaderno.png)
2. Il titolo mantiene l’accesso diretto all’intero v1. «In breve» richiede le stesse due attivazioni dalla home e mette in pagina due blocchi dell’edizione ricevuta dal Core. Per E007 sono il bilancio di forze e il calcolo del complemento a 90 cm³. Per E003 sono l’equazione del gas perfetto e la conversione che porta a 0,499 L. La spiegazione breve è limitata a queste due edizioni. [E007 integrale prima](prima/chromium-320-C2-E007-integrale-lettore.png) · [E007 breve](head/chromium-320-C2-E007-breve-lettore.png) · [E003 integrale prima](prima/chromium-320-C3-E003-integrale-lettore.png) · [E003 breve](head/chromium-320-C3-E003-breve-lettore.png)
3. Un Invio su «Modello e passaggi» apre lo svolgimento nello stesso indirizzo. Con il profilo iniziale di lettura continua ricompaiono tutti i cinque blocchi di E007 e i quattro di E003. Il controllo nativo mantiene il focus sul riepilogo quando lo si espande. Il tutor può proseguire per gruppi (3+2 o 2+2) e tornare al testo intero. La preferenza di ritmo opera sui blocchi dello svolgimento. Le due letture brevi riusano la fonte pubblicata e i suoi dati accessibili. [Dettaglio E007](head/chromium-320-C2-E007-breve-dettaglio.png) · [Dettaglio E003](head/chromium-320-C3-E003-breve-dettaglio.png)

## Confronto misurato

Base prodotto `63fe9b69`, head `578c1753`, su checkout puliti. Il registro conserva le SHA complete.

Account studente sintetico con diritto al corso, ottenuto con ordine di verifica e conferma in archivio effimero. Per ciascun percorso la precondizione è una lettura v1 già segnata. In ogni cella i risultati sono nell’ordine **Chromium / WebKit**, un’esecuzione per motore. I millisecondi sommano i tempi osservati da ciascuna delle due attivazioni da tastiera alla disponibilità del quaderno e del lettore. Non misurano il tempo di comprensione. Il framebuffer ha altezza 820 CSS px e densità 1. «Pagina giù» conta i tasti necessari per rendere interamente visibili i caratteri del risultato, rilevati con un DOM Range sulla rappresentazione visibile. [Otto percorsi di partenza](prima/ricevuta-percorsi.json) · [Sedici percorsi sulla head](head/ricevuta-percorsi.json)

| Larghezza CSS px | Edizione v1 | Vista | Pagina giù per il risultato | Due attivazioni, ms |
|---:|---|---|---:|---:|
| 320 | C2-E007 | Base, integrale | 1 / 1 | 2522 / 511 |
| 320 | C2-E007 | Head, integrale | 1 / 1 | 483 / 338 |
| 320 | C2-E007 | Head, in breve | 0 / 0 | 659 / 343 |
| 320 | C3-E003 | Base, integrale | 1 / 1 | 417 / 563 |
| 320 | C3-E003 | Head, integrale | 1 / 1 | 1706 / 330 |
| 320 | C3-E003 | Head, in breve | 0 / 0 | 1063 / 321 |
| 1280 | C2-E007 | Base, integrale | 1 / 1 | 410 / 515 |
| 1280 | C2-E007 | Head, integrale | 0 / 0 | 346 / 344 |
| 1280 | C2-E007 | Head, in breve | 0 / 0 | 536 / 416 |
| 1280 | C3-E003 | Base, integrale | 0 / 0 | 382 / 453 |
| 1280 | C3-E003 | Head, integrale | 0 / 0 | 404 / 539 |
| 1280 | C3-E003 | Head, in breve | 0 / 0 | 531 / 460 |

A 320 px il documento mantiene la larghezza del viewport. Le formule delle due viste brevi rientrano alla misura effettiva. Nel dettaglio v1 la formula più larga eccede il riquadro di 149 px in E007 e 78 px in E003 e si può scorrere. La figura di E007 v1 rimane schematica. Il cambiamento di geometria 80/90% segue il gate della proposta v2. [Misure del lettore](head/ricevuta-percorsi.json) · [Proposte e geometria](head/anteprima-autore.json)

Sul lettore integrale di E003 a 1280 × 820, una prima collocazione di «Leggi in breve» fra consegna e testo spostava i caratteri del risultato di 38 px in basso su entrambi i motori. Per vederli occorreva una pressione aggiuntiva di Pagina giù. Nascondere soltanto quella riga restituiva le coordinate di partenza. Accanto all’ID e all’edizione il collegamento occupa in altezza 24 px e il risultato rientra per intero nel primo schermo. A 320 px il comando va a capo e l’integrale richiede la stessa pressione della base. Il collegamento è raggiungibile da tastiera ed escluso dal foglio stampato. [Misure, schermata intermedia e replay](posizione-e003/README.md) · [Schermata della head](head/chromium-1280-C3-E003-risultato.png)

## Ricevute e confini

- **Revoca.** Prima si apre la riga nel quaderno con diritto C6. La fixture rimuove quel diritto prima dell’attivazione del collegamento ancora visibile. Il server risponde 403, l’app presenta «Accesso al materiale» e anche il reload conserva il gate. Riaprendo il quaderno scompaiono i collegamenti brevi. Il quaderno conserva la ricevuta della lettura già avvenuta. Su entrambi i motori ciascuno dei due svolti è stato aperto anche con C6 esplicito, conservando il corso durante l’apertura breve. [Casi e ricevute](head/ricevuta-percorsi.json)
- **Edizione sostituita.** Il Core della base registrava la versione live al click. Con C1-E005 v1 già a schermo e la v2 tornata live, la vecchia pagina segnava v2. Ora la scrittura riceve versione vista e sessione. Nella stessa transazione il Core verifica l’accesso e il confronto con l’edizione annulla una scrittura incompatibile con HTTP 409. Dopo il rientro e il reload il lettore apre v2, il quaderno mantiene v1 letta e il tutor vede «Segna la nuova versione come letta». La fixture carica solo nell’archivio effimero la v1 storica di C1-E005 e ripristina la v2 già pubblicata nel canone. [Registro prima](prima/ricevuta-percorsi.json) · [Registro dopo](head/ricevuta-percorsi.json) · [Sorgente storica](https://github.com/AndreaMarro/ardesia/blob/0b3db3a0a1ad807b6546ab77508e0ff6041d0737/officina-di-fisica/content/C1.json)
- **Segnalibro di un’altra edizione.** Il collegamento breve fissato a v2 quando il Core restituisce v1 mostrava l’integrale sotto l’URL della versione richiesta. Ora presenta l’edizione richiesta, quella disponibile e il comando «Apri il testo integrale v1». Prima di quella scelta i blocchi e il comando di registrazione sono assenti. La scelta mantiene C6 e la ricevuta originale. Anche il messaggio temporaneo di lettura indica ID ed edizione dello svolto salvato, così resta identificabile durante una navigazione veloce. [Segnalibro prima](prima/segnalibro-edizione.png) · [Segnalibro sulla head](head/segnalibro-edizione.png) · [Ricevuta dopo il cambio live](head/ricevuta-edizione.png)
- **Lettura e autonomia.** Nei 16 percorsi della head, aprire breve, dettaglio, gruppi e testo integrale conserva una lettura, zero tentativi e zero competenze. Per C2-Q036 su tre account separati per motore, 13 kg senza aiuti dà una prima evidenza e una famiglia autonoma. Dopo un indizio la risposta è corretta e assistita con zero famiglie autonome. Aprire lo svolgimento registra aiuto, zero famiglie e risposta corretta assente. [Riepiloghi del Core](head/ricevuta-percorsi.json)
- **Prove sigillate.** In ciascun motore i tre fascicoli C6 presentano 31 quesiti ciascuno, senza chiave, soluzione o suggerimento aperto. Il DOM prima della consegna offre zero comandi per indizi, svolgimento o risposta breve. I quattro stimoli illustrati conservano gli alt della consegna. Per forza–tempo e ciclo p–V la descrizione comunica geometria e verso. Per specchi e rete resistiva comunica traiettoria o collegamenti. Nel primo fascicolo il reload ritrova la scelta registrata. [Prova di entrambi i motori](head/ricevuta-percorsi.json)
- **Anteprime autore.** Un secondo archivio isola E007, E003 e Q071. Il replay autentico F3 importa i lotti in bozza, riapre le v2 nella UI autore e le v1 nel lettore con diritto. Sono riuscite sei aperture per ruolo sui due motori e sei estrazioni A4. Il lettore riceve 403 sull’editor. L’impronta delle 991 edizioni live prima e dopo coincide. [Ricevuta editoriale](head/anteprima-autore.json) · [Schermate e PDF dei due ruoli](head/anteprime-e-a4.zip)

Andrea ha confermato che per questa sessione non erano disponibili persone consenzienti. Partecipanti osservati 0. Primo tentativo personale, motivazione riferita, comprensione del nome ed esperienza con ausili personali rimangono da osservare. Tempi, aiuti, ritorni ed esiti qui riportati provengono dalle esecuzioni automatiche controllate. I nomi dei profili che compaiono nelle schermate sono sintetici.

## Ripetizione sul commit integrato

Il merge `4f17d7b8b173e6649a93566d7e59a41a2d77c040` ha come genitori la base `63fe9b69` e la head `578c1753`, con tree `5aae289b21a636ccb4f7404e56b32765b9a8869c`. Sul checkout pulito, Chromium 148.0.7778.96 e WebKit 26.4 hanno ripetuto i 16 percorsi, i 14 casi di contesto e le 12 verifiche delle consegne. Per ciascun percorso coincidono con la head l’edizione aperta, i blocchi iniziali e il numero di pressioni di Pagina giù per raggiungere il risultato. Entrambi i motori hanno ricevuto 403 dopo la revoca e 409 al cambio dell’edizione già a schermo. Il registro conserva le durate della singola prova, il focus e le impronte delle 16 schermate. [Commit integrato](https://github.com/AndreaMarro/ardesia/commit/4f17d7b8b173e6649a93566d7e59a41a2d77c040) · [Percorsi sul merge](merge/ricevuta-percorsi.json) · [E003 nel framebuffer](posizione-e003/merge/geometria-invito.json)

In un secondo archivio dedicato alle edizioni, sei anteprime v2 si sono aperte con il ruolo autore e sei letture v1 con il diritto sul corso. La stampa ha prodotto sei A4 con testo estraibile. Il lettore riceve 403 sull’editor e l’impronta delle 991 edizioni live coincide prima e dopo l’importazione in bozza. Il replay ha registrato zero errori browser e zero richieste esterne. [Ricevuta editoriale sul merge](merge/anteprima-autore.json) · [Schermate e sei A4 sul merge](merge/anteprime-e-a4.zip)

## Riproduzione

Occorrono Node 22 o successivo, Python 3 con SQLite, dipendenze del package ottenute con `npm ci` e le versioni Chromium/WebKit del relativo Playwright. Su Linux `npx --no-install playwright install --with-deps chromium webkit` installa i due motori. In `APP` usare il percorso assoluto del package `officina-di-fisica` nel checkout di prodotto, in `F4` questa cartella del ramo documentale. [Replay](prova-percorsi.mjs) · [Edizione storica per la controprova](C1-E005-v1.json)

```sh
node "$F4/prova-percorsi.mjs" "$APP" esito-f4/percorsi dopo
```

Sulla base `63fe9b69b9684defb8cb6aa7ffeaa810a8856233` usare l’argomento finale `prima`. Il replay crea un nuovo archivio SQLite, avvia `multidiscipline.web.Handler` su una porta libera di loopback e rimuove il database al termine. Ciascuna esecuzione salva le schermate, le loro impronte, il commit e le eventuali modifiche locali. Il test di revoca agisce soltanto sul grant sintetico del profilo provato. Il confronto editoriale richiede anche Poppler e un renderer Chrome per la stampa. Nel collaudo locale del commit `866074e3`, a schermo le sei anteprime e le sei letture si sono aperte nei primi due tentativi. Al primo PDF, Chrome macOS ha restituito codice 2 e Chrome for Testing ha superato i 120 secondi del renderer. Con `F3_CHROME` impostata sul binario `chrome-headless-shell` del Playwright installato sono riuscite tutte le sei stampe. La procedura sottostante usa il `server.printing.generate` del checkout prodotto.

```sh
F3="$F4/../../fase-3"
node "$F3/scienza/prova-editoriale.mjs" "$APP" "$F3/scienza/esempi-proposti.astra.json" "$F3/../C2-Q071-per-revisione.astra.json" esito-f4/edizioni
```
