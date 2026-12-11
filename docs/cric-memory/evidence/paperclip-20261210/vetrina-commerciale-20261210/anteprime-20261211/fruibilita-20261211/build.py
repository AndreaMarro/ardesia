#!/usr/bin/env python3
"""Build the dated preview increment on top of the immutable 35-file package."""
from pathlib import Path
import argparse, hashlib, json, shutil, subprocess, sys

p=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('destination', type=Path)
out=parser.parse_args().destination.resolve()
manifest=json.loads((p/'manifest.json').read_text(encoding='utf-8'))
if out.exists():
 raise SystemExit('Choose a fresh output directory')
if manifest['fileCount'] != 39 or len(manifest['files']) != 39:
 raise SystemExit('Unexpected candidate file count')
for name in manifest['files']:
 rel=Path(name)
 if rel.is_absolute() or '..' in rel.parts or name.startswith('.') or name.endswith('.zip'):
  raise SystemExit(f'Unsafe public path: {name}')
 if name.startswith('risorse/') or 'fisica-per-medicina.pdf' in name:
  raise SystemExit('The complete manual must not be in the public preview')
for name in manifest['changedFiles']:
 f=p/'overlay'/name
 if not f.is_file() or f.is_symlink():
  raise SystemExit(f'Missing overlay: {name}')
 if hashlib.sha256(f.read_bytes()).hexdigest()!=manifest['files'][name]:
  raise SystemExit(f'Overlay hash mismatch: {name}')
base_builder=p.parent/'build.py'
if not base_builder.is_file():
 raise SystemExit('Run this builder from the versioned dossier beneath anteprime-20261211')
subprocess.run([sys.executable,str(base_builder),str(out)],check=True)
for name in manifest['changedFiles']:
 target=out/name;target.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(p/'overlay'/name,target)
actual={f.relative_to(out).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in out.rglob('*') if f.is_file()}
if actual != manifest['files']:
 raise SystemExit('Output differs from the verified manifest')
print('PASS: 39-file preview built; three authentic pages; complete manual excluded')
