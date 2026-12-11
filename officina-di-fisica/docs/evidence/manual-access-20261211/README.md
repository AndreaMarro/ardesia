# Accesso al manuale completo e profili di prova

Data: 11 dicembre 2026, Europe/Rome. Autore: Astra, agente `science_quality`. Stato: correzione candidata verificata localmente; la pubblicazione e le verifiche sull'hosting richiedono la revisione del coordinatore.

## Problema riprodotto

Sulla sorgente distribuita `b9e34a00a3c29579478288dffd38ece37608d207`, il percorso statico restituiva il PDF completo, i sei capitoli JSON, le sezioni comuni e le tavole senza verificare l'accesso. Il publisher copiava questi file nel risultato pubblico e non eliminava residui di precedenti build. La controprova conservata in `baseline-static.txt` esegue tre test: gli undici percorsi privati risultavano HTTP 200 sia da ospite sia da account registrato senza diritti; fallivano anche i controlli del confine di build e di routing. Sono 24 assertion fallite, non 24 test distinti.

La prima correzione dei percorsi ha poi reso visibile un secondo problema: `/api/demo` e `/api/v1/review/join` consentivano a un ospite di creare il ruolo `lettore`, dal quale la modalità `verifica` derivava automaticamente l'accesso completo a tutti i corsi. Il codice di rientro della revisione è creato dallo stesso ospite: dimostra il controllo del suo profilo, non un invito del titolare. `baseline-demo.txt` conserva tre controprove fallite prima della correzione di questa autorità.

## Regola applicata

L'account, il quaderno e il diritto di leggere un corso rimangono concetti distinti. L'autore conserva il suo accesso. Per gli altri ruoli la sorgente dei diritti è la tabella esistente `access(user, course, mode)`, con le inclusioni dei corsi già previste da `entitled`; non viene creato un registro alternativo.

| Risorsa | Regola |
| --- | --- |
| Copertina, indice, CSS e pagina di orientamento del manuale | Pubblici; i tre asset di presentazione non richiedono il database. |
| Capitolo C1–C6 e relativa tavola | Accesso esplicito al corso, incluse le inclusioni esistenti. |
| Matematica di base, apertura e bibliografia | Almeno un corso abilitato. |
| PDF completo | Tutti e sei i corsi abilitati; C6 comprende già gli altri corsi nel catalogo corrente. |
| Profilo di prova o revisione senza accessi | Anteprime e quaderno personale; il ruolo e il codice personale non assegnano diritti integrali. |
| Revisore autorizzato mediante accessi espliciti | Conserva l'accesso ai corsi assegnati. Revocare un accesso si applica alla richiesta successiva. |

Le sessioni, i profili, i codici di rientro, gli appunti e i riscontri preesistenti non vengono cancellati né riscritti. Un vecchio `lettore` senza righe di accesso non conserva il precedente privilegio implicito. I dati esistenti non distinguono un lettore invitato informalmente da uno autocreato: non è possibile dedurne un'autorizzazione legittima. Un revisore da abilitare deve avere accessi espliciti, attraverso l'autorità amministrativa esistente; questa modifica non ne assegna automaticamente a nessuno.

## Cambiamenti e esperienza d'uso

Il server normalizza i percorsi prima di autorizzarli e protegge anche gli alias di maiuscole, encoding e filesystem. Le tavole sono associate al capitolo dichiarato nell'indice. I file non previsti non diventano pubblici per il solo fatto di trovarsi nella cartella. Le risposte private usano `Cache-Control: no-store`.

La route Vercel manda `/manuale/…` alla funzione prima del fallback statico. Il publisher elimina dal solo output generato le cartelle private `manuale` e `figures`, comprese varianti del nome e residui precedenti, poi copia esclusivamente copertina, indice e CSS. I sorgenti del libro restano disponibili alla funzione per le letture autorizzate.

Un 403 nel lettore offre accesso all'account, anteprime e ritorno all'indice, con focus sulla spiegazione. Una navigazione diretta al PDF restituisce una pagina HTML comprensibile. Il footer non usa più `download`, che avrebbe potuto scaricare anche l'HTML del 403. La pagina di orientamento dichiara il confine dei diritti. La prova pubblica guidata rimane visibile; il passaggio a una nuova esercitazione salvata richiede C2 e non promette più un'autorizzazione derivante dalla creazione del quaderno.

## Verifica

Il backend è quello composto reale (`multidiscipline.web.Handler`) su loopback, con SQLite e account sintetici eliminati al termine. Non sono stati usati account di studenti, pagamenti, database live o chiamate modello.

