# Controllo incrociato e correzioni · revisione v3

I controlli sono stati ripartiti tra inventario/percorso, annotazioni e persistenza. Gli agenti hanno condiviso ambiente e contesto: questa separazione del lavoro non è una revisione umana né un giudizio completamente indipendente. Le controprove usano il consumer reale o confini di concorrenza deterministici.

| Problema osservato | Correzione | Prova |
| --- | --- | --- |
| Un inventario basato sui soli file avrebbe contato risorse non raggiungibili o duplicato i riusi C6. | Confronto con loader e filtro pubblicato; ID unici, `courseIds` per il riuso. | 9 test catalogo, 8 test modello, browser completo. |
| I 93 quesiti delle simulazioni non passano dalla pratica singola. | Apertura del fascicolo reale con simulazione/posizione; nessuna attestazione dei figli al download. | Test catalogo contro i payload e percorsi; nessun falso completamento nel modello. |
| Il filtro C6 ignorava le risorse di origine C1–C5 e il dock non riconosceva la stessa risorsa con corso di contesto differente. | Filtri e risoluzione per ID conservano riusi e route effettiva. | C6 completo deduplicato nel browser; caso riuso nel dock. |
| Il collegamento da tastiera `#workspace` era interpretato come ID di materiale e poteva interrompere la mostra del codice. | Gli anchor dell'interfaccia sono distinti dagli ID dell'inventario. | RED conservato e scenario finale Tab/Enter/iscrizione PASS. |
| La ricostruzione della lista poteva rimuovere il pulsante che aveva aperto il dialogo. | Alla chiusura il focus torna alla scheda corrente, oppure al comando di ripresa. | Scenario tastiera finale con Escape. |
| Il submit poteva cancellare caratteri aggiunti mentre attendeva il salvataggio, oppure la bozza di una seconda risorsa. | Risorsa e snapshot fissati; pulizia solo se testo e contesto sono ancora quelli inviati. | Tre prove browser con pausa deterministica sul client e verifica dei record Core. |
| Cambiare persona ricreava una bozza pendente prima del controllo e poteva impedire sempre il logout. | Bozza scritta solo quando modificata, invii completati prima del controllo di uscita. | Cambio persona dopo modifica e riscontro `/me` realmente disconnesso. |
| La modifica del profilo durante import/export poteva cambiare il destinatario dopo un await. | Proprietario e generazione verificati lungo l'intera operazione; vecchia scheda congelata ed esportabile. | Prove negative del client e HTTP con identità attesa differente. |
| L'importazione delle immagini poteva fallire dopo aver già aggiunto record o un'immagine precedente invalida. | Preflight completo dei due archivi prima delle scritture; eventuale errore successivo dichiara la parzialità. | Hash errato nella seconda immagine: zero mutazioni durante preflight. |
| La fase `syncing` precede anche la conferma della scrittura locale. | Testo «Salvataggio e sincronizzazione in corso…»; conferma online solo con ricevuta e locale distinta dagli invii pendenti. | Stato e quota verificati; consumer finale nuovamente eseguito dopo la correzione del testo. |
| Il pannello leggeva un aggregato potenzialmente superato da eventi concorrenti. | Stati ricavati dagli eventi della versione corrente; un evento di annullamento prevale sul vecchio aggregato. | Aggregate azzerato dopo conferma, bottone ancora coerente, annullamento esplicito nel dock. |
| Il parametro della revisione poteva essere scambiato per prova di apertura dopo un redirect. | Apertura associata alla route effettiva riconosciuta; percorsi non censiti rimangono episodi separati. | Caso URI estraneo nel dock; clic PDF registrato come sola intenzione. |

## Errori delle fixture, conservati come tali

Il punto dell'immagine veniva confrontato con uguaglianza strutturale stretta; l'importatore normalizza un'etichetta assente in stringa vuota. La correzione riguarda soltanto quella equivalenza: byte dell'immagine, coordinate, colore, spessore e valore normalizzato continuano a essere confrontati. Il RED è conservato nel dossier.

