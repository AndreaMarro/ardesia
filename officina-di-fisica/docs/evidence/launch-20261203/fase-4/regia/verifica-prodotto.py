"""Verifiche locali della stessa revisione usata dal lettore e dal pacchetto statico."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("app", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
app = args.app.resolve()
out = args.output.resolve()
out.mkdir(parents=True, exist_ok=True)

def git(*args):
    return subprocess.check_output(["git", "-C", app, *args], text=True).strip()

if git("status", "--porcelain", "--untracked-files=normal", "--", "."):
    raise SystemExit("Per attribuire il risultato alla SHA occorre un checkout del prodotto pulito.")
result = {"sha":git("rev-parse","HEAD"), "tree":git("rev-parse","HEAD^{tree}"),
          "utc":datetime.datetime.now(datetime.timezone.utc).isoformat(), "gates":[]}
checks = [
    ("js", ["npm","test"]),
    ("contratti", ["npm","run","test:contracts"]),
    ("composizione", [sys.executable,"-m","unittest","discover","-s","tests","-p","test*composition*.py"]),
    ("pacchetto-statico", [sys.executable,"tools/pubblica_statici.py"]),
    ("lettore-due-ingressi", ["node","tests/browser-ritmo.mjs"]),
    ("rientro-quesito", ["node","tests/browser-recovery-return.mjs"]),
]
with tempfile.TemporaryDirectory(prefix="cric-f4-gate-") as data:
    env = {**os.environ, "PYTHON":sys.executable, "ASTRA_HOSTED":"0", "ASTRA_DATA":data,
           "PYTHONDONTWRITEBYTECODE":"1", "ASTRA_RECOVERY_RESULTS":str(out/"rientro")}
    for label, command in checks:
        start = time.monotonic()
        proc = subprocess.run(command, cwd=app, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        record = {"gate":label, "command":" ".join(command).replace(sys.executable,"python3"), "exit":proc.returncode,
                  "ms":round(1000*(time.monotonic()-start))}
        if label == "composizione":
            record["tests"] = re.search(r"Ran (\d+) tests?",proc.stdout)[1]
        elif label in ("js", "contratti"):
            counts = re.findall(r"^(?:# |ℹ )?(tests|pass|fail|skipped) (\d+)\s*$", proc.stdout, re.M)
            record["conteggi"] = {name: int(number) for name, number in counts}
            if proc.returncode == 0 and not record["conteggi"].get("pass"):
                raise ValueError(f"{label}: conteggi Node assenti\n{proc.stdout[-800:]}")
        elif label == "lettore-due-ingressi":
            record["profili"] = [s for s in proc.stdout.splitlines() if s.startswith(("chromium","webkit"))]
        result["gates"].append(record)
        print(label, proc.returncode, record["ms"], flush=True)
        if proc.returncode:
            print(proc.stdout[-1600:],file=sys.stderr)
            raise SystemExit(proc.returncode)
sys.path.insert(0,str(app))
from multidiscipline.frontend import PHYSICS_HOST_ASSETS, PUBLIC_ASSETS, physics_host_asset, public_asset
from tools.corpus_engineering.runtime_fingerprint import runtime_fingerprint
digests = {}
for prefix, names, reader in [("",PHYSICS_HOST_ASSETS,physics_host_asset),("multidiscipline/",PUBLIC_ASSETS,public_asset)]:
    for name in names:
        served = reader(name)
        packaged = (app / "public" / prefix / name).read_bytes()
        if served != packaged:
            raise ValueError(f"{prefix}{name}: i byte impacchettati differiscono dal compositore HTTP")
        digests[prefix + name] = hashlib.sha256(served).hexdigest()
result["sha256AssetStatici"] = digests
profile = runtime_fingerprint(app)
result["profiloScientifico"] = {"sha256":profile["sha256"],"files":len(profile["files"])}
result["rientriVerificati"] = json.loads((out/"rientro/report.json").read_text())["checks"]
if git("rev-parse", "HEAD") != result["sha"] or git("status", "--porcelain", "--untracked-files=normal", "--", "."):
    raise SystemExit("Il checkout è cambiato durante le prove.")
(out/"gate-locali.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
