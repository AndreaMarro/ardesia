# Quaderni: sorgente, statici e passaggio di edizione

Data di osservazione: 11 dicembre 2026, Europe/Rome. Autore: Astra / content_audit.

Questa è una lettura della procedura esistente sul commit `3e80a78b2b4a78f9fe7c90a3b0a737d4d17a5bb8`, con runtime `37f764f190399e4e1ce814528a948b1d164cad3d9f378d5850363a5c736e2aad`. Non è una ricevuta di deployment. Il job di completamento del corpus è ancora in corso al momento della stesura. Prima della distribuzione deve essere fissata la SHA finale integrata e verificata.

## Destinazione verificata

La lettura nativa Vercel identifica `quaderni-ardesia-cric`, progetto `prj_v5IpwtGmelu98vQVQzInfnbvQ0YJ`, team `team_23uD0RgdInaTaOPEL0EGltup`. Il deployment di produzione letto è `dpl_DtZ6M3BUcRkKAPDqNbAhdvJr7txW`: READY, origine `cli`, regione `dub1`, metadato `githubCommitSha=b9e34a00a3c29579478288dffd38ece37608d207`.

La risposta sintetica `get_project` non espone un collegamento Git né `rootDirectory`; non dimostra un automatismo di distribuzione. L'ultima preview del progetto è un deployment diverso dalla produzione sopra indicata. La procedura deve usare esplicitamente il progetto Quaderni, senza riprendere il nome storico `officina-di-fisica` presente nel vecchio manuale operativo.

## Produttori e confini del pacchetto

| File originale | Funzione verificata |
| --- | --- |
| `vercel.json` | Esegue `python3 tools/pubblica_statici.py`, consegna `public/`, configura la funzione `api/index.py`, `dub1` e durata massima 180 secondi. |
| `tools/pubblica_statici.py` | Prima rimuove da `public/` eventuali copie di `figures` e `manuale`, anche alias di maiuscole e punti/spazi finali. Copia gli statici escludendo questi alberi e aggiunge soltanto i tre file pubblici del manuale. Le sorgenti protette non vengono cancellate. |
| `server/manual_assets.py` | I file pubblici sono `copertina.webp`, `indice.json`, `lettura.css`. Capitoli e tavole richiedono i diritti del corso; il PDF completo richiede tutti e sei i corsi. La risposta usa `Cache-Control: no-store`. |
| `api/index.py` | Attiva il runtime ospitato e HTTPS; riusa l'handler dell'applicazione. Imposta Fontconfig e la directory temporanea del browser fissato. |
| `.vercelignore` | Esclude archivi editoriali, prove, dati temporanei e configurazioni private dall'upload. `/editorial/` è distinto da `server/editorial/`, necessario al runtime. |
| `tools/package_release.py` | Produce una installazione **offline** riproducibile dal tree Git. Non include `api/`, `vercel.json`, `.vercelignore` o `requirements.txt`: il suo ZIP non è il pacchetto sorgente Vercel. |

Il bundle della funzione include `static/**` e `materials/**`, quindi conserva i PDF e le tavole che il server deve autorizzare. Le esclusioni del bundle eliminano `editorial/**`, `docs/**`, test, `public/**`, archivi di distribuzione, `tools/corpus_engineering/**`, dipendenze Node, dati temporanei, Git e file d'ambiente. `includeFiles` non viene trattato come un elenco esclusivo di file ammessi: il test originale verifica espressamente le esclusioni.

Le rotte `/api`, `/asset`, `/download`, `/figures` e `/manuale` vengono inoltrate alla funzione prima della risoluzione del filesystem. Il nuovo ordine e la pulizia degli statici lavorano insieme. La prova ospitata dovrà verificare gli asset realmente consegnati dal deployment; la sola configurazione sorgente non è una prova della build Vercel.

## Preparazione del sorgente dalla SHA verificata

Usare una cartella isolata, nuova e vuota. Eseguire da un checkout che contenga la SHA finale; le variabili seguenti sono specifiche di questa operazione. Il comando elenca soltanto percorsi esistenti nel tree letto. Eventuali differenze di tree vanno confrontate prima di usarlo su una SHA successiva.

```sh
CRIC_RELEASE_SHA='<SHA completa della candidata integrata verificata>'
CRIC_VERCEL_STAGE='<cartella isolata nuova>'
mkdir "$CRIC_VERCEL_STAGE"
git archive --format=tar "$CRIC_RELEASE_SHA:officina-di-fisica" \
  api server multidiscipline content contracts policies migrations static materials \
  tools/pubblica_statici.py tools/inventario.py \
  vercel.json .vercelignore requirements.txt .python-version app.py \
  package.json package-lock.json | tar -xf - -C "$CRIC_VERCEL_STAGE"
```

Prima dell'upload, registrare SHA del commit, tree dell'applicazione, lista dei file estratti e relativo SHA-256. Verificare che ogni file estratto coincida con il blob Git selezionato. Il generatore statico originale va eseguito su questa sorgente; conservare separatamente il manifest dell'output, con soli tre file in `public/manuale/` e nessuna copia delle figure protette. Non trasferire la cartella dati o il checkout completo degli archivi editoriali. L'eventuale directory `extensions/` non esiste nel tree osservato e non viene inventata nella selezione.

