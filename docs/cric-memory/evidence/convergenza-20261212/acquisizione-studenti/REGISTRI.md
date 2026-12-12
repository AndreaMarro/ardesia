# Come usare i due registri vuoti

I CSV nel repository contengono esclusivamente intestazioni. Copiarli nel sistema privato autorizzato prima dell'uso. Non inserire nomi, email, telefoni, risposte o citazioni riconducibili a studenti nei commit. Un codice pseudonimo non rende automaticamente anonimi i dati.

## Acquisizione: una riga per canale, creatività e intervallo

[acquisizione-vuoto.csv](acquisizione-vuoto.csv) separa ciò che viene distribuito da ciò che viene osservato.

- `period_start` e `period_end`: finestra ISO 8601 della prima richiesta che ammette un contatto alla coorte; usare Europe/Rome. `outcomes_observed_as_of` è la data limite della rilevazione di iscrizioni e pagamenti successivi. La conversione riguarda questa coorte con questo tempo di osservazione, non tutti i contatti storici.
- `channel`, `creative_id`, `destination_url`, `offer_version`: identificano l'esposizione. Non aggregare finestre o prezzi differenti senza dichiararlo.
- `measurement_source`: sistema o rilevazione da cui arriva ogni conteggio; `evidence_ref` rimanda alla prova privata o a un resoconto aggregato autorizzato.
- `visits_observed`, `contact_opens_observed`: compilare solo se esiste una misurazione effettiva. Un URL con UTM non crea una misura. In assenza di analitica lasciare il campo vuoto e indicare `not_measured` in `missing_reason`.
- `inquiries_received`, `dates_requested`, `enrollments_confirmed`, `payments_confirmed`: contatti unici della coorte che hanno compiuto ciascuno dei passaggi, confermati dal sistema o dal titolare. Due messaggi della stessa persona contano una volta; due corsi acquistati dalla stessa persona contano una persona iscritta, non due. Conservare l'eventuale dettaglio per corso nel sistema privato, senza sommarlo a un totale di persone. Non dedurre iscrizioni o pagamenti da una chat positiva. Nessun pagamento viene effettuato da questo pacchetto.
- La deduplicazione avviene nel sistema privato autorizzato. Attribuire una persona alla prima provenienza documentata della sua prima richiesta nella coorte; se più origini non sono distinguibili usare `multi_source`, se non conosciute `unknown`. Una persona non entra contemporaneamente in due righe di attribuzione. Distinguere provenienza tecnica e autodichiarata; nessuna attribuzione inventata. I conteggi di visite e aperture restano eventi misurati dal relativo sistema, non persone automaticamente deduplicate.
- `zero` significa zero eventi osservati nel periodo con copertura nota; campo vuoto significa dato sconosciuto o non rilevato. Non riempire con zero per comodità.
- `inquiry_to_enrollment_numerator` e `inquiry_to_enrollment_denominator`: facoltativi, rispettivamente contatti unici iscritti e contatti unici con prima richiesta nella stessa coorte riconciliata. Ogni persona del numeratore deve appartenere al denominatore e comparire una sola volta. Un rapporto fra totali di coorti o periodi diversi non è conversione. Se il denominatore è zero, il rapporto resta non definito.
- `outbound_spend_eur`: compilare solo da spesa realmente attestata; `owner` e `next_action` rendono l'osservazione azionabile.
- `self_reported_source`: provenienza riferita dal contatto, distinta dall'attribuzione tecnica. `support_minutes_observed`: minuti effettivi dedicati a chiarimenti e supporto, con la stessa finestra temporale dichiarata; non dedurre margine o sostenibilità dal solo prezzo.

Il primo obiettivo è attribuire le richieste a un contenuto e capire perché si fermano. Con pochi casi mostrare n/N e le obiezioni, senza proclamare vincitori di un A/B test statistico.

## Osservazione: una riga per compito o item

[osservazioni-vuoto.csv](osservazioni-vuoto.csv) implementa il [protocollo C2](PROTOCOLLO-OSSERVAZIONE-C2.md). I valori di `dimension` sono `offer`, `ux`, `learning`, `acquisition`; `task_id` identifica landing, prova C2, diario, decisione oppure item A/B/C. `participant_code` resta nel registro privato.

- Conservare `first_response`, `feedback_given` e `revised_response` separati. Mai sovrascrivere l'errore iniziale con la correzione.
- Per l'apprendimento i tre campi `first_model_score`, `first_reasoning_score`, `first_calculation_score` (0–2) e `first_help_level` (H0–H3) valutano esclusivamente la prima risposta a quell'item, prima del feedback successivo. Il prefisso `first` impedisce di confondere la correzione con la prestazione iniziale. Il testo successivo va in `revised_response`; questo template non calcola un punteggio post-feedback. Per gli altri compiti lasciare vuoti i punteggi fisici.
- `initial_mastery` segnala che l'item iniziale era già padroneggiato: assenza di miglioramento non è automaticamente inefficacia.
- `task_outcome`: `unaided`, `aided`, `not_completed`, `not_observed`. Non completato e non osservato sono diversi.
- `followup_status`: `not_planned`, `agreed`, `completed`, `missing`, `declined`. `followup_actual_hours` riporta l'intervallo effettivo, non quello programmato; annotare lo studio intermedio dichiarato.
- Per ogni compito riportare N partecipanti cui è stato assegnato e n esiti osservati, distinguendo compiti completati, non completati e non osservati. Per i richiami N è il numero di richiami concordati: creare una riga dell'item C anche quando manca la risposta, con `followup_status=missing`, `task_outcome=not_observed` e risposte/punteggi vuoti. Non trasformare il mancante in errore né eliminarlo dal denominatore dei richiami; riportare separatamente il numero di risposte su cui sono valutati i punteggi.
- `production_url` e `build_sha_or_deploy`: distinguono landing pubblica, preview corretta e scheda didattica. Non attribuire a una release gli esiti ottenuti su un'altra.
- Per la demo del diario registrare comprensione dell'esempio. Persistenza di un tentativo personale richiede account autorizzato e una prova distinta; non dedurla dalla demo.
- `contact_opened_at`, `inquiry_received_at`, `enrollment_confirmed_at` restano separati. Non creare un account o un'iscrizione dal solo interesse espresso.

Il materiale riportato al grafo pubblico è una sintesi senza dati riconducibili ai partecipanti: periodo, n/N, problemi osservati, versione, decisione e limite. Se una combinazione di dettagli rende identificabile una persona, aggregare ulteriormente o mantenere il resoconto nel sistema privato.
