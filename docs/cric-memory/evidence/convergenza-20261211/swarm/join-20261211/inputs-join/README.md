# Input effettivo della sintesi Astra

Registrato 2026-12-11T02:19:47.959942+01:00.

`astra-join-original.json` conserva il testo UTF-8 esatto letto dal modello nel campo `text`. Dopo decodifica JSON, il suo SHA256 è `583fe1f523008688efc49c5f7eb7d88d31fa0bc05ae61cc3d05d517a5d6b53e9` e la lunghezza è 10647 caratteri. Il round-trip è stato verificato byte per byte.

`astra-join.txt` è la copia di consultazione: quattro spazi a fine riga sono stati rimossi per rispettare il controllo whitespace esistente. Non va usata come input firmato né per ricalcolare le ricevute storiche. L’archivio operativo e le ricevute di lettura non sono stati modificati.

Per ricostruire il testo esatto: leggere `json.loads(...)["text"].encode("utf-8")` dal file originale JSON. La rappresentazione non rinnova alcuna prova del modello.
