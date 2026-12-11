# La scelta del ripasso nella vetrina

La correzione cambia un paragrafo della home #431, all’interno del diario. Il visitatore può scegliere quando riprovare e legge che la scelta vale solo per la dimostrazione. La build precedente e le sue ricevute restano nel dossier `strumenti-in-vetrina-20261211`.

Dal presente dossier, su una directory nuova:

```sh
python build.py /tmp/cric-vetrina-ripasso
python build.py --verify /tmp/cric-vetrina-ripasso
python ../strumenti-in-vetrina-20261211/counterproof.py /tmp/cric-vetrina-ripasso
```

Il manifest è composto dagli stessi 33 percorsi pubblici della #431. Per 32 file coincidono tutti i byte. Ripristinando il paragrafo originale nella home si riottiene esattamente il suo SHA-256 `b65a949ce4797e049176a90417dd714a24eb32d9c878d6a78cfee2e9a71130d5`. La nuova home ha SHA-256 `0d882ad10b8dad60d1d90cbaf6e17e214548815cd2ed95f8ab5afcc9339113b6`. La prova locale a 320 pixel mostra il testo intero, senza eccedenze orizzontali, e verifica entrambe le scelte. Ricevuta in `mobile-320.json`, schermata in `mobile-320.webp`.
