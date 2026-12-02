"""Prepare one unsaved editorial proposal, never a numbered edition or registry entry."""
import base64
from copy import deepcopy
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP = Path('/workspace/scratch/4b0b9a73354c/ardesia-cric-https/officina-di-fisica')
SOURCE = HERE / 'source-gold'
def sha(raw): return hashlib.sha256(raw).hexdigest()
def write(name, value): (HERE/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n')
source = next(r for r in json.loads((APP/'content/C2.json').read_text()) if r['id']=='C2-Q071')
advanced = next(r for r in json.loads((HERE/'comparison/advanced-v2-package.json').read_text())['records'] if r['id']=='C2-Q071')
candidate = deepcopy(source)
candidate.pop('version')
candidate['prompt'] = ('Una pompa mantiene costante la portata di un fluido. Lunghezza del tubo e viscosità non cambiano. '
    'Il raggio passa da 3 mm a 2 mm. Assumendo valido il modello di Poiseuille in entrambe le prove, '
    'quanto vale il rapporto tra la caduta di pressione finale e quella iniziale, Δp₂/Δp₁?')
candidate['error'] = {'category':'modello','message':'Scrivi quale variabile è fissata: qui la pompa mantiene Q costante. Isola Δp e confronta le due prove; il raggio si trova alla quarta potenza al denominatore.','target':'C2-L008'}
blocks=[]
def text(value): blocks.append({'type':'text','text':value})
def formula(value): blocks.append({'type':'formula','text':value})
def figure(name,caption): blocks.append({'type':'figure','src':'/asset/'+sha((SOURCE/name).read_bytes()),'text':caption})
text('Risposta rapida. Servono 81/16 della caduta di pressione iniziale, circa 5,06 volte. A portata costante, Δp è inversamente proporzionale alla quarta potenza del raggio.')
formula(r'\frac{\Delta p_2}{\Delta p_1}=\left(\frac{r_1}{r_2}\right)^4=\left(\frac{3}{2}\right)^4=\frac{81}{16}')
text('Il tubo si restringe: per mantenere la stessa portata la pompa deve aumentare la caduta di pressione. Il risultato, maggiore di uno, ha il verso atteso.')
text('Capisci perché. 1. Distingui ciò che imponi da ciò che cambia. La pompa fissa Q. Restano uguali anche la lunghezza L e la viscosità η. Il raggio diminuisce e la caduta di pressione necessaria è la grandezza da trovare.')
figure('q071-sezioni.svg','Due prove separate alla stessa scala: raggio iniziale 3 mm e finale 2 mm. Q, L e viscosità sono costanti; la caduta di pressione finale è 81/16 di quella iniziale. Le sezioni non sono due tratti consecutivi dello stesso tubo.')
text('2. Isola la grandezza richiesta. La legge di Poiseuille lega portata, geometria, viscosità e caduta di pressione:')
formula(r'Q=\frac{\pi r^4}{8\eta L}\,\Delta p\qquad\Longrightarrow\qquad\Delta p=\frac{8\eta LQ}{\pi r^4}')
text('Il fattore 8ηLQ/π è lo stesso nelle due prove. Quando dividi il valore finale per quello iniziale, quel fattore si semplifica:')
formula(r'\frac{\Delta p_2}{\Delta p_1}=\frac{8\eta LQ/(\pi r_2^4)}{8\eta LQ/(\pi r_1^4)}=\frac{r_1^4}{r_2^4}')
text('3. Leggi bene l’ordine del rapporto. Compare r₁/r₂, perché il raggio è al denominatore della pressione. Usare r₂/r₁ darebbe il reciproco e prevederebbe una pressione minore nel tubo più stretto, con Q invariata.')
text('4. Calcola senza calcolatrice. Prima elevi al quadrato il rapporto 3/2, poi elevi ancora al quadrato:')
formula(r'\left(\frac32\right)^2=\frac94,\qquad\left(\frac94\right)^2=\frac{81}{16}')
text('Entrambi i raggi sono espressi in millimetri: l’unità si elimina nel rapporto. Anche il rapporto delle pressioni è senza unità.')
text('5. Collega il risultato al modello. La resistenza idraulica aumenta quando il raggio diminuisce:')
formula(r'R_h=\frac{8\eta L}{\pi r^4},\qquad\Delta p=R_hQ')
text('In queste due prove R_h aumenta di 81/16. Per far passare lo stesso volume di fluido ogni secondo, serve un aumento dello stesso fattore di Δp. La sola riduzione dell’area non basta a ricavare questo risultato: la quarta potenza appartiene al modello di moto viscoso nel tubo.')
figure('q071-pressione.svg','Rapporto delle cadute di pressione in funzione del rapporto dei raggi, a portata costante. Curva y = x⁻⁴; punto del quesito (2/3; 81/16) e controllo (1; 1). Entrambi gli assi sono adimensionali.')
text('Come leggere il grafico. In ascissa c’è x = r₂/r₁, in ordinata y = Δp₂/Δp₁. Il punto del quesito è (2/3; 81/16). Il punto (1; 1) è il controllo: se il raggio non cambia, non cambia la caduta richiesta. Qui la curva è decrescente.')
text('Controlla il tuo ragionamento. Se hai ottenuto 16/81, controlla quale rapporto è richiesto e quale variabile la pompa mantiene fissa. Quel numero da solo non rivela il ragionamento che hai seguito.')
text('Se hai usato 9/4, il quadrato descrive il rapporto inverso delle aree; nel modello di Poiseuille la resistenza dipende dalla quarta potenza. Se hai usato 3/2, hai trattato come lineare una dipendenza che qui non lo è.')
text('Se hai previsto che Q diminuisca, stai considerando un confronto diverso: quello a Δp fissata. In questo quesito la pompa impone invece Q costante.')
text('Dove vale il modello. Il confronto richiede tubo rigido, diritto e orizzontale, sezione circolare e raggio uniforme lungo ciascun tratto, condizioni stazionarie, flusso laminare pienamente sviluppato, fluido newtoniano incomprimibile e aderenza alla parete. Il risultato non si estende automaticamente a una situazione che esce da queste ipotesi.')
text('Consolida il procedimento. Mantieni Q, L e η costanti e dimezza il raggio. Prima di leggere il conto, chiediti se la caduta di pressione deve aumentare o diminuire. Il rapporto richiesto è 16:')
formula(r'\frac{\Delta p_2}{\Delta p_1}=\left(\frac{r_1}{r_1/2}\right)^4=2^4=16')
text('Cambia una condizione. Torna ai raggi 3→2 mm, ma questa volta mantieni Δp costante: ora cambia Q. È il tipo di confronto trattato nella lezione e nell’esempio «Mezzo raggio, nuova portata». Con gli stessi raggi di questo quesito, il rapporto delle portate diventa:')
formula(r'\left.\frac{Q_2}{Q_1}\right|_{\Delta p\,\mathrm{costante}}=\left(\frac{r_2}{r_1}\right)^4=\left(\frac23\right)^4=\frac{16}{81}')
text('Prima di confrontare due prove, dichiara sempre quale grandezza controlli. Nell’esempio della lezione il raggio è invece dimezzato e si trova Q₂/Q₁ = 1/16: cambiano sia il vincolo rispetto alla pompa sia il rapporto numerico dei raggi.')
candidate['blocks']=blocks
write('candidate-Q071.json',candidate)
write('comparison/canonical-v1-Q071.json',source)
write('comparison/advanced-v2-Q071.json',advanced)
fields=sorted(set(source)|set(advanced)|set(candidate))
write('comparison/field-comparison.json',[{'field':key,'canonicalV1':source.get(key),'advancedDraftV2':advanced.get(key),'goldUnversioned':candidate.get(key),'goldMatchesCanonical':source.get(key)==candidate.get(key),'goldMatchesAdvanced':advanced.get(key)==candidate.get(key)} for key in fields])
assets=[{'id':sha((SOURCE/name).read_bytes()),'name':name,'mime':'image/svg+xml','data':base64.b64encode((SOURCE/name).read_bytes()).decode()} for name in ['q071-sezioni.svg','q071-pressione.svg']]
write('candidate-assets.json',assets)
write('proposal-status.json',{
 'status':'UNSAVED_UNREGISTERED_EDITORIAL_PROPOSAL','recordId':'C2-Q071','assignedEdition':None,
 'canonicalCommit':'3c31fe930efe7ab6cc62a15d8894df9735bdc234','advancedCommit':'4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa','goldSourceCommit':'f7d8da4ad21161af299565cb665bf387a2802b70',
 'decision':'Keep canonical numeric response, ID and family; recover through C2-L008; reconcile with existing advanced v2 before adoption.',
 'sourceAdaptation':'Student-facing explanation transcribed into native text/formula/figure blocks; editorial instructions, generation metadata and future integration promises excluded.',
 'baseVersionPolicy':'Read current author export/item at adoption; this unversioned record never assigns or reserves v2.',
 'scientificReview':'NOT_RUN_FOR_THIS_COMPLETE_RECORD','pedagogicalEfficacy':'NOT_RUN','humanApproval':'NOT_RUN','publicationAction':'NONE',
 'acceptanceScope':'A new private author preview and schema/formula checks; previous corpus CI and scientific reviewed signatures are not inherited.'})
print(json.dumps({'record':candidate['id'],'blocks':len(blocks),'formulas':sum(b['type']=='formula' for b in blocks),'figures':sum(b['type']=='figure' for b in blocks),'assignedEdition':None}))
