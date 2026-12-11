# Conservazione esatta delle patch storiche

Le due patch `harness-cache-write.patch` e `scheduler-assignment-only.patch` sono conservate nei rispettivi file `.patch.json`. Il campo `content` contiene il testo UTF-8 originale, senza normalizzazione: dopo `json.loads`, `content.encode("utf-8")` ricostruisce esattamente i byte. Nome e SHA-256 originari sono nel contenitore e nella ricevuta di serializzazione. La ricostruzione è stata verificata byte per byte contro gli originali, che restano nell’area di lavoro sorgente.

Questa forma evita che gli spazi delle righe vuote di contesto dei diff unificati siano interpretati come errori di whitespace del repository. Non modifica patch, esiti o pin storici e non introduce eccezioni ai gate. I riferimenti storici ai nomi `.patch` indicano gli originali: prima di un’eventuale riproduzione, materializzare i byte decodificati con quei nomi in una directory temporanea, senza applicarli al sistema installato.

Il codice storico in `scheduler-candidate/native_catalog_control.py` e i nomi in `file-pins.json` sono conservati come prove dell’epoca. I loro riferimenti ai file `.patch` indicano i nomi da ricostruire nella directory temporanea, non file grezzi presenti in questo export del repository. Il dossier non è una nuova installazione né un pacchetto da eseguire direttamente.
