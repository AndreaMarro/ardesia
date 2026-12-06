# Ingresso corrente CRIC — 5 dicembre 2026

Per CRIC aprire la [memoria e il grafo](../cric-memory/README.md), lo [stato e il prossimo prompt operativo](../cric-memory/STATUS.md), i [principi](../cric-memory/PRINCIPLES.md) e l’ultima voce pertinente del [RUNLOG](ARDESIA-RUNLOG.md). Generare prima lo stato tecnico, come prescritto da AGENTS. La revisione didattica ha priorità: F1–F5 sono storia tecnica integrata; R1.1 ha rilievi da correggere e accettazione pendente. F6, espansione e incassi restano sospesi. Il corpus avanzato va conservato e riconciliato, non importato alla cieca. Ogni agente aggiorna fonti, relazioni e consegna secondo il [protocollo](../cric-memory/AGENT-PROTOCOL.md).

I mandati di altre linee del monorepo rimangono nel loro ambito; la sezione seguente è il precedente snapshot del 28 ottobre, conservato integralmente. Verificare le fonti attuali prima di riprendere uno dei suoi incarichi.

---

# Prossimo incarico — accettazione di Fluidi e termodinamica

Snapshot del28 ottobre2026, preparato prima del merge finale. Il mandato CHIUSURA1 riguarda l'intero corso. Leggere prima lo stato generato con `python3 bin/state/project_state.py`, poi la [PR336](https://github.com/AndreaMarro/ardesia/pull/336), il suo record terminale, l'ultima voce del [RUNLOG](ARDESIA-RUNLOG.md) e la [prova di integrazione](closure1-20261028/integration-evidence.json). Un PENDING datato non dimostra un blocco attuale: rileggere GitHub, main, CI e deployment.

1A è unico integratore/deployer;1B possiede contenuti e valutazione;1C plugin e laboratori. Nessun writer parallelo sugli stessi file. Corso:10 DS più la lezione originale con audio,57 obiettivi/0 approvati,16 modelli/17 collocazioni effettive,8 scene3D,199 quesiti/40 svolti/2 mock. La mappa concettuale49 link/45 obiettivi è distinta dalla disponibilità per lezione. Riutilizzare Core/ricevute, registry/ToolHost e WorkspaceStore. eLab non deve rientrare:332 è già integrata e il boundary gate resta obbligatorio; SDK/Core/S19 indipendenti sono conservati.

Preview controllata: https://ardesia-closure1-acceptance-preview.vercel.app . Il percorso al corso include `view=classroom&edition=closure1-fluidi-20261028`. Supabase Auth/PostgreSQL sono reali con tre identità sintetiche; SYNTHETIC_ACCEPTANCE e productionReady=false, nessun profilo ordinario. Nessuna credenziale nei report/Git; non leggere o copiare l'intero bootstrap privato, che contiene anche la password DB. Nessun auto-deploy di main o promozione produzione implicita.

Primo passo: leggere l'esito terminale336. Se non conclusa, verificare collaudo readonly/ingresso docente sul candidato combinato2bef6629, CI strict, main effettiva e CI post-merge, preview main e rollback; soltanto poi disposition331/333/334/335/337. Fonte originale e commit distribuito sono distinti. Tutti i required checks, strict, enforceAdmins e conversazioni risolte restano obbligatori; niente admin/force. Se336 è già integrata e provata, non riaprire la convergenza.

Priorità successive: approvazioni scientifiche/editoriali nominative e cinque stati in uso con Andrea; device/rete/budget concordati con tablet/penna/secondo hardware; pilota di cinque studenti con almeno4/5 compiti UX senza suggerimenti e transfer distinto; decisione esplicita su profilo ordinario/privacy/costi/conservazione. Review AI, screenshot,0 violazioni axe e100 campioni SwiftShader non sostituiscono questi gate. I57 obiettivi restano DRAFT fino all'accettazione richiesta.

Conservare tutte le prove datate, inclusi RED:669 corso/ACK/GET/guard/fonti/audio/esami/Studio export e replay dati; d57b Core axe e compat;392 matrice completa e Poiseuille ma replay visuale RED; b807 conferma seek e dati ma conserva zoom SDK e clippingCSS;2bef6629 integra nomi, apertura del file nella identità originale e reflow, con prova hosted PASS separata:percorso ordinario,seek/scroll,zero replay writes/hashstabili,canvasaxe0violazioni,ownlogout/oldcookie401. Il record terminale distingue questa fonte da main e dal rollback. Le20 incomplete axe Core richiedono esame manuale. §8 unsupported/missing e cache non diventano strict-ready. D52 è restore verticale controllato, non piattaforma DR standalone. D55 provider PASS ma worker operatore disabilitato: non cancellare originali confermati né riattivare il worker senza procedura e decisione specifiche.

