"""Generate two original, exact figures for an unapproved Q071 editorial proposal.

No product model or content is modified. Coordinates derive from radii 3:2
and y=x**-4, under the explicitly stated constant-flow Poiseuille model.
"""
from fractions import Fraction
from pathlib import Path
import csv
import json
import math
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
INK, PAPER, GREEN, VIOLET, GRID = "#241a35", "#f8f6eb", "#176b53", "#4c2694", "#d8d6ca"


def element(parent, tag, text=None, **attrs):
    el = ET.SubElement(parent, "{" + NS + "}" + tag,
                       {key.replace("_", "-"): str(value) for key, value in attrs.items()})
    if text is not None:
        el.text = text
    return el


def start(height, title, description):
    svg = ET.Element("{" + NS + "}svg", {
        "viewBox": f"0 0 360 {height}", "width": "360", "height": str(height),
        "role": "img", "aria-labelledby": "title description",
    })
    element(svg, "title", title, id="title")
    element(svg, "desc", description, id="description")
    element(svg, "rect", x=0, y=0, width=360, height=height, fill=PAPER)
    return svg


def label(svg, x, y, value, size=20, anchor="middle", **attrs):
    return element(svg, "text", value, x=x, y=y, fill=INK,
                   font_family="Arial, sans-serif", font_size=size, text_anchor=anchor, **attrs)


def save(svg, filename):
    ET.indent(svg, space="  ")
    (ROOT / filename).write_text(ET.tostring(svg, encoding="unicode") + "\n")


ratio = Fraction(3, 2) ** 4
assert ratio == Fraction(81, 16)
assert Fraction(66, 44) == Fraction(3, 2)

svg = start(300, "Due prove a portata costante: raggi 3 e 2 millimetri",
            "Due sezioni alla stessa scala, non in serie. La seconda ha raggio due terzi della prima. "
            "A portata, lunghezza e viscosità costanti, nel modello di Poiseuille, "
            "la caduta di pressione necessaria diventa 81/16 della prima.")
label(svg, 180, 30, "La pompa mantiene Q", size=23, font_weight="bold")
for cx, radius, heading, radius_name, value in [(90, 66, "Prima", "r₁", "3 mm"), (270, 44, "Dopo", "r₂", "2 mm")]:
    label(svg, cx, 63, heading)
    element(svg, "circle", cx=cx, cy=142, r=radius, fill="#d5e7df", stroke=GREEN, stroke_width=2)
    element(svg, "circle", cx=cx, cy=142, r=3, fill=INK)
    element(svg, "line", x1=cx, y1=142, x2=cx+radius, y2=142, stroke=VIOLET, stroke_width=3)
    element(svg, "line", x1=cx+radius, y1=136, x2=cx+radius, y2=148, stroke=VIOLET, stroke_width=2)
    label(svg, cx+radius/2, 130, radius_name)
    label(svg, cx, 235, value, font_weight="bold")
label(svg, 180, 277, "Δp₂ / Δp₁ = 81/16 ≈ 5,06", size=22)
save(svg, "q071-sezioni.svg")

svg = start(356, "A portata costante la pressione varia con l'inverso della quarta potenza",
            "Ascissa r2/r1 da 0,5 a 1,5; ordinata delta p2/delta p1 da zero a sedici. "
            "La curva y=x alla meno quarta passa per (1;1) e per (2/3;81/16). "
            "Il punto del quesito è evidenziato. Entrambi gli assi sono rapporti adimensionali.")
label(svg, 180, 27, "Q, L e η costanti", size=23, font_weight="bold")
label(svg, 180, 53, "Δp₂/Δp₁ = (r₁/r₂)⁴", size=20)
left, right, top, bottom = 63, 337, 75, 277
px = lambda x: left + (x-0.5)*(right-left)
py = lambda y: bottom - y/16*(bottom-top)
for y in [0, 4, 8, 12, 16]:
    element(svg, "line", x1=left, y1=py(y), x2=right, y2=py(y), stroke=GRID, stroke_width=1)
    label(svg, left-10, py(y)+6, str(y), size=18, anchor="end")
