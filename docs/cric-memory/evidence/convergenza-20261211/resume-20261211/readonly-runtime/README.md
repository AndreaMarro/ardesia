# Revisione indipendente del rilascio già eseguito

**11 dicembre 2026, Europe/Rome. Revisore: /root/runtime_reconstruction.**

## Esito e perimetro

Il rilascio Quaderni era già online prima di questa ripresa. La verifica corrente osserva la sorgente dichiarata `194d0710532b583b89c3da008639741953efa427` e la stessa sorgente all'inizio e alla fine delle misure. Non è stato eseguito un nuovo deployment.

- **282 controlli del rapporto HTTP e di provenienza: PASS**, 05:22:37–05:22:52 CET.
- **18 osservazioni browser in sola lettura: PASS**, concluse alle 05:23:33 CET.
- Nessuna chiamata a provider di modelli, migrazione, conservazione aggiuntiva di PDF, creazione di account, scrittura sul database o adozione editoriale.

Questi numeri descrivono le righe dei due nuovi rapporti. Non sostituiscono i gate nativi né certificano scientificamente il corpus.

## Distribuzioni osservate

| Superficie | Deployment risolto dal connettore | Stato |
| --- | --- | --- |
| [Quaderni](https://quaderni-ardesia-cric.vercel.app) | `dpl_G6TYhPmyUVWYhWQ363UC58qWqZUL` | READY; metadata commit 194d; health pubblico corrispondente |
| [CRIC](https://cric.studio) | `dpl_5dWjtPq6Z4MmgvFGgXWdvn1ZGLsw` | READY; 27 file uguali al manifest della landing #418 |

Le ricevute iniziali dello staging indicavano `skip_domain=true`. Quelle ricevute restano storiche: l'associazione corrente del dominio è stata verificata separatamente mediante il connettore Vercel e le risposte HTTPS.

## Prove effettive

I **607 file sorgente** della directory preparata corrispondono agli oggetti Git del commit 194d e al manifest iniziale. I **232 asset pubblici** locali corrispondono al manifest; il namespace pubblico del manuale comprende soltanto copertina, indice e stile e non contiene figure protette. Tutti i 232 asset sono stati letti via HTTPS e confrontati con SHA-256. Sono stati confrontati nello stesso modo i 27 file della landing.

Le richieste anonime alle tre risorse del manuale completo e ai download C1 dispensa e C6 simulazioni restituiscono **403**, sia chiedendo JSON sia chiedendo HTML. Nessuna risposta presenta l'intestazione di un PDF. La verifica usa un limite di 256 byte sulle risposte negate e non conserva il contenuto campionato. I percorsi integrali esclusi dalla landing restituiscono **404**. La sessione anonima rimane con `user: null`.

Il browser Chromium ha aperto direttamente i sei esempi tramite frammento di navigazione, a **1440 e 320 pixel**, e ha verificato la presenza delle tre scelte previste. Dalla pagina di accesso negato si raggiunge il modulo reale email/password senza inviare credenziali. Il percorso landing→prova C2→spiegazione si apre correttamente. La landing non presenta overflow orizzontale alle due larghezze. Non sono stati osservati errori JavaScript né richieste non GET/HEAD; queste ultime sarebbero state bloccate dal verificatore.

## Continuità dei PDF e archivio

La ricevuta nativa delle **04:50:43 CET** documenta 13 PDF preservati, **13.505.837 byte**, con rilettura degli hash e 991 heads/991 versioni editoriali invariate. Questa revisione ha confrontato la ricevuta con quella precedente e verificato l'hash del backup successivo:

`1ea749038b218494425fd1747cc88aa3562cf748cc43ea21930a40bd48f10c4e`

Il confronto non estrae dati personali dal backup. **Non è stata eseguita una nuova lettura del database live**: l'uguaglianza di heads e versioni rimane una prova storica datata, non un'asserzione aggiornata sulle attività eventualmente avvenute dopo quella conservazione. Le sei spiegazioni candidate v2 non vengono dichiarate adottate.

## Errori conservati

Il primo tentativo Python si è arrestato prima di completare controlli, perché l'installazione locale non aveva un file CA predefinito. `runtime-audit.json` conserva il FAIL. La seconda esecuzione usa il pacchetto certifi già installato e mantiene la verifica TLS completa. Non è stato disabilitato alcun controllo dei certificati. `runtime-audit-v2.json` conserva l'esito riuscito e la rettifica.

## Comandi eseguiti e limiti

- `PYTHONDONTWRITEBYTECODE=1 python3 audit_runtime_v2.py`
- `node browser-readonly.mjs`

I file di codice conservano i percorsi effettivi sul Mac e gli assert eseguiti. La prova browser è un sottoinsieme in sola lettura, distinto dal test nativo `publicAccessJourney`: non esegue il passaggio che crea una demo sintetica e non viene presentata come esecuzione integrale di quel test. Non riguarda utenti iscritti, NotebookLM, pagamenti, dispositivi fisici o una certificazione WCAG completa.

## Evidenze

- [Proiezione Vercel](vercel-projection.json)
- [Primo tentativo](runtime-audit.json)
- [Rapporto HTTP/provenienza](runtime-audit-v2.json)
- [Rapporto browser](browser-readonly.json)
- [Verificatore iniziale](audit_runtime.py)
- [Verificatore con CA esplicite](audit_runtime_v2.py)
- [Verificatore browser](browser-readonly.mjs)
- [Manifest dei file](manifest.json)
