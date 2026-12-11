# Revisione indipendente del pilot Paperclip

## Aggiornamento verificato · 11 dicembre 2026, 00:33 Europe/Rome

Riletto il delta TLS sulla SHA-256 `7a3c6158c88db2e88f84168bd1beac1b3e1e2f8a46c54a2ec2056abf9390f3de`; **43/43 test locali superati**. La connessione provider usa `ssl.create_default_context(cafile=certifi.where())`, con controllo esplicito di `CERT_REQUIRED` e verifica del nome host. Il bundle è scelto dal modulo `certifi` già presente nell'ambiente riferito dall'autore; non sono disabilitati i controlli TLS, non è introdotto un host configurabile e non sono modificati il retry o i limiti di richiesta. I due nuovi test verificano il caricamento di certificati e rifiutano una configurazione priva delle verifiche obbligatorie. Nessun nuovo blocco concreto individuato nel delta.

L'autore riferisce che il precedente tentativo si è fermato nella GET del catalogo modelli, con `requestCount = 0`, e che una GET anonima con questo bundle raggiunge HTTP 401: verifica TLS riuscita, autenticazione non provata da quella GET. Questa revisione locale non attribuisce al probe un'inferenza, un addebito o un risultato editoriale. Nessuna chiamata provider del revisore.

## Aggiornamento verificato · 11 dicembre 2026, 00:29 Europe/Rome

Ricontrollata la correzione del trasporto nativo, SHA-256 del runner `6791fbcc9ec9a1b6c4d14f1856902734f9c5abf129ab8b994f4f9323ad54302e`; **41/41 test locali superati**. La chiave Paperclip gestita e l'identificativo del run sono separati dalla credenziale provider. Il bearer nativo viene inviato soltanto a `127.0.0.1:3100`, sulle due forme GET con UUID già previste; un token mancante o con CR/LF impedisce la connessione. Non esiste fallback all'identità board implicita. I test verificano anche assenza della chiave provider nelle richieste native, assenza del bearer nativo e dell'header run nelle richieste OpenAI, rifiuto dei percorsi estranei e messaggi HTTP privi del corpo di errore. Nessun nuovo difetto bloccante trovato in questo delta.

L'autore riferisce un probe reale GET-only nel contesto agente: le GET anonime restituiscono 404/401; con credenziale Paperclip gestita e header run restituiscono 200/200 e 33 policy leggibili. È evidenza riferita dall'autore, non ripetuta da questo revisore. Nessuna chiamata a pagamento o modifica del Mac da parte del revisore. I limiti sulla prova completa del provider, sulla fatturazione e sulla copertura del contenuto restano invariati.

## Aggiornamento verificato · 11 dicembre 2026, 00:17 Europe/Rome

Riletta la revisione finale del runner, SHA-256 `fd2feff65d86ac9ee5c744d6975a61ddd139b61f553fdfd69d6bc8b8a122ac09`, e rieseguita la suite locale: **36/36 test superati**. La terza richiesta ora imposta `tool_choice: "none"` e chiede esplicitamente il rapporto sulle prove già raccolte. Il test esistente con tre risposte del provider verifica che l'ultimo payload vieti ulteriori tool; il limite dei tre POST resta invariato. Il percorso di importazione del broker è fissato al deposito `harness-v2` verificato (diretto o padre di `live-v1`), con presenza obbligatoria di `broker.py` e `control.py`; le posizioni STOP includono entrambi i livelli e le directory operative già previste. Non sono emersi nuovi impedimenti concreti al pilot circoscritto.

Verificata la forma delle chiamate contro la documentazione primaria OpenAI: scelta di una funzione obbligatoria, `tool_choice: "none"`, uso di `parallel_tool_calls: false` e inclusione di `reasoning.encrypted_content` con `store: false` sono forme documentate. Riferimenti: https://developers.openai.com/api/docs/guides/function-calling e https://developers.openai.com/api/reference/resources/responses/methods/create. I dati di cache write rimangono nella ricevuta grezza del provider; la riserva superiore applica 0,25 USD/milione all'intero input. Questa revisione non certifica la futura contabilizzazione nativa di ogni componente di cache né una fattura: resta da osservare l'uso reale. Nessuna chiamata a pagamento del revisore.

La sezione seguente conserva la verifica precedente e il difetto chiuso, con la sua SHA e il numero di test osservato allora.

**Osservazione:** 11 dicembre 2026, 00:14 Europe/Rome. **Revisore:** agente `content_audit`, distinto dall’autore `science_quality`. **Stato:** revisione del codice e test locali, nessuna chiamata a pagamento e nessuna modifica al Mac da parte del revisore.

## Esito

Il runner è idoneo a una prova limitata in sola lettura, entro il perimetro descritto e subordinatamente all’ammissione nativa già prevista. È stato individuato e corretto un difetto concreto nella ripresa dopo interruzione. Dopo la correzione sono stati rieseguiti **35 test locali: tutti superati**. Il test end-to-end con adapter, provider e broker reali resta una prova distinta da osservare durante il pilot.

**SHA-256 del runner ricontrollato:** `1b3ea303af91281b29abfc2a646665834d4abd41a20fd7990d22c0adc48081f0`.

## Difetto rilevato e correzione ricontrollata

La prima versione verificava soltanto l’esistenza di `*-usage.json` per considerare riconciliato un precedente `*-dispatch.json`. Ho riprodotto il problema creando una ricevuta con contenuto `{}`: `preflight()` la accettava. Una scrittura interrotta poteva quindi lasciare un file presente ma incompleto, rendendo inefficace la protezione dichiarata contro la ripresa dopo SIGKILL.

