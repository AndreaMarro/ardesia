# Review indipendente — proposta editoriale C2-Q071

**Esito finale:** nessun rilievo aperto. Nessun errore materiale numerico, di rapporto, di asse o di etichetta rilevato nella proposta esaminata. Testo breve e completo mantengono lo stesso vincolo di portata costante e lo stesso risultato. La precisazione editoriale sulle ipotesi, indicata sotto, è stata recepita nel README e riverificata. Questa review non approva la pubblicazione, non adotta una nuova edizione e non attesta efficacia didattica.

Reviewer: `verify_launch_learning`, 2 dicembre 2026. Perimetro: README, generatore, due SVG e PNG, CSV e calculation.json di questa cartella; controcalcolo circoscritto e confronto con la funzione pura del modello nativo. Nessuna esecuzione del banco nel browser, suite del corpus, modifica del prodotto o rigenerazione degli asset. Unico file scritto: questa review.

## Controlli eseguiti

| Aspetto | Riscontro |
|---|---|
| Algebra esatta | `Fraction(3, 2)**4 = 81/16 = 5,0625`. A Q, L e η costanti, Δp₂/Δp₁ = r₁⁴/r₂⁴; l’inversione dei raggi è spiegata correttamente. Il rapporto è adimensionale. |
| Vincolo alternativo | Con Δp fissata, gli stessi raggi danno `Fraction(2, 3)**4 = 16/81` per Q₂/Q₁. La proposta distingue chiaramente questa domanda dal quesito originale. Dimezzare il raggio a Q fissata dà 16 per il rapporto delle pressioni. |
| Sezioni | L’XML contiene cerchi principali di raggio 66 e 44, entrambi centrati a y=142: rapporto esatto 3:2, stessa scala. Le tacche radiali terminano sulle rispettive circonferenze. Le etichette 3 mm e 2 mm sono coerenti. La didascalia specifica due prove separate, non due tratti in serie. |
| Grafico | Assi x=r₂/r₁, y=Δp₂/Δp₁; curva y=x⁻⁴ decrescente. L’evidenziazione usa x=2/3 e y=81/16, con proiezioni sugli assi; riferimento (1;1) corretto. Dominio 0,5–1,5, ordinata 0–16 coerenti con il disegno. |
| CSV e coordinate SVG | 201 righe dati e 201 punti della polilinea. Errore massimo rispetto a x⁻⁴ nel CSV: 4,90×10⁻¹¹, dovuto alla serializzazione decimale; scarto verticale massimo fra CSV e SVG: 4,99×10⁻⁷ unità SVG. Il punto 2/3 è marcato separatamente con coordinate esatte prima dell’arrotondamento numerico; non è una riga della griglia uniforme del CSV. |
| Leggibilità della proposta | Visti direttamente entrambi i PNG: nessuna sovrapposizione o etichetta tagliata osservata alle dimensioni originali. Font ordinari minimi: 20 unità nella tavola delle sezioni e 18 nel grafico. `18×284/360 = 14,2` è corretto come calcolo geometrico; non è una prova della larghezza nel lettore integrato. |
| Stato e promesse | Il README e calculation.json dichiarano proposta non approvata/non pubblicata, v1 intatta, scenario sintetico e assenza di prova d’efficacia. Il raccordo al banco è dichiarato da implementare separatamente. Non ho trovato una promessa commerciale, un’approvazione DRAFT o una funzionalità già eseguita attribuite alla proposta. |

## Controprova con il modello nativo

Importato in Node, senza modificarlo, `static/js/banchi/modelli/tubo.js`; chiamata soltanto la funzione pura `solve` con parametri derivati dai suoi default e sovrascritti con `mode:'flow', flow:1, length:20, mu:4, r:3` e poi `r:2`. Q, L e viscosità sono quindi espressi nelle unità dell’interfaccia: mL/s, cm e mPa·s. La densità usata internamente per Re è 1000 kg/m³.

| Raggio | Δp, Pa | Re | Esito del confronto |
|---|---:|---:|---|
| 3 mm | 25,150410760200746 | 53,05164769729844 | Coincide con calculation.json |
| 2 mm | 127,32395447351625 | 79,57747154594766 | Coincide con calculation.json |

