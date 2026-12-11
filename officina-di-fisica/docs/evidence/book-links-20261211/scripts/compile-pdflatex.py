"""Compile an unchanged local source twice with the isolated installed engine."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
RUNTIME = HERE / "tex-runtime"
DIST = Path("/usr/share/texlive/texmf-dist")
OTHER = Path("/usr/share/texmf")
env = dict(os.environ)
env.update(json.loads((RUNTIME / "environment.json").read_text()))
env.update({"MKTEXPK": "0", "MKTEXMF": "0"})

# Concatenate the installed, unmodified font mapping records. Embed the standard
# URW Type 1 substitutes, as in the distribution's ps2pk35 mapping; no font
# substitution is introduced in the document source.
maps = sorted((DIST / "fonts/map/dvips/amsfonts").glob("*.map")) + [
    DIST / "fonts/map/dvips/tetex/ps2pk35.map",
    DIST / "fonts/map/dvips/psnfss/pazo.map",
    OTHER / "fonts/map/dvips/lm/lm.map",
]
records = {}
map_receipt = []
for path in maps:
    raw = path.read_bytes()
    map_receipt.append({"path": str(path), "sha256": hashlib.sha256(raw).hexdigest()})
    for line in raw.decode().splitlines():
        # Native maps use indented human-readable section headings.
        if not line or line[0].isspace() or line.startswith(("%", "#")): continue
        line = line.rstrip()
        key = line.split()[0]
        if key in records and records[key] != line:
            raise RuntimeError(f"Conflicting native font mapping: {key}")
        records[key] = line
font_map = RUNTIME / "maps/pdftex.map"
font_map.write_text("\n".join(records.values())+"\n")

source = Path(sys.argv[1]).resolve()
output = Path(sys.argv[2]).resolve()
output.mkdir(parents=True, exist_ok=True)
command = ["/usr/bin/pdflatex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "-output-directory", str(output), str(source)]
receipt = {"observed_at": datetime.now(ZoneInfo("Europe/Rome")).isoformat(),
           "command": command, "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
           "font_maps": map_receipt, "font_map_sha256": hashlib.sha256(font_map.read_bytes()).hexdigest(),
           "format_sha256": hashlib.sha256((RUNTIME / "format/pdflatex.fmt").read_bytes()).hexdigest(),
           "system_files_written": False, "source_modified_for_compiler": False, "passes": []}
for number in [1, 2]:
    result = subprocess.run(command, cwd=output, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    log = output / f"pass-{number}.txt"
    log.write_text(result.stdout)
    receipt["passes"].append({"pass": number, "exit_code": result.returncode, "log_sha256": hashlib.sha256(log.read_bytes()).hexdigest()})
    print(f"pass={number} exit={result.returncode}", flush=True)
    print(result.stdout[-5000:], flush=True)
    if result.returncode: break
pdf = output / (source.stem+".pdf")
if pdf.exists(): receipt["pdf"] = {"path": str(pdf), "bytes": pdf.stat().st_size, "sha256": hashlib.sha256(pdf.read_bytes()).hexdigest()}
receipt["status"] = "PASS" if len(receipt["passes"]) == 2 and all(p["exit_code"] == 0 for p in receipt["passes"]) else "FAIL"
(output / "compile-receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
print(json.dumps({k:v for k,v in receipt.items() if k != "font_maps"}, indent=2))
raise SystemExit(0 if receipt["status"] == "PASS" else 1)
