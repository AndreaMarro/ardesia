# PR #426 — diagnosi del solo job web

Il job **149848022867**, run **48745517018**, head **0763b961211861e5a3e3a8019f5d722a9a34e3b1**, fallisce per il provisioning delle dipendenze del browser sul runner. Non emerge un errore della modifica documentale.

## Causa osservata

Lo step 10, **Install browser for the backend-free public preview**, esegue `npx playwright install --with-deps chromium`. APT riceve **HTTP 403 Forbidden** da `https://packages.microsoft.com/ubuntu/24.04/prod/dists/noble/InRelease`, termina con codice **100** e fa fallire Playwright con codice **1**, alle **09:32:59 CET dell’11 dicembre 2026**. Il successivo messaggio sulla firma del repository segue il mancato download; non dimostra una firma effettivamente invalida.

Typecheck web, test web, build web e build statica pubblica risultano **SUCCESS** prima dell’errore. I collaudi browser successivi risultano **SKIPPED**, non falliti. Il job nel complesso resta **FAILURE**.

## Rimedio minimo proposto, non eseguito

Un singolo nuovo tentativo del solo job web sullo stesso head può verificare se l’accesso al repository APT riesce da un nuovo runner. Root gestisce prima e separatamente il controllo PR contract. Non occorre modificare la memoria per risolvere il 403. Un solo episodio non basta a classificare il problema come transitorio o a garantire il successo del retry.

Se il 403 si ripete, va affrontato separatamente il provisioning del runner o l’accesso alla dipendenza APT esterna; il log non motiva una modifica di prodotto. Non sono stati eseguiti rerun, test o suite, né modifiche a repository, workflow o PR.

## Prove conservate

- `job-149848022867.raw.log`: output completo originale di `gh run view --job ... --log` (158.527 byte).
- `job-149848022867.json`: metadati nativi API del job, inclusi head e stati degli step.
- `run-48745517018-summary.json`: identificazione e stato del run al momento della lettura.
- `failed-step-extract.log`: estratto derivato del solo step fallito.
- `acquisition.json`: intervallo e comandi di acquisizione.
- `diagnosis.json`: diagnosi strutturata con hash degli input.

Il controllo PR contract **149848022043** resta fuori da questa revisione ed è in carico a root.
