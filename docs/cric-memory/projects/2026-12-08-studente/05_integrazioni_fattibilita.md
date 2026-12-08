# Integrazioni e fattibilità tecnica

**Versione di progetto: 8 dicembre 2026.** Ricerca documentale verificata; nessun collegamento agli account, download di modelli o prototipo eseguito. Le capacità documentate sono distinte dalle prove ancora necessarie.

## Decisione

Il prodotto può funzionare senza chiamate AI a pagamento per ogni risposta: quesiti revisionati, correzioni determinate, registrazione dei tentativi, selezione del recupero e ripassi possono usare codice ordinario. L'AI può assistere redazione, classificazione di importazioni e suggerimenti; il docente controlla il materiale. Non occorre addestrare un modello personale.

L'integrazione esterna resta una priorità di prodotto. La sua difficoltà principale è ottenere dati affidabili e autorizzati, non collegare un modello più potente. Non è onesto promettere oggi sincronizzazione automatica universale.

## Un contratto dati comune

Ogni tentativo deve conservare almeno: identificatore univoco, studente, fonte, versione del quesito, abilità coinvolte, risposta, correttezza, aiuti ricevuti, momento e contesto (lezione/autonomia/importazione). Un'importazione conserva anche metodo, provenienza e conferma dello studente. La ripetizione dello stesso evento non deve creare due errori.

Distinguere tre livelli nell'interfaccia e nell'algoritmo:

1. **Osservato nel nostro quiz:** conosciamo domanda, soluzione, risposta e aiuti.
2. **Importato da fonte autorizzata:** conosciamo solo i campi realmente forniti; eventuali aiuti o tempo possono essere ignoti.
3. **Segnalato dallo studente:** «Ho sbagliato sulle proporzioni» è utile, ma non equivale a una diagnosi verificata.

Un link aperto, un video visto o una chat avviata non provano apprendimento. Il recupero si verifica con un problema originale equivalente, svolto senza aiuti e riproposto a distanza. Le etichette delle difficoltà restano correggibili.

## NotebookLM / Gemini Notebook: cosa possiamo collegare

Google documenta una API consumer e un server MCP ufficiali in Public Preview. L'autenticazione usa OAuth con account Google personale; le API key non sono accettate e il supporto Workspace compare ancora in roadmap. [N1–N3]

| Operazione | Stato verificato | Conseguenza per Andrea |
|---|---|---|
| Creare notebook e inserire fonti | Disponibile via API/MCP | Automatizzare i sei contenitori da manifesti controllati |
| Caricare file PDF | REST `UploadSource`; non fra i sette tool MCP | Prevedere caricamento REST o interfaccia |
| Interrogare il contenuto via API consumer | In roadmap | Non promettere un tutor incorporato basato su questo endpoint |
| Generare artefatti via API consumer | In roadmap | Quiz/schede si preparano e revisionano nell'interfaccia |
| Ricevere risposte individuali ai quiz e webhook degli errori | Non documentato nella superficie esaminata | Nessuna sincronizzazione automatica da dichiarare funzionante |
| Condividere e usare quiz preparati | Condivisione via interfaccia; creazione richiede modifica | Testare l'accesso con un account gratuito da studente |
| Esportare flashcard | CSV documentato | Non confondere con esportazione dei tentativi quiz |

L'API è gratuita durante la preview; il livello gratuito documenta 100 notebook e 50 fonti per notebook. Non emerge un motivo per acquistare un piano da circa 100 euro per creare sei notebook: il piano superiore non crea endpoint mancanti. Quote dell'interfaccia e dell'API sono questioni separate. [N4–N6]

**Integrazione concreta iniziale:** una scheda del diario collega il concetto al notebook corretto e a una domanda suggerita; il pulsante «Verifica se adesso riesci» torna a un nostro esercizio tracciato. Lo studente può segnalare una difficoltà incontrata nei quiz nativi, sapendo che il diario non ha osservato direttamente quel tentativo.

