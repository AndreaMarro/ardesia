# Fruibilità della vetrina · 11 dicembre 2026

**Stato acquisito l’11 dicembre 2026, ore 00:14 CET:** candidata distribuita in **preview HTTPS READY**, con i 39 file previsti. [Ricevuta del deployment e dei controlli](preview-deployment.json). La preview e il suo alias richiedono ancora SSO; il collaudo visivo e interattivo resta bloccato. Produzione non promossa, protezioni non modificate.

[Apri la preview con un account autorizzato](https://cric-anteprima-11-dicembre.vercel.app/). Il browser automatico ha rifiutato il passaggio al dominio generale di Vercel per il rischio di aprire il pannello privato dell’account. Non è stato seguito quel percorso. I 39 identificativi della sorgente distribuita corrispondono alle impronte SHA-1 dei file assemblati; questa verifica non sostituisce il browser.

**Preparazione delle ore 00:07 CET:** candidata incrementale sulla PR #406. Base osservata il 10 dicembre 2026: `5af5acbde0dc2ebd74bfd8fcf964ae929b2dc8e2`. Manifest e prove hanno un orario di acquisizione in `Europe/Rome`.

## Che cosa cambia

La pagina conserva caratteri, colori, copertina, ritratto, video e struttura della vetrina esistente. Presenta il libro attraverso tre pagine originali estratte dal PDF promozionale: la copertina si apre, i pulsanti e le frecce della tastiera passano tra le pagine. Il collegamento al PDF resta disponibile. Senza JavaScript le tre pagine si leggono in sequenza. Con la preferenza di movimento ridotto le transizioni sono disattivate.

I sei esempi introduttivi hanno ora dati, ipotesi e spiegazioni in quattro passaggi, con controllo del risultato. C3 sostituisce la frase ambigua sul peso delle masse nel bilancio termico con una mescolanza esplicita: 0,200 kg a 20 °C e 0,100 kg a 80 °C, temperatura finale 40 °C. La review indipendente ha suggerito di esplicitare le unità del calore specifico; la candidata usa kg e J/(kg·K) e spiega gli intervalli di temperatura.

La panoramica descrive che cosa fare con libro, esercizi, dimostrazioni, diario, notebook e incontri. Le FAQ chiariscono accesso, anteprime e funzionamento del recupero. Il diario indica che i dati sono inventati; le quattro date dimostrative includono anno e attributo `datetime`. L’ancora Fluidi apre la relativa scheda. Le immagini social dichiarate ma assenti sono sostituite da risorse effettivamente presenti.

## Assemblaggio

Eseguire da questo dossier versionato:

```bash
python3 build.py /percorso/nuovo-output
```

Il builder richiama prima quello del dossier padre, che ricostruisce e verifica la precedente candidata di 35 file. Poi applica i sette file dell’overlay e verifica tutte le 39 impronte della nuova candidata. L’output è la radice autonoma della vetrina. Non sovrapporla all’applicazione didattica.

Lo ZIP `Ardesia-CRIC-vetrina-anteprime.zip` e le prove `browser.json` nel dossier padre sono lo snapshot precedente di 35 file. **Non rappresentano questo incremento.** Il builder, il manifest e l’overlay di questa cartella sono la consegna corrente da verificare. Alla preparazione delle ore 00:07 non era ancora stato eseguito il deploy; l’aggiornamento delle ore 00:14 e la ricevuta sopra registrano la successiva preview protetta.

## Provenienza e perimetro

- I 35 file iniziali derivano dalla SHA base della #406. Le impronte del manifest precedente sono state confrontate con i byte acquisiti.
- Le tre nuove immagini sono rendering delle tre pagine di `estratto-fluidi.pdf`, SHA-256 `fad2978f55bdc5cf5951689511c70929e0046cdd874503a5b9fcefda4874a890`; corrispondono alle pagine numerate 72, 73 e 74. Nessuna pagina è stata inventata o ridisegnata.
- Il PDF di anteprima mantiene tre pagine e i riferimenti alle fonti. I suoi link estratti puntano all’interno dell’estratto o a College Physics; non al libro completo.
- Il ritratto, la copertina blu e gialla, le immagini e i video sono quelli della candidata preesistente. Le recensioni restano attribuite alle lezioni di Andrea, non a un’efficacia verificata di CRIC.
- Nessun archivio NotebookLM privato, manuale completo, chiave, dato di studente, tracker o richiesta a un modello è aggiunto al pacchetto.
- I link all’esempio nativo del diario aprono ancora il dominio didattico esistente. Questo incremento non cambia le autorizzazioni dell’app né rende riservato il manuale già disponibile altrove.

## Prove e limiti

`static-checks.json` registra collegamenti locali, frammenti, unicità degli ID, risorse delle immagini e assenza di payload esclusi. La sintassi di `assets/anteprima.js` è stata verificata con `node --check`. `review-six-examples.json` conserva il perimetro della review scientifica e linguistica indipendente.

Il browser cloud ha mostrato la vetrina pubblica precedente. Non ha raggiunto il server locale della nuova candidata: connessione rifiutata, poi blocco della pagina d’errore da parte della policy URL. Non sono state usate vie alternative per controllare quella pagina. Le prove visive e interattive della nuova candidata restano **NOT_RUN**, così come l’accessibilità con lettore di schermo. I controlli statici non dimostrano queste proprietà.

## Prima della diffusione

1. La candidata `e847732` è distribuita in preview HTTPS separata. Completare il percorso di accesso autorizzato e provare 320, 375, 820 e 1280 px senza debordamenti, immagini mancanti o testo tagliato. Il browser automatico non ha ricevuto approvazione per l’origine generale Vercel; non rimuovere o aggirare le protezioni per dichiarare il controllo eseguito.
2. Provare apertura del libro, avanti/indietro e limiti delle tre pagine; tastiera, focus, movimento ridotto e assenza di JavaScript. Il PDF completo deve restare assente dalla radice della vetrina.
3. Aprire i sei esempi e controllare che le spiegazioni restino leggibili su telefono; verificare il collegamento Fluidi dal diario e dal notebook.
4. Verificare destinazioni HTTPS e QR, accesso effettivo alle anteprime e condizioni commerciali prima della distribuzione. Il dato Superprof è una verifica datata, non un contatore in tempo reale.
5. Registrare SHA, browser e viewport delle nuove prove. La review dei sei esempi non approva il resto della banca di quiz, il manuale o i notebook.

Campagna Paperclip AND-273, incarichi AND-275 e AND-276. Coordinamento canonico: issue #367; aggiornamenti a State Space, record della memoria e RUNLOG sono integrati dal coordinatore nella stessa sessione.
