#!/usr/bin/env python3
"""Isolate corpus replay failures without a checkout, imports from the repo or pin updates."""
import argparse, ast, collections, hashlib, json, os, re, subprocess, sys
from pathlib import Path

APP='officina-di-fisica/'
TOOLS='tools/corpus_engineering/'
PROTOCOL=TOOLS+'runtime_fingerprint.py'
KNOWN='c23abf00cb3665ac9d5b90c1f8256852045a7582fa5e8bae5acf31462b619ab8'
PROOF='editorial/reviews/bench-mechanics-fluids-035-browser.json'
INSTRUMENT=TOOLS+'browser_benches_035.mjs'
DIRS=('server','static','content','contracts','migrations','policies','extensions')
EXTRA=('package.json','package-lock.json',TOOLS+'draft_import.py')
MODULES=('axe-core/axe.min.js','axe-core/package.json','playwright/package.json')

def sha(data):
    return hashlib.sha256(data).hexdigest()

def digest(obj):
    return sha(json.dumps(obj, sort_keys=True, separators=(',',':'), ensure_ascii=False).encode())

def runtime(name):
    parts=name.split('/')
    return name in EXTRA or (parts[0] in DIRS and
        not any(x.startswith('.') or x=='__pycache__' for x in parts) and
        not (parts[0]=='contracts' and parts[-1].startswith('corpus-')))

def parse_ci(path):
    groups=collections.Counter()
    causes=collections.Counter()
    summary=None
    pending=False
    with open(path,errors='replace') as f:
        for line in f:
            line=re.sub(r'^\d{4}-\d\d-\d\dT\S+\s+','',line)
            m=re.match(r'^(ERROR|FAIL): .*?\((test_\w+)\.',line)
            if m:
                groups[m[2]]+=1
                pending=True
            if pending and re.match(r'^[\w.]+(?:Error|Exception):',line):
                key=next((v for v in ('Bench UI evidence instrument/runtime stale',
                    'Runtimeepochchanged','Unknown current runtime','Unreviewed current runtime') if v in line),line.split(':',1)[0])
                causes[key]+=1
                pending=False
            if re.match(r'^Ran [0-9]+ tests? in ',line):
                summary=int(line.split()[1])
    return dict(total=summary,observed=sum(groups.values()),byModule=groups,firstException=causes)

