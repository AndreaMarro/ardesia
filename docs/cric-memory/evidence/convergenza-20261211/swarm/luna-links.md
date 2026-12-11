# Revisione Ardesia–CRIC

Data (Europe/Rome): 2026-12-11T00:55:39+01:00

Modello: gpt-6-luna

Stato: rapporto del modello, revisione indipendente richiesta. Nessuna pubblicazione o approvazione umana.

# Rapporto — collegamenti e ingresso dalla landing al diario

## Perimetro e criterio

Ho esaminato esclusivamente le porzioni indicate di `review/luna-links-1.txt` e `review/luna-links-2.txt`. Il controllo riguarda i collegamenti e le etichette presenti in questi estratti: non stabilisce se le pagine o le destinazioni funzionino effettivamente nel browser.

**Distinzione importante:** un `href` mostra la destinazione dichiarata nel markup; un’ancora è riscontrabile come esistente in queste letture solo quando vi compare anche un elemento con il relativo `id`. Né l’uno né l’altro dimostrano che una pagina sia raggiungibile o che la funzione promessa si comporti come descritto.

## Fatti osservabili

- Nella landing, il link di navigazione **“Diario”** punta a `/diario/`. Anche il riquadro di anteprima **“Esplora il diario”** e il pulsante **“Esplora il diario”** nella sezione dedicata puntano a `/diario/`.
  **Fonte:** `review/luna-links-1.txt`, intestazione di navigazione, scheda 03 e sezione `id="diario"`.
- La landing offre inoltre **“Prova l’esempio”**, che punta a `https://quaderni-ardesia-cric.vercel.app/studente.html#quaderno/esempio`. È un ingresso distinto dalla pagina `/diario/`, verso un URL esterno nel markup.
  **Fonte:** `review/luna-links-1.txt`, sezione `id="diario"`.
- Nella pagina del diario, **“Apri il diario di esempio”** punta allo stesso URL esterno con `#quaderno/esempio`. **“Prova il problema del raccordo”** punta invece allo stesso percorso con `#metodo`.
  **Fonte:** `review/luna-links-2.txt`, hero e sezione `id="dimostrazione"`.
- Nell’estratto della landing è presente il target `id="diario"`; nell’estratto del diario è presente `id="dimostrazione"`. In entrambe le letture il collegamento salta al `main` con `id="contenuto"`. Questi sono riscontri statici di corrispondenza tra frammento e `id`, non prove di funzionamento nel browser.
- La pagina del diario dichiara **“Puoi aprirla senza un account”** e descrive una dimostrazione con dati inventati. Nell’estratto della landing il diario è presentato come esempio di distinzione tra tentativi con aiuto e in autonomia. Sono promesse e descrizioni leggibili nel testo, non comportamenti verificati.
- Il diario contiene un collegamento con etichetta **“Guarda la dimostrazione”** verso `#dimostrazione`, dove il markup include un video e una trascrizione. La presenza del video e della trascrizione nell’HTML non verifica riproduzione, correttezza delle didascalie o corrispondenza fra media e testo.

## Problemi e interventi proposti

### 1. L’ingresso dalla landing distingue poco la pagina informativa dall’esempio esterno

**Gravità: media — possibile confusione nel percorso.** La landing presenta più link con l’etichetta “Esplora il diario” diretti a `/diario/`, ma nella stessa sezione propone “Prova l’esempio” verso un URL esterno. La distinzione è deducibile dagli URL nel markup, non necessariamente dall’etichetta da sola.

**Fonte e porzione:** `review/luna-links-1.txt`, scheda 03 della griglia `preview-grid` e sezione `id="diario"`.

**Intervento preciso:** mantenere “Esplora il diario” per `/diario/` e rinominare il link esterno, per esempio, in **“Apri l’esempio nel quaderno”**. Se la destinazione esterna è effettivamente fuori dal sito, si può esplicitare **“Apri l’esempio nel quaderno esterno”**.

**Conseguenza attesa:** chiarire che un link porta alla pagina di presentazione del diario e l’altro all’esempio.
**Verifica necessaria:** controllare in browser che `/diario/` mostri la pagina attesa e che il link esterno apra la voce indicata.

