"""Rebuild from explicitly supplied, hash-pinned originals; never publish output."""
from __future__ import annotations
import argparse
import base64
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
parser.add_argument("--manual-source", required=True, type=Path)
parser.add_argument("--c2-source", required=True, type=Path)
parser.add_argument("--compile", action="store_true")
args = parser.parse_args()
out = args.output.resolve()
if out.exists():
    raise SystemExit("Use a new directory; existing evidence is never overwritten.")
subprocess.run([sys.executable, str(ROOT / "scripts/build-candidate.py"), str(out),
                str(args.manual_source.resolve()), str(args.c2_source.resolve())], check=True)
observations = []
for relative, expected in [
    ("candidate/manuale-link-descritti.tex", "915ee1c6c695b2c9d0e698e3b97eebae6915c8880bffd7fea68b3daf3e88db27"),
    ("candidate/C2-link-descritti.tex", "2c1a7b7d0b35f40a10aa758abe26f78ee265806dca052ca2254a953b2bc36f5e"),
    ("manuale-link-descritti.patch", "b64de2e355141091b8c4c6f885cd136bd2c3d795a848d248134da0f44e1f0d82"),
]:
    actual = out / relative
    digest = hashlib.sha256(actual.read_bytes()).hexdigest()
    if digest != expected:
        raise SystemExit("Rebuilt bytes differ from the observed candidate: " + relative)
    observations.append({"file": relative, "sha256": digest, "matches_observed_sha256": True})
patch_bytes = base64.decodebytes((ROOT / "manuale-link-descritti.patch.base64").read_bytes())
if (out / "manuale-link-descritti.patch").read_bytes() != patch_bytes:
    raise SystemExit("Rebuilt patch differs from the exact published delta")
if args.compile:
    for name in ("prepare-tex-runtime.py", "compile-pdflatex.py"):
        shutil.copyfile(ROOT / "scripts" / name, out / name)
    subprocess.run([sys.executable, str(out / "prepare-tex-runtime.py")], check=True)
    for name in ("manuale-link-descritti", "C2-link-descritti"):
        subprocess.run([sys.executable, str(out / "compile-pdflatex.py"),
                        str(out / "candidate" / (name + ".tex")), str(out / ("pdflatex-" + name))], check=True)
receipt = {"observed_at": datetime.now(ZoneInfo("Europe/Rome")).isoformat(),
           "status": "PASS", "sources": observations, "compile_requested": args.compile,
           "original_sources_supplied_explicitly": True, "patch_byte_identical": True,
           "web_destinations_rechecked": False, "committed_evidence_overwritten": False}
(out / "source-reproduction.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(receipt, ensure_ascii=False, indent=2))
