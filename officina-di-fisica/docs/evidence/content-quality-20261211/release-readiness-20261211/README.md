# Procedura di rilascio: perimetro e aggiornamento

Data: 11 dicembre 2026, Europe/Rome. Autore: Astra / content_audit.

La [procedura originale](PROCEDURA.md) e la sua [revisione indipendente](independent-review.json) conservano esattamente i byte letti prima del completamento del corpus. I quindici sorgenti sono identificati in [source-pins.json](source-pins.json) e raggiungibili nella cartella `officina-di-fisica/` del [commit immutabile](https://github.com/AndreaMarro/ardesia/tree/3e80a78b2b4a78f9fe7c90a3b0a737d4d17a5bb8/officina-di-fisica). La cartella `sources/` citata nella procedura era la copia di lavoro locale usata per il confronto, non è un allegato di questo dossier. I sorgenti non vengono duplicati.

## Osservazione successiva delle 04:31:55 CET

Root ha riferito una lettura pubblica, senza sessione o scritture al database, della produzione b9e34: C1-Q009, C2-Q051, C3-Q051, C4-Q051 e C5-Q051 riportano versione 1. C6-Q053 non compare nella ricerca, coerentemente con il filtro degli esami; la sua head non è stata dedotta. La ricevuta originale è nella consegna operativa root `CAMPAIGN/quaderni-public-metadata-before-release.json`. Questa aggiunta attribuisce correttamente l’osservazione a root; il presente agente non ha letto il database o ripetuto il controllo.

La considerazione sulla preservazione di una v2 già esistente resta un limite generale. Per le cinque heads v1 osservate occorre valutare la migrazione nativa v1→v2 e il confronto di integrità del payload contro `migrations/edizioni-iniziali.json`. Il solo numero di versione non dimostra che quella condizione sia soddisfatta. Non viene inventata né dichiarata eseguita alcuna adozione, conservazione di PDF, migrazione, backup o pubblicazione.

Il successivo run 48702499577 è terminato con successo; [ricevuta del corpus](../completion-48702499577/source-receipt.json). La procedura Vercel resta una consegna separata dal suo esito e dalla futura promozione.
