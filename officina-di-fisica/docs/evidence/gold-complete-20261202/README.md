# Q071 — proposta completa e anteprima autore verificata

**Stato: proposta editoriale completa, senza versione assegnata, non registrata,
non salvata in bozza e non pubblicata.** Il lavoro rende rivedibili testo,
formule, figure e scelta del formato di risposta. Non eredita i PASS scientifici
o della CI del corpus e non attesta efficacia pedagogica.

La [candidata JSON](candidate-Q071.json) contiene 29 blocchi, con 9 formule e
2 figure. La [copia osservata nel browser](preview/observed-working-copy.json)
corrisponde integralmente al payload candidato, esclusi i soli metadati
`version` e `review` già presenti nella scheda caricata. Questi metadati non
assegnano un'edizione o un'approvazione alla proposta.

## Decisione e confronto con il lavoro esistente

| Fonte | Stato e scelta |
|---|---|
| Canone `3c31fe930efe7ab6cc62a15d8894df9735bdc234` | Q071 v1 numerico: valore 5.0625, tolleranza 0.006, unità vuota; due blocchi di svolgimento; recupero `lab:C2`. |
| Ramo scientifico `4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa` | Il lotto `cric-c2-l008` contiene già una candidata Q071 v2, baseVersion 1, con cinque alternative, una figura e recupero `C2-L008`. Stato nel registro del lavoro: `ROOT_ACCEPTED_DRAFT_PENDING_FULL_INTEGRATION`. |
| Questa proposta | Conserva ID, famiglia, risposta numerica e tolleranza canonici; recupero `C2-L008`; risposta breve, derivazione completa, lettura di due figure, ipotesi e confronto fra variabili controllate. Nessun campo `version`, `baseVersion` o `review` assegnato. |

Leggere il [confronto per ogni campo](comparison/field-comparison.json), la
[v1](comparison/canonical-v1-Q071.json) e la
[v2 avanzata](comparison/advanced-v2-Q071.json). La scelta numerica mantiene
il contratto del prodotto integrato e la direttiva della proposta gold del
2 dicembre; non introduce una seconda v2 concorrente. Prima dell'adozione va
riconciliata con la candidata scientifica già esistente dello stesso ID.

La review avanzata non è assente: [la copia integrale](comparison/advanced-v2-review.json)
conserva il controcalcolo 81/16, la figura e i relativi limiti. I diversi
hash del payload avanzato sono raccordati da un
[certificato di riconciliazione della sola sezione](comparison/advanced-section-certificate.json).
Questo certificato non copre le nuove spiegazioni, le nuove figure o il
ritorno al formato numerico. La proposta completa richiede una nuova lettura
scientifica e didattica riferita ai suoi byte.

## Che cosa vede il lettore

Lo svolgimento inizia con risposta e controllo del verso, poi sviluppa cinque
passaggi: grandezza imposta, isolamento di Δp, rapporto finale/iniziale,
calcolo senza calcolatrice e resistenza idraulica. Le sezioni hanno lo stesso
rapporto dei raggi del quesito; il grafico mostra la legge inversa di quarta
potenza a Q costante. I possibili errori sono inviti a controllare il
ragionamento, non diagnosi dedotte automaticamente dal numero inserito.

Il confronto finale distingue due compiti: dimezzare il raggio mantenendo
Q costante, oppure mantenere Δp costante con i raggi 3→2 mm. La lezione
C2-L008 e l'esempio C2-E015 descrivono correttamente il vincolo Δp costante;
l'esempio usa inoltre raggi in rapporto 2:1, non 3:2. Non sono stati modificati.

Il recupero passa alla lezione esistente. Il futuro invito a un caso del
banco con Q fissata resta un incremento distinto: `error.target` non è un
campo libero per inserire una rotta di caso con query. Nessuna promessa di
nuova integrazione è stata inserita nel testo dello studente.

## Prova effettiva nel consumer autore

La [ricevuta completa](preview/report.json) e il
[driver eseguito](preview/preview.mjs) documentano una nuova prova su
database SQLite temporaneo e account autore sintetico, con Chromium
158.0.8127.0. Il browser ha aperto realmente
`#autore/modifica/C2-Q071`, compilato i campi e tutti i blocchi, caricato le
figure tramite `/api/author/upload` e premuto **Anteprima**. Nessuna
sostituzione del DOM, risposta HTTP simulata o patch al renderer.

Il preflight HTTP dell'importatore canonico, con `commit:false`, ha restituito
`errors: []`, `count: 1`, `saved: false`. La base 1 è stata letta dalla fixture
del test; non è una configurazione da applicare alla cieca all'archivio reale.

