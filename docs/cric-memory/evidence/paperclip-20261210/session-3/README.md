# Diario e provenienza delle prove

La bozza 7c12dd89b contiene il segnalibro del diario. La prova locale ha verificato il salto alla voce del giorno corretto, il filtro di argomento e il passaggio esatto da futuro a dovuto. I dati sono esempi. Il profilo personale richiede ancora il servizio dati. La prova con istanti iniettati non verifica il cambio di stato a pagina aperta.

## Consegne riutilizzabili

- [Guida per i sei microcorsi](Guida-docente.html) e [testi delle domande](teaching.json) in bozza.
- [Prova locale del diario](diary.json) prima e alla scadenza in Chrome, con tre larghezze e filtro.
- [Confronto tra i tre profili](comparison.json) e [strumento di confronto](compare_profiles.py) in sola lettura. Fornire alla funzione compare_profiles due oggetti completi prodotti dal modulo runtime_fingerprint. Il ricalcolo del digest controlla la coerenza dei dati. La provenienza va verificata separatamente sul commit e sulle dipendenze.
- [Consumi e risultati](receipt.json) per esecuzione. Gli importi derivano dai token delle sole sette tranche e sono stime.

## Ripresa

Per il singolo controllo C2 il confronto si arresta prima della verifica delle leggi fisiche. Ricostruendo con le stesse dipendenze i file tracciati delle revisioni d5963c823 e 67c4fefe8 si ottengono esattamente le due impronte iniziali. Tra i due profili cambiano 10 file e se ne aggiungono 21. Il segnalibro modifica ancora il foglio di stile e il modulo del diario. Il protocollo di calcolo resta invariato. Non sostituire l'impronta storica con quella nuova. Verificare separatamente le leggi, i valori temporali e le prove dell'interfaccia sulla revisione corrente. Non attribuire crediti alla prova storica per la versione nuova.

I primi estratti inviati ai revisori erano incompleti. L'ultima decisione sul diario riguarda la sorgente assemblata e le osservazioni separate per istante. I dinieghi intermedi sono conservati nelle ricevute. Resta necessaria l'accettazione della persona responsabile.
