# Review di adozione della candidata cache-write

**11 dicembre 2026, Europe/Rome. Review in sola lettura dei prerequisiti; nessuna installazione o chiamata provider.**

## Decisione

La patch è pronta per il passaggio a un build ordinario, ma il dossier offline non costituisce ancora un pacchetto da installare. Il percorso minimo corretto è: patch dei due sorgenti TS fissati, build e typecheck dei pacchetti interessati e della loro chiusura di dipendenze, confezionamento versionato secondo la pipeline usata dall'istanza, nuova copia del runner con pin e spool propri. La modifica diretta dei file nella directory npm temporanea dell'istanza salterebbe questi passaggi e non è stata eseguita.

**Precisazione alla README e alla ricevuta precedenti:** la formula «full TypeScript monorepo build required» era conservativa. Il minimo tecnico individuato dai manifest è il build ordinario di `shared`, `adapter-utils` e `adapter-codex-local`, con il relativo grafo di dipendenze e i gate richiesti dalla pipeline di rilascio scelta. Non introduco un obbligo autonomo di ricostruire UI, server e ogni altro pacchetto se la pipeline adottata non lo richiede. Rimane vero che qui non è stato eseguito né quel build mirato né quello completo.

## Prerequisiti verificati alle fonti

I manifest, il lockfile e i due script di packaging sono stati letti dal repository ufficiale al commit `89c6e38ad182962d6deb99f58580b822131316f2`. Le impronte e i tre importer pertinenti del lockfile sono in `adoption-build-prerequisites.json`; le copie dei manifest e degli script sono in `upstream-build-metadata/`.

| Voce | Fatto verificato | Situazione corrente |
| --- | --- | --- |
| Node | Il repository richiede `>=24.11.0`; le prove cloud hanno usato `v24.22.3`. | Sufficiente per le prove già eseguite. Sul Mac è presente Node; la sua versione non è stata verificata in questa review. |
| Package manager | `packageManager` è `pnpm@9.15.4`. | pnpm e corepack sono presenti sul Mac; versione effettiva e disponibilità del package manager nella cache non sono state accertate. |
| Compiler | Il lockfile risolve `typescript` a `7.0.2`. | Nessun `tsc` sul PATH del Mac; assente nelle quattro posizioni di pacchetto controllate e nel runtime cloud. Non ho scandito ogni cache o directory del dispositivo. |
| Tipi | `@types/node` è fissato a `24.13.3`; shared usa anche `@types/three@0.185.4`. | Non acquisiti come ambiente di compilazione completo nell'area candidata. |
| shared | Dipende da `zod@4.6.7` e `three@0.185.1`. Il build copia inoltre LICENSE e PROVENANCE di cliplab. | È stata acquisita solo la dipendenza pura `money` necessaria alle prove; non tutti i sorgenti del pacchetto. |
| adapter-utils | Usa shared, `acpx@0.22.0`, `picocolors@1.1.1`, `smol-toml@1.9.1`; tra le dev dependency, `tsx@4.23.15`. | Sono disponibili le copie dei moduli letti e i sorgenti TS modificati, non il pacchetto sorgente completo con dipendenze di sviluppo. |
| codex-local | Usa adapter-utils, shared, `@agentclientprotocol/codex-acp@1.6.2` e picocolors. Il build copia due helper di autenticazione oltre all'output tsc. | Gli helper e l'intero grafo dei sorgenti non sono stati acquisiti per un build completo. |
| Patch di dipendenze | Workspace e lock includono patch fissate per `acpx@0.22.0` e `codex-acp@1.6.2`; quest'ultimo risolve Codex con override `0.170.0`. | Non vanno perse usando un'installazione generica basata soltanto sui numeri di versione. I file patch e tutte le tarball della chiusura non sono stati verificati nella cache. |

La mancanza dimostrata è quindi nell'ambiente candidato assemblato e nelle posizioni controllate, non una dichiarazione che nessuna copia del compiler possa esistere altrove sul dispositivo. Non è stato eseguito alcun `install`, `fetch`, bootstrap del package manager, probe quota o script di release.

## Sequenza minima

