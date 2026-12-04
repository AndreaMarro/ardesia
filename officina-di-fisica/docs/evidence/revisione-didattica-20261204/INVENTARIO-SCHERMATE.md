# Inventario delle superfici e copertura dell’audit

Fonte dell’inventario: router e compositori di `officina-di-fisica@77ce411db3b95afd45cb2a3ebe51588cbdded07c`, 4 dicembre 2026. La colonna finale distingue ora le schermate realmente osservate dagli stati non raggiunti. **Una cattura rappresentativa non verifica ogni risorsa o ogni combinazione di stato.** Analisi e limiti in [AUDIT-REALE.md](AUDIT-REALE.md).

Le catture sono in [`schermi/`](schermi/). I numeri sotto sono i prefissi dei file JPEG. Le 13–51 provengono dal browser Chrome cloud, desktop (catture larghe 1348–1363 pixel; altezza variabile per le pagine complete), istanza locale `http://127.0.0.1:4173/`, quaderno demo sintetico. Il coordinatore ha acquisito 01 e 09–12 nel canone locale e 02–08 sul dominio pubblico `https://officina-di-fisica.vercel.app`. La SHA pubblica non è stata riletta con health in questa sessione; la baseline documentata è `ac3084e0`, distinta dal canone locale `77ce411d`.

Il client effettivo di CRIC è composto da `multidiscipline/frontend.py`. Non basta aprire `static/index.html`: lì la navigazione originaria differisce da quella realmente servita. Per ogni famiglia verificare almeno lo stato iniziale e il cambio/ritorno pertinente; evitare di spacciare l’inventario delle route per un esame di tutti i singoli contenuti.

