# Riferimenti UI/UX e architettura applicata

**Registrato:** 11 dicembre 2026, 00:53:40 CET, Europe/Rome. **Responsabile:** Astra coordinatore.
**Mandato:** «usare anche tutti i riferimenti ui e ux che erano stati trivati. massima scaklabilità.solid, clean code, best practices».
La data di invio originale del singolo messaggio non è esposta: questa è la data di acquisizione. Il recupero copre i documenti e le conversazioni elencati; non prova che ogni precedente riferimento del progetto sia stato ritrovato.

## Decisione corrente e precedenza dello storico

Il documento del **9 dicembre** sceglie **Quaderno essenziale**. Carta chiara, inchiostro scuro, cobalto, spiegazione continua, aiuti facoltativi e figure pertinenti formano il sistema comune. Il banco affiancato è una disposizione utile per certi problemi; la ripresa quotidiana organizza Oggi. La navigazione del prodotto studente resta **Oggi · Microcorsi · Il mio quaderno**. La landing commerciale può usare un indice delle sue anteprime: non è la stessa superficie.

La specifica dell’8 dicembre conserva la frase storica «scelta pendente». È superata dalla decisione del 9 dicembre, già recuperata nel repository in [Quaderno essenziale](../../quaderno-essenziale-20261209/README.md). Lo storico viene preservato e collegato, senza retrodatare l’implementazione o confondere concept generativi con schermate reali.

Il [testo completo scelto](standard-visivo-20261209.md) proviene dal file salvato dall’utente, versione 1; la copia con suffisso (1) ha contenuto identico. [Ricevuta e contenuto originario](recovery-source.json). Nel testo leggibile vengono normalizzati soltanto gli spazi terminali; l’originale resta nel JSON.

## Patrimonio recuperato e uso concreto

