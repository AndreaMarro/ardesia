# Review indipendente — contratto della versione HTTPS

Data: 2 dicembre 2026. Reviewer: agente `/root/reader_continuity_audit`, distinto dall'autore del cambiamento. Review di sorgenti e ricevute, senza esecuzione di browser, richieste al dominio pubblico, dispatch, deploy o nuovi test del corpus. Unico file scritto dal reviewer: questa nota.

## Identità ed esito

**Nessun finding bloccante nel perimetro esaminato.** Il cambiamento impedisce che un dispatch senza versione attesa venga presentato come verifica di una nuova distribuzione. Distingue la versione del test dalla release osservata e conserva prove di errore.

- Base: `3c31fe930efe7ab6cc62a15d8894df9735bdc234`.
- Candidata locale: `f6054eb0885e2f66ad329b7f424f1cac9027ba5c`.
- Tree: `77bb0af4a43a497c7c441fad4181ab0b99afa038`.
- Branch: `fix/cric-https-version-20261202`.
- Nove file modificati: workflow, consumer HTTPS, helper del contratto, test, guida e dossier. Worktree pulito alla rilettura finale; `git diff --check` tra base e candidata senza rilievi.

Questa review non è una prova HTTPS e non attribuisce alla candidata la CI della base. Il prodotto applicativo e il contenuto editoriale non sono modificati da questo commit.

## Esame del flusso

| Confine | Comportamento verificato nel codice |
| --- | --- |
| Configurazione → import driver | `releaseContract()` precede l'import dinamico di Playwright e PNGJS. La modalità sconosciuta, una SHA mancante/malformata o un dispatch/push degradato a smoke interrompono il test prima del browser. |
| Evento → significato della prova | Push richiede la SHA del push; dispatch richiede l'input `expected_commit`; PR dichiara smoke sulla release osservata. Lo smoke rifiuta una SHA attesa, evitando una ricevuta dal significato misto. |
| Health → identificazione | Status 200, JSON leggibile e commit completo sono necessari. Non esiste un successo per risposta 503, JSON invalido, commit mancante o abbreviato. |
| Versione attesa → percorso | Il percorso e la creazione del quaderno demo iniziano soltanto dopo `awaitRelease()`. La prima SHA e l'ultima lettura valida precedente al percorso sono conservate separatamente dalla SHA attesa. |
| Fine percorso → esito | Una nuova lettura health deve corrispondere alla versione precedente al percorso. Un cambio di distribuzione produce FAIL, non viene attribuito il percorso al commit atteso. |
| Errore → ricevuta | Stato, fase, messaggio, SHA attesa/test, osservazioni disponibili e impronte sorgenti vengono salvati. Le osservazioni non effettuate restano null. La pagina opzionale non maschera un errore avvenuto prima del browser. |
| Cleanup | Il logout è tentato solo se era stato avviato il POST demo, quando il context esiste già; il browser viene chiuso se creato. Il percorso browser precedente rimane invariato dopo l'identificazione della release. |

Il controllo delle SHA non normalizza mai silenziosamente spazi, abbreviazioni o maiuscole. `OFFICINA_TEST_COMMIT` è una provenienza dichiarata distinta: può essere null in CLI, mentre i due file eseguiti hanno sempre le rispettive impronte quando il programma arriva al preflight. Questo non prova da solo il collegamento di quei byte al Git commit dichiarato; la guida usa correttamente il termine "dichiarata".

L'attesa mantiene il budget di polling di quattro minuti e intervalli fino a tre secondi; ogni richiesta health ha timeout 15 secondi. Il limite di polling non va descritto come un timeout rigido dell'intero processo: una richiesta già iniziata può terminare dopo il suo istante di scadenza. La matrice ha inoltre il timeout del job. Questo limite operativo non indebolisce il confronto finale delle identità.

## Workflow e Windows