Per un deployment preparato da root dopo i gate, usando la sessione CLI già autorizzata e senza esporre token:

```sh
cd "$CRIC_VERCEL_STAGE"
vercel --version
VERCEL_ORG_ID=team_23uD0RgdInaTaOPEL0EGltup \
VERCEL_PROJECT_ID=prj_v5IpwtGmelu98vQVQzInfnbvQ0YJ \
vercel deploy --prod --skip-domain \
  --env "OFFICINA_COMMIT=$CRIC_RELEASE_SHA" \
  --meta "githubCommitSha=$CRIC_RELEASE_SHA"
```

`--skip-domain` prepara il deployment nell'ambiente di produzione senza spostare automaticamente i domini. Verificare il deployment esatto prima dell'eventuale `vercel promote <deployment-id-o-url-verificato>`. Il metadato e `/api/health` dichiarano la versione configurata; per attestare i byte servono anche manifest e confronto degli asset. I comandi qui sono documentati, non eseguiti.

Fonti CLI verificate l'11 dicembre: [deploy](https://vercel.com/docs/cli/deploy), [promote](https://vercel.com/docs/cli/promote), [identificatori del progetto](https://vercel.com/docs/monorepos/monorepo-faq), [procedura CLI](https://vercel.com/docs/cli/deploying-from-cli).

## Sei spiegazioni e archivio persistente

I sei record candidati `C1-Q009`, `C2-Q051`, `C3-Q051`, `C4-Q051`, `C5-Q051`, `C6-Q053` hanno tutti `version: 2`. `store.initialize()` conserva le heads esistenti. Esegue soltanto la migrazione predefinita dalla prima edizione intatta alla seconda; non sostituisce una seconda edizione già presente con altri byte della stessa versione. Un deployment riuscito del codice non dimostra quindi che uno studente legga le sei spiegazioni nuove nel database già in uso.

La procedura esistente offre questi passi, da svolgere sul database della destinazione effettiva dopo averne letto lo stato:

1. Conservare un backup privato dell'archivio e identificare le heads/versioni/bozze dei soli sei record. Non registrare dati personali nel dossier pubblico.
2. Dal checkout precedentemente pubblicato, `tools/conserva_fascicoli.py` salva nel database i PDF corrispondenti agli stamp precedenti, se non sono già durevoli. Il controllo originale rifiuta un PDF di un'altra edizione.
3. `tools/prepara_archivio_cloud.py --provision` usa il backend configurato: Neon se sono presenti le variabili `CRIC_NEON_*`, altrimenti Turso. Rileva la firma del seed, applica l'inizializzazione canonica e conserva i dati esistenti. Non è un comando di sostituzione indiscriminata dei sei item.
4. Se le spiegazioni correnti differiscono ancora dalla candidata, usare il contratto editoriale `astra/1` e l'API di importazione con `baseVersion` uguale alla versione effettivamente letta. `editor.imported(..., commit=False)` effettua il controllo senza salvare. Il salvataggio crea una nuova bozza con versione successiva; `editor.publish` deve riguardare esattamente i sei ID e le rispettive versioni. Un conflitto non va aggirato forzando la versione.
5. Verificare pubblicazioni e PDF con il fingerprint reale delle versioni ora servite. `multidiscipline.web` consegna il PDF del bundle soltanto se il relativo `.stamp` coincide con quel fingerprint, dopo il controllo di autorizzazione del Core. Una nuova versione editoriale può richiedere un PDF rigenerato anche se il testo coincide con quello della candidata.

Questi passi non sono stati eseguiti sul database dal presente agente. Non è stata letta né inventata la versione live dei sei record. L'aggiornamento dell'archivio e la consegna dei PDF devono comparire nella ricevuta del rilascio, distinti dal successo della build.

## Verifiche originali da collegare alla distribuzione

La CI della candidata include i test del confezionamento ospitato e del confine degli accessi. Per la destinazione HTTPS il consumer corrente è `tests/browser-pubblicazione.mjs`: dopo la #411 il percorso pubblico verifica accessi/anteprime e negazione dei materiali integrali, senza attribuire diritti a profili live. Il percorso didattico integrale è nel collaudo locale con utenti sintetici autorizzati. La modalità `release` richiede `OFFICINA_COMMIT_ATTESO` completo e deve leggere la stessa versione prima e dopo; uno smoke della vecchia produzione non accredita la candidata.

La lettura ha rilevato due descrizioni ormai superate nel README principale: l'ingresso di prova è ancora presentato come accesso ai sei percorsi e ai materiali completi. Vanno allineate alla correzione #411 con un delta documentale; non serve modificare il runtime H37.

## Riferimenti immutabili

Il file `source-pins.json` conserva i Git blob dei quindici sorgenti letti. La base URL è `https://github.com/AndreaMarro/ardesia/blob/3e80a78b2b4a78f9fe7c90a3b0a737d4d17a5bb8/officina-di-fisica/`. Le copie in `sources/` sono state confrontate con tutti i quindici blob, byte per byte. Nessuna build Vercel, operazione di archivio, promozione o nuova raccolta del corpus è stata avviata per questa lettura.
