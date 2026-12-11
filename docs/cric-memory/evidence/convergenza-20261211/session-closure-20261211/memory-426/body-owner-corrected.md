## Problema e risultato

Le sei spiegazioni aggiornate nei sorgenti non coincidevano con quelle pubblicate nell'archivio, mentre il ritorno dalla prova C2 riapriva il libro dalla copertina. Questa PR aggiorna la memoria canonica con le tre verifiche richieste e con il rilascio effettivo della #425.

La lettura nativa delle 08:49 trova sei v1, 991 heads/versioni e 13 fascicoli invariati. Il caso C2 Q044 → Q041 prova scelta, persistenza e un cambiamento di ragionamento in browser isolati. NotebookLM C2 ha una risposta reale a una domanda nuova e una citazione pertinente aperta nel profilo autorizzato Andrea.

La #425 è integrata e pubblicata: 10 check premerge, 2 workflow postmerge, 27 file pubblici conformi, 8 esclusioni 404 e 2 percorsi WebKit/Chromium a 390 × 844 px riusciti. Il libro conserva pagina 73 dopo il collegamento di ritorno e Indietro.

## Perimetro

- Aggiornati i due nodi esistenti, checkpoint, ingressi, RUNLOG e NEXT; 251 nodi e 926 relazioni, nessuna seconda autorità.
- Conservati ricevute native, manifest, originali dei tentativi di test interrotti e relative correzioni.
- Review documentale M1–M4 chiusa; date di sintesi e acquisizione separate.
- Vista autenticata di uno studente ancora non eseguita. Il percorso PDF preparato evita scritture nello storico; non equivale a login effettuato.
- Nessuna adozione delle sei v2, modifica al database, importazione Notebook, nuova condivisione o accettazione editoriale.
- La #424 resta una bozza distinta che corregge due frasi.

## Verifica

`validate`, `build`, `check --generated`, controllo locale dei link, 33 test memoria e `git diff --check`: PASS. Link: 1.362 destinazioni, 936 verificate localmente, zero errori noti e 426 non verificate; zero richieste HTTP del crawler. Le nuove destinazioni GitHub/Space e il sito sono state lette separatamente tramite i percorsi autorizzati.

Prove: `docs/cric-memory/evidence/convergenza-20261211/percorsi-20261211-0847/` e `release-425/`. Le prove applicative hanno il proprio ambiente e la propria SHA; non sono attribuite ai test della memoria.

<!-- ardesia-pr
{
  "version": 1,
  "owner": "AndreaMarro",
  "acceptance": "Memoria datata e coerente su contenuti serviti, recupero C2, primo pilot Notebook e #425 pubblicata, con limiti di accesso studente e adozione editoriale espliciti; cronologia e prove originali conservate.",
  "verification": [
    {"command": "python3 bin/cric_memory.py validate && python3 bin/cric_memory.py build && python3 bin/cric_memory.py check --generated", "evidence": "docs/cric-memory/evidence/convergenza-20261211/percorsi-20261211-0847/memory-validation-final.json"},
    {"command": "python3 bin/cric_memory_links.py", "evidence": "docs/cric-memory/evidence/convergenza-20261211/percorsi-20261211-0847/memory-final-check-4.txt"},
    {"command": "python3 -m unittest discover -s tests -p test_cric_memory*.py", "evidence": "docs/cric-memory/evidence/convergenza-20261211/percorsi-20261211-0847/memory-final-check-5.txt"}
  ],
  "depends_on": [],
  "risk": "Documentazione e prove; nessun runtime, permesso, database o criterio scientifico modificato. Login studente e adozione v2 restano non attestati."
}
-->
