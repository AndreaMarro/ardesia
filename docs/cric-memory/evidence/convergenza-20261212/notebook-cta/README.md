# Verifica dell’invito NotebookLM e del campione di Stevino

**Osservazione consolidata:** 12 dicembre 2026, 09:13 CET. **Perimetro:** vetrina pubblica CRIC e sorgenti pubbliche della candidata derivata dalla #442. **Owner:** `fluidi_didattica`. La ricevuta strutturata è in [`receipt.json`](receipt.json).

La home di produzione rispondeva HTTP 200 ma l’azione **«Prova il notebook dei fluidi»** puntava a `#fonti-notebook`, un riepilogo statico della home. Non apriva NotebookLM né una citazione. Il campione pubblico C2, la pagina C4 e i materiali rispondevano HTTP 200; i sei esempi `#prova-c1`–`#prova-c6` erano presenti. La produzione resta alla copia precedente finché il titolare non integra e rilascia la PR.

La candidata sostituisce l’invito con il collegamento alla prova pubblica C2 sui tubi, descrive il riepilogo come statico, collega la fonte OpenStax e la guida Google sui notebook condivisi. La guida ufficiale specifica che per i notebook pubblici condivisi tramite link serve un Account Google; l’accesso agli altri notebook dipende dalle autorizzazioni del proprietario. La vetrina non contiene link privati. Il gate della build respinge sia il vecchio claim sia una destinazione NotebookLM privata.

**Quaderni e accesso studente:** non ho trovato un percorso NotebookLM autorizzato da studente da poter verificare. La sezione Quaderni presente nella sorgente dell’app (`apps/web/src/integrations/notebook/ScientificNotebooks.tsx`) gestisce PDF personali e annotazioni; non espone un collegamento NotebookLM. Non ho effettuato accessi, creato identità, modificato condivisioni o invitato lettori. Di conseguenza non dichiaro verificata l’accessibilità dei sei notebook, né un esito da secondo lettore.

Le condizioni fisiche sono visibili senza NotebookLM: C2 esplicita regime laminare e stazionario, fluido newtoniano e incomprimibile e tubi rigidi, rettilinei e uniformi; C4 specifica resistori e sorgente ideali e la stessa differenza di potenziale sui due rami in parallelo. I sei esempi e le fonti pubbliche sono stati ricontrollati nel pacchetto da 36 file.

Il campione p. 72 aggiornato dice che nello stesso liquido connesso e in quiete la pressione è uguale alla stessa quota. Il PDF di tre pagine ha SHA-256 `7a613188bf8316f0c6cd7f01c2836882c06fd9b0c541feef1e76282a9117c710`, con sei link interni e tre fonti esterne pubbliche. È stato aggiornato anche il solo PNG della p. 72; le altre immagini sono byte-identiche.

La verifica d’interazione è stata eseguita con Chromium 158 in viewport 320×800, 390×844 e 1280×900: la tastiera ha raggiunto il nuovo collegamento con Tab e l’ha attivato con Invio; il browser è arrivato a `#tubi-c2` senza overflow orizzontale. Il servizio browser CUA non era disponibile, quindi la prova è Chromium headless tramite DevTools, non un test su un telefono fisico. Nessuna risorsa remota è stata richiesta dal candidato statico durante il percorso.

**Limiti:** verifica d’accesso NotebookLM autenticata non svolta; le fonti pubbliche restano alternative autonome, non una prova che i notebook siano accessibili. Nessun merge o rilascio è avvenuto qui. La provenienza è separata in due commit: CTA e gate (`01203f85a`) e campione Stevino (`fb9dfd9a4`).

## Fonti pubbliche

- [CRIC, home](https://cric.studio/) e [prova pubblica C2 sui tubi](https://cric.studio/prove/c2/#tubi-c2).
- [OpenStax, legge di Poiseuille e moto laminare](https://openstax.org/books/college-physics-2e/pages/12-4-viscosity-and-laminar-flow-poiseuilles-law).
- [Guida Google alla condivisione dei notebook pubblici](https://support.google.com/gemininotebook/answer/16322204?hl=it).
