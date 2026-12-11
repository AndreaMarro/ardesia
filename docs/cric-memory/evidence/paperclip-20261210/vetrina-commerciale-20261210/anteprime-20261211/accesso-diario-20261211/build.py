#!/usr/bin/env python3
"""Build the 27-file public preview, restoring only two synthetic-diary entry links."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "ripresa-libro-20261211"
CHANGED = {"index.html", "diario/index.html"}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("destination", type=Path, help="New public output directory")
args = parser.parse_args()
out = args.destination.resolve()
manifest = json.loads((ROOT / "manifest.json").read_text())
previous = json.loads((BASE / "manifest.json").read_text())
if out.exists():
    raise SystemExit("Choose a new output directory; existing files are preserved")
if sha(BASE / "manifest.json") != manifest["baseManifestSHA256"]:
    raise SystemExit("The published #425 manifest differs")
if len(manifest["files"]) != 27 or set(manifest["files"]) != set(previous["files"]):
    raise SystemExit("The public file membership changed")
if set(manifest["changedFiles"]) != CHANGED or {
    name for name in manifest["files"] if manifest["files"][name] != previous["files"][name]
} != CHANGED:
    raise SystemExit("Only the two public HTML entries may change")
for name in CHANGED:
    source = ROOT / "overlay" / name
    if source.is_symlink() or sha(source) != manifest["files"][name]:
        raise SystemExit("Invalid HTML overlay: " + name)
out.parent.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(prefix="diary-base-", dir=out.parent) as temporary:
    baseline = Path(temporary) / "site"
    subprocess.run([sys.executable, str(BASE / "build.py"), str(baseline)], check=True)
    shutil.copytree(baseline, out)
    for name in CHANGED:
        shutil.copy2(ROOT / "overlay" / name, out / name)
    subprocess.run([
        sys.executable, str(ROOT / "verify_static.py"), str(baseline), str(out),
        "--output", str(out.with_name(out.name + "-static.json"))
    ], check=True)
print("PASS: 27 public files; two explicit diary-example links; 25 files unchanged")
