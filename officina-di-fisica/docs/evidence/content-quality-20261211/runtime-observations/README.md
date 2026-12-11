# Osservazioni sul tree integrato delle candidate #407 e #411

Preparazione: 11 dicembre 2026, Europe/Rome. Owner operativo: `content_audit`; coordinamento: Astra. Questa cartella prepara nuove osservazioni; non contiene ancora esiti di esecuzione e non rinnova alcuna accettazione.

## Identità concreta e ragione della raccolta

Il tree isolato `fd6fd624c3f3f3a3e1dc260573c76207c8c083f6` combina #407 `38294f8ae6666ac5d5f82bfd1d3d1596ca5d5423` e #411 `f170de1e24d899775aff8399c4ccf4a35861408c`, entrambe dalla base prodotto `b9e34a00a3c29579478288dffd38ece37608d207`. I 41 e 26 file delle due PR non si sovrappongono: ogni blob è conservato. Il ramo di prodotto non viene spostato dalla raccolta.

Il manifest completo ricostruito enumera 536 file, con 14 delta rispetto all'epoca f7a1: i sei JSON e percorso.js della #407, più sette file di accesso/lettura della #411, di cui uno nuovo. Il fingerprint atteso è `37f764f190399e4e1ce814528a948b1d164cad3d9f378d5850363a5c736e2aad`. Il protocollo canonico di fingerprint non viene modificato: i suoi confini sono quelli del progetto. Anche i file esterni a quel manifest sono attribuiti al commit integrato tramite il diff Git; non si afferma che quel solo hash includa qualsiasi file del monorepo.

La prima istruzione del raccoglitore ricalcola il manifest dal checkout reale e richiede uguaglianza completa. Un ulteriore controllo estrae il runtime originale dalla base b9e34 in una directory temporanea e verifica che riproduca davvero f7a1, con gli stessi input di audit installati. È un controllo d'identità storica, non una nuova approvazione scientifica. La CI originale della sola #407 ha osservato 18954599… e l'esito verde Officina; quella prova conserva il proprio perimetro.

## Produttori conservati e fixture esplicite

Le nove ricette sono i protocolli originali dei banchi 035/036, cinematica 039, moti accelerati 040, lavoro 048, quantità di moto 049 e supplemento, revisioni e idrostatica 047. Nei nuovi byte di osservazione cambiano soltanto il literal del runtime da osservare e la fixture di accesso del lettore sintetico. Valori attesi, casi fisici, assert e criteri restano identici. La ricostruzione verifica che rimuovendo le sole inserzioni dichiarate si recuperi esattamente ogni sorgente originale.

La #411 separa correttamente l'identità di prova dal diritto di leggere corsi completi. Le vecchie ricette creavano un lettore con /api/demo e presumevano accesso implicito. La fixture nuova legge l'UID restituito dal server locale, richiede HTTP 403 per C1 prima dell'assegnazione, inserisce il solo diritto C6 in `access` nel database temporaneo di quel protocollo e richiede HTTP 200 dopo. Mantiene il ruolo lettore; gli ulteriori controlli che gli vietano porte autore e asset DRAFT restano attivi. Ogni grant produce una ricevuta. Nessun account o database reale viene usato, nessuna autorità del prodotto viene modificata.

Il checkout CI è temporaneo. Per ogni ricetta il raccoglitore conserva i byte originali ed eseguiti, i rispettivi hash, date, log, report, immagini e ricevute della fixture. I protocolli sovrapposti vengono ripristinati; la ricetta 047 lavora in una directory nuova perché il suo output è relativo al file. Nessuna prova storica viene sovrascritta. Il manifest del runtime viene ricontrollato dopo ogni ricetta e alla fine.

`release_physics.verify` esegue inoltre il produttore originale sui 20 gruppi, con 129 attività e 2004 stati di controllo attesi dal codice originale. Il controllo delle fonti degli oracoli rimane invariato. Un risultato negativo viene mantenuto e il job fallisce; l'artefatto conserva gli output effettivi anche in caso di errore.

## Soglia e limiti

La raccolta separa le osservazioni dal successivo giudizio su di esse. Non riscrive i verifier storici, le sei chiusure di ritiro, il registro dei pacchetti o il checkpoint del corpus. Non assegna approvazione umana, credito alle attività o autorizzazione alla pubblicazione. Le immagini vanno ispezionate e i nuovi report verificati prima di proporre il rinnovo delle evidenze correnti con i produttori originali. Le vecchie prove rimangono attribuite ai loro byte.

Il workflow `.github/workflows/cric-current-observations-20261211.yml` usa dipendenze e azioni già adottate dal progetto, un solo job Ubuntu, permesso `contents: read` e nessun segreto di applicazione. Esegue `python -m tools.corpus_engineering.collect_current_20261211` e conserva `var/current-observations-20261211/` come artefatto. Il Mac non è usato.

I controlli preparatori sono parsing Python/YAML, sintassi Node dei nove protocolli generati, identità Git dei file combinati e ripristino esatto dei byte originali dopo la rimozione dell'adattamento dichiarato. Non sono presentati come esecuzione browser o scientifica; quelle ricevute nasceranno dall'esecuzione effettiva.
