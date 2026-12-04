"""Confronta l’impronta ufficiale e i blob effettivi col punto di partenza F4."""
import argparse,hashlib,json,sys,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('app',type=Path);p.add_argument('output',type=Path);args=p.parse_args()
a=args.app.resolve();base='4f17d7b8b173e6649a93566d7e59a41a2d77c040'
sys.path.insert(0,str(a));from tools.corpus_engineering.runtime_fingerprint import runtime_fingerprint
def git(*cmd):return subprocess.check_output(['git','-C',a,*cmd])
def sha(b):return hashlib.sha256(b).hexdigest()
if git('status','--porcelain','--','.').strip():sys.exit('Checkout modificato')
head=git('rev-parse','HEAD').decode().strip();current=runtime_fingerprint(a);root=git('rev-parse','--show-prefix').decode().strip()
touched=git('diff','--name-status',base,head,'--','.').decode().splitlines();old=dict(current['files']);changes=[]
for row in touched:
    status,name=row.split('\t',1);name=name.removeprefix(root)
    if name not in old:continue
    before=sha(git('show',base+':'+root+name)) if status!='A' else None
    changes.append({'file':name,'stato':status,'prima':before,'dopo':old[name]})
    if before is None:del old[name]
    else:old[name]=before
payload={'files':old,'protocolSha256':current['protocolSha256']}
before=sha(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
result={'base':base,'sha':head,'tree':git('rev-parse','HEAD^{tree}').decode().strip(),'prima':{'file':len(old),'sha256':before},
        'dopo':{'file':len(current['files']),'sha256':current['sha256']},'cambiNellImpronta':changes,
        'cambiContenutiEdizioni':[r for r in touched if any(t in r for t in (root+'content/',root+'editorial/',root+'materials/'))]}
assert not result['cambiContenutiEdizioni']
args.output.parent.mkdir(exist_ok=True,parents=True);args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