Il rapporto numerico del modello è 5,062499999999999, coerente con 81/16 entro aritmetica floating point. Entrambi gli input rispettano gli intervalli dei selettori nativi; il modello restituisce `laminar:true`. La lunghezza d’ingresso stimata dal modello è circa 1,59 cm in entrambi i casi, rispetto a L=20 cm: dato compatibile con lo scenario, non misura sperimentale né garanzia del profilo reale. Questo confronto è nuovo rispetto al README, che descriveva correttamente soltanto il calcolo analitico eseguito dall’autore; non va chiamato nuova esecuzione UI del banco.

## Precisazione recepita e chiusa

Nel paragrafo che elenca le ipotesi renderei espliciti **tubo rigido, raggio uniforme lungo il tratto in ciascuna prova e disposizione orizzontale**. Le prime due qualificano la geometria ideale già implicita; l’ultima chiarisce che Δp è la caduta di pressione usata nella formula senza aggiungere una differenza di quota. È coerente con la lezione L008 e con il modello nativo. Il quesito assume già valido Poiseuille, quindi questa precisazione non cambia l’algebra o i risultati: completa il livello di spiegazione promesso dal testo esteso.

**Chiusura:** il coordinatore ha aggiornato il paragrafo in «tubo rigido, diritto e orizzontale, sezione circolare e raggio uniforme lungo ciascun tratto», mantenendo le altre ipotesi. Ho riletto il testo finale e verificato che sostituire soltanto questo paragrafo con quello precedente restituisce esattamente lo SHA-256 iniziale del README. Non sono cambiati SVG, PNG, CSV, generatore o calcoli. La precisazione è risolta.

Gli SVG hanno `<title>` e `<desc>`; le alternative nel README distinguono le grandezze. Se gli asset fossero inseriti come `<img>` nel consumer, l’alternativa esposta dipenderebbe dal suo `alt`: la presenza di `<desc>` nel file esterno non è da sola una verifica del comportamento assistivo. Il README rimanda già correttamente a questa verifica e non la dichiara superata.

## Impronte della versione esaminata

SHA-256 degli otto file letti prima dei controlli:

| File | SHA-256 |
|---|---|
| `README.md` | `07d06d1631c2e85a05f182a46bda96ab1cacdc89f4495ba9d22415659498342d` |
| `generate.py` | `c68ff9fe43b1eac0bc3d3f2018415ba20c4c5e40251d9f2646a42f2ee2da487e` |
| `calculation.json` | `8d910e8f76aee5dae3813771a32e3a47349801a1076f3f7f1f1d899c237d2739` |
| `q071-sezioni.svg` | `e7a5e7dcd3b275caccaa4eff52b44df6a0b89b07d5edacbc19ca2a482ab13325` |
| `q071-pressione.svg` | `f8934d9b3f5986c132e1d1a66a9553e93902f0b59fb6bfac44f78096da24eed6` |
| `q071-pressione.csv` | `0e55b6e61456445ce8ad37009c2ae33e328d0b0dc4fb4898a16e44fc02b02e34` |
| `q071-sezioni.png` | `5b3ab049996b55363ef91dfe8fd92ba438985e22a431b52f25cb3ce018a1dd96` |
| `q071-pressione.png` | `820c02fdabcaf90b5534004a642b53dede1b550bc5de8766be4a0acbeedf3068` |

Impronte del codice nativo usato nel controcalcolo:

- `static/js/banchi/modelli/tubo.js`: `ebe96bda5301f124182d7bd6ee3042b9ecad61b46689ea26a093deac784c3cd6`.
- `static/js/banchi/misure.js`: `46c769f22651529e439b1396e59a017d2c429310b7ae59e2a9717b2ced93c66d`.

Le sette impronte degli asset, del generatore e dei calcoli restano quelle elencate. Il README finale, riletto dopo la sola precisazione sulle ipotesi, ha SHA-256 **`913586ea3c3825566621f7ac3221d49eabc52837c8d98d1231eee73ebb2564ff`**. Questo è il testo a cui si riferisce l’esito finale; l’impronta precedente nella tabella conserva la cronologia della review.
