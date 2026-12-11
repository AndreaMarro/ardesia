# Diario: dipendenza e impatto sui gate

Data: 11 dicembre 2026, 04:19 CET. Autore operativo: /root/science_quality. Coordinamento e integrazione: /root. Stato: incremento successivo preparato per PR; nessun merge o deploy.

## Dipendenza reale

La correzione è sulla branch `fix/diary-evidence-20261211`. Il commit del codice e dei test è `a4f67b7a8882fd3871efff0610acf553dbaf7272`; le prime ricevute sono nel commit `b9261d992b8cdeff60d10a99e8d8dbfbcdf7fcb6`. La head di allineamento `7ca98eaa0aa934f2028a9f9c99944a950c916617` incorpora con merge normale la base `fix/cric-runtime-evidence-20261211` a `3e80a78b2b4a78f9fe7c90a3b0a737d4d17a5bb8`.

La base integra i delta di contenuto #407 e accesso #411. Il suo deposito finale di prove e i gate globali sono ancora in corso al momento di questa nota. La PR del diario deve seguire quel rilascio, senza modificarne il runtime né trasferirne i PASS. Le ricevute precedenti restano datate e non sono riscritte come esiti della nuova head.

## Misurazione con il produttore originale

È stato eseguito `tools/corpus_engineering/runtime_fingerprint.py` originale, SHA-256 `c23abf00cb3665ac9d5b90c1f8256852045a7582fa5e8bae5acf31462b619ab8`, su archivi Git reali e con i tre file di dipendenza verificati. L'archivio contiene i percorsi previsti dal produttore; non è una misura del solo sparse checkout.

| Oggetto | Risultato |
| --- | --- |
| Base integrata | `37f764f190399e4e1ce814528a948b1d164cad3d9f378d5850363a5c736e2aad` |
| Candidata diario | `2b0a5b1a2693d60846174d8c99eb2f65fa01a7be5aa3ac9bc49248ce4a491462` |
| Percorsi confrontati | 536 in entrambe le versioni |
| Unico byte-set runtime diverso | `static/js/diario.js` |
| SHA-256 prima | `ab0dfc7935eaa9fddd66bc99241ea58a9fd10952c41d63305e381e58b17115f3` |
| SHA-256 dopo | `feb0d896b1babf7a9ed67a0d2fffa7f08adac6ce1e8276ec1462fbe6ce7988c6` |

La seconda misura dopo l'allineamento, alle 04:16:38 CET, riproduce **entrambi i manifest completi**, non soltanto i due hash. Vedere `impact/impact-measurement.json` e `impact/alignment-runtime.json`.

## Controprova sul riuso

Il protocollo originale `tests/corpus/browser-batches-resume.mjs`, SHA-256 `95742b52f29e8b94d18aedf49245e737badfdf00a20d70279a577a36b5a1bef9`, è importato senza modifiche. Il caso autentico `accelerated-final-speed-014` proviene dal run Actions [48695112830](https://github.com/AndreaMarro/ardesia/actions/runs/48695112830), artifact `16480861328`, sul runtime H37.

- Pacchetto, report e marker originali con H37: accettati.
- Identici byte con H2b: respinti dall'asserzione nativa.
- Marker con solo il campo runtime rietichettato in memoria: respinto.
- Nessun file storico modificato; nessun browser o provider avviato da questa controprova.

Il report e il marker del caso sono conservati byte-identici in `impact/saved-example/`, con la loro provenienza. La ricevuta `impact/reuse-probe.json` inventaria 219 marker terminali dell'artifact H37. **Sono un inventario di pin, non 219 nuove esecuzioni del validatore o del browser.** La riproduzione portabile del caso è `impact/probe_saved_example.mjs`; l'esito è `impact/native-reuse-example.json`.

Il primo tentativo di leggere un archivio terminale dalla head preparatoria 3e80 si è fermato prima del validatore: quell'archivio non era ancora stato depositato in Git. Il fallimento è preservato in `impact/git-probe-unavailable.json`; il secondo tentativo usa i byte autentici dell'artifact, senza inventare un percorso Git.

### Closure: due stati distinti

Alla head 3e80 le sei closure presenti nel ledger Git conservano ancora il vecchio pin f7a. Il job di generazione [48700152807](https://github.com/AndreaMarro/ardesia/actions/runs/48700152807), artifact `16480562839`, ha prodotto separatamente sei nuove closure candidate H37; al momento di questa lettura non erano ancora depositate come ledger corrente.

Entrambi gli insiemi sono inventariati separatamente nella ricevuta. Nessuno dei dodici riferimenti, vecchi o candidati, attesta H2b. `acceptance_withdrawals.py` confronta esplicitamente la closure con il fingerprint corrente e rifiuta un runtime diverso.

## Cosa resta valido e cosa va rinnovato

Le prove mirate già raccolte restano riferite alla correzione a4f67b7a e ai suoi byte: 6 test nativi, 18 osservazioni native più 10 controlli di schema, 26 casi browser, percorso originale del diario in 5 configurazioni e 15 scansioni axe. I 12 casi di presentazione richiamati dal percorso desktop non sono contati una seconda volta come nuovi casi indipendenti. L'allineamento non ha cambiato quei tre file di codice/test; il dossier originario resta la fonte per i limiti.

Il fingerprint globale impone invece nuove osservazioni terminali per H2b. Lo stager nativo cerca un archivio dal nome dell'hash effettivo; in sua assenza non accredita le ricevute H37. Il validatore delle anteprime, i verificatori scientifici e il controllo delle closure mantengono i loro criteri.

Percorso successivo concordato:

1. Integrare e rilasciare prima la base contenuti/accessi con i suoi gate H37.
2. Allineare normalmente la PR diario a quella base definitiva e misurare di nuovo il fingerprint; non presumere che rimanga H2b se altri byte runtime cambiano.
3. Riutilizzare **i produttori e le funzioni originali**, fissando input e destinazioni della nuova raccolta sull'hash effettivo. Le osservazioni H37 restano archiviate separatamente. La collezione già riuscita H37 non va rifatta per chiudere il suo rilascio.
4. Raccogliere le anteprime e le evidenze scientifiche richieste dal contratto corrente; generare i report e le sei closure per lo stesso runtime soltanto dopo le prove previste.
5. Eseguire i gate originali della nuova head, senza relax delle asserzioni o sostituzione di hash nelle prove storiche. Merge e pubblicazione restano al coordinatore dopo esiti effettivi.

La PR successiva rende il lavoro revisionabile; non costituisce completamento del rilascio. Nessun risultato di apprendimento, efficacia adattiva o assenza di aiuti esterni è dedotto da queste prove.

## Riproduzione del caso di riuso

Dalla radice del repository, con Node disponibile:

```sh
node officina-di-fisica/docs/evidence/diary-presentation-20261211/impact/probe_saved_example.mjs \
  . 3e80a78b2b4a78f9fe7c90a3b0a737d4d17a5bb8 \
  officina-di-fisica/docs/evidence/diary-presentation-20261211/impact \
  /tmp/diary-reuse-observation.json
```

Il file di uscita deve essere nuovo. Il programma legge Git e gli input conservati; non modifica evidenze, accessi o dati del prodotto.
