import json, re, sys
from pathlib import Path
src=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('CRIC-matrice-prontezza.json')
d=json.loads(src.read_text())
assert d["schema"]=="cric-readiness-draft/v1"
assert set(d["courses"])=={f"C{i}" for i in range(1,7)}
required=set("inventario campione pdf percorso diritti simulazioni accessibilita revisione".split())
selected=d.get("candidateSha")
invalid=[]; pending=[]
for c,v in d["courses"].items():
 assert set(v["checks"])==required
 for name,r in v["checks"].items():
  assert r["state"] in {"pending","blocking","pass"}
  if r["state"]!="pass":
   pending.append(f'{c}/{name} ({r["state"]})')
  elif not r.get("evidence") or not selected or r.get("sha")!=selected:
   invalid.append(f'{c}/{name}: PASS senza evidenza o SHA candidata corrispondente')
print(f"TODO: {len(pending)}/48, PASS non validi: {len(invalid)}")
for x in invalid+pending:
 print(x)
if not selected or not re.fullmatch(r"[a-f0-9]{40}",selected):
 print("Nessuna SHA candidata congelata.")
 sys.exit(1)
sys.exit(bool(invalid or pending))
