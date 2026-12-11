#!/usr/bin/env python3
"""Apply four reviewed book-preview assets to the immutable 27-file offer release."""
from pathlib import Path
import argparse, hashlib, json, shutil, subprocess, sys

root = Path(__file__).resolve().parent
arguments = argparse.ArgumentParser(description=__doc__)
arguments.add_argument('destination', type=Path)
output = arguments.parse_args().destination.resolve()
if output.exists():
    raise SystemExit('Choose a new destination; existing files are not overwritten')
manifest = json.loads((root / 'manifest.json').read_text())
base = root.parent / 'offerta-20261211'
if not (base / 'build.py').is_file():
    raise SystemExit('Run this builder from the versioned dossier alongside offerta-20261211')
if hashlib.sha256((base / 'manifest.json').read_bytes()).hexdigest() != manifest['baseManifestSHA256']:
    raise SystemExit('Previous offer manifest differs from the verified release')
allowed_changes = {'estratto-fluidi.pdf', 'assets/estratto-1.png', 'assets/estratto-2.png', 'assets/estratto-3.png'}
if set(manifest['changedFiles']) != allowed_changes or len(manifest['files']) != 27:
    raise SystemExit('Unexpected release perimeter')
for name in manifest['changedFiles']:
    asset = root / 'overlay' / name
    if not asset.is_file() or asset.is_symlink() or hashlib.sha256(asset.read_bytes()).hexdigest() != manifest['files'][name]:
        raise SystemExit(f'Invalid preview asset: {name}')
subprocess.run([sys.executable, str(base / 'build.py'), str(output)], check=True)
for name in manifest['changedFiles']:
    shutil.copy2(root / 'overlay' / name, output / name)
actual = {file.relative_to(output).as_posix(): hashlib.sha256(file.read_bytes()).hexdigest()
          for file in output.rglob('*') if file.is_file()}
if actual != manifest['files']:
    raise SystemExit('Output differs from the verified 27-file manifest')
print('PASS: 27 preview files; only PDF excerpt and three original page images updated')
