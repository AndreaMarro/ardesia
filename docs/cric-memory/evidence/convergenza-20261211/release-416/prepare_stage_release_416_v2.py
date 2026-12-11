from pathlib import Path
import argparse,subprocess,os,json,datetime as dt,hashlib,re
from zoneinfo import ZoneInfo
p=argparse.ArgumentParser();p.add_argument('--merge',required=True);a=p.parse_args()
assert re.fullmatch('[0-9a-f]{40}',a.merge)
B=Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211')
REPO=B/'diary-next-20261211'; R=B/'quaderni-release-416'; ROOT=B/('quaderni-release-416-'+a.merge[:12]);APP=ROOT/'officina-di-fisica'
HEAD='42c9ffa0fcbf14a6c14cc8c233ee8157a9c85d87'
sha=lambda b:hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=REPO)
pr=json.loads(subprocess.check_output(['gh','pr','view','416','--repo','AndreaMarro/ardesia','--json','state,headRefOid,mergeCommit,mergedAt,baseRefName'],text=True))
assert pr['state']=='MERGED' and pr['headRefOid']==HEAD and pr['mergeCommit']['oid']==a.merge and pr['baseRefName']=='officina-di-fisica',pr
subprocess.run(['git','fetch','origin','officina-di-fisica'],cwd=REPO,check=True)
assert git('rev-parse',a.merge+'^{commit}').decode().strip()==a.merge
subprocess.run(['git','merge-base','--is-ancestor',HEAD,a.merge],cwd=REPO,check=True)
assert not ROOT.exists() and not R.exists(),'Preserve earlier attempt; use a new reviewed path if a retry is necessary'
R.mkdir()
producer_git_path='officina-di-fisica/docs/evidence/public-cover-mime-20261211/prepare_quaderni_source.py'
producer_bytes=git('show',a.merge+':'+producer_git_path)
assert producer_bytes==git('show',HEAD+':'+producer_git_path),'Producer changed between reviewed head and merge'
producer=R/'prepare_quaderni_source.py';producer.write_bytes(producer_bytes)
prep=R/'source-preparation.json'
out=subprocess.run(['python3',str(producer),'--repo',str(REPO),'--sha',a.merge,'--stage',str(APP),'--receipt',str(prep)],capture_output=True,text=True)
(R/'source-producer-output.txt').write_text(out.stdout+out.stderr)
assert out.returncode==0,out.stdout+out.stderr
data=json.loads(prep.read_text());assert data['result']=='PASS' and data['source_file_count']==607 and data['public_file_count']==232
for rel,meta in data['source_files'].items():
 b=(APP/rel).read_bytes();assert sha(b)==meta['sha256']
 reviewed=git('show',HEAD+':officina-di-fisica/'+rel)
 assert b==reviewed,'Merge/source differs from reviewed head: '+rel
assert sha((APP/'vercel.json').read_bytes())=='9ed4b984e7c1bd4b807b74318f6cfe973e81024d7776ab97da6465b2017cb34b'
previous=json.loads((B/'public-cover-mime-review-20261211/source-preparation-8bfb7fe9d.json').read_text())
assert set(previous['source_files'])==set(data['source_files'])
source_delta=[rel for rel,v in data['source_files'].items() if v['sha256']!=previous['source_files'][rel]['sha256']]
assert source_delta==['static/js/diario.js'],source_delta
assert set(previous['public_files'])==set(data['public_files'])
public_delta=[rel for rel,v in data['public_files'].items() if v['sha256']!=previous['public_files'][rel]['sha256']]
assert public_delta==['js/diario.js'],public_delta
binding={'recorded_at':dt.datetime.now(ZoneInfo('Europe/Rome')).isoformat(),'pr':pr,'reviewed_head':HEAD,'source_sha':a.merge,'source_files':607,'public_files':232,'reviewed_head_and_merge_source_identical':True,'previous_release_source':'8bfb7fe9df12a187ac548dea64f90789030dcabf','source_delta':source_delta,'public_delta':public_delta,'runtime':'2b0a5b1a2693d60846174d8c99eb2f65fa01a7be5aa3ac9bc49248ce4a491462','source_receipt_sha256':sha(prep.read_bytes()),'producer_git_path':producer_git_path,'producer_sha256':sha(producer_bytes),'producer_source_matches_reviewed_head':True,'static_diary_sha256':data['source_files']['static/js/diario.js']['sha256'],'database_access':False,'adoption':False}
(R/'source-binding.json').write_text(json.dumps(binding,indent=2)+'\n')
env=os.environ.copy();env['VERCEL_PROJECT_ID']='prj_v5IpwtGmelu98vQVQzInfnbvQ0YJ';env['VERCEL_ORG_ID']='team_23uD0RgdInaTaOPEL0EGltup'
cmd=['/opt/homebrew/opt/node@24/bin/node','/Users/andreamarro/.npm-global/lib/node_modules/vercel/dist/vc.js','deploy','--prod','--skip-domain','--yes','--scope','team_23uD0RgdInaTaOPEL0EGltup','--local-config',str(APP/'vercel.json'),'--env','OFFICINA_COMMIT='+a.merge,'--meta','githubCommitSha='+a.merge]
started=dt.datetime.now(ZoneInfo('Europe/Rome')).isoformat();run=subprocess.run(cmd,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
log=run.stdout;(R/'stage-cli.log').write_text(log)
urls=sorted(set(re.findall(r'https://quaderni-ardesia-cric-[a-z0-9]+-andreas-projects-6d4e9791\.vercel\.app',log)))
receipt={'recordedAt':dt.datetime.now(ZoneInfo('Europe/Rome')).isoformat(),'startedAt':started,'sourceSHA':a.merge,'projectId':env['VERCEL_PROJECT_ID'],'sourceFilesVerified':607,'exitCode':run.returncode,'urls':urls,'logSHA256':sha(log.encode()),'stagedWithSkipDomain':True,'promoted':False,'dbActions':False,'stageRoot':str(ROOT)}
(R/'stage-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt));raise SystemExit(run.returncode)