| Riferimento già trovato | Provenienza e data della fonte | Applicazione nel progetto corrente | Stato e limite |
| --- | --- | --- | --- |
| Quaderno essenziale, Banco del problema, Ripresa quotidiana | Specifica 8 dicembre e decisione 9 dicembre | Un sistema di colori, tipografia e componenti; spiegazione completa raggiungibile; layout affiancato solo se utile | Decisione vigente. La conformità va verificata per ciascuna superficie |
| PhET Inclusive Features | Radar CRIC 2 dicembre, sezione banchi | Comandi riconoscibili, focus continuo, aiuti vicini alla scena, libertà del tutor | Riferimento già documentato. L’estrazione web dell’11 dicembre mostra solo la struttura: nessuna nuova prova della simulazione PhET |
| Khan Academy: hints e rationales; integrazione PhET | Radar CRIC, URL ufficiali; annuncio citato 12 novembre | Indizio e soluzione distinti; spiegazione, esempio e banco mantengono lo stesso problema; lettura con aiuto distinta da risposta autonoma | Pattern pertinente. Nessuna prova causale che il suo uso migliori già CRIC |
| W3C WCAG 2.2, Reflow e APG | Ricerca 8 luglio; radar 2 dicembre; documenti W3C riletti 11 dicembre | Reflow del testo, tastiera, focus, nomi comprensibili, movimento ridotto; slider/spinbutton solo nei banchi che li usano | 320 px verificati nella candidata landing. Accessibilità completa e lettori di schermo non verificati |
| Goodnotes / Notability | Ricerca UIUX 8 luglio e conversazioni luglio–agosto | Continuità di lettura e annotazione; naturalezza del quaderno; accesso rapido alle risorse | Benchmark storico per quaderno/lavagna. Parità iPad/Pencil non attestata; nessuna toolbar da aggiungere alla landing |
| Excalidraw, tldraw, Penpot | Ricerca UIUX 8 luglio | Separare documento persistente e stato di sessione; oggetti/versioni e comportamento; composizione invece di un unico componente onnisciente | Riferimenti architetturali per la lavagna. Licenze e API storiche richiedono verifica prima di riuso concreto |
| Miro, Explain Everything, Obsidian | Conversazioni recuperate 13–22 luglio e 9 agosto | Contesto spaziale per la lezione; collegamenti e memoria navigabile; strumenti vicini al lavoro | Recupero storico, non nuova ispezione dei servizi. Il grafo deriva da evidenze e non diventa l’ingresso obbligatorio per lo studente |
| Atlante M03/M06, M01/M02, R05/R10, B01–B04 | Conversazione recuperata 30 luglio | Attività dominante, gerarchia e pochi overlay; separare studente, docente e sviluppatore; tessera/lavoro/ispezione | Codici rintracciati nello storico. Le immagini originarie dell’atlante non sono state ritrovate e rivalutate in questo incremento |
| Brilliant, GeoGebra, Desmos, Observable, Manim, Wolfram, MATLAB/Jupyter | Radar CRIC 2 dicembre | Collegare testo, formule, parametri, grafici e spiegazioni progressive | Lista di confronto già registrata; ciascun pattern richiede una prova CRIC pertinente, non implementazione automatica di tutti gli strumenti |
| Falstad/CircuitJS, CircuitLab/EveryCircuit, Tinkercad, Wokwi, CircuitVerse, Labster | Radar 2 dicembre e conversazioni luglio | Per i futuri banchi: rappresentazione del fenomeno, manipolazione, controllo delle ipotesi e ritorno al ragionamento | Riferimenti per moduli specifici. Nessun ampliamento a nuove materie viene avviato da questo recupero |
| Khanmigo, Math Academy, ALEKS, IXL, ASSISTments | Radar CRIC 2 dicembre | Prerequisiti, pratica, recupero, verifica differita; distinguere segnali osservati da competenza dimostrata | Nessuna equivalenza fra etichetta “stabile”, apprendimento o efficacia didattica; il controesempio CRIC resta aperto sul piano del modello |
| Brisk, MagicSchool, SchoolAI, Nearpod, Class Companion, Diffit | Conversazioni recuperate luglio | Strumenti inseriti nel lavoro esistente, aiuto contestuale, feedback e libertà del tutor | Benchmark storico, non capacità integrate in CRIC |
| Maven, Udemy, Teachable, Thinkific, Podia, Circle, Coursera/edX, MIT OCW | Radar CRIC 2 dicembre | Campione reale, programma, docente, accesso comprensibile e condizioni esplicite | Prezzi o soglie di altri mercati non validano prezzi o domanda CRIC |
| Canva Education, WeSchool, Moodle/Canvas/Open edX/H5P | Radar e conversazioni luglio | Materiali riusabili, accessi e ruoli, interoperabilità da progettare su contratti verificati | Nessuna integrazione già attiva dedotta dalla sola lista di nomi |
| Calder, Miró, Keith Haring, Matisse | Preferenza dell’utente recuperata dal 14 luglio | Ritmo, proporzioni e chiarezza della composizione, subordinati alla leggibilità scientifica | Ispirazione storica; non imitazione di opere né obbligo di aggiungere decorazione |
| Ardesia Next: LessonOS, evidenze, quaderni, export e Plugin Host; MathComposer/MathLive | Conversazioni 22 novembre e ricognizione architetturale 8 dicembre | Recuperare componenti e contratti adatti; identità, versioni, fonti ed eventi conservati | Patrimonio separato da CRIC: presenza in un repository non prova integrazione nell’altro |

Il [radar completo recuperato](research-radar-20261202.txt) conserva i nomi e gli URL originali dal ramo prodotto alla SHA `b9e34a00a3c29579478288dffd38ece37608d207`. I collegamenti relativi appartengono al percorso originale `officina-di-fisica/docs/RESEARCH-RADAR-20261202.md`, non a questa copia testuale. La [ricerca UIUX dell’8 luglio](../../../../ops/CLAUDE-ARDESIA-UIUX-RESEARCH-20260708.md) resta storica: non vengono rinnovate automaticamente affermazioni su licenze, leggi, prezzi o funzioni dei servizi. I frammenti di conversazione sono conservati nel JSON di recupero; una voce ripete il mandato corrente con una data di giugno e viene marcata dubbia, senza convertirla in decisione accertata.