| Controllo eseguito | Esito osservato |
|---|---|
| Record completo nella copia autore | 29 blocchi, identità/risposta/feedback corrispondenti al JSON candidato |
| Formule | 9 render KaTeX, nessun errore; tutte le 9 formule interamente visibili senza scorrimento orizzontale a 320 e 390 px |
| Figure | Due upload reali con byte e hash corrispondenti agli originali recuperati |
| Pagina e pannello di anteprima | Overflow orizzontale 0 a entrambe le larghezze |
| Testo minimo nelle figure a 320 px | 14.5546875 CSS px per entrambe |
| Testo minimo nelle figure a 390 px | Sezioni 18.21875; grafico 18.2178819444 CSS px |
| Chiudi e riapri anteprima | Ritorno alla stessa copia; focus sul pulsante Anteprima; testo finale e formule conservati |
| Errori JavaScript | Nessuno registrato |
| Salvataggio e pubblicazione | Nessun POST save/publish/restore/withdraw; un solo import con commit:false |
| Stato editoriale | Q071 live=1, draft=null; hash di tutte le head e di tutti i payload/versioni identici prima e dopo |
| Apprendimento | Tentativi, sessioni, letture e lab_events restano a zero nella fixture |
| Asset e pulizia | Due asset temporanei creati; browser/server chiusi e database temporaneo eliminato |

La soglia locale di 14 CSS px non è una certificazione WCAG. La misura del
testo nelle SVG deriva dal box effettivo dell'immagine, `object-fit` e
trasformazione viewBox/meet; il DOM interno di una SVG caricata come `img`
non è esposto. Il sorgente XML è stato letto senza inserirlo nella pagina.

Questa è una **preview autore completa**, non una prova di una futura pagina
studente pubblicata. L'anteprima mostra esplicitamente la risposta attesa;
non dimostra che il normale tentativo mostri anticipatamente la soluzione.
Questa anteprima autore non monta il controllo «Un passaggio alla volta».
Il consumer della pratica nativa può invece trattare una soluzione come
`kind: worked` e montare quel controllo. La nuova soluzione nel consumer
studente rimane **NOT_RUN**: non si deduce l'assenza del controllo dalla
sola preview autore.

[Anteprima integrale a 320 px](preview/preview-320.png) ·
[Anteprima integrale a 390 px](preview/preview-390.png) ·
[Grafico nel viewport a 320 px](preview/viewport-320-graph.png) ·
[Grafico nel viewport a 390 px](preview/viewport-390-graph.png)

## Errori e correzioni conservati

1. Il [primo tentativo](attempts/01-metadata-comparison/report.json) si è
   fermato al confronto della copia di lavoro: la scheda seed contiene anche
   il campo `review`, che la proposta non assegna. È stato corretto il confronto
   per separare i due metadati editoriali dal payload. Questo exit 1 è una
   correzione della fixture, non un difetto del prodotto o un PASS completo.
2. Il [secondo tentativo](attempts/02-long-formulas/report.json) ha completato
   l'operazione e dimostrato l'immutabilità editoriale. L'ispezione dell'immagine
   a 320 px ha però rilevato due catene algebriche troppo larghe: il contenitore
   nativo le rende scorrevoli e il finale resta fuori vista. La misura iniziale
   usava un selettore inesistente `.mathblock` e restituiva zero box; non prova
   l'assenza di overflow delle formule. Screenshot, candidato e driver di quel
   tentativo sono conservati.
3. La revisione finale divide soltanto quelle due catene in formule più brevi,
   passando da 27 blocchi/7 formule a 29/9. Testi, risposta, figure, dati fisici
   e gli altri campi restano identici. Il driver usa ora il vero elemento `.math`
   e richiede nove misure a ciascuna larghezza: tutti i valori di overflow sono
   zero. Le formule e le immagini complete sono state rilette visivamente.

Non è stato indebolito alcun gate del prodotto e non è stata modificata
un'implementazione per adattarla al test.

## Correzioni dopo la revisione distinta

Prima di intervenire è stata congelata l'intera consegna precedente: tutti
i 44 file, incluso il manifest, sono conservati byte per byte in
[prior-complete-proposal.zip](prior-complete-proposal.zip). La
[ricevuta dello snapshot](prior-snapshot-receipt.json) registra la verifica
dei byte estratti e l'impronta dell'archivio. I report di quella consegna
descrivono i propri input e non vengono attribuiti alla candidata corretta.

