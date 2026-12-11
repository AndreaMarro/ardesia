#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,shutil,subprocess,sys
root=Path(__file__).resolve().parent
base=root.parent/'diario-dimostrativo-20261211'
out=Path(sys.argv[1]).resolve()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((root/'manifest.json').read_text())
old=json.loads((base/'manifest.json').read_text())
assert not out.exists() and sha(base/'manifest.json')==m['baseManifestSHA256']
assert len(m['files'])==27 and set(old['files'])==set(m['files'])
assert {p for p in m['files'] if m['files'][p]!=old['files'][p]}=={'materiali/index.html'}
p=root/'overlay/materiali/index.html'; assert not p.is_symlink() and sha(p)==m['files']['materiali/index.html']
subprocess.run([sys.executable,str(base/'build.py'),str(out)],check=True)
shutil.copy2(p,out/'materiali/index.html')
assert {p.relative_to(out).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}==m['files']
print('PASS: 27 files, only materiali/index.html changed; PDF and diary unchanged')