### 2. Il testo “senza un account” esprime una condizione non verificata

**Gravità: media — aspettativa d’accesso potenzialmente disattesa.** L’affermazione è chiara, ma queste letture non consentono di verificare se l’esempio si apra senza login o senza altri passaggi.

**Fonte e porzione:** `review/luna-links-2.txt`, hero del diario, nota sotto i pulsanti: **“Dimostrazione con dati inventati. Puoi aprirla senza un account.”**

**Intervento preciso:** mantenere la frase solo dopo aver verificato l’accesso effettivo senza account. In attesa della verifica, sostituirla con **“Dimostrazione con dati inventati. Apri l’esempio nel quaderno.”**

**Conseguenza attesa:** evitare una promessa non confermata sulle condizioni di accesso.
**Verifica necessaria:** provare la destinazione senza account; nessuna verifica di login è stata svolta in questa revisione.

### 3. L’etichetta del link al frammento `#metodo` promette uno specifico problema

**Gravità: media — possibile disallineamento fra etichetta e destinazione.** Il link si chiama **“Prova il problema del raccordo”**, ma il frammento dichiarato è `#metodo`. L’estratto non mostra il contenuto né il target di quell’ancora nella pagina esterna: non è quindi possibile stabilire se conduca direttamente al problema del raccordo.

**Fonte e porzione:** `review/luna-links-2.txt`, sezione `id="dimostrazione"`, link **“Prova il problema del raccordo”**; destinazione `https://quaderni-ardesia-cric.vercel.app/studente.html#metodo`.

**Intervento preciso:** se `#metodo` apre davvero il problema del raccordo, mantenere il link e verificare tale corrispondenza. Se non lo apre direttamente, correggere la destinazione usando l’URL verificato della voce oppure sostituire l’etichetta con **“Apri il quaderno di esempio”**, che non promette un punto specifico.

**Conseguenza attesa:** ridurre il rischio che l’utente arrivi in una sezione diversa da quella annunciata.
**Verifica necessaria:** aprire la destinazione e confrontare il punto di atterraggio con l’etichetta.

### 4. Altre destinazioni interne non riscontrabili come ancore esistenti negli estratti

**Gravità: bassa — limite di verifica, non difetto accertato.** La landing contiene link verso `#libro`, `#programma`, `#recensioni`, `#contatti`, `#metodo` e `#notebook`; la pagina del diario contiene, fra gli altri, link verso `/#programma` e `/#c2`. Le porzioni lette non mostrano tutti i rispettivi elementi con `id`. Non è corretto concludere che le ancore manchino: potrebbero trovarsi fuori dagli estratti.

**Fonti e porzioni:** `review/luna-links-1.txt`, navigazione, pulsanti e griglia delle anteprime; `review/luna-links-2.txt`, navigazione, collegamenti di ritorno e sezione “Continua a studiare”.

**Intervento preciso:** nessuna correzione di destinazione è giustificata dai soli estratti. Verificare ciascun frammento contro l’`id` effettivo della pagina di destinazione; correggere eventuali frammenti non corrispondenti.

**Conseguenza attesa:** evitare link interni che non portino alla sezione promessa.
**Verifica necessaria:** controllare i target nelle pagine complete e provarli nel browser.

## Limiti

Non ho eseguito test browser, verifiche di raggiungibilità o di HTTPS, né prove di accesso con o senza account. Non ho verificato la riproduzione del video o il funzionamento dell’app esterna. La copertura resta limitata alle porzioni contenute in `review/luna-links-1.txt` e `review/luna-links-2.txt`; i frammenti non visibili in tali porzioni non sono dichiarati inesistenti.

## Ricevuta delle letture effettive

- review/luna-links-1.txt — SHA256 `6738e87c6f65e8e09fd598155ff2dbde61d7d686ff67f1b3d855be96261ea662`; offset 0, caratteri 4900.
- review/luna-links-2.txt — SHA256 `cb01d5ba7d8232ec4dd36793006c3530c3998992f7c027b534054629b685e2e8`; offset 0, caratteri 4446.
