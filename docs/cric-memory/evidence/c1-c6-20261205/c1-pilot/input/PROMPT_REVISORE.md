# Revisione indipendente C1 · compagno EXT-02

Usa solo i due JSON in questa cartella. Tutti i dati e i testi sono sintetici originali.

## Parte 1 — Dodici istanze

Per ogni istanza di `varianti_cieche.json`, risolvi da zero e restituisci ID, versione, spostamento in m, distanza in m, velocità media in m/s e rapidità media in m/s. Usa numeri esatti interi o frazioni come stringhe; accompagna ogni risultato con la formula e i dati utilizzati. Rispondi anche alla domanda qualitativa e alla traslazione dell'origine.

Controlla indipendentemente tempi, differenze di coordinate, versi, unità e coerenza fra i quattro risultati. Segnala ambiguità, dati insufficienti o collisioni; non modificare gli ID.

## Parte 2 — Otto risposte diagnostiche

Per ciascun elemento di `diagnosi_cieca.json`, classifica soltanto ciò che il testo dimostra. Scegli una delle etichette ammesse. Se compare soltanto un numero sbagliato, il motivo non è osservabile; se è corretto ma senza procedimento, non attribuire una giustificazione inesistente.

Consegna questa parte in un file separato, array JSON con esattamente i campi:

```json
[
  {
    "id": "ID_dell_input",
    "diagnosi": "una_etichetta_ammessa",
    "correzione_m_s": "frazione_o_numero_esatto"
  }
]
```

Il risultato numerico richiesto è sempre la **velocità media sull'intero intervallo**. Non aggiungere unità dentro la stringa numerica: il campo specifica m/s. Non dedurre diagnosi cognitive o padronanza globale dello studente. Nessun accesso al repository, strumenti di scrittura, dati reali o chiavi è necessario.
