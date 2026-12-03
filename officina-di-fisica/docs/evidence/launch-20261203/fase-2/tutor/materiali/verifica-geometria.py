"""Controllo indipendente della geometria degli SVG compilati, non dei soli dati sorgente."""
from pathlib import Path
import json, re, sys
import xml.etree.ElementTree as ET
p=Path(sys.argv[1]); ns={'s':'http://www.w3.org/2000/svg'}

def rect(root,i):
    g=next(g for g in root.findall('.//s:g',ns) if g.get('id')==f'patch_{i}'); d=g.find('s:path',ns).get('d');xy=[tuple(map(float,p)) for p in re.findall(r'[ML]\s*([-\d.]+)\s+([-\d.]+)',d)]
    return (min(x for x,y in xy),min(y for x,y in xy),max(x for x,y in xy),max(y for x,y in xy))
rows=[]
for m in ('figura','passo','margine'):
 for rho in [800,900]:
  for stato in ('misura','previsione'):
   name=f'{m}-{rho}-{stato}.svg';t=ET.parse(p/name)
   texts=[x.text for x in t.findall('.//s:text',ns)]
   if m=='figura':
    _,up,_,down=rect(t,3);_,water,_,bottom=rect(t,4);f=(bottom-water)/(down-up);method='altezza zona immersa / altezza blocco, coordinate vettoriali'
   elif m=='passo':
    parts=[g.find('s:path',ns) for g in t.findall('.//s:g',ns) if re.fullmatch(r'patch_([2-9]|10|11)',g.get('id',''))];assert len(parts)==10;counts=sum('fill: url(' in q.get('style') for q in parts);f=counts/10;method='celle tratteggiate / dieci celle uguali'
   else:
    x0,_,x1,_=rect(t,2);x2,_,x3,_=rect(t,3);assert abs(x1-x2)<0.001;f=(x1-x0)/(x3-x0);method='lunghezza primo tratto / barra cumulativa, con estremi contigui'
   assert abs(f-rho/1000)<.00001,(name,f)
   rows.append({'file':name,'metodo':method,'frazioneMisurata':round(f,6),'frazioneAttesa':rho/1000,'titoliFigura':texts})
Path(sys.argv[2]).write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
