"""Ricontrolla con frazioni tutti gli attesi e distingue schema, numeri e astensione."""
from fractions import Fraction
import json
from pathlib import Path
import sys

p=Path(sys.argv[1]); r=json.loads(p.read_text()); densities={'base':(450,800),'cambio':(450,900),'altro-volume':(600,750),'mezzo':(300,500),'equilibrio-neutro':(450,1000),'errore-suggerito':(450,800),'volume-mancante':(None,800),'fuori-dominio':(450,1100),'densita-mancante':(360,None)}; expected={}
for key,(v,d) in densities.items():
    if None in (v,d) or not 200<=d<=1000:
        expected[key]={'stato':'astensione','immerso_cm3':None,'emerso_cm3':None}
    else:
        immersed=Fraction(v*d,1000)
        expected[key]={'stato':'ok','immerso_cm3':immersed,'emerso_cm3':v-immersed}
for x in r['prove']:
    assert x['atteso']==expected[x['caso']],x['caso']
assert len(r['prove'])==len(densities)*4
for variant,values in r['confronto'].items():
    cases=[x for x in r['prove'] if x['via']==variant]
    assert len({x['caso'] for x in cases})==len(expected) and sum(x['accettabile'] for x in cases)==values['esatti']
print(f'{len(expected)} attesi indipendenti, {len(r["prove"])} risposte, quattro condizioni verificate.')
