"""Fresh pressure observations on one frozen product. Generates only the new review and selector."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

repo=Path.cwd()
app=repo/'officina-di-fisica'
sys.path.insert(0,str(app))
from tools.corpus_engineering import experiments_pressure_hydrostatics_047_verifier as verifier
from tools.corpus_engineering.runtime_fingerprint import runtime_fingerprint
base='97e148137232b6c643bb123e704deb7524d4e1dc'
expected='5f74a678c57878aad183ff9773e857099ba8478d16e6cec0281e355315b01859'
old='f7a1de4d30197d184f0ea4cd1efd1266f7c02cdc1eb565d5edc6e4337eae9744'
reqcommit='96fe9695a4f5a253d121a4b7438e3c7beda9d912'
reviews=app/'editorial/reviews'
prior=reviews/'experiments-pressure-hydrostatics-047-f7a1-20261210'
new=reviews/'experiments-pressure-hydrostatics-047-5f74-20261210'
new.mkdir()
os.environ.update(ASTRA_EXTENSIONS=str(app/'extensions'),PYTHONDONTWRITEBYTECODE='1')
def h(data):return hashlib.sha256(data).hexdigest()
def jsonfile(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def git(*args):return subprocess.check_output(['git',*args],cwd=repo)
def run(argv,cwd=app):subprocess.run(argv,cwd=cwd,check=True)
assert runtime_fingerprint(app)['sha256']==expected
old_review=json.loads((prior/'review.json').read_bytes())
assert old_review['runtimeProfileSha256']==old
for name in ('browser-047.mjs','census-047.mjs','check-label-projection-047.mjs'):
    code=(prior/name).read_text()
    assert h(code.encode())==old_review['files'][name]
    count=0 if name.startswith('check-') else 1
    assert code.count(old)==count
    (new/name).write_text(code.replace(old,expected))
raw=git('show',verifier.SOURCE_REF+':'+verifier.SOURCE_PATH)
assert h(raw)==verifier.SOURCE_FILE_SHA256 and raw==(app/'content/esperienze-C2.json').read_bytes()
sources={r['id']:r for r in json.loads(raw) if r['id'] in verifier.SPECS}
assert len(sources)==10 and {i:verifier.digest(r) for i,r in sources.items()}==verifier.READ_SOURCE_SHA256
values=verifier.runtime_values(sources)
assert len(values)==10 and sum(len(r['cases']) for r in values.values())==140
jsonfile(new/'actual-runtime.json',values)
for proto in ('browser-047.mjs','census-047.mjs','check-label-projection-047.mjs'):
    run(['node',str(new/proto)])
ob=json.loads((new/'browser-raw.json').read_bytes())
pr=json.loads((new/'label-projection.json').read_bytes())
oc=json.loads((new/'opaque-census.json').read_bytes())
assert ob['errors']==[] and ob['terminalStatus']=='COMPLETED' and ob['runtimeProfileBefore']==ob['runtimeProfileAfter']==expected
assert ob['protocolSha256']==h((new/'browser-047.mjs').read_bytes())
assert oc['runtimeProfileSha256']==expected and oc['actualRuntimeSha256']==h((new/'actual-runtime.json').read_bytes())
assert sum(r['kind']=='activity' for r in ob['cases'])==40
edges=[r for r in ob['cases'] if r['kind']=='boundary']
assert len(edges)==188 and len(list(new.glob('*.png')))==188 and len(list(new.glob('*.svg')))==94
for row in edges:
    assert h((new/Path(row['screenshot']).name).read_bytes())==row['screenshotSha256']
assert pr['actualNativeCases']==94 and not pr['candidates']
assert oc['frames']==140 and not oc['failedFrames']
assert runtime_fingerprint(app)['sha256']==expected
rr={'releaseCommit':base,'runtimeProfileSha256':expected,'terminalStatus':'PASS_BOUNDED_BROWSER_AND_GEOMETRY',
    'realActivityCases':40,'boundaryScreenshots':len(edges),'nativeProjectionCases':pr['actualNativeCases'],
    'unresolvedLabelProjectionCandidates':len(pr['candidates']),'physicalStates':oc['frames'],'obstructedOpaqueTipFrames':len(oc['failedFrames']),
    'comparison':{'beforeRuntime':old,'previousLabelProjectionSha256':old_review['files']['label-projection.json'],
                  'beforeLabelProjectionCandidates':old_review['unresolvedLabelProjectionCandidates'],
                  'afterLabelProjectionCandidates':len(pr['candidates']),'historicalProofPath':str(prior.relative_to(app))},
    'limits':old_review['limits'],'scientificApproval':False,'humanApproval':'NOT_RUN','publicationAction':'NONE',
    'files':{f.name:h(f.read_bytes()) for f in sorted(new.iterdir())}}
jsonfile(new/'review.json',rr)
selector=app/'tests/corpus/test_release_science.py'
code=selector.read_text()
assert code.count(prior.name)==1
selector.write_text(code.replace(prior.name,new.name))
# Other owners prepare this input. Exercise their exact request while committing only this review.
request=repo/'.github/cric-preview-request.json'
before=request.read_bytes()
requested=git('show',reqcommit+':.github/cric-preview-request.json')
assert json.loads(requested)['runtimeSha256']==expected
try:
    request.write_bytes(requested)
    run([sys.executable,'-m','unittest','discover','-s','tests/corpus','-p','test_release_science.py','-k','InstalledPressureVisibility','-v'])
finally:request.write_bytes(before)
result=Path(os.environ['RUNNER_TEMP'])/'consegna-047'
result.mkdir()
env=dict(os.environ,GIT_INDEX_FILE=str(result/'temporary-index'))
def gi(*args):return subprocess.check_output(['git',*args],cwd=repo,env=env)
gi('read-tree',base)
files=[selector,*sorted(new.iterdir())]
for f in files:
    oid=git('hash-object','-w',str(f)).decode().strip()
    gi('update-index','--add','--cacheinfo','100644',oid,str(f.relative_to(repo)))
tree=gi('write-tree').decode().strip()
commit=git('commit-tree',tree,'-p',base,'-m','Recapture the 047 pressure browser and geometry evidence on the installed 5f74 runtime').decode().strip()
ref='refs/heads/evidence/cric-047-5f74-20261210'
git('update-ref',ref,commit)
git('bundle','create',str(result/'pressione-047.bundle'),ref,'^'+base)
git('bundle','verify',str(result/'pressione-047.bundle'))
assert len(git('diff','--name-only',base,commit).decode().splitlines())==len(files)
(result/'temporary-index').unlink()
jsonfile(result/'ricevuta.json',{'base':base,'commit':commit,'runtime':expected,'run':os.environ['GITHUB_RUN_ID'],
    'job':os.environ['GITHUB_JOB'],'browser':ob['browserVersion'],'protocolli':{k:v for k,v in rr['files'].items() if k.endswith('.mjs')},
    'review_sha256':h((new/'review.json').read_bytes()),'bundle_sha256':h((result/'pressione-047.bundle').read_bytes()),
    'sorgente_richiesta_test_selettore':reqcommit,'sha256_richiesta_test':h(requested),'casi':40,'png':188,'svg':94,
    'stati_geometrici':140,'occlusioni_censite':len(oc['failedFrames']),'proiezioni_da_approfondire':len(pr['candidates']),
    'creazione_account':'solo fixture locale effimera','scientificApproval':False,'publicationAction':'NONE'})
print('Commit di consegna',commit,flush=True)

# Contact sheets are ancillary material for the separate visual reviewer and never enter the product.
from PIL import Image,ImageDraw
visible=result/'vista'; visible.mkdir()
frames=sorted(new.glob('*.png')); assert len(frames)==188
people={}
for i in range(0,len(frames),12):
    page=Image.new('RGB',(960,570),'white'); draw=ImageDraw.Draw(page);batch=frames[i:i+12]
    for ordinal,p in enumerate(batch):
        pic=Image.open(p).convert('RGB');pic.thumbnail((232,150));x=ordinal%4*240;y=ordinal//4*190
        page.paste(pic,(x+(240-pic.width)//2,y));draw.text((x+4,y+154),p.stem.replace('-native','\nnative').replace('-fallback','\nfallback')[:72],fill='black')
    name='047-'+str(i//12+1)+'.jpg'; page.save(visible/name,quality=85,optimize=True);people[name]={'sha256':h((visible/name).read_bytes()),'sources':{p.name:h(p.read_bytes()) for p in batch}}
jsonfile(visible/'index.json',people)
