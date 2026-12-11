from pathlib import Path
import subprocess,json,hashlib,datetime,os,re
from zoneinfo import ZoneInfo
base=Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210')
repo=base/'diary-demo-20261211/repo'
run=base/'lancio-20261211/landing-release-423-0723'
run.mkdir(exist_ok=False)
def stamp():return datetime.datetime.now(ZoneInfo('Europe/Rome')).isoformat()
def git(*a):return subprocess.check_output(['git',*a],cwd=repo,text=True).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
reviewed='bbf86119203acd0496905cddaa4e70385f2391b4'
merged='4e1102b246f793ec2f5bfe6250ffebd2dedb9335'
previous='8f51c8ec3e029f6947c2b43ec51c1e7bbc09da60'
merge=json.loads((base/'lancio-20261211/pr423-integration-20261211/merge-receipt.json').read_text())['pr']
assert merge['state']=='MERGED' and merge['headRefOid']==reviewed and merge['mergeCommit']['oid']==merged
assert git('rev-parse','HEAD')==previous
assert not git('status','--porcelain')
subprocess.run(['git','fetch','origin','main'],cwd=repo,check=True)
assert git('rev-parse','origin/main')==merged
subprocess.run(['git','merge','--ff-only','origin/main'],cwd=repo,check=True)
relative='docs/cric-memory/evidence/paperclip-20261210/vetrina-commerciale-20261210/anteprime-20261211/orientamento-fonti-20261211'
source=repo/relative
paths=[p for p in source.rglob('*') if p.is_file()]
assert len(paths)==9
source_hashes={}
for p in paths:
 assert not p.is_symlink()
 raw=subprocess.check_output(['git','show',reviewed+':'+p.relative_to(repo).as_posix()],cwd=repo)
 assert raw==p.read_bytes(),p
 source_hashes[p.relative_to(source).as_posix()]=sha(p)
assert sha(source/'build.py')=='9e326344b77305a64b68a4854eae48c3658fe650078b8ed411f32518e99d093a'
assert sha(source/'manifest.json')=='7df07f1af4715e0c8474683fa56297f7c4eba2b695ae9d16db247e2dd9d98e9c'
manifest=json.loads((source/'manifest.json').read_text())
assert manifest['base']==previous and manifest['baseManifestSHA256']=='1aefc0ff4c89bc2a9ac133934ded15a212ad9ccddfe1281579f2f7cec8745c58'
old_manifest=json.loads((source.parent/'fonti-pubbliche-20261211/manifest.json').read_text())
assert set(old_manifest['files'])==set(manifest['files'])
assert [p for p in manifest['files'] if manifest['files'][p]!=old_manifest['files'][p]]==['index.html']
out=run/'site'
p=subprocess.run(['python3',str(source/'build.py'),str(out)],capture_output=True,text=True)
(run/'build.log').write_text(p.stdout+p.stderr)
assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
actual={f.relative_to(out).as_posix():sha(f) for f in out.rglob('*') if f.is_file()}
assert actual==manifest['files'] and len(actual)==27
assert actual['diario/index.html']=='534a9ccc5239847bd2372d1d2d166f285f855d975b7d379a3aa105969389c450'
assert actual['materiali/index.html']=='303da2161beb264f014a03ddbf46ce91f2432e8ef9ffbf49ee7efb8b8545f6ca'
before={'recordedAt':stamp(),'sourceMerge':merged,'reviewedHead':reviewed,'manifestSHA256':sha(source/'manifest.json'),'publicFiles':actual,'fileCount':27,'sourceFiles':source_hashes,'changedPublicFiles':['index.html'],'privateMaterialsUploaded':False,'projectId':'prj_23ISOa4Bc636NBPK1IXwiGSUzl3o','rollbackDeployment':'dpl_91R7EcqsKVUedpARkeeW4eBJX9NH','aliasChanged':False}
(run/'preparation-receipt.json').write_text(json.dumps(before,ensure_ascii=False,indent=2)+'\n')
env=os.environ.copy();env['VERCEL_ORG_ID']='team_23uD0RgdInaTaOPEL0EGltup';env['VERCEL_PROJECT_ID']='prj_23ISOa4Bc636NBPK1IXwiGSUzl3o'
cmd=['/opt/homebrew/opt/node@24/bin/node','/Users/andreamarro/.npm-global/lib/node_modules/vercel/dist/vc.js','deploy','--prod','--skip-domain','--yes','--scope','team_23uD0RgdInaTaOPEL0EGltup','--meta','reviewedHead='+reviewed,'--meta','sourceMerge='+merged]
started=stamp()
with (run/'cli.log').open('w') as log:result=subprocess.run(cmd,cwd=out,env=env,stdout=log,stderr=subprocess.STDOUT)
log=(run/'cli.log').read_text();urls=re.findall(r'https://ardesia-cric-medicina-[a-z0-9-]+\.vercel\.app',log)
receipt={'startedAt':started,'finishedAt':stamp(),'exitCode':result.returncode,'urls':sorted(set(urls)),'logSHA256':sha(run/'cli.log'),'preparationSHA256':sha(run/'preparation-receipt.json'),'manifestSHA256':sha(source/'manifest.json'),'aliasChanged':False,'stagedWithSkipDomain':True}
(run/'stage-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(receipt,ensure_ascii=False))
assert result.returncode==0
