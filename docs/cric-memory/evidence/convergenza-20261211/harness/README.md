# Pilot reale e limitato Ardesia–CRIC

Data: **11 dicembre 2026**, Europe/Rome. Stato: codice preparato e testato localmente con trasporto simulato; nessun avvio a pagamento effettuato dall'autore di questi file.

## Integrazione prevista

Copiare `live_runner.py` in `lancio-20261211/harness-v2/live-v1/`. Il runner importa `broker.py` e `control.py` dalla directory padre fissa `harness-v2`; è compatibile anche con il deposito diretto accanto a quei file. Non crea un nuovo sistema contabile: `live-spool/` conserva richieste e ricevute immutabili del provider per consentire la riconciliazione nel sistema nativo.

Il comando dell'adapter deve usare il Python già funzionante e questo file. Supporta `--version` e `--help`; gli altri argomenti CLI non vengono interpretati come istruzioni eseguibili. Il compito è esclusivamente quello selezionato nella configurazione fissa. Non legge il prompt stdin per ricostruire comandi o strumenti.

Il file `live-config.json` deve essere creato dall'integratore, con questi campi esatti:

```json
{
  "schema": "cric.readonly-pilot.v1",
  "pilot_id": "identificativo-unico-del-pilot",
  "company_id": "UUID-REALE",
  "project_id": "UUID-REALE",
  "agent_id": "UUID-DELLA-LUNA-SCELTA",
  "issue_id": "UUID-DELL-INCARICO-REALE",
  "task": "links",
  "archive": "/percorso/assoluto/dell/archivio.zip",
  "manifest": "/percorso/assoluto/del/manifest.json",
  "archive_sha256": "sha256-reale-di-64-caratteri",
  "manifest_sha256": "sha256-reale-di-64-caratteri",
  "expires_at": "2026-12-11T23:59:59+01:00"
}
```

La configurazione d'esempio non è eseguibile: UUID e hash devono provenire dalle risorse scelte. I compiti ammessi sono `links` e `six_examples`. Una lettura è intenzionalmente limitata: il rapporto deve dichiarare quando non ha esaminato tutta la pagina o tutti gli esempi.

Il runtime Paperclip deve fornire `PAPERCLIP_RUN_ID`, `PAPERCLIP_AGENT_ID` e `OPENAI_API_KEY` tramite il collegamento gestito. Il runner non cerca chiavi su disco e non le scrive nelle ricevute. Richiede che il run nativo risulti già `running`, associato esattamente ad agente, company, issue e progetto della configurazione.

## Limiti applicati

- Modello fisso `gpt-6-luna`, da trovare realmente nel catalogo dell'account; anche il modello restituito deve coincidere.
- Tier richiesto e restituito `default`; ragionamento `medium`; nessuno strumento ospitato a pagamento.
- Massimo **3 POST**, **2048 token di output per POST** e **24.000 byte di richiesta JSON serializzata**. Il contesto comprende risultati degli strumenti e cronologia; se non entra, si ferma.
- Riserva prudenziale di 50.000 token di input per richiesta, comprendente il payload limitato e margine per la rappresentazione degli strumenti. Con il massimo prezzo di input/cache-write fornito dall'integratore (0,25 USD/milione) e output (0,50 USD/milione), la riserva è **0,040572 USD**, inferiore al tetto del pilot di **0,05 USD**. Non è una promessa di fattura esatta; il consumo restituito viene conservato per la tariffazione nativa.
- Rilegge le policy native prima di ogni POST: company, progetto e agente devono avere stato `ok`, hard stop attivo e policy `block`. I due scope aggregati devono conservare almeno **1,133 USD + 0,05 USD** di margine. Le sole ricevute pendenti non generano più il falso blocco generale.
- Il controllo `overview` è una verifica aggiornata, **non una prenotazione atomica aggiuntiva**. L'ammissione del run deve essere effettuata da Paperclip all'avvio. Il pilot non modifica il codice o le policy native.
- Un lock esclusivo limita questo runner a un pilot simultaneo. Run ID e pilot ID non possono essere riutilizzati automaticamente.
- L'host provider è fisso `api.openai.com`; nessuna lettura di proxy dall'ambiente, nessun redirect e nessun retry automatico.
- Dopo un esito ambiguo, `UNKNOWN.json` conserva il limite riservato e blocca altri pilot. Un processo ucciso dopo la registrazione dell'invio viene rilevato anche se non ha avuto il tempo di scrivere `UNKNOWN.json`.

## Prova di esecuzione e ricevute

Ogni richiesta ha un record preparato e un record di invio, sincronizzati su disco prima del POST. La risposta completa, il request ID di trasporto, il response ID del provider e l'uso dei token vengono salvati prima dell'interpretazione.

Il rapporto richiede almeno una vera chiamata `read_text`, contenuto non vuoto e citazione nel risultato del nome e hash del file letto. Questo prova che lo strumento è passato nel ciclo; la pertinenza dell'analisi resta da giudicare indipendentemente. Il risultato è sempre `MODEL_REPORT_READY_REVIEW_REQUIRED`, mai approvazione umana o scientifica del corpus.

I contatori sono emessi come eventi JSONL compatibili con il parser Codex dell'adapter (`turn.started`, `item.completed`, `turn.completed`). Per una risposta di uso noto ma compito fallito, viene comunque emesso il contatore, mantenendo codice di uscita non nullo e `failure.json`. Se l'uso è incerto, non viene emesso un falso conteggio finale a zero: la ricevuta conserva l'incertezza e richiede riconciliazione.

## Verifica locale

```bash
python3 -m unittest -v test_live_runner.py
```

I test usano provider e API nativa simulati, senza traffico verso il provider. Coprono percorso positivo con lettura reale nel broker simulato, output/consumo, identità, scope, scadenza, budget, buffer, lock, replay, errori incerti, interruzione, divieto di shell, bound di lettura, tre POST e limite JSON. Il test di redirect controlla una singola chiamata al trasporto simulato e nessun seguito dell'URL.

**Prima dell'avvio reale:** rivedere il codice, conservare gli artefatti scelti come snapshot immutabili, compilare la configurazione, verificare la versione dell'adapter e avviare soltanto il run previsto. La verifica end-to-end con Paperclip, il provider e il broker reali deve essere registrata separatamente dai test locali.