| N. | Schermata / route canonica | Ruolo e stati essenziali | Questione per lo studente nuovo | Evidenza audit corrente |
|---|---|---|---|---|
| 01 | Copertina `#home` | Ospite; studente con studio precedente | Capisce da dove iniziare e cosa offre CRIC? | 01: copertina osservata; ritorno personale non confrontato |
| 02 | Materie `#discipline` | Catalogo installato | La scelta materia serve? Il comparatore algebrico qui aiuta o distrae? | 46–48: una materia e confronto algebrico eseguito |
| 03 | Catalogo Fisica `#percorsi` | Sei corsi | Come sceglie Fluidi senza conoscere C1–C6? | 08: catalogo osservato |
| 04 | Ricerca `#percorsi/cerca` | Query naturale; zero risultati; risultato protetto | Trova “quanto legno resta fuori dall’acqua”? | 13–14: zero risultati per domanda naturale; tre per «galleggiamento» |
| 05 | Corso `#corso/C2/parti` | Ospite e titolare | Nove tab, CTA e tre vie di studio: quale iniziare? | 02 e 15–20: quadro iniziale e famiglie dei tab |
| 06 | Formule e grafici `#corso/C2/metodo` | Indice e attività metodo | La nomenclatura spiega cosa può fare? | 15: pagina e primo passaggio; non tutte le varianti |
| 07 | Elenchi lezioni / esempi / esercizi | `#corso/C2/lezioni`, `esempi`, `esercizi` | Riesce a riconoscere una sequenza utile oltre ai tipi di risorsa? | 03, 16, 17: indici osservati |
| 08 | Lezione `#materiale/C2-L004/C2` | Protetta; passaggi/intera; preferenze | Simboli, prerequisiti e successiva azione sono chiari? | 31–32: lezione intera dopo caso condiviso; 04: L001 gratuita |
| 09 | Esempio gratuito `#materiale/C2-E001/C2` | Ospite; lettura e fine esempio | Il metodo è spiegato sufficientemente per convincere chi arriva? | 05: dominio pubblico, collegamento Poiseuille ancora presente; non è il canone corrente |
| 10 | Esempio protetto `#materiale/C2-E007/C2` | Titolare; v1 breve/intera; da C6 | Ragionamento continuo, figura coerente, comandi contestuali? | 11 e 49–51: intera, progressiva e breve; passaggio da C6 non ripetuto |
| 11 | Preferenze, lettura progressiva, ascolto | Dalla spiegazione | Aprire/chiudere preserva il punto e riduce fatica? | 49–50: pannello e segmentazione; audio indisponibile nel browser, zoom/focus non provati |
| 12 | Recupero `#corso/C2/recupero` | Scelta errore; compito proposto | Lo studente comprende il motivo della proposta? | 18: scelta competenza/situazione; recupero effettivo in 37–38 |
| 13 | Attività `#allenamento/C2` | Allenamento, verifica | Le modalità e le conseguenze sono spiegate con parole comuni? | 33: scelta; adattivo eseguito con dati sintetici |
| 14 | Quesito `#prova/<id>/<indice>` | Prima risposta; errore; aiuto; soluzione; ritorno | Risposta e spiegazione restano nello stesso problema? | 34–35: errore, soluzione e consegna parziale; aiuto prima della risposta non eseguito |
| 15 | Preparazione rapida `#sprint` | Ospite e titolare | È una scelta utile o una seconda tassonomia? | 43: pagina intera osservata |
| 16 | C6 esame `#allenamento/C6` → `#prova/<id>` | Avvio, consegna, correzione, resume | Sigillo delle soluzioni preservato e regole comprensibili? | 40–42: avvio, risposta registrata senza soluzione, consegna e correzione; resume fra dispositivi non ripetuto |
| 17 | Catalogo simulazioni `#laboratori[/C2/C2-L004]` | Elenco e filtri | Si capisce differenza da Risorse e Verifiche e laboratori? | 21: catalogo C2 e gruppo L004 aperto |
| 18 | Banco guidato `#banco/SIM-C2-L004-03` | Previsione, comandi, misura, verifica, ritorno | Il laboratorio è parte del ragionamento o un cambio di prodotto? | 22–24: previsione, osservazione, comprendi e confronto; verifica finale non eseguita |
| 19 | Laboratorio precedente `#lab/LAB-C2/C2` | Poiseuille; ritorno alla spiegazione | Lessico e controllo della profondità coerenti? | 39: previsione e tavola iniziale; route corretta dall’UI effettiva |
| 20 | Risorse `#risorse` | Ospite e titolare; ricerca | Il catalogo strumenti confonde chi deve solo studiare? | 07: catalogo osservato; strumento in 12 e 26 |
| 21 | Strumento libero `#strumento/SIM-C2-L004-03` | Modifica, salvataggio, ritorno | Il tutor trova comandi diretti e lo studente vede solo quelli utili? | 12, 25–26: banco e riapertura di parametri e nota salvati |
| 22 | Caso `#caso/<id>` | Proprietario; estraneo; revoca; incompatibilità | È chiaro cosa è salvato e cosa si riapre? | 25–26: proprietario/salvataggio/riapertura; revoca e incompatibilità non provocate |
| 23 | Raccolte `#raccolte` / `#raccolta/<id>` | Vuota/piena; creazione, modifica | Quaderno, raccolta e caso hanno differenze comprensibili? | 27–29: vuota, creata, caso aggiunto, salvata |
| 24 | Condivisione / assegnazione `#condivisione/<token>`, `#assegnazione/<id>` | Destinatario con diritto; fuori sessione; errore | Istruzione e attività assegnata emergono senza gestione interna? | 28–30: form assegnazione e link sintetico locale aperto; nessuna assegnazione inviata, nessuna ricevuta destinatario |
| 25 | Il mio studio `#studio` | Vuoto; letture, note, corsi, ordini; sessione nuova | Una sola azione chiara permette di riprendere? | 09–10 e 36: ingresso, vuoto e attività consegnata; caso di Risorse assente dal riepilogo |
| 26 | Diario `#studio/diario` | Vuoto; errore; assistito; ripasso | Nessuna diagnosi personale certa da una singola risposta? | 37–38: errore sintetico e dettagli espansi; nessuna ricerca su studenti reali |
| 27 | Accesso `#accedi` e quaderno di prova | Login, registrazione, errore, logout | Sa dove finirà il lavoro e come ritrovarlo? | 09–10: ingresso e demo; autenticazione reale e recupero credenziali non provati |
| 28 | Accesso/offerta `#acquisto/C2` | Solo verifica; ricevuta sintetica | Distinguere disponibilità, inclusioni e ordine senza attivare vendita | 06: gate accesso; flusso ordine/offerta non eseguito in questo audit |
| 29 | Fascicoli `#corso/C2/pdf` e download | Con/senza diritto; mobile e stampa | Unico punto chiaro, figure e formule leggibili? | 20: due link di download; PDF, mobile e stampa non riletti in questo audit |
| 30 | Programma/fonti `#fonti` | Informazione secondaria | Recuperabile senza dominare il percorso didattico? | 44: schermata osservata; fonti esterne non riverificate qui |
| 31 | Area autore `#autore` | Ticket locale; elenco; bozza; anteprima | Schermata professionale distinta dall’esperienza dello studente | 45: gate richiede collegamento personale; redazione interna non raggiunta |
| 32 | Amministrazione / edizioni `#amministrazione`, `#edizioni` | Ordini sintetici e versioni | Capacità preservate senza esporre comandi gestionali allo studente | Censite nel codice; UI interna non raggiunta senza accesso autore, non attribuire screenshot45 alle schermate interne |
| 33 | Disciplina aggiuntiva `#disciplina/<disciplina>/<corso>/<unità>/<attività>` | Solo se effettivamente installata | Non va inventata una nuova disciplina per dichiarare completezza dell’audit | 46: catalogo presenta solo Fisica; nessuna disciplina aggiunta |
| 34 | Stati trasversali | Attesa, rete assente, errore, sessione scaduta, accesso revocato, Back/Forward, reload | Stato comprensibile, risposta conservata quando consentito, possibilità di ripresa | Vuoti, gate, transizioni, salvataggio/riapertura osservati; offline, scadenza, revoca e matrice cross-browser non rieseguiti |

