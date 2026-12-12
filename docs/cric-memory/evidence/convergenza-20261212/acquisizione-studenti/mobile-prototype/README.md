# CRIC — percorso mobile per scegliere, provare e chiedere le date

Verifica e prototipo del 12 dicembre 2026. L’ora precisa delle singole azioni non è registrata; la ricevuta del pacchetto data la loro acquisizione, distinta dall’evento.

## Consegna

- Prototipo: https://designs.magicpath.ai/v1/sweetly-peak-2326
- Progetto MagicPath: https://www.magicpath.ai/files/457910077794451456
- Componente: 482438003655065600; revisione: 482438003655065601.
- Build MagicPath: completata; tre asset originali normalizzati e conservati dal servizio.
- Sorgente: `src/components/generated/CRICPercorsoMobileEProssimaAzione.tsx` e CSS accanto. Scaffold MagicPath preservato nel servizio, non incluso in questa copia. Questa consegna è un pacchetto sorgente per MagicPath, non un repository applicativo autonomo con dipendenze installate.
- Produzione di CRIC: non modificata da questo intervento.

## Perché questo esperimento

La vetrina già espone prezzi, durata, materiali, prove e diario. Il punto da osservare con studenti è se il percorso prioritario porta a comprendere l'offerta, scegliere un argomento e capire come iniziare. Il prototipo rende più vicino il passo commerciale e conserva i materiali originali come prova concreta dell'offerta. Non richiede una nuova riprogettazione del diario o la riscrittura dell'app studenti.

Non c'è evidenza che questa variante converta meglio. È una proposta funzionante da confrontare con il sito esistente in sessioni osservate. Nessun sistema di analytics è stato installato e nessuna interazione di prova è stata registrata come attività di uno studente.

## Audit del sito esistente: osservazioni attuali

Fonte primaria: https://cric.studio/ visitato nella stessa sessione. Browser cloud a 1363×936. Non è stato svolto un collaudo della produzione su un telefono fisico o in viewport mobile.

