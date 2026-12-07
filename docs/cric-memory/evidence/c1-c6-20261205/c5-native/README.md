# C5: prima prova del renderer e dei diritti, slot delle 08:30 del 6 dicembre

**Contesto osservato.** Main `4f1493c8a28daa1ef601902c853c84482073ad61`, Piano unico V4, #386 ancora in bozza; sorgente prodotto `77ce411db3b95afd45cb2a3ebe51588cbdded07c`. Ruolo: collaudo Dot, studenti sintetici e SQLite temporanea, HTTP loopback; nessun invio, rilascio o modifica del prodotto. Il pilota si applica al renderer vigente senza alterarne contenuti o schema.

- **C5 nativo in distribuzione:** i PDF esistenti di dispensa ed esercizi restituiscono i byte attesi con digest e intestazioni controllati. Anonimo, studente senza diritti e con solo C4: 403 sulla dispensa. C6: 200 perché include C1–C5 per contratto, non è un bypass. Con grant C5: 200 sui due fascicoli. La suite di distribuzione ha verificato byte e stamp dei 13 slot e revoca su C6 (2 test mirati superati).
- **C5 editoriale e nuovo innesto:** l'attuale dispensa nativa ha 24 pagine A4, tag PDF presenti, nessun link esterno rilevato da `pdfinfo -url`. Il campione tecnico separato di due pagine A4 ha tre URL, ma il ritorno solo alla home e nessun tag PDF. Il [pilota](pilot.py) completa un primo innesto minimo come HTML nativo: subito sotto C5-L10 aggiunge due ancore assolute per lezione e LAB-C5, senza cambiare il resto del documento. L'HTML si genera e l'esistenza degli ID è verificata nel catalogo; navigazione browser di questi link non rieseguita. La compilazione Chrome nativa della variante e il controllo del layout nuovo restano bloccati: Chrome locale termina con SIGABRT; il clone non dispone di brotli per l'adapter hosted. Nessun PDF nuovo consegnato, nessuna prova con screen reader. Non spostare i file del pilot in `materials/`: prima includere i dati del blocco/revisione di rendering nello stamp e verificare che un cambio invalidi la cache senza falsare la release.
- **Recupero e varianti:** quattro test server su diario, trasferimento, versioni e collezione di recupero distribuita passano; non provano l'integrazione dei piloti parametrizzati C1/C2. La diagnosi doppia C2-Q044 e il riaggancio a una variante della stessa abilità restano da riprovare nel lettore con risposte sintetiche che esplicitino il ragionamento.
- **Corpus:** passano cinque test mirati su coesistenza dei lotti in un unico database temporaneo e rappresentazione esplicita del backlog. Sono condizioni di conservazione, non riconciliazione dei conteggi a runtime né chiusura del run rosso 47434119259: distinguere ancora guardie/versioni del driver e difetti di contenuto.
- **C6:** il test di workflow su tutte e tre le prove verifica 31 quesiti, 21 scelte da cinque opzioni, 10 completamenti, 50 minuti di default, nessuna anticipazione delle soluzioni nella sessione a tempo, esito di prova 1 corretta / 1 errata / 29 omesse = 0,9. La politica locale consente separatamente 65 e 75 minuti. Formato standard concorde con la [guida Sapienza §7](https://www.uniroma1.it/it/pagina/semestre-aperto-2026-2027-guida-alla-frequenza-dei-corsi); [CISIA](https://www.semestreaperto-medodovet.it/) ha pratica gratuita a tempo, risorse complete via registrazione. Non provato il feedback con account CISIA. Nessuna deduzione su apprendimento o prova inedita: il PDF riusa tutti i 93 quesiti della modalità a tempo.

## Riproduzione

Dalla radice della directory prodotto sullo SHA sopra, passare il percorso assoluto al pilota e una cartella temporanea destinazione. Esecuzione nativa facoltativa con `--print-native` e Chrome adatto.
```bash
PYTHONPATH="$PWD" ASTRA_HOSTED=0 python3 /percorso/pilot.py /tmp/cric-c5-prova
ASTRA_HOSTED=0 python3 -m unittest \
  tests.test_hosted_pdf_delivery.HostedPdfDelivery.test_all_thirteen_packaged_books_return_release_bytes \
  tests.test_hosted_pdf_delivery.HostedPdfDelivery.test_signed_matching_handout_overrides_hosted_and_warm_pdf_without_writing \
  tests.test_workflows.Workflows.test_exam_format_grading_edits_expiry_and_no_early_solution \
  tests.test_error_diary \
  tests.test_workflows.Workflows.test_error_diary_across_courses_and_editions \
  tests.test_workflows.Workflows.test_recovery_collection_protects_exam_and_preserves_independent_evidence
```

**Prossimo passo (Dot):** produrre l'output nativo C5 in ambiente Chromium compatibile, controllare ancore, digest, validità dello stamp, lettura/tag e resa a 320/390 px e in stampa. Confrontare poi il campione con C2 prima di proporre l'estensione. Revisione estetico-didattica Andrea dopo un artefatto apribile.

## Seguito dello slot 11:00 — candidato nativo prodotto

Stessi SHA, account e storage sintetici. Il Chrome distribuito da sistema non parte (127: eseguibile mancante); il Chrome locale separato resta SIGABRT. Installate in una directory temporanea le dipendenze Brotli 1.2.1 e websocket-client 1.9.0. Usato l'adapter hosted del prodotto con Chromium 153.0.0, checksum del pacchetto controllato dal codice. Primo tentativo CDN-Lambda in cloud locale: 13 pagine, tag presenti, nessun testo estraibile/font o ancore URI. Il PNG mostrava geometria ma niente testo: la configurazione Fonts Lambda puntava a directory non presenti in questo ambiente. È un esito negativo del collaudo, non un file distribuibile e non una diagnosi di produzione.

Con configurazione Fontconfig **limitata alla fixture**, directory dei font effettivamente installati + DejaVu, è riuscito il ciclo nativo `printing.generate` con impaginazione, segnalibri e stamp. 24 pagine A4, tag e testo estraibile, ancore URI di C5-L10 e LAB-C5 a p. 21, pagina ispezionata visivamente in PNG. SHA-256 del campione: `13cf43c03da0135fff20611eb02fded203a1e0daa79921274a6a55f68dd1150c`. Potrà cambiare a nuova generazione coi metadati temporali. Il PDF è conservato come candidato locale e non ridistribuito. Non è il nuovo stile editoriale completo né è stato provato con screen reader. I tag da soli non lo certificano.

Con fingerprint del blocco ottico e CSS applicato soltanto a C5/dispensa, lo stamp cambia `1e46595674a885e9c20ea5c1` → `f7c1b128f9cb7bd4a0c036ed`; restano invariati 12 fascicoli. Il vecchio file non può passare (409 per C6 autorizzato nel test), quello appena renderizzato ha 200 con byte/digest identici dall'handler reale e dal codec hosted in SQLite temporanea; l'anonimo resta 403. Chromium 153.0.8010.0, studente fittizio C5 e origine loopback equivalente: entrambi i fragment del PDF aprono il titolo corretto del lettore a 320/390 px, nessun overflow orizzontale nella finestra. Non sono stati verificati il flusso di autenticazione in produzione né la lettura del PDF nel viewer mobile.

Riproduzione dalla radice prodotto, con Chrome adapter installabile:
```bash
PYTHONPATH="$PWD:/percorso/dipendenze" ASTRA_HOSTED=0 python3 /percorso/render_adapter.py /tmp/cric-c5-candidato
ASTRA_CHROME=/tmp/officina-chromium-153.0.0/chromium node /percorso/check_links.cjs
```
Destinazione successiva: confrontare C5 nativo e doppia pagina editoriale con un equivalente C2 prima di standardizzare. Conservare il test negativo “tag senza contenuto” e provare PDF mobile, ordine di lettura e reale ambiente hosted. No release, no modifiche al prodotto e nessuna nuova assegnazione.

## Ritorno al contenuto dopo login, prova separata

Finestra del 6 dicembre, prima delle 15:00 Europe/Rome. Baseline F5: ospite da C5-L10 verso login, poi Studio generico (destinazione persa). Dot ha provato [patch JS circoscritta](cold-entry.patch) su server locale e Chromium 153.0.8010.0; usa la route di login già presente con sola allowlist C5-L10/LAB-C5. Nessun cambio a diritti o server. [Test](cold-check.cjs) e [ricevuta](cold-check.json): 1 controllo nativo, 4 combinazioni C5/C6 per i due rimandi (anche ricarica/cronologia), 2 C4 negati correttamente. La sostituzione iniziale dell'intero JS composto rompeva i percorsi relativi; la prova riportata riscrive il singolo blocco effettivamente servito. Prossimo: portare il solo hunk su candidata concordata, riprovare opportunità di uscita e revoca e fare una verifica assistiva; nessuna replica in staging o produzione.

Riproduzione cold-entry: usare una copia pulita del prodotto a 77ce411d come cartella corrente e `ASTRA_CHROME=/percorso/a/chromium node /percorso/a/cold-check.cjs` con Playwright. [Blocco JS revisionato](cold-entry-block.txt); non sostituire l'intero script servito.

## Matrice diritti e revoca: 13 fascicoli

6 dicembre, finestra 18:00 Europe/Rome. Dot, handler HTTP composto a `77ce411d` su loopback con account sintetici, SQLite isolato e codec blob nativo; C5 candidato di stampa e stamp già verificati. [Script](verify_access_matrix.py) · [riscontro JSON](access-matrix-1800.json). Otto ruoli (ospite, account senza acquisti, sei accessi singoli; C6 include per riferimento C1–C5), tre condizioni (baseline, cambio stamp senza file, file corrispondente) × 13 slot: 312 risposte. Su baseline e candidato 23 download corretti e 81 negazioni in ciascuna matrice; senza nuovo blob, solo due 200 passano a 409 (C5 e C6 sulla dispensa C5), e i 12 slot non modificati conservano l'hash. Ogni 200 ha i byte attesi, `Cache-Control: no-store` e nome corretto. Ogni caduta di diritto nega nuovi download dell'interessato senza restituire un PDF.

Altre 52 risposte dopo cambiamenti di accesso nella stessa sessione: revoca C5 (tutti negati, account C6 indipendente ancora autorizzato), revoca C6 con C5 diretto (solo 2 slot concessi), revoca dell'ultimo C5 (tutti negati); tabella blob invariata durante la revoca. **364 risposte HTTP verificate.** Non è una revoca di un file già salvato, né una verifica con CDN, sessioni su istanze diverse, auth reale, pagamenti, workflow di rimborso o produzione. I grant sono predisposti/rimossi nel database sintetico, non con un'operazione amministrativa. Il risultato copre i fascicoli candidati qui, non approva la pubblicazione, il brand o l'accessibilità.

Ripeti dal checkout F5: `PYTHONPATH="$PWD" python3 /percorso/verify_access_matrix.py /percorso/C5-dispensa.pdf /tmp/access.json`. Usa il PDF e lo stamp ottenuti con il renderer di prova di questa sezione (non una risorsa del repository modificata). Prossimo: riscontro nell'ambiente ospitato autorizzato con un account sintetico e revoca su una seconda istanza, senza toccare acquisti veri; revisione assistiva/editoriale separata.