Ogni pacchetto contiene manifesto di fonti/versioni/diritti, obiettivi e prerequisiti, spiegazioni selezionate, esempi completi, esercizi originali e istruzioni per lo studio. Sei cartelle piene di PDF non sono sei percorsi pronti. Le fonti condivise non devono includere i diari privati. Il viewer può leggere le fonti condivise: Notebook non è un sistema DRM. [N6]

**Prova di accettazione:** creare un notebook pilota con materiale posseduto, controllare caricamento e apertura, preparare un artefatto, provarlo come viewer, verificare citazioni e qualità, registrare link e limiti. Solo dopo replicare sei volte. Alla verifica documentale odierna non corrisponde ancora una prova autenticata.

## Alpha Test, Testbusters e altri ambienti

La ricerca mirata nei siti ufficiali non ha individuato una API pubblica per terzi che esporti le risposte individuali dei loro studenti. Questo è un limite della verifica, non la dimostrazione che un accordo privato sia impossibile. Le condizioni pubblicate limitano riproduzione e uso dei contenuti; il consenso dello studente non concede automaticamente diritti sui quesiti del fornitore. [E1–E2]

| Livello | Esperienza | Priorità e limite |
|---|---|---|
| Collegamento contestuale | Apri la risorsa esterna e torna al recupero | Immediato; non osserva risposte |
| Segnalazione assistita | Studente indica argomento/esito e link | Primo ponte pratico; pochi campi, nessuna copia obbligatoria del quesito |
| Importazione autorizzata | File/report esportabile e relativo parser | Verificare che esista davvero e quali diritti/campi abbia |
| Accordo/API ufficiale | Sincronizzazione autenticata dei tentativi | Obiettivo preferibile; dipende dal fornitore |
| Estensione su siti specifici | Acquisizione volontaria di eventi consentiti | Ricerca separata, non «vede qualunque app» |

Per un'estensione occorrono permessi limitati ai domini selezionati, azione esplicita, anteprima di ciò che viene acquisito, cancellazione e nessuna raccolta di password/cookie. L'accesso a una pagina nel browser non garantisce accesso a quiz in iframe, applicazioni native o dati di correzione. Aggiornamenti dei siti possono rompere i parser. Il permesso tecnico del browser non sostituisce la verifica dei diritti e delle condizioni applicabili.

**Esperimento prioritario:** su un solo fornitore, con un account autorizzato e materiali utilizzabili, verificare come ottenere dieci eventi completi e corretti. Documentare campi, errori, attrito, manutenzione e autorizzazioni. Se manca un canale lecito/affidabile, mantenere il ponte manuale e cercare accordo; non aggirare il problema mediante scraping nascosto.

Un quesito esterno non va copiato nella banca dati condivisa. La ripresa può usare un nuovo esercizio originale sulla stessa abilità. Eventuali foto/OCR richiedono comunque diritti sul materiale e minimizzazione dei dati: elaborare localmente non risolve da solo questi aspetti.

## Risorse ufficiali MUR: disponibili per studiare, importazione distinta

Universitaly documenta la piattaforma gratuita CRUI–MUR–CISIA con esercitazioni sui syllabus2026/27 e simulazioni. È quindi un collegamento pertinente, non soltanto un archivio storico. Non sono state verificate una API pubblica, un'esportazione strutturata dei tentativi o una licenza di reimportazione commerciale della banca. Il piano può collegare la piattaforma e raccogliere una segnalazione personale; sincronizzazione e importazione richiedono riscontri specifici del gestore. URL apparentemente tecnici restituiti dalla ricerca, ma privi di specifica leggibile, non dimostrano l'esistenza di una API. [M1]

## Adattività senza dipendenza obbligatoria da un modello

Primo incremento sul motore già esistente: grafo piccolo di prerequisiti, coda delle riprese, distinzione fra successo aiutato e autonomo, regole leggibili. Un errore apre una breve domanda di chiarimento; poi propone il minimo prerequisito utile, esempio guidato e nuova prova. La scadenza si adatta a evidenze successive e disponibilità dello studente. Gli intervalli iniziali sono parametri sperimentali, non un algoritmo scientificamente validato per questo pubblico.

