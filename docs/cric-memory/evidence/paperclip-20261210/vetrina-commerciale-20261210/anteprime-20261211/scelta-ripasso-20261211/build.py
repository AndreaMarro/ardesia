"""Reproduce the published #431 package and change only the ripasso paragraph."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "strumenti-in-vetrina-20261211"
sys.path.insert(0, str(BASE))
from build import hashes
from verify import verify as verify_public_surface

BASE_MANIFEST = "240b6893542ca8990a229c05f6d3c11c514ef584e480768dd67249f19c581191"
BEFORE = '<p class="stato-ripresa"><strong>Il ripasso da rinviare e riprendere è in fase di rilascio.</strong> In questo esempio puoi scegliere quando riprovare, lasciando intatto il primo tentativo.</p>'
AFTER = '<p class="stato-ripresa"><strong>Puoi riprendere l’esercizio ora o rinviarlo a più tardi.</strong> Scegli qui sotto per vedere il prossimo passo. La scelta vale solo per questa dimostrazione.</p>'


def verify(site):
    previous = (BASE / "manifest.json").read_bytes()
    if hashlib.sha256(previous).hexdigest() != BASE_MANIFEST:
        raise ValueError("Unexpected #431 manifest")
    files = json.loads(previous)["files"]
    actual = hashes(site)
    if actual.keys() != files.keys() or {name for name in files if actual[name] != files[name]} != {"index.html"}:
        raise ValueError("Expected the same 33 public files, with only the home page changed")
    html = (site / "index.html").read_bytes()
    if html.count(AFTER.encode()) != 1 or hashlib.sha256(html.replace(AFTER.encode(), BEFORE.encode())).hexdigest() != files["index.html"]:
        raise ValueError("The home page must be identical to #431 outside the ripasso paragraph")
    verify_public_surface(site, json.loads((ROOT / "manifest.json").read_text())["files"])
    print("PASS 32 unchanged files, one paragraph changed, #431 HTML recovered byte for byte")


def build(destination):
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        site = Path(tmp) / "site"
        subprocess.run([sys.executable, BASE / "build.py", site], check=True)
        page = site / "index.html"
        html = page.read_bytes()
        if html.count(BEFORE.encode()) != 1:
            raise ValueError("Expected one original ripasso paragraph")
        page.write_bytes(html.replace(BEFORE.encode(), AFTER.encode()))
        verify(site)
        site.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("site", type=Path)
    args = parser.parse_args()
    (verify if args.verify else build)(args.site.resolve())