## Osservazioni confermate dalle superfici

- Il corso espone nove tab: **Inizia qui, Formule e grafici, Lezioni, Simulazioni 3D, Esempi svolti, Esercizi, Errori e recupero, Verifiche e laboratori, Fascicoli PDF**. I tre ingressi della tab iniziale aggiungono un secondo livello di scelta.
- Lo stesso fenomeno è raggiungibile mediante lezione, esempio, laboratorio, banco guidato, strumento libero, caso e raccolta. Sono capacità reali, ma lo studente non deve necessariamente scegliere fra questi tipi.
- La pagina Materie include un comparatore di espressioni razionali, derivate e primitive. Questa presenza potrebbe essere utile al tutor in un contesto preciso; la collocazione nell’ingresso generale va verificata.
- La lettura breve F4 usa una selezione esplicita per due esempi. Non è una revisione editoriale dell’intero catalogo.
- La copia pubblica documentata è `ac3084e0`; il prodotto F5 è `77ce411d`. Misure e screenshot devono sempre indicare quale dei due è realmente osservato.

## Prove ancora necessarie per il confronto nuovo

Usare almeno desktop e schermo stretto per: primo ingresso, esempio iniziale, passaggio algebrico più lungo, errore, interazione, problema nuovo e ripresa. Per le altre superfici acquisire lo stato rappresentativo e gli ostacoli riscontrati; dichiarare i casi non accessibili. Lo stesso compito va ripetuto nelle due alternative nuove e nel riferimento corrente.

Non occorre ripetere decine di test di infrastruttura per produrre una misura di “qualità UX”. Le prove proporzionate servono a proteggere il comportamento; il giudizio finale dell’esperienza resta aperto alla prova diretta di Andrea.