def inspect(args):
    env=dict(os.environ,GIT_OPTIONAL_LOCKS='0', GIT_NO_REPLACE_OBJECTS='1', GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0')
    cmd=['git','-C',str(args.repo)]
    def git(*params):
        return subprocess.check_output(cmd+list(params),env=env,stderr=subprocess.PIPE)
    rev=git('rev-parse','--verify','--end-of-options',args.ref+'^{commit}').decode().strip()
    if os.getenv('ASTRA_EXTENSIONS') is not None and Path(os.environ['ASTRA_EXTENSIONS']).resolve()!=(args.repo/APP/'extensions').resolve():
        raise ValueError('External ASTRA_EXTENSIONS is not covered')
    ids={}
    for row in git('ls-tree','-rz',rev,'--',APP).split(b'\0'):
        if not row: continue
        hdr,name=row.decode().split('\t',1)
        name=name[len(APP):]
        if not (runtime(name) or name in (PROTOCOL,PROOF,INSTRUMENT)
            or (name.startswith(TOOLS) and name.endswith('.py'))): continue
        mode,kind,oid=hdr.split()
        if mode not in ('100644','100755') or kind!='blob': raise ValueError('Unsupported entry '+name)
        ids[name]=oid
    if not all(n in ids for n in [PROTOCOL,PROOF,INSTRUMENT,*EXTRA]):
        raise ValueError('Required CRIC inputs missing at '+rev)
    files={}
    saved={}
    pins={}
    epochs={}
    with subprocess.Popen(cmd+['cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,env=env) as worker:
        for name,oid in sorted(ids.items()):
            worker.stdin.write((oid+'\n').encode())
            worker.stdin.flush()
            meta=worker.stdout.readline().split()
            if len(meta)!=3 or meta[0].decode()!=oid: raise ValueError('Missing blob '+name)
            data=worker.stdout.read(int(meta[2]))
            if worker.stdout.read(1)!=b'\n': raise ValueError('Truncated blob '+name)
            if runtime(name): files[name]=sha(data)
            if name in (PROTOCOL,PROOF,INSTRUMENT): saved[name]=data
            if not (name.startswith(TOOLS) and name.endswith('.py') and (b'READ_' in data or b'RUNTIME' in data)):continue
            for node in ast.parse(data).body:
                if isinstance(node,ast.Assign) and isinstance(node.value,ast.Constant) and isinstance(node.value.value,str) and re.fullmatch('[a-f0-9]{64}',node.value.value):
                    if any(isinstance(t,ast.Name) and t.id=='RUNTIME' for t in node.targets):
                        epochs[name+':'+str(node.lineno)]=node.value.value
                if not isinstance(node,ast.Assign) or not isinstance(node.value,ast.Dict):continue
                for target in node.targets:
                    if not isinstance(target,ast.Name) or not target.id.startswith('READ_'):continue
                    for key,val in zip(node.value.keys,node.value.values):
                        if isinstance(key,ast.Constant) and isinstance(key.value,str) and runtime(key.value) and isinstance(val,ast.Constant) and isinstance(val.value,str) and re.fullmatch('[a-f0-9]{64}',val.value):
                            pins.setdefault(key.value,[]).append((name+':'+str(node.lineno),val.value))
        worker.stdin.close()
        if worker.wait(): raise ValueError('git cat-file failed')
    psha=sha(saved[PROTOCOL])
    if psha!=KNOWN: raise ValueError('Review changed runtime_fingerprint.py before comparing '+psha)
    proof=json.loads(saved[PROOF])
    prior=proof['runtimeFingerprint']
    before=prior['files']
    if digest(dict(files=before,protocolSha256=prior['protocolSha256']))!=prior['sha256']:
        raise ValueError('Inconsistent archived fingerprint')
    missing=[]
    for name in MODULES:
        path=args.modules/name
        if path.is_file():files['node_modules/'+name]=sha(path.read_bytes())
        else: missing.append('node_modules/'+name)
    change={n:dict(before=before[n],after=files[n]) for n in sorted(before.keys()&files.keys()) if before[n]!=files[n]}
    added=sorted(files.keys()-before.keys())
    removed=sorted(before.keys()-files.keys()-set(missing))
    direct={n:[dict(location=source,pinned=pin,actual=files.get(n)) for source,pin in rows if files.get(n)!=pin] for n,rows in pins.items() if n not in missing}
    direct={k:v for k,v in direct.items() if v}
    actual=None if missing else digest(dict(files=files,protocolSha256=psha))
    instrument=sha(saved[INSTRUMENT])==proof['instrumentSha256']
    status=('INCOMPLETE_DEPENDENCIES' if missing else 'BLOCKED_RUNTIME_DRIFT' if
        actual!=prior['sha256'] or not instrument or direct else 'NO_DRIFT_IN_CHECKED_INPUTS')
    out=dict(status=status,commit=rev,scope='Committed blobs + supplied node_modules only',
        publicationAuthorized=False,reference=PROOF,baseline=prior['sha256'],computed=actual,
        baselineCount=len(before),observedCount=len(files),instrumentMatches=instrument,
        protocolMatches=prior['protocolSha256']==psha,missing=missing,added=added,removed=removed,
        changed=change,directPinConflicts=direct,
        archivedEpochReferences=[k for k,v in epochs.items() if v==prior['sha256']])
    if args.log:out['ciLog']=parse_ci(args.log)
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=Path,default=Path.cwd())
    p.add_argument('--ref',default='HEAD')
    p.add_argument('--modules',type=Path)
    p.add_argument('--log',type=Path,help='Optional uncompressed unittest CI log (correlation only)')
    a=p.parse_args()
    if a.modules is None:a.modules=a.repo/APP/'node_modules'
    try:
        report=inspect(a)
    except Exception as e:
        report=dict(status='DIAGNOSIS_ERROR',reason=str(e)[:350],publicationAuthorized=False)
    print(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2))
    sys.exit({'NO_DRIFT_IN_CHECKED_INPUTS':0,'BLOCKED_RUNTIME_DRIFT':2,'INCOMPLETE_DEPENDENCIES':3}.get(report['status'],1))
