# Candidata di PR con aggiornamento sincrono del lettore

Il primo gate prodotto su `dc60de5` ha rilevato una differenza temporanea nell’HTML di C1-E018 dopo «Mostra tutto». Il lettore ripristinava il contenuto prima che il ridimensionamento del browser ripristinasse gli attributi delle formule scorrevoli. È stata mantenuta l’asserzione originale di uguaglianza. Il modulo ascolta l’evento del lettore nel passaggio di cattura e aggiorna gli attributi nella stessa interazione. La suite lunga dell’app è passata a 1440, 810 e 390 px, insieme ai controlli tastiera. [Job che ha rilevato la regressione](https://github.com/AndreaMarro/ardesia/actions/runs/47006226035/job/143912106239) · [Correzione](https://github.com/AndreaMarro/ardesia/commit/03b068161b30c2c9960bcaacdbc87f9e43bc7637)

Candidata `03b068161b30c2c9960bcaacdbc87f9e43bc7637`, tree del prodotto `bcb86267642935b72f10183896bef1b731474521`, deployment protetto `dpl_HCb1j3tcvmZF41L99mH9upCZmJLD`. Il percorso della versione pubblica conserva il proprio esito.

| Prova completata in preview HTTPS | Ricevute |
|---|---|
| 485 sorgenti su 485, 191 risposte da 190 file statici, 13 PDF uguali byte per byte | [Sorgenti Git](sorgenti-git.json) · [Upload](upload.json) · [Asset HTTP](statici.json) · [Fascicoli autorizzati](fascicoli.json) |
| Percorso completo del lettore su tre motori, ricerca, quaderno, recupero e versione letta prima e dopo | [Chromium desktop](darwin-chromium-1440-banco.json) · [Firefox tablet](darwin-firefox-820-tavola.json) · [WebKit telefono](darwin-webkit-320-tavola.json) |
| Medesima run, edizione, risposta, C6 e passaggio 2 | [Cinque quesiti](c6-ordinary.json) · [Secondo passaggio](c6-worked.json) |
| Formula da tastiera in entrambe le shell a 320/390 px e sequenza Tab a 1280 px | [Sei percorsi](tastiera.json) |
| Segnalibro di acquisto, ordine di verifica, ricevuta, annullamento, diritti C2. Verifica delle 10 lezioni e dei 21 esempi | [Ordine](ordine.json) · [Edizioni](edizioni.json) |
| Quaderno e risposte conservati tra le due versioni e dopo il ritorno alla precedente | [Prima](ripristino-before.json) · [Candidata](ripristino-candidate.json) · [Ritorno](ripristino-rollback.json) |

Il confronto indipendente ha eseguito la stessa funzione di accettazione di C1-E018 senza cambiare l’asserzione. Prima falliva tre volte su tre. Con la correzione le tre ripetizioni mantengono lo stesso hash HTML prima del cambio di modalità, durante «Mostra tutto» e dopo. [Ricevuta del confronto](sincronia-lettore.json)