- Suite finale Python: **60 eseguiti, 59 PASS, 1 skip**. Lo skip è il controllo dei font Linux perché Fontconfig non è disponibile sul Mac; non è riportato come PASS. Comprende 13 nuovi test sul confine, la regressione degli alias delle figure, account/acquisti, isolamento del diario, risorse multidisciplina, edizioni, confezionamento hosted e distribuzione dei PDF autorizzati.
- Contratto HTTP/consenso/biblioteca MCP della disciplina installata: **1 PASS**, con il protocollo esistente invariato.
- Chromium mobile 390×844: **9 controlli PASS**, nessun errore pagina. Copre spiegazione/focus del 403, link, indice pubblico, PDF diretto, tavola C1 realmente decodificata con accesso esplicito, C2 negato e CTA pubblica coerente.
- `git diff --check` e controlli sintattici Node dei tre file JS modificati: PASS.

Il primo controllo browser si fermava perché verificava la decodifica dell'immagine immediatamente dopo la comparsa del contenitore. Il rapporto fallito resta conservato; il test attuale attende `img.decode()` e fallisce se l'immagine non si carica. Non è stato modificato il codice della tavola per ottenere il risultato.

Quattro fixture pregresse usavano il ruolo `lettore` come scorciatoia per abilitare corsi interi. Ora creano accessi espliciti nel database temporaneo; gli assert su punteggi, edizioni, privacy, revoca e isolamento restano invariati. Il primo passaggio d'impatto e l'errore successivo di dipendenza AJV mancante sono conservati come limiti della preparazione. Le dipendenze già installate sono state riutilizzate senza seconda copia, verificando le versioni AJV 8.20.0 e MCP SDK 1.32.2 contro il lockfile.

## Limiti e seguito

Queste prove non equivalgono a una verifica del deployment live. Prima di dichiarare chiuso il problema servono la promozione della versione revisionata e richieste anonime effettive a PDF/capitoli/tavole/alias, oltre a copertina e indice. Le vecchie URL immutabili di deployment e gli eventuali contenuti già scaricati non vengono rimossi da questa patch: vanno considerati separatamente nella chiusura dell'esposizione. Non sono state modificate le impostazioni SSO globali.

La modifica cambia il fingerprint del runtime. Le prove corpus storiche non vengono rietichettate: il coordinatore e l'agente contenuti preparano una raccolta sul tree integrato con i sei esempi corretti. Questo lavoro non rinnova approvazioni scientifiche del libro, non modifica i contenuti dei sei corsi e non attribuisce risultati al futuro runtime prima della verifica.

Per il disco quasi pieno è stato alleggerito soltanto il worktree di questa correzione, inizialmente clean: `editorial/` e `distribuzione/` esclusi tramite sparse-checkout locale. Nessun dato utente rimosso; spazio libero verificato da circa 393 MiB a 1,4 GiB. La build negativa usa un piccolo albero sintetico e controlla che i sorgenti restino identici.

## Aggiornamento dopo la review — 11 dicembre 2026, 02:29 CET

La review indipendente del coordinatore ha individuato una lacuna concreta nel controllo iniziale dei collegamenti: verificare l'href non dimostrava che comparisse il modulo di accesso. Due clic reali, dal lettore e dalla navigazione diretta al PDF, riproducono il problema: `#entra` porta a una schermata senza campi email/password. La correzione `f170de1e24d899775aff8399c4ccf4a35861408c` usa `#accedi/entra/oggi` in entrambe le CTA e corregge «quaderno personale in questo browser». Lo stesso protocollo passa sui due percorsi. `entrypoints-before.json` e `entrypoints-after.json` conservano i risultati separati; non è stato inviato alcun modulo.

La prima CI sulla head documentale `dce8e393482516583dfc84c4422e8128690c1244` ha eseguito 145 test Python con esito OK e uno skip, oltre ai contratti Node; il job complessivo era fallito nei browser, che creavano profili pubblici e presumevano diritti integrali. Le fixture correnti ora assegnano l'accesso esplicito solo nel proprio SQLite temporaneo. Il helper condiviso rifiuta host non loopback, archivi fuori dalle directory temporanee dei test, profili diversi da `lettore` e diritti già presenti; verifica HTTP 403 prima e 200 dopo il grant. Gli account reali non vengono modificati. Restano invariati i controlli scientifici, i limiti di prestazione, la revoca e l'isolamento tra utenti. Il vecchio passaggio pubblico direttamente all'esercizio integrale è sostituito con una controprova del 403, seguita dalla prosecuzione con diritti sintetici espliciti.

Sullo stesso runtime `f170de1` il percorso studente completo ha **18 controlli PASS**, zero errori pagina e viewport 1280, 390 e 320 px. Comprende prova pubblica, nuovo profilo senza diritti, esercizio autorizzato, aiuti, salvataggio fallito e ripresa, diario, cambio account, contrasto del lettore e ritorno dal banco ottico. La nuova sessione può avere diritto allo stesso corso e continua a non poter leggere il tentativo dell'utente precedente. Una simulazione C2 mobile mirata (`SIM-C2-L010-03`) passa con la stessa fixture. Queste esecuzioni non sono presentate come una ripetizione dell'intera matrice Chromium/WebKit, che rimane affidata ai gate CI.

### Inventario dei deployment Quaderni

