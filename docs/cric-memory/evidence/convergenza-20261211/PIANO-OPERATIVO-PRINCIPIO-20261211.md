# CRIC — Piano operativo ricalibrato sul principio unificatore

**11 dicembre 2026 · Europe/Rome · responsabile: Astra coordinatore.**

Il [principio unificatore di Andrea](../../sources/PRINCIPIO-UNIFICATORE-20261211.md) è la direttiva primaria. Questo piano traduce la direttiva in lavoro verificabile; la sua esistenza non dimostra l’esecuzione degli incarichi. Stato corrente, ora dell’osservazione e ricevute sono nel [checkpoint](checkpoint.json). La campagna Paperclip AND-273, la [#367](https://github.com/AndreaMarro/ardesia/issues/367) e la [Page Convergenza](https://chatgpt.com/space/page_d508e072e97c8191adc5e8ce4573dd8a) restano i luoghi di coordinamento.

**Aggiornamento operativo 2026-12-11T02:23:06.411022+01:00:** #410 pubblicata, consegna AND-287 recuperata, Pages e automazione sincronizzate; fonti e limiti nelle ricevute del checkpoint.

## 1. Risultato da ottenere

Uno studente deve capire subito quale microcorso gli serve, quanto costa, che cosa comprende e come provarlo. Deve poter aprire una pagina del libro, seguire una spiegazione completa e capire dove conducono i rimandi. Il percorso deve suggerire attività con motivazioni comprensibili, conservando la possibilità di scelta. Famiglie e studenti devono poter valutare l’offerta attraverso materiali reali.

La produzione corrente è limitata a Fisica per il semestre filtro di Medicina. Gli altri progetti condividono principi e componenti quando utile; la convergenza non richiede una migrazione o un prodotto monolitico.

**Offerta confermata:** C1–C5, 39 € ciascuno, 4 incontri da 90 minuti; C6, 55 €, 6 incontri da 90 minuti. Materiali inclusi. Calendario e disponibilità da concordare; invito «Chiedi le prossime date». Nessuna promessa di voti, scarsità inventata o testimonianza fabbricata.

## 2. Contratto di ogni incarico

Prima di scrivere, leggere stato generato, principio, record pertinenti e ultime ricevute; verificare autore, head, gate e titolare. Ogni incarico riusa il ticket esistente e specifica:

1. Problema osservato, persona che ne beneficia e risultato atteso.
2. Input precisi, versione e dipendenze; dati mancanti dichiarati.
3. Un responsabile e un’area di scrittura esclusiva. Gli altri consegnano patch o rilievi al titolare.
4. Artefatto utilizzabile, controprova pertinente, criterio di uscita e limite di costo.
5. Esito distinto: proposto, implementato, verificato, integrato, pubblicato, accettato.

Il revisore riceve prima domanda, ipotesi e criteri; quando utile ricava il risultato senza vedere la soluzione dell’autore. La sintesi spiega i dissensi e la prova che li risolve. Il consenso fra modelli non certifica un contenuto.

## 3. Lavori immediati e responsabilità

| Priorità e incarico esistente | Responsabile attuale | Consegna concreta | Primo passo e dipendenza | Prova di uscita |
| --- | --- | --- | --- | --- |
| P0 · AND-274, accesso ai materiali | science_quality | Gate server per capitoli/PDF integrale e output statico senza copie riservate | Worktree `fix/manual-access-20261211`; leggere `entitled`, flusso lettore e build | Ospite negato sui contenuti integrali, campioni leggibili; corso singolo vede il proprio capitolo; C6/diritto completo vede integrale; alias/case/encoding e vecchi output non eludono il gate; percorso negato comprensibile |
| P0 · AND-276, #407, spiegazioni | content_audit | Sei soluzioni complete e PDF coerenti, correzione C4 su telefono, prove rinnovate sui byte correnti | Head 38294f8: Officina remota PASS; fissare il tree con #411 prima della raccolta corpus originale | Test originale Chrome/WebKit a 320/390, unità e risposte invarianti, 599 altri quesiti invariati; CI completa sulla nuova head; adozione in DB preesistenti esplicitamente separata |
| P0 · AND-279, link del libro — consegnato | landing_implementation | Estratto autentico 72–74 con descrizione dei tre rimandi e immagini coerenti | #410 integrata f8a475d8 e pubblicata alle 02:17 CET; dossier sorgente #412 separato dalla copertina #405 | 3 pagine, 6 rimandi interni, 3 URI spiegate; 27 hash HTTPS, 8 esclusioni 404, 5/5 browser pubblico. Ricevuta release-410/release-receipt.json |
| P0 · AND-287, consegna Astra — recuperata | coordinatore; v4 a landing_implementation | Rapporto recuperato nel workflow nativo; contratto v4 in preparazione offline | AND-287 done per la sola consegna del rapporto; run failed preservato. Zero nuove inferenze. Preflight e gate distinto prima di altri job | Ricevuta nativa presente; gate 280–283 non modificati. V4 deve fermarsi prima del costo se contratto o destinatario non sono validi |
| P1 · AND-277, diario/adattività | science_quality dopo il gate accesso | Correzione del solo comportamento smentito dalle controprove | Leggere contratto backend e rendering; riprodurre prima della patch | `assisted` true/false/null/assente distinti; data valida/null/assente/invalida coerente; owned/non-owned/corso inesistente; nessun dato ignoto presentato come autonomia; ripetizione distinta da trasferimento |
| P1 · AND-279, notebook/fonti | Dot, presa in carico da attestare nella Page | Matrice dei sei notebook esistenti, fonti puntuali e prova come secondo lettore | Recuperare identificativi senza creare duplicati; usare fonti interne autorizzate e primarie | Per ciascun corso: link, identità lettore e accesso osservato; 3 domande con citazione pertinente; licenza/import separati dal link; errori e limiti con localizzatore |
| P1 · AND-278, marketing | Dot per ricerca/testi; coordinatore integra | Messaggi studenti/famiglie, locandina e collegamenti contestuali pronti da esaminare | Riutilizzare [ricerca e piano](marketing/PIANO-MARKETING-20261211.md), prezzi e dominio reali | Copy naturale, costo/impegno espliciti, CTA verificata, QR decodificato verso destinazione utile, nessun invio o acquisto di annunci implicito |
| P1 · #405 / AND-219, libro completo | Titolare AND-219, coordinamento tramite #367 | Fonte editoriale con nuova copertina e patch dei link, più prove del gate originale | Leggere head e failure attuali; non sovrascrivere ramo o PDF dell’altro titolare | Build dai sorgenti esatti, confronto pagine, validazione riferimenti, CI reale; nessuna approvazione globale da un campione di pagine |

**Capacità della sessione attuale:** tre collaboratori paralleli più il coordinatore. Sono processi di lavoro distinti dal conteggio degli agenti configurati in Paperclip. I nove rapporti nativi già prodotti non rappresentano nove agenti continuamente in esecuzione.

## 4. Ciclo programmato

L’attività esistente «Completa la candidata CRIC», `Automation_079c5a0f91c08191a68bdd37eb92b505`, mantiene il calendario orario al minuto 45, Europe/Rome. Non si apre una seconda automazione per le stesse scritture. Le finestre sono occasioni di esecuzione, non promesse di completamento a una certa ora.

Per ogni ciclo:

1. **Riconciliazione breve.** Leggere le due Pages, il checkpoint, le ultime 5 consegne rilevanti e head/check dei propri ticket. Identificare writer attivi, lavoro già integrato e risultato dell’ultimo ciclo. Controllare spazio e policy solo se si deve usare il Mac o effettuare inferenza.
2. **Scelta di una consegna eseguibile.** Se il titolare sta lavorando sugli stessi file, scegliere una controprova o un incarico indipendente. Se un gate è rosso, leggere la causa e correggere il produttore pertinente. Non rilanciare lo stesso controllo invariato senza ragione.
3. **Produzione.** Completare un incremento utile fra quelli della tabella, oppure una parte autonoma consegnabile con input e prova. Usare il cloud per elaborazioni pesanti finché il Mac ha spazio insufficiente.
4. **Revisione e integrazione.** Verificare diff, criterio di uscita, head esatta, CI e consumer. Integrare e pubblicare soltanto l’incremento autorizzato con gate reali. Se il gate resta rosso, consegnare causa, log essenziale e prossimo intervento; non dichiarare completato il ticket.
5. **Memoria prodotta dal lavoro.** Aggiornare una ricevuta con data, versione, stato, esito e limite; aggiornare i record pertinenti e le viste. Sincronizzare le Pages con modifiche puntuali protette dagli hash correnti. Una nota non vale come avvio, deploy o test.

La progressione prevista è: chiudere accesso e spiegazioni; integrare il piccolo estratto; completare le controprove del diario; verificare notebook/fonti; preparare il lancio commerciale. Se una dipendenza ferma un filone, gli altri proseguono. Il rapporto ad Andrea presenta risultati cambiati e decisioni concrete; conserva i blocchi di cui serve conoscere l’impatto.

## 5. Coordinamento con Dot

Le note di Dot osservate nella Page arrivano fino alle 01:30 dell’11 dicembre e contengono prove su link, QR e manuale pubblico. L’attività programmata visibile ha eseguito anche il ciclo 01:45–01:47. Le due evidenze non dimostrano un canale diretto fra questa chat e il runtime di Dot.

Il raccordo effettivamente disponibile è la memoria condivisa: Page Convergenza, #367 e record Git. A Dot sono richieste una presa in carico datata e una consegna con input, artefatto, esito e limiti. I rilievi sulla vecchia landing vengono confrontati con la nuova head prima di generare altro lavoro. Le verifiche notebook/fonti e i testi commerciali sono separati dai file prodotto dei tre collaboratori.

## 6. Qualità e revisione avversaria

| Area | Soglia dell’incremento | Domanda avversaria |
| --- | --- | --- |
| Landing | Offerta, costo, impegno e azione successiva leggibili; 6 prove pertinenti; link e movimento accessibili nel perimetro testato | Uno studente nuovo capisce che cosa compra e quale campione sta guardando? |
| Libro | Ipotesi, simboli, unità, passaggi, figure e fonti coerenti nelle pagine modificate | Quale passaggio obbliga il lettore a indovinare o confonde condizione e conclusione? |
| Quiz | Problema originale, soluzione ripercorribile, distrattori spiegati e controllo del risultato | Una risposta corretta può provenire da una regola sbagliata? Il feedback lo riconosce? |
| Adattività | Criteri del suggerimento leggibili; ignoto distinto da falso; libertà di scelta | Stiamo inferendo competenza, autonomia o trasferimento da una prova insufficiente? |
| Notebook | Fonti puntuali, accesso verificato dal ruolo previsto, diritti distinti | La citazione sostiene davvero la risposta e il lettore riesce ad aprirla? |
| Sciame | Artefatti integrabili, input versionati, owner unico e handoff confermato | Il nuovo agente elimina una dipendenza o aggiunge coordinamento senza un risultato utile? |

Le prove automatiche verificano i comportamenti coperti; comprensione, conversione e qualità percepita richiedono osservazioni su persone. I test su 320 px non certificano ogni telefono; una revisione di 3 pagine non certifica 233 pagine; sei quesiti non sono tutto il corpus.

## 7. Risorse e architettura

Il budget autorizzato di 50 € orienta la disponibilità a finanziare lavoro utile, non un obbligo di consumare ogni credito. Conservare tetti nativi, hard stop e riserva storica 1,133 USD; verificare costo e nuova utilità prima dell’invio. Il saldo provider resta ignoto finché non viene letto da una fonte contabile pertinente. Una riserva, una stima a listino e una fattura sono grandezze diverse.

Non introdurre Convex, nuovi database, code o agenti per il solo fatto che il plugin è disponibile. Valutarli con il criterio universale: problema, beneficio, alternativa semplice, risorse, reversibilità e prova. L’applicazione attuale usa i suoi contratti esistenti; una migrazione richiederebbe una necessità dimostrata e un incremento dedicato.

Misurare valore per contributo accettato, difetti intercettati, tempo d’integrazione, richieste duplicate e spesa per risultato. Il conteggio degli agenti e dei messaggi è soltanto un dato di attività.

## 8. Ricerca che orienta questa configurazione

La versione 3 dell’8 aprile 2026 di [Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296v3) valuta 260 configurazioni su 6 benchmark e mostra che il risultato dipende dalla compatibilità fra struttura del compito e coordinamento. Qui ne deriva una scelta ingegneristica da verificare: parallelizzare artefatti indipendenti, mantenere sequenziali le dipendenze e concentrare l’integrazione. Non si trasferiscono a CRIC le percentuali dei benchmark. La versione corrente differisce dai numeri delle sintesi precedenti.

[Why Do Multi-Agent LLM Systems Fail?](https://proceedings.neurips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html), NeurIPS 2025, distingue problemi di progettazione, disallineamento fra agenti e verifica del compito. La lezione applicata è richiedere contratti di input, responsabilità del seguito e prove di completamento. Sono indicazioni derivate dalla ricerca, non validazione del nostro harness.

Fonti aperte l’11 dicembre 2026; lettura qui limitata agli abstract correnti. HuggingFace paper_search ha restituito UNAVAILABLE: nessuna ricerca su quel connettore è dichiarata riuscita. Le ricerche didattiche e commerciali già raccolte con SciSpace, Consensus ed Exa rimangono nel dossier con il loro perimetro.
