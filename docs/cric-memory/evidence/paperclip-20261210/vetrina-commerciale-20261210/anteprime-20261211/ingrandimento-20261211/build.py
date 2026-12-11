#!/usr/bin/env python3
"""Apply the three reader improvements to the verified 27-file preview release."""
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
if output.exists():
    raise SystemExit('Choose a new destination; existing files are not overwritten')

manifest = json.loads((root / 'manifest.json').read_text())
base = root.parent / 'rimandi-libro-20261211'
allowed_changes = {'index.html', 'assets/edizione.css', 'assets/anteprima.js'}
if not (base / 'build.py').is_file():
    raise SystemExit('Run from the versioned dossier alongside rimandi-libro-20261211')
if hashlib.sha256((base / 'manifest.json').read_bytes()).hexdigest() != manifest['baseManifestSHA256']:
    raise SystemExit('The previous book-preview manifest differs from the verified release')
if set(manifest['changedFiles']) != allowed_changes or len(manifest['files']) != 27:
    raise SystemExit('Unexpected release perimeter')
for name in allowed_changes:
    asset = root / 'overlay' / name
    if not asset.is_file() or asset.is_symlink() or hashlib.sha256(asset.read_bytes()).hexdigest() != manifest['files'][name]:
        raise SystemExit(f'Invalid reader source: {name}')

subprocess.run([sys.executable, str(base / 'build.py'), str(output)], check=True)
for name in allowed_changes:
    shutil.copy2(root / 'overlay' / name, output / name)
actual = {file.relative_to(output).as_posix(): hashlib.sha256(file.read_bytes()).hexdigest()
          for file in output.rglob('*') if file.is_file()}
if actual != manifest['files']:
    raise SystemExit('Output differs from the verified 27-file manifest')
print('PASS: 27 preview files; per-page native PDF links; book assets unchanged')
