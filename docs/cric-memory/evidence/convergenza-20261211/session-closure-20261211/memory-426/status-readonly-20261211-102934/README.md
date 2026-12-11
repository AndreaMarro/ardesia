# PR #426 — verifica nativa delle 10:29 CET

**La CI corrente risulta chiusa con successo; non emerge un ulteriore intervento necessario.**

La lettura indipendente pre-merge è avvenuta fra **10:29:34.531192 e 10:29:37.076788 CET dell’11 dicembre 2026**. Head atteso e osservato: `0763b961211861e5a3e3a8019f5d722a9a34e3b1`. In quella finestra la PR era **OPEN**, non draft, **MERGEABLE**, con `mergeStateStatus=CLEAN`.

- CI `48745517018`, tentativo **2**: **SUCCESS**. Web `149850939970`: **SUCCESS**, completato alle **09:42:42 CET**. Tutti e sette i job del run risultano SUCCESS.
- Nuovo PR contract `48746383476`, job `149850933808`: **SUCCESS**, completato alle **09:36:57 CET**.
- Il vecchio contract `48745517029 / 149848022043`, FAIL alle **09:31:12 CET**, resta nel rollup grezzo come esecuzione storica distinta. Il successivo check omonimo è SUCCESS.
- Considerando l’ultima esecuzione per nome: **10 SUCCESS**, **CodeRabbit SKIPPED**, nessun FAILURE corrente.

## Separazione temporale

Root ha comunicato un merge ordinario con `--match-head-commit`, senza bypass, alle **10:29:38 CET**, commit `69d5089faa2e7e99f036762aa01fe871623e1bf5`. Questo evento è riportato come comunicazione root, non come verifica indipendente dell’agente.

Il controllo `gh pr checks 426 --required` era già partito prima di ricevere tale messaggio ed è stato letto fra **10:29:58.694830 e 10:30:00.008441 CET**: **7 required SUCCESS**, exit **0**. È una lettura successiva al merge comunicato; non viene retrodatata né presentata come prova usata prima del merge.

Nessun rerun, edit, merge o nuova suite è stato eseguito dall’agente. Root segue separatamente CI post-merge e Pages.

`receipt.json` conserva conclusioni, finestre temporali e hash. Le risposte native e i comandi sono nei file `pr426-native.json`, `run*-summary.json`, `run*-jobs*.json`, `acquisition.json` e `required-checks*`.
