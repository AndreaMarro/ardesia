# Verifica HTTPS della versione richiesta — 2 dicembre 2026

**Esito locale: 19/19 controlli del contratto superati. HTTPS reale NOT_RUN.**
Base canonica letta: `3c31fe930efe7ab6cc62a15d8894df9735bdc234`.
Il cambiamento riguarda il collaudo della distribuzione, non il motore
applicativo o una nuova pubblicazione. Coordinamento: [#367](https://github.com/AndreaMarro/ardesia/issues/367).

## Problema e correzione

Nel workflow precedente la SHA attesa era impostata soltanto per gli eventi
push. Un avvio manuale poteva completare il percorso sulla versione già
presente nel dominio, senza confrontarla con la versione che l'operatore
intendeva verificare. Nei PR il test aveva lo stesso significato di smoke
della release osservata; non era un test della distribuzione candidata.

Il [workflow](../../../../.github/workflows/officina-https.yml) ora richiede
`expected_commit` nel dispatch e dichiara la modalità. Il
[contratto](../../../tests/https-release-contract.mjs) richiede una SHA
completa in modalità `release`, predefinita da terminale. Lo `smoke` è
esplicito, non accetta una SHA attesa e non è consentito per push o dispatch.
La configurazione viene validata prima di importare Playwright e prima di
aprire un browser o un quaderno di prova.

Il [consumer HTTPS](../../../tests/browser-pubblicazione.mjs) conserva il
percorso precedente, l'attesa limitata e il confronto della release finale.
In più verifica status 200 e formato della SHA di health, scrive una
ricevuta anche in caso di errore e distingue:

- `PINNED_RELEASE` da `OBSERVED_RELEASE_SMOKE`;
- SHA attesa da SHA osservate prima e dopo il percorso;
- SHA dichiarata del codice di test da quella della distribuzione;
- impronte SHA-256 dei file effettivamente eseguiti da una provenienza Git
  locale eventualmente non dichiarata (`testCommit: null`).

Il runner Windows scarica anche il nuovo helper dal medesimo `GITHUB_SHA`.
Permessi, cinque profili browser e filtri PR/push sono conservati. La guida
[pubblicazione Vercel](../../verifica-prodotto/pubblicazione-vercel.md)
spiega il comando con versione attesa e il significato distinto dello smoke.
Nessun deploy o promozione viene aggiunto al workflow.

## Prove eseguite e loro perimetro

| Evidenza | Esito osservato | Significato |
| --- | --- | --- |
| [RED](red.json), consumer della base | 4/4 controprove fallite al confine di avvio browser | SHA mancante, SHA malformata, modalità sconosciuta e dispatch degradato a smoke raggiungevano il tentativo di avvio. Il browser era sostituito da un tripwire locale. |
| [GREEN](green.json), [test corrente](../../../tests/https-release.test.js) | 19/19 PASS, exit 0 | Sette configurazioni invalide sono fermate prima dell'import dei driver; due configurazioni valide raggiungono il tripwire; gli altri controlli verificano configurazione, health, attesa limitata e stabilità della release. |
| Sintassi Node | Due controlli `node --check`, exit 0 | Il consumer e l'helper sono sintatticamente validi nell'ambiente indicato. |
| Confronto semantico YAML | Filtri PR/push, permessi e matrice invariati; input richiesto | Il confronto ha letto il workflow della base e quello modificato con PyYAML. Non è un'esecuzione di GitHub Actions. |

Ambiente locale: Node `v24.22.3`; versione Python/PyYAML, comandi, exit code,
output e impronte sorgenti sono nella ricevuta GREEN. I test health usano
risposte costruite localmente, il timer un orologio controllato e il browser
un tripwire. Nessuna di queste prove ha inviato richieste HTTPS pubbliche.
Il campo `status: FAIL` nelle ricevute dei due preflight validi è voluto:
il tripwire ferma l'avvio e non simula un percorso browser riuscito.

I casi negativi comprendono status 503, JSON invalido, commit mancante o
abbreviato, mancata convergenza al termine dell'attesa e cambio della release
durante il percorso. La versione attesa e il commit del codice del test
sono intenzionalmente diversi nella controprova positiva.

Per ripetere i controlli correnti, dalla cartella `officina-di-fisica`:

```sh
node --test tests/https-release.test.js
node --check tests/browser-pubblicazione.mjs
node --check tests/https-release-contract.mjs
```

Il [sorgente RED congelato](red-preflight.test.js) conserva esattamente
l'impronta registrata prima della correzione. È un reperto: per riprodurlo
va copiato come `tests/https-release.test.js` in una checkout isolata della
base indicata, insieme al consumer di quella base. Non eseguirlo direttamente
dalla cartella del dossier, dove il riferimento relativo al consumer sarebbe
diverso. Il test corrente entra automaticamente nel comando `npm test`.

## Limiti e seguito

- Nessuna esecuzione reale del browser o del workflow GitHub, né prova su
  Node 22, Windows o macOS in questa ricevuta locale.
- Nessuna verifica della versione attualmente servita, dei contenuti online,
  del pagamento o dell'efficacia pedagogica; nessuna approvazione editoriale.
- `/api/health` espone il commit dichiarato dall'ambiente hosted: il confronto
  non attesta da solo che ogni asset provenga dal tree indicato. Provenienza,
  destinazione e autorizzazione alla distribuzione rimangono nel relativo
  contratto di pubblicazione.
- I filtri restano stretti: modifiche isolate a `multidiscipline/**` o al nuovo
  helper non aggiungono esecuzioni HTTPS automatiche. Il contratto locale è
  invece compreso nella suite prodotto. NOT_RUN non equivale a PASS.

Prima dell'integrazione servono review indipendente e check della PR effettiva.
Dopo una distribuzione autorizzata, il dispatch deve usare la SHA esatta di
quella distribuzione; solo la relativa ricevuta potrà attestare il percorso
HTTPS. Un merge di questo cambiamento attiverà il trigger push già esistente
per il workflow modificato: un dominio rimasto alla release precedente
continuerà correttamente a fallire il confronto. Non effettuare un deploy
per rendere verde quel controllo senza la relativa autorizzazione.


## Review distinta prima della PR

[Review indipendente](independent-review.md) del commit locale `f6054eb0885e2f66ad329b7f424f1cac9027ba5c`:
nessun finding bloccante nel perimetro letto. Impronte GREEN/RED e filtri
verificati senza nuovo browser, endpoint o workflow pubblico. I quattro minuti
sono il budget di polling; una richiesta health già iniziata può usare fino
a quindici secondi ulteriori. Non è un timeout rigido dell'intero processo.