La revisione ha richiesto tre precisazioni: enunciato con **portata positiva
e costante**, per escludere il caso Q=0 e il rapporto 0/0; feedback su 3/2
formulato come invito a controllare il ragionamento; ambito della dichiarazione
sul controllo per passaggi limitato a questa anteprima autore. Inoltre il
driver ora richiede esplicitamente che il numero dei box `.math` misurati
corrisponda al numero di formule nel JSON, prima di controllarne l'overflow:
un elenco vuoto non può soddisfare il controllo.

La nuova replica mirata usa la candidata corretta sullo stesso runtime
canonico 3c31fe9… in un checkout detached dedicato. Figure, formule, risposta
e dati fisici sono invariati; cambia il dominio esplicito dell'enunciato e
una frase di feedback. La ricevuta corrente è riferita ai nuovi input. Il
[delta della revisione](review-changes.json) conserva i confronti puntuali.

## Provenienza e perimetro del runtime

Gli otto file in [source-gold](source-gold/README.md) provengono byte per byte
da `docs/cric-launch-radar-20261202@f7d8da4ad21161af299565cb665bf387a2802b70`.
Tutti gli otto Git blob sono stati ricalcolati e confrontati con quelli
restituiti da GitHub; [sources.json](sources.json) conserva commit, percorsi,
blob e SHA256. Le immagini non sono state modificate.
Il README sorgente è una copia documentale congelata: i suoi rimandi relativi
descrivono la [cartella originale](https://github.com/AndreaMarro/ardesia/tree/f7d8da4ad21161af299565cb665bf387a2802b70/officina-di-fisica/docs/evidence/launch-followthrough-20261202/gold-proposal),
non questo nuovo dossier. Per navigare il lavoro corrente usare questo indice;
non riscrivere il sorgente per adattarne i link e poi attribuirgli il vecchio hash.

Il test corrente usa un checkout detached dedicato, con HEAD 3c31fe9… e
worktree pulito, rimosso dopo la prova. Il test precedente usava
`ardesia-cric-https` mentre un altro agente preparava un incremento del
workflow; la sua ricevuta è conservata nello snapshot. I 18 file runtime/seed
pertinenti risultano identici alla base e hanno hash prima/dopo invariati.
Nessuna CI precedente viene attribuita a questa replica locale.
Nessun file del repository, registro scientifico o database persistente è
stato scritto da questa attività.

## Passaggio di adozione

1. Rileggere l'export o `/api/author/item/C2-Q071` dell'archivio destinatario:
   recuperare base, bozza, storico e asset reali; non assumere che la base sia 1.
2. Riconciliare la variante numerica con `cric-c2-l008` avanzato, conservando
   storia e prove precedenti. Un solo ID/famiglia e una sola autorità editoriale.
3. Sottoporre questo payload completo e le due figure a nuova revisione
   scientifica/didattica e controllo dei riferimenti. Nessun PASS ereditato.
4. Preparare il pacchetto astra/1 con la base riletta; usare l'importatore
   esistente. La transazione assegna la nuova versione: questa proposta non
   ne riserva una.
5. Salvare la bozza, provarla nel percorso destinatario e ottenere la
   distinta autorizzazione alla pubblicazione. Il banco contestuale, gli
   accessi commerciali e la distribuzione hanno prove proprie.

Per ripetere la sola prova qui eseguita, copiare il dossier in una nuova
cartella di output e creare al suo interno un checkout detached pulito
`.runtime-3c31` del commit indicato, oppure adattare il percorso del runtime
nel generatore e nel driver. Adattare anche il percorso del pacchetto
Playwright e rendere disponibile Chromium. Non
eseguire il driver nella cartella delle ricevute congelate: sovrascrive i
propri output. Il generatore dei candidati legge la v1 e la v2 pin, non
un'installazione in produzione. Ogni esecuzione su ambiente o SHA diversi
produce una nuova prova, senza ereditare l'esito di questa.

Raccordi: [mappa canonica](https://github.com/AndreaMarro/ardesia/blob/officina-di-fisica/officina-di-fisica/docs/START-HERE-20261202.md),
[coordinamento #367](https://github.com/AndreaMarro/ardesia/issues/367),
[guida autore](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/docs/guida-autore.md),
[importatore](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/server/editor.py),
[continuità numerica esistente](https://github.com/AndreaMarro/ardesia/blob/3c31fe930efe7ab6cc62a15d8894df9735bdc234/officina-di-fisica/tests/browser-resource-native-context.mjs).
