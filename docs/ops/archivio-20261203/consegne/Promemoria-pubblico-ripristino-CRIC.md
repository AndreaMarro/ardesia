# Ripristino del rilascio CRIC del 3 dicembre 2026

Il rilascio autorizzato in modalità verifica serviva la SHA `ac3084e015fea78e346527952bf7ecad6b064c0a`. Gli incassi erano sospesi. Il punto di rientro del codice è `5d1dc8dc7b601aef959d10d564c75462be74708d`. Questo promemoria conserva le verifiche di quel rilascio. [Verbale di distribuzione e ripristino](https://github.com/AndreaMarro/ardesia/blob/c5ebeafbdce5d4f8611350080337236b5b0c7b82/officina-di-fisica/docs/evidence/launch-20261203/pubblico/README.md#distribuzione-e-ripristino)

## Rientro del codice

1. L’operatore autorizzato legge sul dominio `/api/health` e annota la SHA effettivamente servita prima di qualsiasi intervento. Verifica che il deployment di rientro corrisponda alla SHA `5d1dc8dc7b601aef959d10d564c75462be74708d` e confronta le condizioni correnti con l’autorizzazione registrata.
2. Per il rientro del codice riassegna il dominio al deployment verificato mantenendo il database corrente. Il progetto e i comandi operativi sono identificati nella [procedura pubblica del rilascio](https://github.com/AndreaMarro/ardesia/blob/c5ebeafbdce5d4f8611350080337236b5b0c7b82/officina-di-fisica/docs/evidence/launch-20261203/pubblico/README.md#procedura-per-il-ripristino).
3. Controlla di nuovo `/api/health` per la SHA attesa e `/api/state` in sessione anonima per `mode=verifica` e `ospite=true`. Dal quaderno di collaudo riapre C1-Q027 v2, già risposto sul codice precedente, e C2-Q071 v1, risposto sulla candidata. [Ricevuta delle quattro riaperture](https://github.com/AndreaMarro/ardesia/blob/c5ebeafbdce5d4f8611350080337236b5b0c7b82/officina-di-fisica/docs/evidence/launch-20261203/pubblico/ripristino.json)

## Recupero dei dati

Il titolare custodisce il backup riservato `officina-pre-ac3084e0.sqlite3` con la relativa `ricevuta-privata.json`. Per verificarlo confronta l’impronta con la ricevuta e ripristina in una directory nuova. Gli esiti attesi sono `ok` per l’integrità SQLite e zero righe nel controllo delle chiavi esterne. Prima di un eventuale recupero in produzione occorre riconciliare le scritture successive al backup. Il verbale pubblico contiene i risultati senza dati del quaderno. [Verifica documentata](https://github.com/AndreaMarro/ardesia/blob/c5ebeafbdce5d4f8611350080337236b5b0c7b82/officina-di-fisica/docs/evidence/launch-20261203/pubblico/README.md#procedura-per-il-ripristino)