Andrea riceve gli argomenti critici del gruppo, senza accesso ordinario ai percorsi personali. Gli endpoint del docente devono applicare questa separazione; nascondere una tabella nell'interfaccia non basta. Nei gruppi piccoli anche un aggregato può rivelare una persona: evitare dettagli o filtri che isolino un singolo studente. La condivisione individuale deve essere una scelta esplicita dello studente. L'amministrazione tecnica resta distinta dal ruolo didattico.

## Locale, modelli aperti e regia

Il plugin Hugging Face è stato usato per ispezionare effettivamente candidati e licenze. Nessun modello è stato provato sul Mac di Andrea.

| Candidato | Uso plausibile | Decisione |
|---|---|---|
| Qwen3-4B, Apache 2.0 | Etichettare appunti, suggerire una risorsa, brevi trasformazioni | Benchmark con esempi italiani; non correttore infallibile di fisica [H1] |
| Systran/faster-whisper-small, MIT | Trascrizione locale | Test su voce, formule e rumore; il pacchetto non è un regista [H2] |
| PaddleOCR-VL, Apache 2.0 | Testo, strutture e formule da documenti | Verificare runtime macOS e qualità su scrittura/formule; non promettere lettura perfetta [H3] |
| Qwen3-Omni-30B-A3B | Audio/video multimodale | Non base del lancio su 16 GB: la scheda riporta 78,85 GB BF16 per 15 s di video nel setup indicato; quantizzazione e altro runtime richiedono prove separate [H4] |

Locale significa assenza del costo per token del provider, non assenza di sviluppo, energia, latenza o manutenzione. Il diario web per gli studenti deve rimanere disponibile quando il MacBook è spento. Un'app macOS non è necessaria per la prima esperienza multipiattaforma; può diventare in seguito un accessorio per il docente.

La parte utile della regia è **conservare la sequenza della spiegazione**, con collegamenti fra passaggi, esempi, interventi autorizzati e riprese. Primo livello: marcatori e schede scelte dal docente, con riordino successivo. Secondo livello: suggerimenti AI privati al docente. Terzo livello, sperimentale: comparsa automatica dopo misura di pertinenza, ritardo e distrazione.

A2UI descrive interfacce tramite dati, AG-UI trasporta eventi, CopilotKit collega agenti e interfaccia. Non sono modelli da scaricare e non forniscono da soli comprensione didattica. Prima del loro inserimento, verificare se schede React già disponibili e normali eventi applicativi risolvano il flusso con meno dipendenze. [R1]

## Fonti primarie consultate

- M1 — [Universitaly: piattaforme ufficiali per il semestre2026/27](https://www.universitaly.it/it/medicina-info-2026).

- N1 — [MCP ufficiale](https://developers.google.com/notebook/docs/mcp).
- N2 — [Autenticazione e metodi](https://developers.google.com/notebook/docs/authentication).
- N3 — [Roadmap](https://developers.google.com/notebook/docs/roadmap).
- N4 — [Quote e gratuità preview](https://developers.google.com/notebook/docs/rate-limits).
- N5 — [Quiz e flashcard](https://support.google.com/gemininotebook/answer/16958963?hl=en).
- N6 — [Creazione, condivisione e permessi](https://support.google.com/gemininotebook/answer/16206563?hl=en).
- E1 — [Condizioni Alpha Test](https://www.alphatest.it/condizioni-contrattuali).
- E2 — [Condizioni Testbusters](https://www.testbusters.it/termini-e-condizioni).
- H1 — [Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B).
- H2 — [Whisper small convertito](https://huggingface.co/Systran/faster-whisper-small).
- H3 — [PaddleOCR-VL](https://huggingface.co/PaddlePaddle/PaddleOCR-VL).
- H4 — [Qwen3-Omni](https://huggingface.co/Qwen/Qwen3-Omni-30B-A3B-Instruct).
- R1 — [Google: A2UI, AG-UI e CopilotKit](https://developers.googleblog.com/build-generative-ui-apps-with-a2ui-copilotkit-agents/).
