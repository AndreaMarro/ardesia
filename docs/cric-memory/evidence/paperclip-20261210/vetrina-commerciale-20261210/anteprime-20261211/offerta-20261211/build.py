#!/usr/bin/env python3
"""Assemble the exact verified, preview-only 27-file release into a new directory."""
from pathlib import Path
import argparse, hashlib, json, shutil

root = Path(__file__).resolve().parent
arguments = argparse.ArgumentParser(description=__doc__)
arguments.add_argument('destination', type=Path)
destination = arguments.parse_args().destination.resolve()
if destination.exists():
    raise SystemExit('Choose a new destination; existing files are not overwritten')
manifest = json.loads((root / 'manifest.json').read_text())
if manifest['fileCount'] != 27 or len(manifest['files']) != 27:
    raise SystemExit('Unexpected public file count')
source = root / 'site'
actual = {f.relative_to(source).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
          for f in source.rglob('*') if f.is_file()}
if actual != manifest['files']:
    raise SystemExit('Source files differ from the verified manifest')
for name in manifest['files']:
    relative = Path(name)
    if relative.is_absolute() or '..' in relative.parts or any(part.startswith('.') for part in relative.parts):
        raise SystemExit(f'Unsafe public path: {name}')
    if name.endswith(('.mp4', '.vtt', '.mp3', '.zip')) or ('pdf' in name and name != 'estratto-fluidi.pdf'):
        raise SystemExit(f'Unexpected public resource: {name}')
    if (source / name).is_symlink():
        raise SystemExit(f'Symlink refused: {name}')
destination.mkdir(parents=True)
for name in manifest['files']:
    target = destination / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source / name, target)
actual = {f.relative_to(destination).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
          for f in destination.rglob('*') if f.is_file()}
if actual != manifest['files']:
    raise SystemExit('Output differs from the verified manifest')
print('PASS: 27 preview files; six sample pages; no full manual or spoken video')
