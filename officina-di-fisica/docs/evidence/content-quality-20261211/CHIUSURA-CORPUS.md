# Chiusura del corpus sul candidato integrato — 11 dicembre 2026

Questo dossier riguarda il runtime `37f764f190399e4e1ce814528a948b1d164cad3d9f378d5850363a5c736e2aad`: comprende le sei spiegazioni e la formulazione dell’adattività della PR #407, insieme alla correzione degli accessi e ai test della PR #411. I test e workflow di #411 fino al commit `be537ebb7394265c8fe2caea397b7c2054564367` sono già inclusi. Le osservazioni di questo runtime non attestano una delle due PR presa separatamente.

## Risultati già osservati

Il run `48700152807`, sul commit `1f7bb16b4406826bd703363081a6630320d760a6`, ha concluso positivamente la produzione dei report e 86 controprove correnti e storiche. I nove gruppi comprendono 52 attività; le sei chiusure di ritiro sono vincolate al rispettivo ID, report positivo e runtime. Le 219 importazioni temporanee e la successiva coesistenza hanno conservato tutti i 991 record dell’edizione attiva, lo stesso digest prima/dopo, le versioni storiche e gli ingressi delle esperienze. Nessuna pubblicazione è stata eseguita.

Il run `48695112830`, sul commit `3c508fc2c98ecbfb82d7068f280f3fb8fe862cd5`, ha renderizzato 219 package senza fallimenti: 206 package di quesiti e 13 revisioni di attività, complessivamente 3.329 record a tre larghezze, per 9.987 casi. Le 1.270 immagini selezionate restano nell’artifact originale. Il controllo automatico di ogni caso non equivale a una lettura umana di tutte le immagini o di tutto il contenuto.

I denominatori sono distinti: i sei JSON principali contengono 605 quesiti; il catalogo corrente contiene 606 quesiti in 991 record; il patrimonio storico del checkpoint comprende 4.606 quesiti e 385 attività. Le prove di rendering dei package DRAFT non rappresentano una nuova revisione scientifica di tutti i quesiti, né una misura dell’apprendimento degli studenti.

## Rettifiche conservate

Nel primo deposito erano stati preparati 1.639 file originali, ma Git ne aveva tracciati 1.624: la regola `*.log` aveva escluso 15 log, complessivamente 28.096 byte. Il confronto completo del tree ha confermato l’identità di tutti i blob presenti. Il commit `4fcfe54d89be75e5b5294ebbbba83fb2e0e3dba1` aggiunge esclusivamente i log originali mancanti, senza sostituire hash o attenuare controlli. La ricevuta precedente rimane storica; `deposit-completeness-correction.json` documenta la rettifica.

Due errori del nuovo confezionamento sono stati corretti secondo i contratti esistenti: le date delle chiusure ora usano il suffisso UTC `Z`; i nomi dei moduli nuovi terminano in `_20261211_verifier`. Schema, identità e oracoli matematici sono rimasti invariati. I fallimenti precedenti e il preflight dei contratti sono documentati separatamente.

L’artifact della prima generazione riuscita contiene 472 dei 473 file dichiarati, oltre alla ricevuta: il filtro predefinito dell’azione di upload ha escluso `.github/cric-preview-request.json`. Quel file è stato ricostruito dall’originale archiviato, dal registro generato e dai pin effettivi dei protocolli; il risultato coincide con l’hash già registrato dal produttore. L’estrazione originale resta separata. L’upload successivo include i file nascosti **soltanto** nella directory controllata `var/current-epoch-output`, senza acquisire configurazioni o credenziali dell’ambiente.

## Completamento e riuso delle prove

`complete_current_epoch_20261211.py` usa soltanto GET GitHub per recuperare l’artifact esatto: run, commit, workflow, esito terminale, dimensione e SHA256 devono coincidere. I dati scaricati non vengono eseguiti. Prima del runner richiama `persist_previews.mjs`, originale e invariato, in modalità completa: ogni package, marker, protocollo, hash e coppia ID–larghezza deve essere valido.

Il runner originale viene poi eseguito sul registro corrente. La fase richiede 219 package riusati, zero render nuovi e zero errori, con l’hash effettivo del registro corrente. Non attribuisce il precedente esito globale a un registro diverso. Il checkpoint viene prodotto dal CLI originale, confrontato con la sua ripresa incrementale e sottoposto alla suite corpus completa, alla validazione dei batch, alla coesistenza e al confine del pacchetto distribuito.

Nella CI ordinaria, `resume_saved_previews.mjs` prepara i soli report e marker già presenti per quel runtime. Usa i validatori originali prima di copiarli e lascia obbligatorio il controllo globale del runner. Non scrive nuovi marker o esiti positivi. Il codice di rendering e i tre protocolli che determinano i marker restano invariati.

La fase di completamento è un produttore di una candidata locale. Non possiede permessi di scrittura GitHub, non effettua merge e non distribuisce il prodotto. La ricevuta terminale effettiva, il tree pubblicato della PR di convergenza e i suoi controlli ordinari determinano il successivo esito: questa preparazione non li sostituisce.
