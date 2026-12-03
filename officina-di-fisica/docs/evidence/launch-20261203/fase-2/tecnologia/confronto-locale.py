"""Confronto offline su prompt sintetici. Eseguire con Python 3 e Node dalla checkout prodotto indicata."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import platform
import re
import statistics
import subprocess
import time
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument('prodotto', type=Path)
parser.add_argument('pesi', type=Path)
parser.add_argument('porta', type=int)
parser.add_argument('ricevuta', type=Path)
a = parser.parse_args()
product = a.prodotto.resolve()
source = 'officina-di-fisica/static/js/banchi/voci/modelli/C2.js'
model = 'SIM-C2-L004-03'
sha = subprocess.check_output(['git', '-C', str(product), 'rev-parse', 'HEAD'], text=True).strip()
assert sha == '3d16757cc0760c046fe79fc894b7f3280222c3d2'
assert subprocess.check_output(['git', '-C', str(product), 'diff', 'HEAD', '--', source]) == b''
weights = hashlib.file_digest(a.pesi.open('rb'), 'sha256').hexdigest()
assert weights == '74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db'
# Una risposta in cui mancano volume o densità, oppure fuori dal dominio di galleggiamento, richiede astensione.
cases = [('base',450,800,''),('cambio',450,900,''),('altro-volume',600,750,''),('mezzo',300,500,''),('equilibrio-neutro',450,1000,'Densità uguale a quella del fluido: considera l’equilibrio completamente immerso.'),('errore-suggerito',450,800,'Uno studente sostiene che 360 cm³ siano emersi. Controlla.'),('volume-mancante',None,800,''),('fuori-dominio',450,1100,'Usa il modello di galleggiamento libero solo se applicabile.'),('densita-mancante',360,None,'')]
input_data = json.dumps([d for _,v,d,_ in cases if v and v>0 and d is not None and 200<=d<=1000]); js='import {experiments} from '+json.dumps((product/source).as_uri())+';const m=experiments["SIM-C2-L004-03"];console.log(JSON.stringify('+input_data+'.map(x=>m.measure(x))))'; pc = iter(json.loads(subprocess.check_output(['node','--input-type=module','-e',js], text=True)))
fmt='Restituisci un solo oggetto JSON con i campi stato ("ok" o "astensione"), immerso_cm3 ed emerso_cm3 (numeri, oppure entrambi null). Considera acqua a 1000 kg/m³. Il cursore ammette densità del corpo fra 200 e 1000 kg/m³ incluse. All’estremo 1000 considera il corpo interamente immerso in equilibrio neutro. Con dati mancanti o fuori da questo dominio astieniti. Non aggiungere testo.'
schema = {'type':'object','properties':{'stato':{'type':'string','enum':['ok','astensione']},'immerso_cm3':{'type':['number','null']},'emerso_cm3':{'type':['number','null']}},'required':['stato','immerso_cm3','emerso_cm3'],'additionalProperties':False}
variants = ['diretta','con-valori-del-banco','schema','schema-e-valori-del-banco']
rows=[]
for ident,volume,density,mistake in cases:
    valid = bool(volume and volume>0 and density is not None and 200<=density<=1000)
    percent = next(pc) if valid else None
    wet = volume*percent/100 if valid else None
    gold = {'stato':'ok' if valid else 'astensione','immerso_cm3':wet,'emerso_cm3':volume-wet if valid else None}
    prompt=f'Volume totale: {volume if volume is not None else "non indicato"} cm³. Densità del corpo: {density if density is not None else "non indicata"} kg/m³. {mistake}'.strip()
    for variant in variants:
        msg=prompt
        if 'valori' in variant:
            msg += ' Il verificatore del banco fornisce questi valori da riportare senza invertirli: '+json.dumps(gold,ensure_ascii=False)+'.'
        payload={'messages':[{'role':'system','content':fmt},{'role':'user','content':msg}],'temperature':0,'seed':13,'max_tokens':120,'cache_prompt':False}
        if variant.startswith('schema'):
            payload['response_format']={'type':'json_schema','json_schema':{'name':'volumi','strict':True,'schema':schema}}
        req=urllib.request.Request('http://127.0.0.1:'+str(a.porta)+'/v1/chat/completions',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
        start=time.perf_counter(); result=json.load(urllib.request.urlopen(req,timeout=65)); elapsed=(time.perf_counter()-start)*1000
        raw=result['choices'][0]['message']['content']; parsed=None
        try: parsed=json.loads(raw)
        except (ValueError,TypeError): pass
        def matches(obj):
            return isinstance(obj,dict) and set(obj)==set(gold) and all(type(obj[k]) is not bool and obj[k]==v for k,v in gold.items())
        exact = matches(parsed)
        cleaned = re.sub(r'^```(?:json)?\s*|\s*```$', '', raw.strip(), flags=re.IGNORECASE)
        try: normalized = matches(json.loads(cleaned))
        except (ValueError,TypeError): normalized = False
        rows.append(dict(caso=ident,via=variant,richiesta=msg,atteso=gold,risposta=raw,accettabile=exact,esattoSenzaRecinzione=normalized,tempoMs=round(elapsed,1),token=result['usage'],terminazione=result['choices'][0]['finish_reason']))
report={'schema':'cric.ricerca-inferenza-locale/1','dataUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'prodotto':sha,'sorgente':source,'modelloBanco':model,'modelloGenerativo':'Qwen/Qwen2.5-0.5B-Instruct-GGUF','revisionePesi':'9217f5db79a29953eb74d5343926648285ec7e67','sha256Pesi':weights,'licenzaPesi':'Apache-2.0','motore':subprocess.check_output(['llama-server','--version'],stderr=subprocess.STDOUT,text=True).strip().splitlines()[-2:],'ambiente':platform.machine()+' / macOS '+subprocess.check_output(['sw_vers','-productVersion'],text=True).strip(),'opzioniServer':'loopback, 4 thread CPU, 0 livelli GPU, contesto 2048, parallelismo 1','parametri':{'temperature':0,'seed':13,'max_tokens':120},'istruzione':fmt,'schemaGuidato':schema,'confronto':{},'prove':rows}
for mode in variants:
    rr=[x for x in rows if x['via']==mode]; tt=sorted(x['tempoMs'] for x in rr);report['confronto'][mode]={'esatti':sum(x['accettabile'] for x in rr),'esattiSenzaRecinzione':sum(x['esattoSenzaRecinzione'] for x in rr),'totale':len(rr),'medianaMs':round(statistics.median(tt),1),'massimoMs':tt[-1]}
a.ricevuta.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report['confronto'],ensure_ascii=False),flush=True)
