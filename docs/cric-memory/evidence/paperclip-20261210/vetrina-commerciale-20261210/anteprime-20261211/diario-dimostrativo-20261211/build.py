#!/usr/bin/env python3
"""Build the public diary demonstration from the verified #418 preview."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('destination', type=Path)
output = parser.parse_args().destination.resolve()
base = root.parent / 'promesse-verificabili-20261211'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest = json.loads((root / 'manifest.json').read_text())
expected = {'index.html', 'diario/index.html', 'media/diario-desktop.webp', 'media/diario-mobile.webp'}
if output.exists():
    raise SystemExit('Choose a new destination; existing files are preserved')
if sha(base / 'manifest.json') != manifest['baseManifestSHA256']:
    raise SystemExit('The #418 preview manifest differs')
previous = json.loads((base / 'manifest.json').read_text())
if set(manifest['files']) != set(previous['files']) or len(manifest['files']) != 27:
    raise SystemExit('Unexpected public perimeter')
if set(manifest['changedFiles']) != expected:
    raise SystemExit('Unexpected change scope')
if {p for p in manifest['files'] if manifest['files'][p] != previous['files'][p]} != expected:
    raise SystemExit('Changes do not match the declared scope')
for name in expected:
    source = root / 'overlay' / name
    if source.is_symlink() or sha(source) != manifest['files'][name]:
        raise SystemExit('Invalid diary source: ' + name)
subprocess.run([sys.executable, str(base / 'build.py'), str(output)], check=True)
for name in expected:
    shutil.copy2(root / 'overlay' / name, output / name)
actual = {p.relative_to(output).as_posix(): sha(p) for p in output.rglob('*') if p.is_file()}
if actual != manifest['files']:
    raise SystemExit('The output differs from the verified manifest')
print('PASS: 27 files, 4 diary demonstration changes; all 23 other files preserved')