**Precisazione dopo il riscontro di root alle 11:00 CET:** la [PR #442](https://github.com/AndreaMarro/ardesia/pull/442) distingue le due composizioni. Sotto 640 px la produzione espone già prezzi, «Prova un esercizio sui fluidi» e «Tutti i corsi»; il desktop conserva la propria apertura. La CTA «Sfoglia il diario» nella tabella seguente è un'osservazione desktop. Non dimostra che la landing mobile corrente nasconda prezzi o prova. La variante MagicPath confronta una scelta del corso prima della prova; non ripara un difetto mobile dimostrato da questo audit.

| Passo | Stato osservato | Conseguenza progettuale |
|---|---|---|
| Prima schermata desktop | Titolo, docente, prezzi 39/55 €, durata e materiali sono presenti. Il pulsante primario desktop è «Sfoglia il diario». Sotto 640 px il sorgente `apps/cric-vetrina/azioni-home.html` e `home-mobile.css` della #442 espone già «Prova un esercizio sui fluidi» e «Tutti i corsi». | Confrontare la scelta del corso prima della prova; è un'ipotesi di priorità, non un difetto mobile dimostrato dall'audit desktop. |
| Programma | Sei schede, ricerca argomento, prezzi, prove e richiesta date sono presenti. | La selezione compatta per argomento può ridurre la quantità di testo da scorrere sul telefono. |
| C2 | La soluzione si apre con quattro passaggi corretti per acqua in quiete e liquido connesso; il contatto è dopo la soluzione. | Rendere disponibile «Chiedi le prossime date» prima di aprire tutta la correzione e ripeterlo in chiusura. |
| Diario | Renderer originale a due pagine; dati inventati dichiarati; distingue attività registrate e richiami. | Conservarlo. Usarlo come dimostrazione di cosa lo studente ritroverà, senza rifarlo come componente decorativo. |
| Notebook | Il link «Prova il notebook dei fluidi» porta alla sezione statica #fonti-notebook. | Allineare il nome all'azione effettiva. È già una questione nota nella PR444: verificare merge e pubblicazione prima di aprire un lavoro duplicato. |

Le osservazioni visive non certificano accessibilità completa. Restano da verificare lettore di schermo, ingrandimento testo, viewport 320, touch su dispositivo reale e navigazione senza mouse della versione eventualmente integrata.

## Che cosa fa il prototipo

1. Primo schermo: microcorsi online in diretta, Andrea, due fasce di prezzo e durata, materiali inclusi e date da concordare. CTA primaria «Scegli il microcorso»; seconda «Prova un esercizio di Fluidi».
2. Selezione: tutti i sei microcorsi con argomenti e prezzo.
3. Scheda: prezzo, incontri, ore, materiali, richiesta date e possibilità di provare.
4. Prova C2: scelta della risposta, indizio opzionale e quattro passaggi. I dati sono del caso pubblico esistente. Nessun punteggio di competenza, nessun invio al diario reale, nessuna persistenza.
5. Contatto: anteprima del messaggio contenente corso, durata e prezzo. Il link apre WhatsApp; l'utente deve poi inviare il messaggio. Nessun invio è stato eseguito nel collaudo.

Logo, copertina e ritratto provengono dal sito pubblico CRIC. Palette e tipografia riprendono il sito: carta chiara, blu, dettaglio giallo, Baskervville e Work Sans. Il diario, gli altri esercizi e i laboratori restano collegati agli originali pubblici.

## Verifica eseguita

Build remota riuscita; anteprima visuale MagicPath ispezionata. Attraverso il selettore responsive del sito MagicPath è stata selezionata la modalità Mobile 402×874. Il percorso iniziale, selezione C2, scheda, risposta errata (200 Pa), indizio, soluzione (2000 Pa) e contatto è stato percorso realmente via UI. L'anteprima WhatsApp conteneva C2, Fluidi, quattro incontri da 90 minuti, 39 euro e materiali inclusi. Il link non è stato attivato. L'anteprima è emulata, non un telefono fisico.

Screenshot di evidenza sono nel dossier. Un tentativo aggiuntivo di ritaglio nativo ha avuto timeout; non è usato come evidenza e non modifica i controlli riusciti.

## Indicazioni per State Space

Questa è una consegna nel piano esistente, non una nuova roadmap concorrente.

- Esecuzione: confrontare la gerarchia della vetrina attuale con questa variante; scegliere una modifica piccola e tracciabile dopo osservazione di comprensione; non importare questo prototipo integralmente nell'app studenti.
- Didattica: chiedere allo studente di descrivere cosa sta acquistando, risolvere la prova e individuare quale passo ha richiesto aiuto. Non interpretare il singolo risultato come competenza stabile.
- Review: controllare veridicità di etichette, prezzi, disponibilità e destinazioni; poi 320/390/402 px, tastiera, testo ingrandito e percorsi di ritorno sulla modifica effettivamente proposta.
- Acquisizione: comunicare l'offerta attuale e invitare a provare un esercizio mentre la revisione tecnica prosegue. Date e disponibilità del docente sono dati operativi da confermare, non da inventare nella grafica.

Misure proposte per la prima osservazione: riconoscimento spontaneo di modalità in diretta, prezzo per singolo corso, durata, materiali inclusi; primo clic; tempo per trovare una prova; capacità di spiegare che cosa accade premendo «Chiedi le date»; eventuale motivo di rinuncia. Sono dati descrittivi per decidere il prossimo intervento, non una stima causale della conversione.

## Limite tecnico prima di una possibile integrazione

La CSS del prototipo importa i caratteri da Google Fonts. La build pubblica CRIC usa invece un contratto di risorse autonome: prima di un’eventuale integrazione, riusare i font locali e i componenti del prodotto. Il sorgente conservato qui è la revisione MagicPath osservata, senza fingere equivalenza con la produzione.

Le schermate [inizio](screenshots/05-prototipo-mobile-402.jpg), [prova C2](screenshots/06-c2-mobile-402.jpg) e [contatto](screenshots/07-contatto-mobile-402.jpg) documentano l’anteprima emulata. La [cattura desktop del sito esistente](screenshots/01-landing-desktop.jpg) mantiene distinto l’audit della produzione dalla prova del prototipo.
