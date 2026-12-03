#!/usr/bin/env python3
"""Ricontrolla i due richiami e il grafico p–T sulle ricevute del consumer."""
import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from fractions import Fraction as F
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("runtime", type=Path)
p.add_argument("diario", type=Path)
p.add_argument("regia", type=Path)
args = p.parse_args()
catalogo = {}
for corso in ("C2", "C3"):
    for r in json.loads((args.runtime / "content" / (corso + ".json")).read_bytes()):
        catalogo[r["id"]] = r
diario = json.loads(args.diario.read_bytes())
regia = json.loads(args.regia.read_bytes())
forze = 1000 * 10 * F(200, 10**6) - F("0.12") * 10
due_liquidi = 60 * F("1.0") + 40 * F("0.8")
for id_, valore in (("C2-Q033", forze), ("C2-Q038", due_liquidi)):
    assert catalogo[id_]["version"] == 1
    assert F(str(catalogo[id_]["answer"]["value"])) == valore
z = {s["caso"]:s["scheda"]["osservato"] for s in diario["osservazioni"] if s["scheda"]}
prima = z["terza famiglia autonoma un secondo prima della soglia"]
soglia = z["ulteriore famiglia autonoma esattamente dopo 72 h"]
aiuto = z["controllo del falso positivo, risposta assistita esattamente dopo 72 h"]
assert prima["delayedAt"] is None and prima["reviewedAt"] is None
assert soglia["due"] - soglia["transferAt"] == 3 * 86400
assert soglia["delayedAt"] == soglia["due"] == soglia["reviewedAt"]
assert aiuto["reviewedAt"] == aiuto["due"] and aiuto["delayedAt"] is None and aiuto["assistedAfter"] == 1
q = catalogo["C3-Q019"]
assert q["version"] == 1 and q["answer"]["value"] == "Quella del volume V"
figura = q["promptBlocks"][0]
file = args.runtime / "static" / figura["src"].lstrip("/")
svg = ET.fromstring(file.read_bytes())
paths = [v for v in svg if v.tag.endswith("}path") and v.get("fill") == "none"]
coords = [list(map(float, re.findall(r"[\d.]+", v.get("d")))) for v in paths]
assert len(coords) == 2 and coords[0][:2] == coords[1][:2]
pendenze = [(y0-y1)/(x1-x0) for x0,y0,x1,y1 in coords]
relazione = pendenze[0] / pendenze[1]
assert abs(relazione - 2) < .003
log = next(f for f in regia["figure"] if f["id"] == "C3-Q019")
assert log["sha256"] == hashlib.sha256(file.read_bytes()).hexdigest() and log["lines"] == coords
assert all(abs(a-b)<1e-12 for a,b in zip(pendenze,log["slopes"]))
prima_prova = next(f for f in regia["prove"] if f["id"] == q["id"])
assert prima_prova["beforeFeedback"] == 0 and prima_prova["stored"] == {"correct":True,"aided":False,"hints":0}
print(json.dumps({"forza_esterna_verso_il_basso_N":float(forze), "massa_fra_due_liquidi_g":float(due_liquidi),
                  "richiamo_ore_dopo_trasferimento":72, "anticipato_riconosciuto":False,
                  "assistito_ripasso":True, "assistito_trasferimento_differito":False,
                  "C3-Q019": {"edizione":q["version"],"rapporto_pendenze_fisico":2,
                  "rapporto_nel_disegno":relazione,"quote":coords,"alt_consegna":figura["text"],
                  "larghezza_disegno_a_320_css_px":log["rendered"][0],"esito":prima_prova["stored"]}},
                 ensure_ascii=False,indent=2))