Ho segnalato il difetto all’autore senza modificare i suoi file. L’autore ha aggiunto lettura e validazione della ricevuta di uso e della risposta provider conservata: JSON valido, response ID, modello/tier e conteggi devono corrispondere. Sono stati aggiunti controlli per ricevute vuote, parziali o incoerenti. Ho riletto la modifica e rieseguito i 35 test. **Difetto chiuso sulla SHA indicata.**

## Controlli osservati nel codice

- Massimo tre POST, output massimo 2048 token per POST, payload JSON massimo 24.000 byte; nessun retry automatico.
- Host provider fisso, nessun redirect e nessun tool shell o hosted tool a pagamento.
- Catalogo dell’account interrogato per il modello esatto. Modello e tier della risposta vengono ricontrollati; uso assente o ambiguo non diventa costo zero.
- Intento di invio persistito prima del POST; risposta provider e uso conservati prima dell’interpretazione del compito.
- Lock esclusivo per questo spool e prevenzione del riuso di run/pilot ID. Un invio privo di ricevuta completa impedisce un nuovo pilot nello stesso spool.
- Controllo delle policy company/progetto/agente e del budget residuo prima di ogni POST. Il buffer storico di 1,133 USD è preservato nei due scope aggregati. Le sole ricevute pendenti non generano un blocco aggiuntivo estraneo alle policy native.
- Rapporto finale subordinato a una lettura effettiva non vuota con nome e SHA-256 citati. È un requisito di provenienza, non una certificazione che l’analisi del modello sia corretta.
- Eventi JSONL `turn.started`, `item.completed`, `turn.completed`; in caso di uso noto e compito fallito vengono conservati conteggi e codice di uscita non nullo. Con uso incerto non viene prodotto un falso totale finale a zero.

La verifica di `overview` non è una prenotazione atomica aggiuntiva. È correttamente documentata la necessità che l’avvio sia ammesso dal meccanismo nativo Paperclip. Non ho suggerito modifiche alle policy o una nuova contabilità parallela.

## Tariffe e limite economico

Il limite numerico è coerente con le tariffe fornite dal coordinatore: per turno `(50.000 × 0,25 + 2.048 × 0,50) / 1.000.000 = 0,013524 USD`; tre turni riservano **0,040572 USD**, inferiori al tetto di **0,05 USD**.

Le tariffe sono un input esplicito del coordinatore, che riferisce verifica ufficiale. Questa revisione non ha acquisito una seconda ricevuta indipendente della tariffa del provider e non la presenta come tale. La riserva è prudenziale, non una fattura; il costo nativo deve essere riconciliato con l’uso osservato.

## Integrazione reale: ciò che è confermato e ciò che resta da osservare

L’autore ha verificato sul Mac, prima del deposito, che il payload reale del run nativo contiene `issueId` al livello superiore e `contextSnapshot.projectId`, coerentemente con il matcher del runner. Ha inoltre istanziato il broker reale sull’archivio di 35 file: `read_text` restituisce `name`, `sha256`, `offset`, `totalCharacters` e `text`, come richiesto. Queste sono **verifiche riferite dall’autore**, non chiamate ripetute da questo revisore.

Il broker riferisce:

- `base_sha`: `68cc026c279836edf294874e0b808fac3251e0d2`;
- SHA-256 dell’archivio: `57809ca9f2e57a570ade09f8ad4ec7aa342d1b643dc8615cc37d446bcd46675c`;
- SHA-256 del file `index.html` letto: `4df337e8b4cf84cafc0327dd57ad555c91ed0fa3722c7a5d30bc6cfd83b1cdf5`;
- lunghezza del testo: 21.928 caratteri.

Il pilot va quindi interpretato come revisione di quello snapshot. **Non è una revisione automatica della nuova candidata di 39 file**, né del libro completo.

## Limiti produttivi da rendere espliciti

Con tre risposte del modello, un tool per risposta e la prima lettura obbligatoria di massimo 5000 caratteri, il pilot può svolgere al massimo due operazioni di lettura/verifica prima del rapporto finale. È adeguato a dimostrare il ciclo reale con un controllo circoscritto. Non può essere presentato come revisione completa di una pagina di 21.928 caratteri, dell’intero corpus o di tutti i collegamenti HTTPS.

Il compito `links` chiede il controllo locale di integrità, ma il runner non lo impone come condizione distinta del rapporto: un modello può terminare dopo una sola lettura. Il coordinatore deve giudicare la ricevuta degli strumenti e il rapporto prodotto prima di segnare l’incarico completato. Non è necessario aggiungere un gate generico; per assegnare obbligatoriamente quel controllo in futuro basterebbe una condizione specifica sulle ricevute del compito.

Il compito `six_examples` non dovrebbe essere usato per dichiarare tutti e sei gli esempi revisionati se le finestre effettivamente lette non li comprendono. La copertura va registrata per intervallo o sezione. La verifica indipendente dei sei esempi della nuova landing è già disponibile nell’audit contenuti e non va attribuita al pilot.

## Patch minima per l’etichetta di adattività

È pronta separatamente `work/content-audit-20261210/adattivita-etichetta-proposta.patch`, limitata al renderer `officina-di-fisica/static/js/percorso.js` sulla base `b9e34…`. Traduce il valore tecnico «risultati stabili» in **«Almeno tre risposte corrette senza aiuti nelle prove recenti»**, aggiunge una nota operativa sul perimetro e rende più chiaro il conteggio dei casi recenti.

La proposta conserva il valore interno, l’API, il calendario di richiamo, la persistenza e l’algoritmo delle competenze. Non risolve la granularità delle famiglie e non finge di farlo. È una correzione di comunicazione del risultato già osservato; l’applicazione è lasciata al coordinatore. Il controllo sintattico JavaScript è stato eseguito; la prova visiva resta da fare.