## Cosa è applicato e cosa è ancora una richiesta

La candidata landing `08227b5b959fa33e3adceae7f7d6e151e0d5991f` usa il marchio, la copertina, i font e la palette già presenti. Le spiegazioni dei sei esempi si aprono nello stesso contesto con elementi HTML nativi. Il libro usa tre pagine autentiche, comandi espliciti e ritorno alla copertina. Il movimento ridotto elimina la transizione; senza JavaScript pagine e PDF rimangono fruibili.

Il coordinatore ha letto il JavaScript e verificato tutte le 39 impronte, senza file estranei. Ha osservato direttamente le schermate desktop, tablet, 390 px, 320 px e libro aperto. Il collaudo dell’autore ha trovato un difetto di focus e lo ha corretto: **52/60 prima, 60/60 dopo**, più due prove senza JavaScript. Le prove sono circoscritte alla landing; non certificano la lavagna, i notebook esterni, l’accessibilità completa o il libro intero.

La pagina del libro ridotta alla larghezza del telefono mantiene testo piccolo: il PDF ingrandibile è una via di lettura, ma una futura resa testuale adattabile del campione migliorerebbe accessibilità e comfort. È un miglioramento proposto, non implementato in questo rilascio. Le animazioni non devono ostacolare il compito né nascondere la spiegazione.

Il quaderno conserva la propria filiera di tentativi e non deve diventare un secondo archivio. La revisione #407 cambia sei spiegazioni e un’etichetta e rigenera i derivati con il produttore originale. Non dimostra ancora una migliore stima della competenza; non aggiorna da sola tutte le copie già inizializzate.

## SOLID e clean code: criteri verificabili

SOLID viene applicato dove rende più semplice una modifica reale. Non impone una classe per ogni funzione, nuovi framework o servizi separati. La separazione fra regole didattiche e dettagli di interfaccia segue la direzione descritta dalla [fonte originale di Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html), riletta l’11 dicembre. È una scelta di ingegneria, non una misura sperimentale di qualità del progetto.

| Principio | Regola operativa per CRIC | Prova di accettazione |
| --- | --- | --- |
| Responsabilità singola | Contenuto scientifico, selezione del recupero, persistenza, rendering e distribuzione hanno responsabilità distinte | Una modifica al testo non richiede una nuova regola del diario; un tema grafico non cambia la risposta corretta |
| Apertura alle estensioni | Nuovi corsi e risorse passano dagli stessi contratti/versioni, senza rami condizionali sparsi per nome del corso | Il generatore esistente produce i derivati; i vecchi ID continuano ad aprire l’edizione attesa |
| Sostituibilità | Adapter di archivio e provider rispettano gli stessi esiti, errori e invarianti | Test contrattuali pertinenti su accesso, idempotenza, versione e fallimenti; nessun successo simulato al posto di un errore |
| Interfacce mirate | Un lettore, un revisore e un autore ricevono le sole capacità necessarie al loro lavoro | I worker di review leggono input fissati; il browser di anteprima non possiede credenziali o capacità di pubblicazione |
| Inversione delle dipendenze | Le regole didattiche dipendono da contratti quali StudyRepository, non da SDK AI o dal DOM | Le regole possono essere provate senza browser/provider; l’interfaccia non duplica la valutazione o il database |

Per la landing la dimensione attuale giustifica moduli semplici: stato locale `index/opened`, funzioni `render/move`, CSS separato e builder con manifest. Per il diario si riusano dominio e applicazione già esistenti, con una sola scrittura dei tentativi. I ruoli Paperclip sono processi e directory distinti; la convergenza avviene con ricevute e un integratore. Queste sono proprietà osservate o vincoli applicati nel perimetro letto, non un audit completo del monorepo.

