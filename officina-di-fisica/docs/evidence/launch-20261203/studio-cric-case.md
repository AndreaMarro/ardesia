# Riuso tutor locale · un caso CRIC sulla lavagna Studio

Per ripetere sullo stesso commit con i pacchetti già installati:

```sh
CRIC_STUDIO_CHECKOUT=/percorso/ardesia \
  node /percorso/studio-cric-case.mjs /tmp/studio-cric-prova 0f8c53f3310efbb95975b8bc97eaa945c3430ab6
```

Il checkout deve comprendere `officina-di-fisica/`, `apps/studio/` e `apps/web/`. Il modulo Studio che visualizza le didascalie importa codice di `apps/web`. Se il checkout è sparso, va materializzato quel percorso prima di eseguire il runner. Serve Chromium Playwright (installabile con `npx playwright install chromium` dalla directory Studio). Lo script avvia su porte loopback i due server, usa un database CRIC temporaneo e isola il browser Studio dal contesto con la sessione CRIC.

Il percorso crea un caso pubblico LAB3D-04 dalla UI CRIC con raggio 2,2 mm, istante 0,1 s e vista Tavola 2D. La nota privata e la run esistono solo come controprove sintetiche. Nella vera lavagna Studio crea un rettangolo e usa «Crea link» di Excalidraw, con salvataggio Studio, export da Materiali e riapertura della scena in una nuova scheda. Il runner usa il comando nativo «Inquadra lavagna» e le coordinate dell’oggetto salvato per aprire il link. Nel primo tentativo sulla SHA finale l’oggetto era fuori inquadratura; l’apertura era fallita. Dopo la correzione della prova sono riuscite due riaperture consecutive. Dopo aver aperto il caso in un'altra scheda senza sessione CRIC, misura di nuovo lo stato esposto e torna alla stessa scena.

Il runner verifica il collegamento in `board.excalidraw`, la relativa impronta nel manifest e tutti i membri estratti del bundle per i marcatori CRIC privati della fixture. La prova riguarda questo collegamento pubblico e l'archivio Studio locale. Il bundle è sintetico e il link di esempio usa una porta loopback temporanea. La prova non attesta pubblicazione, import ospitato, incorporamento del banco nella scena, confluenza dei registri o trasferimento di identità e permessi.

## Esito registrato

Il replay [studio-verified/report.json](studio-verified/report.json) è PASS sulla SHA di checkout e build Studio `0f8c53f3310efbb95975b8bc97eaa945c3430ab6`, con Chromium 148. Il bundle nativo contiene un solo oggetto collegato e sei voci ZIP esaminate. Il caso riaperto in una scheda ospite conserva raggio, istante e vista; la nota e la run della fixture restano inaccessibili da quel contesto. Il [bundle](studio-verified/cric-case-reuse-local.lesson) conserva il link loopback della singola prova. Lo [screenshot](studio-verified/studio-saved-link.png) mostra il link salvato nella scena riaperta. Completato anche `npm run typecheck` di Studio.

[Secondo replay, nuovo archivio e nuova scheda](studio-verified/report-secondo.json).