Il vecchio handoff dei quattro corsi rimane nella [versione precedente](https://github.com/AndreaMarro/ardesia/blob/d57b7c45f8cb55ad473572589b2bf5c06f17d10d/docs/ops/NEXT-SESSION-PROMPT.md); questo incremento non accetta gli altri corsi. Prima di terminare aggiornare RUNLOG/NEXT con risultati, limiti, errori/correzioni,3–5 priorità e prove. AgentMemory esterno è cache opzionale e non certifica lo stato.


## Addendum documentale, 28 ottobre 2026 — PR #338 — sintesi visiva e requisito W0

Questo aggiornamento **non è un nuovo task di implementazione** e non sostituisce i gate e le priorità operative già aperte. [PR #338](https://github.com/AndreaMarro/ardesia/pull/338) raccoglie la [specifica integrale datata](../product/ARDESIA_specifiche_integrali_ricostruite_2026-10-28.md), l'[atlante HTML dei 36 mockup](../design/visual-reference-library/ARDESIA_atlante_visivo_36_modelli_2026-10-28.html) e l'[indice visuale/accettazione W0](../design/visual-reference-library/README.md). Tutti i file sono riferimenti progettuali: **non** un nuovo canon, un attestato di implementazione o un motivo per pubblicare la banca DRAFT.

**Come riprendere correttamente:** generare lo stato con `bin/state/project_state.py` nel checkout reale; verificare `main`, PR/CI/Vercel correnti; leggere `AGENTS.md`, [CANON-INDEX](../CANON-INDEX.md), le ultime voci del [RUNLOG](ARDESIA-RUNLOG.md), contratti CoursePack/Core e i gate della chiusura attiva. `RUNLOG` è indicato come lettura per gli agenti, ma la lettura automatica da ogni host non è attestata. `CURRENT.md` non si aggiorna a mano e AgentMemory non è una seconda fonte autorevole.

**Per la prossima chiusura visuale:** usare B03/B04/G01/B01 del 27 ottobre come criterio W0: foglio didattico, penna, fonte e revisione esatta, laboratorio indipendente manipolabile, salvataggio e cold reopen; la stessa risorsa nel Taccuino e nella Lavagna, senza nuovo DB, plugin registry o authoring. **Non ripristinare eLab** e non realizzare un clone integrale dei mockup. Le verifiche UX, sicurezza, prestazioni e collaborazione restano da eseguire su un candidato preciso.

**Quattro prossime azioni subordinate ai gate correnti:** (1) chiudere PR #338 con check e stato GitHub effettivo; (2) mappare B03/B04/G01 ai componenti reali senza implementare più di una lezione W0; (3) verificare permessi, revoca, nuovo dispositivo e ripresa nella prova sintetica remota già in sviluppo; (4) fare review grafico-pedagogica su browser e hardware disponibile, registrando RED/GREEN e `not_checked`. Non sostituire con questi suggerimenti i mandati operativi delle PR #331–#337.

Esito integrazione documentale338: main778e2ebbb6f5d8f6b836d799d8a3fdfc41e66a58 già verificata come origine dei riferimenti. Il task documentale338 è MERGED; la checklist storica di apertura resta uno snapshot. I riferimenti W0 non sostituiscono la chiusura336 e non assegnano nuove implementazioni. Il file HTML contiene36 immagini integrate, distinto dai36 PNG originali del27 ottobre.

## CRIC: mandato operativo C1–C6, 5 dicembre 2026

Riparti dalla [memoria canonica](../cric-memory/README.md) e dal nodo `DECISION-C1-C6-PARALLEL`. In parallelo: (1) collaudare un ciclo previsione → svolgimento → trasferimento compreso da principianti e separato dal punteggio; (2) mappare i sei microcorsi per incontro su patrimonio, PDF, simulazioni e richiamo, riusando gli ID senza duplicarli; (3) riprodurre le tre incongruenze R1.1 sul candidato esatto; (4) verificare nel lettore come C6 espone il catalogo composto senza aprire le prove sigillate. Usare il 10 dicembre come riferimento, non scadenza di rilascio. Nessun merge, rilascio o incasso autorizzato.


### Aggiornamento CRIC: scadenza di prontezza, non rilascio

Il mandato successivo rende il 10 dicembre una scadenza per la prontezza completa dei sei corsi. Ripartire dalla [mappa C1–C6](../cric-memory/evidence/c1-c6-20261205/README.md). (1) Provare il renderer vigente con C5/ordine di lettura e fissare il tema e il manifest link. (2) Preparare i 13 fascicoli con marker/byte e accessi coerenti con la stessa SHA. (3) Distinguere il PDF C6 di pratica dalla misura a prima esposizione. (4) Congelare inventario e candidato e chiudere percorso reale, accessibilità e revisione per C1–C6. Il corpus avanzato non diventa pronto per implicazione. Nessun merge, rilascio o incasso autorizzato.

### 6 dicembre: orientamento CRIC

Rileggere la [riconciliazione datata](../cric-memory/evidence/convergenza-20261206.md) e il Piano unico V3 nello Space, poi verificare le ref e il lavoro concorrente. Riprendere quaderno C5, piloti C1/C2 e triage corpus. Lasciare un risultato verificabile con SHA, ambiente, prova e limite; non ricreare storico, candidati o piani esistenti.