Ho letto il workflow completo. La matrice dei cinque profili, i permessi contents:read, le action fissate a commit, i filtri di percorso e l'upload degli artefatti rimangono invariati. Windows scarica ora anche `tests/https-release-contract.mjs`, nello stesso ciclo e allo stesso `GITHUB_SHA` di consumer, package e lockfile. Non viene introdotto checkout su un branch mobile o un helper recuperato da main.

Il codice del test nei PR può essere il merge commit GitHub, distinto dalla versione online: `OFFICINA_TEST_COMMIT` e la modalità OBSERVED_RELEASE_SMOKE rendono esplicita questa distinzione. Il dispatch seleziona il codice del test tramite il ref del workflow e la release da verificare tramite l'input.

I filtri stretti non comprendono modifiche isolate al nuovo helper o a `multidiscipline/**`; è una limitazione dichiarata, non un PASS implicito. Il test locale del contratto entra in `npm test` attraverso `tests/*.test.js`. Nessun trigger di deploy, promozione o pubblicazione editoriale è aggiunto.

## Evidenza locale letta e integrità controllata

Il reviewer ha letto il sorgente RED congelato, il test corrente e gli output integrali nelle ricevute. Non ha ripetuto i 19 test per attribuirsi una seconda esecuzione.

- RED: quattro controprove sulla base raggiungevano il tentativo di lancio, intercettato dal tripwire; 4 FAIL, exit 1. Non è stato aperto un browser.
- GREEN: 19 PASS, 0 FAIL, exit 0. Sette configurazioni invalide sono respinte prima degli import browser; le configurazioni valide raggiungono volutamente il tripwire. Le ricevute FAIL di questi due preflight positivi non sono presentate come percorsi HTTPS riusciti.
- Gli altri casi coprono identità valide e invalide, attesa con orologio controllato, convergenza al commit atteso, mancata convergenza e cambio della release dopo il percorso.
- Le impronte dei tre sorgenti nel GREEN coincidono con i byte del commit esaminato. Coincide anche l'impronta del workflow. Il sorgente consumer RED coincide con quello della base Git; il test RED congelato coincide con l'impronta dichiarata.
- Ambiente dell'esecuzione originaria: Node v24.22.3, Python 3.12.16, PyYAML 6.0.3. La matrice usa Node 22: la compatibilità effettiva del workflow resta da osservare nella CI della candidata.

| Artefatto | SHA256 |
| --- | --- |
| `tests/browser-pubblicazione.mjs` | `124ec9377f2e49661254b5f51fea3fbf831c0f0ee8c4262c440f23232a76e160` |
| `tests/https-release-contract.mjs` | `5376d45f290cc793ae517b27e4d0b41e95a56d6592ff38cd0310c8b1c426eced` |
| `tests/https-release.test.js` | `fc9bad763283dcac1742e96e25f354405ca50ac4d8a62a756d7fa264ff908336` |
| Workflow | `2e58696dac99c9e9a805835265f5d3725fdd9637df7d6a8c928957a8b05cc519` |
| Ricevuta GREEN | `5fd7dfca89f22f73abc3f0f78c9254c2203e1a363090d28be4b2ffcdcfe8bd4d` |
| Ricevuta RED | `fb716ada4e60c842d0c9cf1b61fe7805dc9c9fd54c67be2f084da00323f15e27` |

## Limiti da conservare nell'integrazione

L'esito locale dimostra il contratto del collaudo, non la versione oggi distribuita, un pagamento, l'apprendimento o un'approvazione umana. Health riporta una SHA dichiarata dal deployment; non certifica l'intero tree degli asset. La guida conserva questi limiti e distingue test, distribuzione e autorizzazione.

La modifica del workflow attiverà il trigger push già presente dopo il merge. Se il dominio serve ancora una release diversa, il confronto deve fallire: non è motivo per abbassare il gate, dichiarare smoke come prova della nuova release o distribuire codice senza il relativo mandato. Per lo stato finale occorreranno le ricevute delle vere esecuzioni sulla SHA effettiva.
