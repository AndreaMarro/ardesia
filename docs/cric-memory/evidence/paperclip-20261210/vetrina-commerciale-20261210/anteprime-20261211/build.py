#!/usr/bin/env python3
"""Assemble the public preview package from the preserved site and verified overlay."""
from pathlib import Path
import argparse,hashlib,json,shutil
p=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument("destination",type=Path)
out=parser.parse_args().destination
manifest=json.loads((p/"manifest.json").read_text())
assert not out.exists(), "Use a fresh destination"
files=manifest["files"]
assert len(files)==35 and "risorse/fisica-per-medicina.pdf" not in files
out.mkdir(parents=True)
for name,expected in sorted(files.items()):
 rel=Path(name)
 assert not rel.is_absolute() and ".." not in rel.parts
 original=p.parent/"site"/rel
 overlay=p/"overlay"/rel
 source=overlay if overlay.is_file() else original
 assert source.is_file() and not source.is_symlink()
 assert hashlib.sha256(source.read_bytes()).hexdigest()==expected,name
 target=out/rel
 target.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(source,target)
assert len([x for x in out.rglob("*") if x.is_file()])==35
print("PASS: verified 35-file preview, full manual excluded")
