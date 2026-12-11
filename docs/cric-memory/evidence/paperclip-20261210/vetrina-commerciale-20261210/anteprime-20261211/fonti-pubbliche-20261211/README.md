# Fonti pubbliche: alternative di consultazione per le pagine 72–74

Registrazione 2026-12-11T05:50:35.448777+01:00; produttore presidio AND-279; destinatario e unico integratore/deployer root. Base #419 merge `dd440e0016c9de87be4947444d513a4e856f6558`; osservazione HTTP sulla pagina pubblica `/materiali/`, SHA256 `f512dfe2af80246709a44c2efa7c301a8ffed90b9c2a1bcad1dfeb9712ba0538`, identica alla candidata #419. Il PDF conserva l'edizione originale e i suoi rimandi. Root sta gestendo il rilascio #419; non viene effettuata alcuna promozione da questo incarico.

## Difetto osservato e modifica

I tre riferimenti BCcampus restituiscono HTTP 403 e una pagina di verifica automatica sia da curl con TLS verificato sia da Chromium isolato a 390 px. Si tratta di una osservazione iniziale, non prova che BCcampus sia indisponibile a tutti i lettori. Non si tenta di eludere il controllo. Primo tentativo urllib interrotto per CA locale mancante; ripetuto con curl che verifica TLS. L'accesso al browser personale NotebookLM non è disponibile in questa sessione; nessuna prova di permessi o risposte viene dichiarata.

Conservati i tre riferimenti originali del libro. Aggiunto un collegamento alternativo esplicito, in inglese, per ogni argomento, senza sostituire la fonte dell'edizione citata:

| Pagina CRIC | Alternativa consultata | Pertinenza |
| --- | --- | --- |
| 72 | [OpenStax College Physics 2e, §11.4](https://openstax.org/books/college-physics-2e/pages/11-4-variation-of-pressure-with-depth-in-a-fluid) | Dipendenza idrostatica dalla profondità, eq. 11.17 |
| 73 | [§11.6](https://openstax.org/books/college-physics-2e/pages/11-6-gauge-pressure-absolute-pressure-and-pressure-measurement) | Pressione relativa e assoluta, manometro |
| 74 | [§11.5](https://openstax.org/books/college-physics-2e/pages/11-5-pascals-principle) | Incremento di pressione, rapporto forza/area nel modello ideale |

Edizione: Paul Peter Urone e Roger Hinrichs, OpenStax, 13 luglio 2022; consultazione 11 dicembre 2026. Si aggiungono soltanto link esterni, nessun testo, immagine o allegato del manuale, nessun import in NotebookLM. Consultazione gratuita non equivale a diritto di importazione o redistribuzione commerciale; le condizioni correnti OpenStax indicano restrizioni NC-SA e sull'ingestione in AI. Le alternative non sono citazioni originali del PDF.

## Verifica

`python3 build.py NEW_OUTPUT`: ricostruzione dalla ricetta #419, 27 file, unico delta `materiali/index.html`; gli altri 26 hash, PDF, diario, home e perimetro di esclusione invariati. Nessun nuovo asset. `PLAYWRIGHT_MODULE=/path/to/playwright node audit.cjs NEW_OUTPUT report.json`: 17 controlli/registrazioni, tra cui tre osservazioni 403 (non PASS di accesso), tre alternative 200 con titolo di sezione, conservazione originali, tastiera e assenza di overflow a 1440/390/320 px, reduced motion e disponibilità senza JavaScript. Orari originali UTC nel JSON; inizio 2026-12-11T04:49:03.567Z, fine 2026-12-11T04:49:09.571Z (CET = UTC+1). Nessuna validazione visiva su device fisico o utente reale; non prova disponibilità futura delle fonti. Nessun invio, costo API o cambio permessi.

Manifest SHA256 `1aefc0ff4c89bc2a9ac133934ded15a212ad9ccddfe1281579f2f7cec8745c58`; rapporto `647810bff1d82e22d90bab6fca2053d1afdd072b3461547e7b2b36dc38a980ed`. Stato: implementato e verificato localmente, non integrato né pubblicato; CI/review e rilascio restano di root. Non modificare la memoria canonica in concorrenza. Nessun notebook o addendum duplicato.