## Scalabilità nei quattro punti che contano

**Fruizione.** La vetrina statica contiene sole anteprime e non richiede inferenza per aprire il libro, leggere un esempio o navigare. L’immagine, il PDF e il video non devono essere duplicati per ciascuna pagina. Quantità di utenti contemporanei, prestazioni sotto carico e capacità massima del servizio studente **non sono state misurate**: nessun numero viene promesso.

**Contenuti.** Un’identità/versione per risorsa; dati, ipotesi, figura, soluzione e fonte riconciliati. HTML, PDF e fascicoli sono derivati riproducibili. Il difetto rilevato nel CI #407 — catalogo aggiornato e PDF vecchio — mostra perché serve il controllo del produttore, non un’etichetta “clean code”. Nuove fonti devono avere un riferimento puntuale, non soltanto una homepage.

**Evoluzione del codice.** Dipendenze esplicite, componenti comuni già esistenti, nessun secondo sistema di sessione/diario, modifiche piccole con confronto fra base e candidata. Le astrazioni vengono introdotte quando separano variazioni già presenti; non per una scala futura immaginata. Le migrazioni preservano ID/versioni e dichiarano quali copie vengono aggiornate.

**Lavoro degli agenti.** Otto incarichi distinti, sei Luna e due Sol, input/versioni fissati e un solo responsabile per ciascun insieme di file modificato. Astra riceve i risultati dopo le revisioni reali. Concorrenza nativa per agente, budget per singola esecuzione e per progetto, output e ricevute separati. Il numero di agenti non misura la produttività: contare contributi accettati, difetti veri risolti, duplicazioni, tempo e costo stimato per consegna.

## Controlli necessari per dichiarare concluso un incremento

1. Obiettivo concreto, versione iniziale, proprietario dei file e dipendenze.
2. Fonte UI/UX riusata con motivazione; scostamenti espliciti dallo standard.
3. Prova del comportamento cambiato e del principale rischio, con esito negativo iniziale quando si corregge un difetto.
4. Per contenuti: soluzione indipendente, ipotesi, unità, figure, fonti e derivati coerenti; revisione italiana.
5. Per l’esperienza: punto di partenza comprensibile, spiegazione completa, aiuti distinti, feedback veritiero, ritorno e salvataggio attendibili.
6. Per rilascio: stessa revisione verificata, pacchetto pubblicabile, normale integrazione e prova dell’indirizzo effettivo.
7. Memoria datata con fatto/proposta/limite e prossimo lavoro assegnabile. I gate non eseguiti restano tali.

## Fonti primarie rilette l’11 dicembre

- [WCAG 2.2](https://www.w3.org/TR/WCAG22/): criteri testabili; il rispetto di qualche controllo non equivale a conformità completa.
- [W3C Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html): 320 CSS px per contenuto verticale con eccezioni specifiche per rappresentazioni bidimensionali.
- [W3C Target Size Minimum](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html): 24 × 24 CSS px o eccezioni definite; 44 × 44 è un obiettivo di progetto più ampio, non il minimo AA universale.
- [Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html): regole centrali indipendenti dai dettagli; dipendenze rivolte verso le regole.
- [Riuso architetturale CRIC, 8 dicembre](../../../projects/2026-12-08-studente/06_riuso_architettura.md): cinque file sorgente allora esaminati, limiti espliciti, nessuna migrazione automatica a Next.

**Aggiornamento 2026-12-11T01:10:22+01:00:** la #407 ha rigenerato i derivati mediante i produttori originali; questo non implica integrazione o rilascio del prodotto. I prezzi ora confermati e la nuova direttiva sui link nel libro sono registrati nel mandato e nel checkpoint.
