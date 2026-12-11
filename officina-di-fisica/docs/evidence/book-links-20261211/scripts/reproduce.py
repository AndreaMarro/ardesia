"""Rebuild the two edited sources in a new directory; compile only on request."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
parser.add_argument("--compile", action="store_true")
args = parser.parse_args()
out = args.output.resolve()
if out.exists():
    raise SystemExit("Use a new directory; existing evidence is never overwritten.")
subprocess.run([sys.executable, str(ROOT / "scripts/build-candidate.py"), str(out)], check=True)
observations = []
for relative, expected in [
    ("candidate/manuale-link-descritti.tex", ROOT / "sources/manuale-link-descritti.tex"),
    ("candidate/C2-link-descritti.tex", ROOT / "sources/C2-link-descritti.tex"),
    ("manuale-link-descritti.patch", ROOT / "manuale-link-descritti.patch"),
]:
    actual = out / relative
    if actual.read_bytes() != expected.read_bytes():
        raise SystemExit("Rebuilt bytes differ: " + relative)
    observations.append({"file": relative, "sha256": hashlib.sha256(actual.read_bytes()).hexdigest(), "byte_identical": True})
if args.compile:
    for name in ("prepare-tex-runtime.py", "compile-pdflatex.py"):
        shutil.copyfile(ROOT / "scripts" / name, out / name)
    subprocess.run([sys.executable, str(out / "prepare-tex-runtime.py")], check=True)
    for name in ("manuale-link-descritti", "C2-link-descritti"):
        subprocess.run([sys.executable, str(out / "compile-pdflatex.py"),
                        str(out / "candidate" / (name + ".tex")), str(out / ("pdflatex-" + name))], check=True)
receipt = {"observed_at": datetime.now(ZoneInfo("Europe/Rome")).isoformat(),
           "status": "PASS", "sources": observations, "compile_requested": args.compile,
           "web_destinations_rechecked": False, "committed_evidence_overwritten": False}
(out / "source-reproduction.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(receipt, ensure_ascii=False, indent=2))

