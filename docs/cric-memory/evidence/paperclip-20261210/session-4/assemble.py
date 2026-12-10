"""Rebuild the observed offline reader from its immutable sources."""
import argparse,base64,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--source',type=Path,required=True,help='Directory containing copertine and manuale from PR 401')
p.add_argument('--output',type=Path,required=True)
a=p.parse_args()
here=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inline(p,kind):return 'data:'+kind+';base64,'+base64.b64encode(p.read_bytes()).decode()
metadata=read(here/'receipt.json')
source={r['path']:r['sha256']for r in metadata['sourceSha256']}
cover='copertine/ARDESIA-CRIC-blu-giallo.webp'
pdf='manuale/Fisica_per_Medicina_Semestre_Filtro_2026-27.pdf'
for name in [cover,pdf]:
 if digest(a.source/name)!=source[name]:raise ValueError('Original source changed '+name)
fig=read(here/'figure.json');index=read(here/'indice.json');snap=read(here/'schede.json')
pages=[]
for k,(n,title,image)in index.items():
 f=here/'figure'/(k+'.svg')
 if image and digest(f)!=fig[k]['sha256']:raise ValueError('Figure changed '+k)
 pages.append(dict(id=k,page=n,title=title,image=inline(f,'image/svg+xml')if image else None,card=snap['cards'].get(k)))
data=dict(cover=inline(a.source/cover,'image/webp'),pdf=inline(a.source/pdf,'application/pdf'),pages=pages)
template=(here/'lettore.html').read_text()
if template.count('__DATA__')!=1:raise ValueError('Invalid template')
html=template.replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')).encode()
sha=hashlib.sha256(html).hexdigest()
if sha!=metadata['artifactSha256'] or sha!=snap['hash']:raise ValueError('Assembly differs from observed version')
with a.output.open('xb') as f:f.write(html)
print(sha,len(html))
