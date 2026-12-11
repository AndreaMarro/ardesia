from pathlib import Path
import tempfile,subprocess,os,json,datetime,hashlib
from zoneinfo import ZoneInfo
B=Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211')
OUT=B/'public-cover-mime-review-20261211'
stage=json.loads((OUT/'stage-receipt-8bfb7fe9d.json').read_text())
deployment=stage['urls'][0]
env=os.environ.copy();env['VERCEL_PROJECT_ID']='prj_v5IpwtGmelu98vQVQzInfnbvQ0YJ';env['VERCEL_ORG_ID']='team_23uD0RgdInaTaOPEL0EGltup'
base=['/opt/homebrew/opt/node@24/bin/node','/Users/andreamarro/.npm-global/lib/node_modules/vercel/dist/vc.js','curl']
jobs=[('GET','/manuale/copertina.webp',200,'image/webp'),('HEAD','/manuale/copertina.webp',200,'image/webp'),('GET','/manuale/fisica-per-medicina.pdf',403,None),('GET','/manuale/C1.json',403,None),('GET','/manuale/C6.json',403,None),('GET','/manuale/../manuale/fisica-per-medicina.pdf',403,None),('GET','/api/health',200,'application/json')]
rows=[];started=datetime.datetime.now(ZoneInfo('Europe/Rome')).isoformat()
for method,url,status,mime in jobs:
 with tempfile.TemporaryDirectory(prefix='cric-stage-http-') as tmp:
  header=Path(tmp)/'headers';body=Path(tmp)/'body'
  cmd=base+[url,'--deployment',deployment,'--scope','team_23uD0RgdInaTaOPEL0EGltup','--','--silent','--show-error','--max-time','35','--dump-header',str(header),'--output',str(body),'--write-out','%{http_code}','--header','Accept: application/json' if url.endswith('.json') else 'Accept: */*']
  if method=='HEAD':cmd.append('--head')
  result=subprocess.run(cmd,cwd=B/'quaderni-cover-mime-8bfb7fe9d',env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=60)
  http=int(result.stdout.strip()[-3:]) if result.stdout.strip()[-3:].isdigit() else None
  heads={}
  if header.exists():
   for line in header.read_text(errors='replace').splitlines():
    if ':' in line:
     key,value=line.split(':',1);heads[key.lower().strip()]=value.strip()
  payload=body.read_bytes() if body.exists() else b''
  record={'method':method,'path':url,'exitCode':result.returncode,'status':http,'contentType':heads.get('content-type'),'cacheControl':heads.get('cache-control'),'nosniff':heads.get('x-content-type-options'),'bytes':len(payload) if method=='GET' else 0,'expectedStatus':status}
  record['pass']=result.returncode==0 and http==status and (not mime or heads.get('content-type','').startswith(mime))
  if method=='GET' and url=='/manuale/copertina.webp':
   record['sha256']=hashlib.sha256(payload).hexdigest();record['pass']=record['pass'] and record['sha256']=='e8d4ae18e47a22903d85ce82c71a49369080754917c65b97b70436b5b04eb7ed'
  if url=='/api/health' and http==200:
   health=json.loads(payload);record['health']=health;record['pass']=record['pass'] and health.get('commit')==stage['sourceSHA']
  rows.append(record)
report={'schema':'cric.staged-cover-http/v1','startedAt':started,'finishedAt':datetime.datetime.now(ZoneInfo('Europe/Rome')).isoformat(),'deployment':deployment,'sourceSHA':stage['sourceSHA'],'authentication':'Vercel CLI account access; application requests anonymous','methods':['GET','HEAD'],'applicationWrites':False,'credentialsPersisted':False,'checks':rows,'status':'PASS' if all(x['pass'] for x in rows) else 'FAIL'}
(OUT/'stage-http-8bfb7fe9d.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
raise SystemExit(0 if report['status']=='PASS' else 1)
