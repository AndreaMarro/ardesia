from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,os,re
base=Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210')
repo=base/'lancio-20261211/mobile-journey-current/repo'
run=base/'lancio-20261211/landing-release-425-current'
now=lambda:datetime.now(ZoneInfo('Europe/Rome')).isoformat()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=repo,text=True).strip()
def write(name,data):(run/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
reviewed='35356d8c3074e18f081c13b43b0a3d35a2469d83'
merged='b8dd41d8d1c19555565e5803d464a38cc6ccb47f'
m=json.loads((run/'merge-receipt.json').read_text())['data']
assert m['state']=='MERGED' and m['headRefOid']==reviewed and m['mergeCommit']['oid']==merged
assert git('rev-parse','HEAD')==reviewed and not git('status','--porcelain')
assert not (run/'site').exists() and not (run/'stage-receipt.json').exists()
subprocess.run(['git','fetch','origin','main'],cwd=repo,check=True)
assert git('rev-parse','origin/main')==merged
subprocess.run(['git','switch','--detach',merged],cwd=repo,check=True)
relative='docs/cric-memory/evidence/paperclip-20261210/vetrina-commerciale-20261210/anteprime-20261211/ripresa-libro-20261211'
source=repo/relative
assert not git('status','--porcelain')
pins={}
for p in source.rglob('*'):
 if not p.is_file():continue
 assert not p.is_symlink()
 raw=subprocess.check_output(['git','show',reviewed+':'+p.relative_to(repo).as_posix()],cwd=repo)
 assert raw==p.read_bytes(),p
 pins[p.relative_to(source).as_posix()]=sha(p)
manifest_path=source/'manifest.json'
assert sha(manifest_path)=='f2e0ff80f6589b897e8183fb9a7e67f2420df37a6b865ef960953ff7dff82e6d'
manifest=json.loads(manifest_path.read_text())
baseline=json.loads((source.parent/'orientamento-fonti-20261211/manifest.json').read_text())
assert len(manifest['files'])==27 and set(manifest['files'])==set(baseline['files'])
changed=[p for p in manifest['files'] if manifest['files'][p]!=baseline['files'][p]]
assert changed==['assets/anteprima.js']
p=subprocess.run(['python3',str(source/'build.py'),str(run/'site')],capture_output=True,text=True)
(run/'build.log').write_text(p.stdout+p.stderr)
assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
actual={p.relative_to(run/'site').as_posix():sha(p) for p in (run/'site').rglob('*') if p.is_file()}
assert actual==manifest['files']
write('preparation-receipt.json',{'recordedAt':now(),'sourceMerge':merged,'reviewedHead':reviewed,'manifestSHA256':sha(manifest_path),'publicFiles':actual,'fileCount':len(actual),'sourceFiles':pins,'changedPublicFiles':changed,'privateMaterialsUploaded':False,'projectId':'prj_23ISOa4Bc636NBPK1IXwiGSUzl3o','rollbackDeployment':'dpl_AVjqyFX7BozcpDL3eYVgR3mWsJbS','aliasChanged':False})
env=os.environ.copy()
env['VERCEL_ORG_ID']='team_23uD0RgdInaTaOPEL0EGltup'
env['VERCEL_PROJECT_ID']='prj_23ISOa4Bc636NBPK1IXwiGSUzl3o'
cmd=['/opt/homebrew/opt/node@24/bin/node','/Users/andreamarro/.npm-global/lib/node_modules/vercel/dist/vc.js','deploy','--prod','--skip-domain','--yes','--scope','team_23uD0RgdInaTaOPEL0EGltup','--meta','reviewedHead='+reviewed,'--meta','sourceMerge='+merged]
start=now()
with (run/'cli.log').open('w') as log:r=subprocess.run(cmd,cwd=run/'site',env=env,stdout=log,stderr=subprocess.STDOUT)
log=(run/'cli.log').read_text()
urls=re.findall(r'https://ardesia-cric-medicina-[a-z0-9-]+\.vercel\.app',log)
receipt={'startedAt':start,'finishedAt':now(),'exitCode':r.returncode,'urls':sorted(set(urls)),'logSHA256':sha(run/'cli.log'),'preparationSHA256':sha(run/'preparation-receipt.json'),'manifestSHA256':sha(manifest_path),'aliasChanged':False,'stagedWithSkipDomain':True}
write('stage-receipt.json',receipt)
print(json.dumps(receipt))
assert r.returncode==0
