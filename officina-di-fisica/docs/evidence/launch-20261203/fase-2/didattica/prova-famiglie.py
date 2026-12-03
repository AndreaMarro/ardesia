"""Confronta le edizioni distribuite e le regole del diario nella sola effimera installazione indicata."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from xml.etree import ElementTree

root = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
sys.dont_write_bytecode = True
sys.path.insert(0, str(root))
with tempfile.TemporaryDirectory(prefix="cric-f2-famiglie-") as directory:
    os.environ.update(ASTRA_DATA=directory, ASTRA_HOSTED="0", ASTRA_EXTENSIONS=str(Path(directory) / "plugins"))
    from server.store import initialize, connect, published
    from server.domain.error_diary import choose_retest, follow_up, recommendation, DAY
    initialize()
    with connect(readonly=True) as db:
        records = published(db)
by_id = {r["id"]: r for r in records}
study = [r for r in records if r["kind"] == "question" and not r.get("exam")]
groups = defaultdict(list)
for item in study:
    groups[item["skill"]].append(item)
courses = {}
for course in sorted({q["course"] for q in study}):
    subset = [q for q in study if q["course"] == course]
    pairs = Counter((q["skill"], q["family"]) for q in subset)
    skills = sorted({q["skill"] for q in subset})
    family_counts = {skill:len({q["family"] for q in groups[skill]}) for skill in skills}
    courses[course] = {"quesitiPropri": len(subset), "obiettiviPropri": len(skills), "coppieSkillFamiglia":len(pairs),
                       "famiglieConUnSoloQuesito":sum(v == 1 for v in pairs.values()), "famigliePerObiettivo":family_counts}
def event(key, days, correct, aided=False, seq=0):
    return {"id":key, "family":by_id[key]["family"], "stamp":int(days*DAY), "seq":seq, "correct":correct, "aided":aided}
origin = event("C2-Q034", 0, False)
variants = {
    "soloErrore": [],
    "rispostaGiustaAssistita": [event("C2-Q036", 1, True, True)],
    "rispostaGiustaAutonoma": [event("C2-Q036", 1, True)],
    "altraFamigliaUnSecondoPrima": [event("C2-Q036", 1, True), {**event("C2-Q039",4,True), "stamp": 4*DAY-1}],
    "altraFamigliaAllaSoglia": [event("C2-Q036", 1, True), event("C2-Q039",4,True)],
    "assistenzaAllaScadenza": [event("C2-Q036",1,True),event("C2-Q039",4,True,True)]
}
scenarios = {}
for name, extra in variants.items():
    observed = follow_up(origin, [origin,*extra])
    assert (observed["delayedAt"] is not None) == (name == "altraFamigliaAllaSoglia")
    scenarios[name] = {"risposteSintetiche":[origin["id"],*[e["id"] for e in extra]], "esitoDelDiario": observed,
                    "proposta5min":recommendation(observed, 1, False, 5, max([origin["stamp"],*[e["stamp"] for e in extra]]))["step"],
                    "proposta15min":recommendation(observed, 1, False, 15, max([origin["stamp"],*[e["stamp"] for e in extra]]))["step"]}
choices = {}
for original in ("C2-Q034", "C3-Q014", "C6-Q003"):
    item=by_id[original]
    pool=groups[item["skill"]]
    selected=choose_retest(item,pool,{original},{item["family"]})
    exhausted=choose_retest(item,pool,{q["id"] for q in pool},{q["family"] for q in pool})
    choices[original]={"primoRetest":selected["id"],"idSeTuttiVisti":exhausted["id"],"frescoSeTuttiVisti":False}
fig="/figures/C2-spinta.svg"
svg=ElementTree.parse(root/"static"/fig.lstrip("/"))
ns={"svg":"http://www.w3.org/2000/svg"}
block=next(e for e in svg.findall("svg:rect",ns) if e.attrib.get("x")=="135")
surface=next(e for e in svg.findall("svg:line",ns) if e.attrib.get("x1")=="66")
height=int(block.attrib["height"]); underwater=int(block.attrib["y"])+height-int(surface.attrib["y1"])
uses=sorted(r["id"] for r in records if any(b.get("src")==fig for b in [*r.get("blocks",[]),*r.get("promptBlocks",[])]))
physics=[]
for density in [800,900]:
    fraction=Fraction(density,1000); immersed=450*fraction
    physics.append({"densitaBlocco":density,"frazioneImmersa":str(fraction),"cm3Immersi":float(immersed),"cm3Emersi":float(450-immersed),
                    "puntiPercentualiDa25":float(100*fraction-25),"variazionePercentualeRelativaDa25":float((100*fraction-25)*100/25)})
out.write_text(json.dumps({"utc":datetime.now(timezone.utc).isoformat(),"product":subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip(),
    "criterio":"server.store.published su SQLite locale appena inizializzato. Solo quesiti con kind=question e senza exam. C6 è contato per proprietà, senza duplicare gli inclusi.",
    "edizioniPubblicate":len(records),"quesitiOrdinari":len(study),"improntaCoppieConQuesito":sha256(json.dumps(sorted((q["id"],q["version"],q["skill"],q["family"]) for q in study)).encode()).hexdigest(),
    "corsi":courses,"diario":"Input in giorni sintetici a partire da zero. Chiamate dirette alla policy Fisica, nessuna prestazione studentesca.",
    "scenari":scenarios,"scelta":choices, "figura":{"path":fig,"altezzaTotale":height,"altezzaImmersa":underwater,"frazioneDisegnata":str(Fraction(underwater,height)),"riusiInBlocchi":uses},
    "calcoliIndipendenti":physics}, indent=2,ensure_ascii=False)+"\n")
print(len(records),len(study),len(groups),courses["C6"],uses,scenarios["assistenzaAllaScadenza"])