Alle **02:15:57 CET** sono stati confrontati l'inventario nativo Vercel e 39 richieste anonime: tre percorsi su 13 host distinti, ricavati da sette deployment READY e sei alias del solo progetto Quaderni. Nessuna chiave, cookie o bypass è stato inviato; i redirect non sono stati seguiti e sono stati letti al massimo 128 byte per risposta.

- I dodici host immutabili, di branch o team rispondono tutti con redirect alla protezione `https://vercel.com/sso-api` per i tre percorsi: 36 risposte HTTP 302.
- Il solo alias pubblico `quaderni-ardesia-cric.vercel.app`, ancora associato a `b9e34a00a3c29579478288dffd38ece37608d207`, restituisce HTTP 206 al PDF completo, a C1 JSON e all'indice pubblico. La firma PDF e il prefisso JSON sono verificati senza conservare il corpo completo.
- Non emerge la necessità di cancellare deployment precedenti. L'intervento richiesto è promuovere sul solo alias corrente la versione corretta dopo review e gate, quindi ripetere le richieste anonime. La protezione SSO e gli altri progetti rimangono invariati.

`deployment-inventory-native-20261211.json`, `deployment-anonymous-20261211.json` e il relativo script conservano inventario, impronte, status, date e metadati non sensibili. Questi risultati descrivono i percorsi effettivamente richiesti, non attestano una scansione di tutti gli asset o la revoca di copie già scaricate.

## Confezionamento della ricevuta — 11 dicembre 2026

La CI ha rilevato uno spazio finale nella prima riga del log originale. `baseline-static.txt` è ora la copia leggibile senza spazi finali; i byte acquisiti restano integralmente ricostruibili da `baseline-static.original.b64`, con SHA-256 `6a212f19859c723a79fee372582af84cdb2ecd2b95bd146b21b6db87fc4073f0`. `manifest.json` conserva il pin della cattura originale. `log-packaging-receipt.json` collega originale, rappresentazione codificata e copia leggibile; nessun esito del test è stato modificato.

## CI, confine pubblico e curriculum autorizzato — 11 dicembre 2026

La CI della head f7629793 aveva completato le dodici matrici Chromium/WebKit, ma il collaudo si fermava su una fixture di segnalazioni esterne che usava ancora il diritto implicito della demo. Il nuovo test assegna esclusivamente C2 al lettore sintetico nel SQLite temporaneo e conserva tutti gli assert su aiuti sconosciuti, testo, sanitizzazione URL, assenza di credito didattico, ritiro e logout: cinque controlli riusciti. I rimanenti protocolli del collaudo sono stati letti; i casi privati hanno già grant espliciti, i negativi ospite/demo e revoca non ricevono diritti.

Il controllo HTTPS precedente mescolava una demo creata sul servizio pubblico con attività del curriculum integrale. Gli assert privati sono ora in `tests/published-private-journey.mjs`: 3.763 byte trasferiti senza modifiche, SHA-256 `64899d5a59aaeff6d4ef22fd2d338b249ba92fadd995e277d242102e7dedd6be`. Il nuovo launcher locale verifica prima il confine pubblico rigoroso, poi concede C6 al solo utente sintetico. La CI esegue il percorso in Chromium/WebGL e WebKit/2D. La prova locale qui acquisita è Chromium, non una prova WebKit o una pubblicazione.

Il test hosted controlla indice, copertina, sei anteprime, riscontro pubblico, collegamento dal 403 al modulo email/password e assenza di diritti completi per ospite/demo. Non invia credenziali, non concede diritti su produzione, non apre i provider e non esegue il curriculum privato. La prova locale ha osservato sei GET403 e un POST di pratica rifiutato, poi l'intero percorso privato originale con grant esplicito, zero errori pagina e movimento WebGL misurato.

Unica compatibilità osservativa: uno smoke PR sull'esatta vecchia release b9e34, già inventariata pubblica, può registrare `LEGACY_EXPOSURE_OBSERVED`. Questo risultato non è un PASS del confine e non verifica la candidata. Ogni esecuzione `release`, anche se attende la vecchia SHA, e ogni altra SHA osservata devono soddisfare i nuovi403. Quattro test di policy impediscono di allargare questa distinzione; i19 test del contratto HTTPS continuano a rifiutare SHA mancanti, downgrade di push/dispatch e cambi di release. Totale23 controlli riusciti.

Le prime prove del nuovo protocollo hanno rilevato errori del test: nome della ricevuta aggiornato, richiesta HTML non esplicita e selettore ambiguo fra due titoli. Le ricevute e i log prima/dopo sono conservati; non si tratta di difetti di prodotto mascherati. `ci-followup-manifest.json` fissa i nuovi sorgenti e le prove. Il commit riportato dal browser è la base del checkout; i file candidati del test sono identificati separatamente dai loro hash. Nessun byte del runtime è cambiato dopo f7629793 e queste modifiche non invalidano la raccolta corpus integrata.

La verifica del confine sul dominio pubblicato resta da eseguire dopo la promozione autorizzata. I materiali già pubblici nella storia GitHub non diventano riservati per effetto di questi controlli.
