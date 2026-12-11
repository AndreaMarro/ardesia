from pathlib import Path
import subprocess,os,json,datetime,hashlib,re
from zoneinfo import ZoneInfo
B=Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211')
ROOT=B/'quaderni-cover-mime-8bfb7fe9d';APP=ROOT/'officina-di-fisica'
R=B/'public-cover-mime-review-20261211'
sha=lambda b:hashlib.sha256(b).hexdigest()
prep=R/'source-preparation-8bfb7fe9d.json'
assert sha(prep.read_bytes())=='f5fd1f802cf8ae8390f92ef159a1bf1aaba4df6464cff9173130ba078dd9aec4'
data=json.loads(prep.read_bytes())
assert data['source_sha']=='8bfb7fe9df12a187ac548dea64f90789030dcabf'
assert len(data['source_files'])==607
for p,meta in data['source_files'].items():
 assert sha((APP/p).read_bytes())==meta['sha256'],p
assert sha((APP/'vercel.json').read_bytes())=='9ed4b984e7c1bd4b807b74318f6cfe973e81024d7776ab97da6465b2017cb34b'
env=os.environ.copy();env['VERCEL_PROJECT_ID']='prj_v5IpwtGmelu98vQVQzInfnbvQ0YJ';env['VERCEL_ORG_ID']='team_23uD0RgdInaTaOPEL0EGltup'
cmd=['/opt/homebrew/opt/node@24/bin/node','/Users/andreamarro/.npm-global/lib/node_modules/vercel/dist/vc.js','deploy','--prod','--skip-domain','--yes','--scope','team_23uD0RgdInaTaOPEL0EGltup','--local-config',str(APP/'vercel.json'),'--env','OFFICINA_COMMIT='+data['source_sha'],'--meta','githubCommitSha='+data['source_sha']]
started=datetime.datetime.now(ZoneInfo('Europe/Rome')).isoformat()
run=subprocess.run(cmd,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
log=run.stdout;(R/'stage-cli-8bfb7fe9d.log').write_text(log)
urls=sorted(set(re.findall(r'https://quaderni-ardesia-cric-[a-z0-9]+-andreas-projects-6d4e9791\.vercel\.app',log)))
receipt={'recordedAt':datetime.datetime.now(ZoneInfo('Europe/Rome')).isoformat(),'startedAt':started,'sourceSHA':data['source_sha'],'projectId':env['VERCEL_PROJECT_ID'],'sourceFilesVerified':607,'exitCode':run.returncode,'urls':urls,'logSHA256':sha(log.encode()),'stagedWithSkipDomain':True,'promoted':False,'dbActions':False}
(R/'stage-receipt-8bfb7fe9d.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
raise SystemExit(run.returncode)
