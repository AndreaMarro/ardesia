# AND-275 · Promesse verificabili: aiuti registrati, non autonomia certificata

11 dicembre 2026, 04:52–04:54 CET · produttore: presidio; destinatario: root/Astra. **Candidata testuale locale, non integrata né pubblicata.** Base Git 07f48461951260dcef3e7d4d95c354c1c03f9e1c, pubblicazione #413, merge 317d8df88b241ba1c406bfbc69b5c82cd4a74fe3. Manifest base 7e0f557f8f9c2113c03bab8cda28fc0c176ce06abaf5897f27db766df29559fc. Fonte: landing pubblica e copie fissate dal produttore #413, Convergenza e #367. Nessun writer attivo rilevato sulla vetrina; diario runtime #416 escluso.

## Percorso di scelta: osservazioni e limiti

| Testo effettivo (estratto) | Destinazione / evidenza | Limite |
|---|---|---|
| Fisica per Medicina; semestre 2026/27 | Home; titolo, offerta e sei schede | Non verifica allineamento integrale al syllabus |
| Microcorsi online in diretta · da 39 € · materiali inclusi | Home, schede | Condizioni dichiarate dal proprietario, non erogazione già osservata |
| C1–C5 39 € per corso, 4 incontri da 90 minuti | #programma | 6 ore per corso; disponibilità non definita |
| C6 55 €, 6 incontri da 90 minuti | #programma | 9 ore; nessuna data inventata |
| Scegli e prova un corso | #programma, sei URL /prove/c1/…/prove/c6/ | Hash pubblici dei sei HTML; C1 aperta e soluzione espansa nel browser, non tutti i quesiti |
| Chiedi le prossime date | Sei link wa.me con testo contestuale | Destinazione e parametri verificati, non aperti né inviati; consegna messaggio non provata |
| Qui puoi sfogliarne tre e aprire l’estratto PDF | #libro e /estratto-fluidi.pdf | PDF e facsimili byte-identici; sfoglio già verificato da #413, non ripetuto in questo giro |
| Errore, suggerimento e risposta in autonomia raccontano cose diverse | /diario/ | Demo afferma invece assenza di suggerimenti registrati; frase e due richiami in home eccedono l'evidenza |
| I notebook organizzano i materiali e i riferimenti per argomento | /materiali/ | Pagina pubblica precisa che il notebook completo non è navigabile; uso reale e secondo lettore NON_VERIFIED |
| 229 valutazioni, con una media di 5/5 (dato verificato il 10 dicembre 2026) | Recensioni private attribuite a lezioni di Andrea | Data dichiarata, non riconteggiata oggi né prova di risultati CRIC |
| Il diario di esempio è il mio diario personale? | FAQ, risposta espansa a tre larghezze | Dati inventati; non prova persistenza o autonomia personale |

## Delta e verifica

Tre sostituzioni in un solo HTML: «risposta in autonomia» → «risposta senza suggerimenti registrati», «con l’aiuto e l’autonomia tenuti distinti» → «con gli aiuti registrati tenuti distinti», «una risposta autonoma» → «una risposta senza suggerimenti registrati». Non cambiano CTA, prezzi, JS, CSS, PDF o immagini. La demo già distingue il flag dai risultati su problemi diversi: non modificare in parallelo il runtime del diario. Restano da rivedere in altra consegna le formulazioni meno precise nella demo stessa (ad esempio «risultato ottenuto senza aiuti») e le schermate storiche; non certificare una correzione globale.

`report.json` conserva 27 corrispondenze SHA256 HTTPS sulla base #413, 12 esclusioni 404 (otto originali e quattro aggiuntive) e 6 percorsi prima/dopo in Chromium isolato a 1440,390,320 CSS px, reduced motion. Tab, Invio su C1, soluzione, ritorno, libro e limiti di materiali/diario; FAQ aperta realmente. I link WhatsApp sono solo analizzati, le richieste esterne del browser sono bloccate. Il candidato è un override locale della sola home, non un deployment. Prima esecuzione: l'asserzione `innerText` non vedeva la FAQ chiusa; conservata in initial-failure.json, corretto il test aprendo la FAQ. Il primo passaggio con textContent è conservato in first-pass.json. Non sono studi su studenti, audit WCAG, prova telefono fisico, certificazione scientifica complessiva o prova di conversione.

## Riferimenti primari, consultazione 11 dicembre 2026

- Butler, A. C. (2010), *Repeated testing produces superior transfer of learning relative to repeated studying*, JEP:LMC 36(5), 1118–1133, DOI 10.1037/a0019902, [abstract dell'articolo](https://pubmed.ncbi.nlm.nih.gov/20804289/), inglese. Quattro esperimenti su brani, confronto con ristudio e test a una settimana con domande uguali o nuove; giustifica distinguere ripetizione e prova di trasferimento, non attribuire effetti a CRIC.
- Roediger & Karpicke (2006), *Test-enhanced learning: taking memory tests improves long-term retention*, Psychological Science 17(3), 249–255, DOI 10.1111/j.1467-9280.2006.01693.x, [abstract dell'articolo](https://pubmed.ncbi.nlm.nih.gov/16507066/), inglese. Due esperimenti: prestazione immediata e ritenzione differita non coincidono. Nessuna deduzione di autonomia da telemetria o misura dell'efficacia commerciale CRIC. Consultati abstract, non testo completo.

Criterio di uscita: build dal dossier #413, un solo file cambiato e manifest 27/27, review root/CI normale, poi eventuale rilascio e verifica HTTPS. Nessun acquisto, invio, permesso, modifica prodotto didattico o inferenza API. Memoria/RUNLOG/NEXT al writer root tramite #367.
