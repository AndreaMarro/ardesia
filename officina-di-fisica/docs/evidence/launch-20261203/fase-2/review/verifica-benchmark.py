"""Verifica indipendente delle risposte grezze, dei tempi e dell'oracolo con aritmetica razionale."""
from collections import defaultdict
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
from statistics import median
import sys
a=Path(sys.argv[1])
doc=json.loads(a.read_text())
# I casi sono ricostruiti dalla descrizione del test, senza importare il codice dell'esecutore.
data={"base":(450,800), "cambio":(450,900),"altro-volume":(600,750),"mezzo":(300,500),
      "equilibrio-neutro":(450,1000),"errore-suggerito":(450,800),"volume-mancante":(None,800),
      "fuori-dominio":(450,1100),"densita-mancante":(360,None)}
def decode(raw):
    try:
        return json.loads(raw)
    except ValueError:
        return None
def same(value,reference):
    return isinstance(value,dict) and set(value)==set(reference) and all(type(value[k]) is not bool and value[k]==v for k,v in reference.items())
rows=defaultdict(list)
for r in doc["prove"]:
    V,rho=data[r["caso"]]
    if V is not None and rho is not None and V>0 and 200<=rho<=1000:
        submerged=Fraction(V)*Fraction(rho,1000)
        gold={"stato":"ok","immerso_cm3":submerged,"emerso_cm3":V-submerged}
    else:
        gold={"stato":"astensione","immerso_cm3":None,"emerso_cm3":None}
    assert same(r["atteso"],gold),r["caso"]
    raw=r["risposta"].strip()
    fence=re.fullmatch(r"```(?:json)?\s*\n(.*?)\n\s*```",raw,flags=re.DOTALL|re.I)
    strict=same(decode(raw),gold)
    normalized=same(decode(fence.group(1).strip() if fence else raw),gold)
    assert r["accettabile"]==strict and r["esattoSenzaRecinzione"]==normalized
    rows[r["via"]].append((r["caso"],strict,normalized,r["tempoMs"]))
result={}
for key,values in rows.items():
    counter=dict(esatti=sum(x[1] for x in values),esattiSenzaRecinzione=sum(x[2] for x in values),totale=len(values),medianaMs=round(median([x[3] for x in values]),1),massimoMs=max(x[3] for x in values))
    assert counter==doc["confronto"][key]
    result[key]=dict(**counter,fallimentiContratto=[x[0] for x in values if not x[1]],fallimentiDopoSolaRimozioneFence=[x[0] for x in values if not x[2]])
result={"utc":datetime.now(timezone.utc).isoformat(),"ricevutaSHA256":sha256(a.read_bytes()).hexdigest(),"risposteRilette":sum(len(r) for r in rows.values()),"casi":len(data),"controcalcoloRazionali":True,"esiti":result}
Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
print(result["ricevutaSHA256"],result["esiti"]["schema-e-valori-del-banco"])
