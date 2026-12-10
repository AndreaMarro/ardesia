"""Commit just verified scientific deliverables on the immutable producer, never the operational tools."""
import hashlib,json,os,re,subprocess
from pathlib import Path
parent='96fe9695a4f5a253d121a4b7438e3c7beda9d912';rt='5f74a678c57878aad183ff9773e857099ba8478d16e6cec0281e355315b01859';publish='refs/heads/evidence/cric-endpoint-5f74-20261210';temp=Path(os.environ['RUNNER_TEMP']);dest=temp/'science-delivery';dest.mkdir();env=dict(os.environ,GIT_INDEX_FILE=str(temp/'only-scientific-index'));prefix='officina-di-fisica/'
def git(*args,body=None,e=env):return subprocess.check_output(['git',*args],env=e,input=body).decode().strip()
assert git('diff','--name-only',parent,'HEAD','--',prefix)=='';git('read-tree',parent)
raw=subprocess.check_output(['git','status','--porcelain','-z','--untracked-files=all','--',prefix+'editorial/acceptance',prefix+'editorial/batches/registry.json',prefix+'editorial/reviews',prefix+'tests/corpus',prefix+'tools/corpus_engineering'],env=env)
paths=[]
for row in raw.decode().split('\0'):
 if not row:continue
 mode,name=row[:2],row[3:];p=Path(name)
 if not (p.is_file() and not p.is_symlink() and (mode=='??' or mode==' M')):raise ValueError((mode,name))
 if name.startswith((prefix+'tests/',prefix+'tools/')): assert git('ls-files','--',name)==name
 assert '/__pycache__/' not in name and p.suffix in ('.json','.png','.svg','.py','.mjs'),name;paths.append(name)
assert any(x.endswith('/six-acceptance-closures.json') for x in paths) and any(x.endswith('/endpoint-label.json') for x in paths)
assert prefix+'tests/corpus/test_release_science.py' in paths and len([n for n in paths if '/experiments-pressure-hydrostatics-047-5f74-20261210/' in n])==290
subprocess.run(['git','add','-f','--',*paths],env=env,check=True);tree=git('write-tree');commit=git('-c','user.name=github-actions[bot]','-c','user.email=41898282+github-actions[bot]@users.noreply.github.com','commit-tree',tree,'-p',parent,'-m','Reobserve the endpoint label and independently verify the scientific evidence'); changed=git('diff','--name-only',parent,commit).splitlines();assert set(paths)==set(changed)
assert git('rev-parse',commit+':.github')==git('rev-parse',parent+':.github');assert git('diff','--name-only',parent,commit,'--',prefix+'static',prefix+'server',prefix+'content')==''
git('update-ref',publish,commit);bundle=dest/'scienza.bundle';git('bundle','create',str(bundle),publish,'^'+parent);git('bundle','verify',str(bundle));assert git('bundle','list-heads',str(bundle))==commit+' '+publish
current=Path(prefix+'editorial/reviews/current/'+rt);closures=json.loads((current/'six-acceptance-closures.json').read_bytes());science=json.loads((current/'installed-science.json').read_bytes());receipt={'commit':commit,'tree':tree,'parent':parent,'ref':publish,'runtime':rt,'paths':len(changed),'bundleSha256':hashlib.sha256(bundle.read_bytes()).hexdigest(),'bundleBytes':bundle.stat().st_size,'pathListSha256':hashlib.sha256(('\n'.join(changed)+'\n').encode()).hexdigest(),'runtimeDelta':json.loads((current/'endpoint-label.json').read_bytes()),'closures':len(closures['closures']),'scienceGroups':len(science['groups']),'scienceIDs':sum(len(g['ids']) for g in science['groups']),'scienceStates':sum(g['controlStates'] for g in science['groups']),'pressure047':json.loads((current/'pressure047-receipt.json').read_bytes()),'run':int(os.environ['GITHUB_RUN_ID']),'operationalHead':os.environ['GITHUB_SHA'],'attempt':int(os.environ['GITHUB_RUN_ATTEMPT'])};(dest/'ricevuta.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
