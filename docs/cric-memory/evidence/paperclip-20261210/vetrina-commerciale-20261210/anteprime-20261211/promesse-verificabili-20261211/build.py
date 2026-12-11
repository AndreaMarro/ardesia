#!/usr/bin/env python3
from pathlib import Path
import hashlib, json, shutil, subprocess, sys
root = Path(__file__).resolve().parent
base = root.parent / 'ingrandimento-20261211'
output = Path(sys.argv[1]).resolve()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
m = json.loads((root/'manifest.json').read_text())
if output.exists(): raise SystemExit('Choose a new output directory')
if sha(base/'manifest.json') != m['baseManifestSHA256']: raise SystemExit('Wrong base manifest')
old = json.loads((base/'manifest.json').read_text())
assert set(old['files']) == set(m['files']) and len(m['files']) == 27
assert {p for p in m['files'] if m['files'][p] != old['files'][p]} == {'index.html'}
assert sha(root/'overlay/index.html') == m['files']['index.html']
subprocess.run([sys.executable,str(base/'build.py'),str(output)],check=True)
shutil.copy2(root/'overlay/index.html',output/'index.html')
assert {p.relative_to(output).as_posix():sha(p) for p in output.rglob('*') if p.is_file()} == m['files']
print('PASS: 27 files, only index.html changed; PDF and all other assets unchanged')