1. Preparare un checkout isolato della revisione fissata con i sorgenti completi dei tre pacchetti, manifest e lockfile originali, patch delle dipendenze e strumenti di workspace richiesti. Applicare `delivery/paperclip-upstream.patch`; la patch riguarda soltanto filtro e parser. I due file modificati hanno una corrispondenza AST dimostrata con l'installazione, senza assumere che ogni altro file installato sia identico alla release upstream.
2. Con il package manager fissato e le dipendenze già presenti, eseguire il build e typecheck dei pacchetti. Rigenerare `.js`, `.d.ts` e mappe. Ripetere le controprove del dossier sui moduli così generati e controllare il delta del pacchetto: i tre moduli del dist attesi devono coincidere semanticamente con la candidata; versioni, dichiarazioni, mappe e helper copiati devono derivare dal build.
3. Versionare e confezionare gli artefatti attraverso il meccanismo ordinario dell'istanza, fissando dipendenze, versione e hash delle tarball. Il solo `build:npm` letto nel repository costruisce il bundle CLI e riscrive il manifest CLI per la pubblicazione: non è un sostituto dimostrato del packaging dei due pacchetti adapter. `pack-staged-packages.mjs` usa `npm pack --ignore-scripts` su directory già predisposte; non prepara da solo versioni, dipendenze o staging. Non eseguire gli script `release:*` per questo passaggio offline.
4. Preparare la nuova versione del runner applicando `harness-cache-write.patch` alla copia fissata, con una nuova revisione e binding propri. Il vecchio binding non autorizza i nuovi byte. Usare uno spool nuovo; le vecchie ricevute restano nel loro formato storico e non vanno riscritte per soddisfare il nuovo estrattore.
5. Attivare il pacchetto tramite la configurazione di avvio standard, conservando la precedente installazione come versione separata. In questa review non ho letto il launcher o un lockfile di distribuzione dell'istanza: non dispongo quindi di un comando di installazione unico verificato per quella istanza. Alla successiva esecuzione nativa autorizzata osservare una volta ricevuta, schema e merge finale. Nessun recupero del contatore storico deve creare una nuova spesa o rettifica automatica.

## Comandi offline disponibili

Nell'area isolata completa, questi comandi non richiedono compiler esterni, provider o servizi nativi. Sono già stati eseguiti durante la preparazione e le prove, salvo l'esempio separato di controllo patch che ripete la medesima verifica già effettuata dal confezionatore:

```bash
cd /workspace/scratch/3e661e3eea0f/work/cache-write-resume-20261211
python prepare_candidate.py
python tests/test_cache_write.py
node --expose-internals tests/check_modules.cjs
git -C upstream apply --check ../delivery/paperclip-upstream.patch
```

Non occorre ripeterli per confermare il risultato già ricevuto. I test sono 50 Python e 17 gruppi JS; la review indipendente aggiuntiva è in `independent-runtime-review.json`.

Quando esisterà il checkout completo con dipendenze già risolte e package manager fissato, la selezione mirata corrispondente ai manifest è:

```bash
pnpm -r --filter '@paperclipai/adapter-codex-local...' build
pnpm -r --filter '@paperclipai/adapter-codex-local...' typecheck
```

Questi due comandi **non sono stati eseguiti** e non sono attualmente riproducibili dal solo dossier. L'ellipsis seleziona il pacchetto e le dipendenze workspace. Devono essere eseguiti con la configurazione e gli eventuali preflight previsti dal checkout, senza usare opzioni per saltare il typecheck. Un'installazione con opzione `--offline` può utilizzare soltanto una cache completa; non abbiamo dimostrato che tale cache esista. Il bootstrap di corepack o gli script di installazione possono avere proprie operazioni esterne, quindi non sono inclusi tra i comandi offline già accertati.

## Limiti mantenuti

La tariffazione provata è quella del modulo puro installato, lasciato intatto. Lo schema DB e il processo completo dell'adapter non sono stati eseguiti. La stima controfattuale `0.002350550` conserva il carattere di stima; il costo storico `0.002201500` rimane immutato. Un campo assente non diventa zero, il contatore write non viene aggiunto al totale input una seconda volta e il contratto attuale continua a non distinguere tariffe per TTL.
