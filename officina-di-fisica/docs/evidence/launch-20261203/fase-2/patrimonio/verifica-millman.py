"""Ricontrolla tre derivazioni del medesimo circuito DC sul commit pubblico ispezionato."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
import urllib.request

rev = 'b35a8b5da061'
m = json.load(urllib.request.urlopen('https://api.github.com/repos/AndreaMarro/kirchhoff/commits/'+rev))
base = 'https://raw.githubusercontent.com/AndreaMarro/kirchhoff/'+m['sha']+'/web/public/lessons/'
rows = []
for method in ['millman','nodal','superposition']:
    url = base+'due-generatori-'+method+'.json'
    data = urllib.request.urlopen(url).read()
    v = json.loads(data)
    net = {parts[0]:parts[1:] for l in v['netlist'].splitlines() if (parts:=l.split())}
    # Collegamenti e orientamenti del caso specifico; una topologia differente richiede una nuova prova.
    assert {k:val[:2] for k,val in net.items() if k!='?'} == {'V1':['1','0'],'R1':['1','2'],'R2':['2','0'],'V2':['3','0'],'R3':['3','2']}
    assert net['?']==['current','R2']
    E1,R1,R2,E2,R3=[Fraction(net[x][2]) for x in ['V1','R1','R2','V2','R3']]
    potential=(E1/R1+E2/R3)/(1/R1+1/R2+1/R3)
    current=potential/R2
    assert v['answer']['exact']==str(current) and v['answer']['unit']=='A' and v['answer']['reference']=='2 → 0'
    rows.append({'metodo':method,'url':url,'sha256':hashlib.sha256(data).hexdigest(),'passaggi':len(v['steps']),'unita':'A','correnteEsatta':str(current),'verso':'2 → 0','valutazioneDelDonatore':v['verification'],'sourceShaInterna':v['source_sha']})
Path(sys.argv[1]).write_text(json.dumps({'commit':m['sha'],'nodo2Volt':str(potential),'correnteR2Ampere':str(current),'fonti':rows,'perimetro':'Ricalcolo razionale della netlist e confronto dei tre artefatti versionati. Nessun porting, test del backend o prova di apprendimento.'},ensure_ascii=False,indent=2)+'\n')
print([r['passaggi'] for r in rows],str(current))
