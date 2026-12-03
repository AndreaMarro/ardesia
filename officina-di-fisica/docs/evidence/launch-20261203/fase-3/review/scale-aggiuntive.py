#!/usr/bin/env python3
"""Ricontrolla lo stimolo C1 e misura i due tracciati C5 sui file del canone."""
import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from fractions import Fraction as F
from itertools import groupby
from pathlib import Path

sys.dont_write_bytecode = True
SHA = "62d2c03791b9bfa782383f2d3f9b5d421749b690"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("runtime", type=Path)
root = parser.parse_args().runtime.resolve()
impronte = {}


def dati(percorso):
    raw = (root / percorso).read_bytes()
    commit = subprocess.check_output(["git", "-C", str(root), "show", f"{SHA}:officina-di-fisica/{percorso}"])
    assert raw == commit
    impronte[percorso] = hashlib.sha256(raw).hexdigest()
    return raw


def massimi(svg):
    xy = [tuple(F(c) for c in point.split(",")) for point in svg.find("{*}polyline").get("points").split()]
    # Una cresta in un SVG ha y minima. Due campioni consecutivi alla stessa
    # quota sono due bordi della stessa cresta campionata.
    candidati = [(x,y) for i,(x,y) in enumerate(xy[1:-1], 1) if xy[i-1][1] >= y <= xy[i+1][1]]
    risultato = []
    for _, gruppo in groupby(enumerate(candidati), key=lambda item:item[1][0] - item[0]):
        v = [pt for _,pt in gruppo]
        assert len({y for x,y in v}) == 1
        risultato.append(((v[0][0] + v[-1][0]) / 2, v[0][1]))
    return risultato


def etichette(svg):
    return {"".join(t.itertext()): F(t.get("x")) for t in svg.findall("{*}text")}


# Calibrazione dello stimolo sintetico. Con y di schermo crescente verso il
# basso, un'etichetta +2 al di sotto dello zero ha segno fisico positivo.
durate = (3, 8)
velocita = (2, -1)
for scala in (20, -20):
    ordinate = [80 + scala * v for v in velocita]
    lette = [(y - 80) / F(scala) for y in ordinate]
    tratti = [v*t for v,t in zip(lette, durate)]
    assert tratti == [6,-8] and sum(map(abs,tratti)) == 14
dx = sum(v*t for v,t in zip(velocita, durate))
dx_con_asse_fisico_opposto = sum(-v*t for v,t in zip(velocita, durate))
assert dx == -2 and dx_con_asse_fisico_opposto == 2

records = {r["id"]:r for r in json.loads(dati("content/C5.json"))}
esempio, quesito = [records[id_] for id_ in ("C5-E001","C5-Q002")]
assert esempio["version"] == quesito["version"] == 1
assert esempio["kind"] == "example" and quesito["kind"] == "question"
figura_esempio = next(b for b in esempio["blocks"] if b["type"]=="figure")
figura_quesito, = quesito["promptBlocks"]
svg_a, svg_b = [ET.fromstring(dati("static" + b["src"])) for b in (figura_esempio, figura_quesito)]

picchi_a = massimi(svg_a)
ticks_a = etichette(svg_a)
scala_t_a = (ticks_a["1,00"] - ticks_a["0"]) / 1
periodi_a = [(b[0]-a[0]) / scala_t_a for a,b in zip(picchi_a,picchi_a[1:])]
assert periodi_a == [F(1,2),F(1,2)]
linee = [el.attrib for el in svg_a.findall("{*}line")]
zero, = [l for l in linee if l["x1"]=="84.00" and l["x2"]=="594.00"]
due_cm, = [l for l in linee if l["x1"]=="78.00" and l["x2"]=="131.00"]
y0, y2 = F(zero["y1"]), F(due_cm["y1"])
ampiezze = [(y0-y) * 2 / (y0-y2) for x,y in picchi_a]
assert all(abs(a-2)<F(1,1000) for a in ampiezze)
assert "0,50 s" in figura_esempio["text"]

picchi_b = massimi(svg_b)
marcati = [(F(el.get("cx")),F(el.get("cy"))) for el in svg_b.findall("{*}circle")]
assert marcati == picchi_b and len(marcati) == 6
ticks_b = etichette(svg_b)
tempi = [F(k.replace(",",".")) for k,v in sorted(ticks_b.items(), key=lambda item:item[1]) if v in {x for x,y in picchi_b}]
assert tempi == [F(s) for s in ("0.10","0.25","0.40","0.55","0.70","0.85")]
assert all(x2-x1 == 81 for (x1,y1),(x2,y2) in zip(picchi_b,picchi_b[1:]))
T = (tempi[-1] - tempi[0]) / (len(tempi)-1)
assert all(t2-t1 == T for t1,t2 in zip(tempi,tempi[1:])) and T == F(15,100)
dati("server/domain/assessment.py")
spec = importlib.util.spec_from_file_location("correttore", root/"server/domain/assessment.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
chiave = quesito["answer"]
assert chiave["unit"] == "s" and F(str(chiave["value"])) == T
casi = {v: mod.matches(chiave,v) for v in ["0,149","0.15","0,151","0.125","6.667"]}
assert list(casi.values()) == [True,True,True,False,False]
print(json.dumps({"prodotto":SHA, "C1_stimolo_sintetico":{"secondi":[3,8],"velocita_m_s":[2,-1],
    "spostamenti_parziali_m":[6,-8],"spostamento_m":dx,"cammino_m":14,
    "spostamento_se_si_inverte_asse_fisico_m":dx_con_asse_fisico_opposto},
    "C5-E001_v1":{"creste_x_svg":[float(x) for x,y in picchi_a],"unita_svg_per_secondo":float(scala_t_a),
    "ampiezza_misurata_dalla_polilinea_cm":float(ampiezze[0]),"ampiezza_dichiarata_cm":2,
    "periodo_s":float(periodi_a[0]),"frequenza_Hz":2,"pulsazione_rad_s":"4π"},
    "C5-Q002_v1":{"creste_x_svg":[int(x) for x,y in picchi_b],"tempi_s":[float(t) for t in tempi],
    "intervalli":len(tempi)-1,"ampiezza_intervallo_svg":81,"periodo_s":float(T),
    "frequenza_derivata_Hz":str(1/T),"incognita_valutata":"soltanto il periodo in secondi",
    "testo_alternativo_in_consegna":figura_quesito["text"],"risposte_al_correttore":casi},
    "sha256":impronte}, ensure_ascii=False,indent=2))
