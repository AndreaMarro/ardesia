# Riprodurre l’audit strutturale

Registrazione: 2026-12-11T00:23:07+01:00. Il rapporto storico conserva la versione letta. `audit_inventory.py` richiede esplicitamente una directory con `C1.json`–`C6.json` e `assessment.py` estratti dalla SHA prodotto `b9e34a00a3c29579478288dffd38ece37608d207`. I primi sei provengono da `officina-di-fisica/content/`; l’ultimo da `officina-di-fisica/server/domain/assessment.py`.

Prima di eseguire il modulo, lo script verifica tutte le impronte contro `audit-evidence.json`. Un input diverso è rifiutato. Il comando è:

```bash
python3 audit_inventory.py --source-dir /percorso/sorgenti-fissati --output /percorso/nuovo-rapporto.json
```

Il nuovo output deve avere un percorso diverso dal rapporto storico. Il controllo conta struttura e riproduce un caso avversario: non certifica la scienza di tutti i quesiti. Le copie integrali dei sorgenti non sono duplicate in questo dossier; versione e percorsi rendono il recupero ripetibile dal repository.