for x, name in [(0.5, "0,5"), (Fraction(2, 3), "2/3"), (1, "1"), (1.5, "1,5")]:
    xx=px(float(x))
    element(svg, "line", x1=xx, y1=bottom, x2=xx, y2=bottom+5, stroke=INK)
    label(svg, xx, bottom+27, name, size=18)
element(svg, "path", d=f"M{left},{top}V{bottom}H{right}", fill="none", stroke=INK, stroke_width=2)
samples=[(0.5+i/200, (0.5+i/200)**-4) for i in range(201)]
element(svg, "polyline", points=" ".join(f"{px(x):.6f},{py(y):.6f}" for x,y in samples),
        fill="none", stroke=VIOLET, stroke_width=3)
x, y = float(Fraction(2, 3)), float(ratio)
element(svg, "path", d=f"M{left},{py(y)}H{px(x)}V{bottom}", fill="none", stroke=GREEN, stroke_width=1.6, stroke_dasharray="4 4")
element(svg, "circle", cx=px(x), cy=py(y), r=5, fill=GREEN)
element(svg, "path", d=f"M{px(x)+6},{py(y)-5}L163,174", fill="none", stroke=GREEN, stroke_width=1.6)
label(svg, 168, 169, "81/16 ≈ 5,06", size=19, anchor="start")
element(svg, "circle", cx=px(1), cy=py(1), r=4, fill=VIOLET)
label(svg, px(1)+11, py(1)-8, "(1; 1)", size=18, anchor="start")
label(svg, 200, 341, "Rapporto dei raggi r₂/r₁", size=20)
label(svg, 18, 176, "Δp₂/Δp₁", size=20, transform="rotate(-90 18 176)")
save(svg, "q071-pressione.svg")

with (ROOT / "q071-pressione.csv").open("w", newline="") as out:
    writer=csv.writer(out, lineterminator="\n")
    writer.writerow(["radius_ratio_r2_r1", "pressure_ratio_dp2_dp1"])
    for x,y in samples:
        writer.writerow([format(x, ".12g"), format(y, ".12g")])

physical=[]
for radius_mm in [3,2]:
    r=radius_mm/1000; q=1e-6; eta=.004; length=.2; density=1000
    dp=8*eta*length*q/(math.pi*r**4)
    re=density*(q/(math.pi*r*r))*(2*r)/eta
    physical.append({"radius_mm":radius_mm,"flow_ml_s":1,"length_cm":20,
                     "viscosity_mPa_s":4,"density_kg_m3":1000,"dp_Pa":dp,"Re":re})
assert math.isclose(physical[1]["dp_Pa"]/physical[0]["dp_Pa"],float(ratio),rel_tol=1e-14)
verification={"status":"EDITORIAL_PROPOSAL_NOT_APPROVED_NOT_PUBLISHED",
              "question":"C2-Q071 v1; future edition proposed, original unchanged",
              "exactPressureRatio":"81/16", "decimalPressureRatio":float(ratio),
              "circleRadiiSvgUnits":[66,44], "svgViewBoxWidth":360,
              "minimumOrdinaryLabelSizeSvgUnits":18,
              "effectiveMinimumAt284CssWidth":18*284/360,
              "graph":{"x":"r2/r1", "y":"dp2/dp1", "equation":"y=x**-4",
                       "rangeX":[0.5,1.5], "rangeY":[0,16], "exactHighlightedPoint":["2/3","81/16"]},
              "syntheticModelScenario":physical,
              "limitations":["Analytic calculation and original proposal only, not a product test.",
                             "No runtime model, content edition or publication record modified.",
                             "CSS width assumption is explicit; actual reader rendering remains to verify.",
                             "The physical scenario is synthetic and is not a physiological claim."]}
(ROOT / "calculation.json").write_text(json.dumps(verification,ensure_ascii=False,indent=2)+"\n")
print(json.dumps({"figures":2,"ratio":str(ratio),"scenario":physical},ensure_ascii=False))