Il wrapper Chromium presente nell'ambiente non conteneva l'eseguibile. Il download ordinario Playwright è stato rifiutato dal CDN con 403; un runtime pubblico npm, installato fuori dal repository, ha consentito la verifica del prodotto tramite browser. La stampa CLI dello stesso binario ha però incontrato timeout: i due fallimenti del run Python completo restano nella ricevuta, distinti dalle controprove del solo ambiente di stampa. Nessun test del prodotto è stato rimosso o indebolito per attribuire un PASS.

## Limiti mantenuti

I partecipanti sono sintetici. Le prove responsive e touch emulate non sostituiscono telefoni fisici, iOS/Safari o una verifica completa con tecnologie assistive. Le osservazioni reali di Daiana restano da acquisire quando Andrea le fornirà. Il catalogo completo rende i materiali revisionabili; la correttezza scientifica di ogni risorsa, l'efficacia didattica e l'accettazione editoriale richiedono evidenze proprie.

Il secondo run Python completo ha superato entrambe le prove PDF e 148 test su 149. La fixture legacy leggeva il numero di segni subito dopo il comando di ridimensionamento, prima che il browser notificasse `resize`: il getter mostrava già le nuove dimensioni ma il listener non aveva ancora rimosso i vettori. Ora il test attende quello stato osservabile per al massimo tre secondi e mantiene l’asserzione rigorosa di zero segni. Il RED e la controprova successiva sono conservati separatamente; nessuna logica di prodotto è cambiata.


## Correzione successiva alla prima pubblicazione: primo testo dell'annotazione

Il job `collaudo` di `ece5ce73bd18b0391436aa7e7dd3f7110072ae4a` ha superato 148 test Python su 149 e ha fallito la ricevuta remota dell'annotazione con immagine. Il medesimo RED è stato riprodotto localmente prima dell'interruzione dell'ambiente; non è stato archiviato come semplice intermittente CI.

La lettura indipendente di annotatore e persistenza ha isolato l'avvio: i campi erano disponibili prima di `openDatabase()` e `restoreDraft()`. Un input precoce veniva ignorato quando `draft` non esisteva, poi sostituito da `updateInputs()`. L'immagine attendeva `ready`, ma il salvataggio incontrava un'osservazione testuale vuota e si fermava con un errore gestito nel pannello, senza chiamata remota o errore JavaScript non gestito.

La patch `4780dc634348fdf997461c916198ad33961a4526` usa un fieldset disabilitato e `aria-busy` durante il recupero. I controlli vengono abilitati soltanto dopo il ripristino; i disabled specifici di immagine e annullamento restano intatti. Un errore lascia il pannello bloccato e spiegato. Il CSS neutralizza margine e larghezza minima predefiniti del fieldset. Client, bridge e backend non cambiano.

La regressione trattiene deterministicamente la notifica iniziale del vero IndexedDB, verifica che il primo campo non sia utilizzabile e poi la rilascia. Conserva tutte le asserzioni su immagine, punto, ricevuta backend, byte dopo ripresa su contesto vuoto ed export; non aumenta timeout. La raccolta diagnostica include ora gli errori gestiti del pannello. L'intero job principale `collaudo` è **PASS** sulla patch: 345/345 JavaScript, 2/2 contratti e 149/149 Python, inclusi i consumer; gli altri esiti e i limiti hosted restano separati nella [ricevuta](publication.json).

Il controllo editoriale del corpus sulla prima v3 ha segnalato differenze di runtime/epoca rispetto alle evidenze indipendenti: 924 test, 15 failure e 27 errori. Non è stato indebolito o trasformato in approvazione. La successiva matrice WebKit ha anche segnalato un timeout mobile nel ritorno alla ricerca della lente; la causa resta da isolare. Il sistema di revisione rimane una candidata protetta in una PR draft.
