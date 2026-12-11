from pathlib import Path
import tempfile,subprocess,os,json,datetime as dt,hashlib,argparse
from zoneinfo import ZoneInfo
p=argparse.ArgumentParser();p.add_argument('--public',action='store_true');a=p.parse_args()
B=Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211');OUT=B/'quaderni-release-416'
stage=json.loads((OUT/'stage-receipt.json').read_text());prep=json.loads((OUT/'source-preparation.json').read_text())
assert len(stage['urls'])==1 and prep['source_sha']==stage['sourceSHA']
deployment='https://quaderni-ardesia-cric.vercel.app' if a.public else stage['urls'][0]
env=os.environ.copy();env['VERCEL_PROJECT_ID']='prj_v5IpwtGmelu98vQVQzInfnbvQ0YJ';env['VERCEL_ORG_ID']='team_23uD0RgdInaTaOPEL0EGltup'
jobs=[('GET','/manuale/copertina.webp',200,['image/webp']),('HEAD','/manuale/copertina.webp',200,['image/webp']),('GET','/manuale/fisica-per-medicina.pdf',403,[]),('GET','/manuale/C1.json',403,[]),('GET','/manuale/C6.json',403,[]),('GET','/manuale/../manuale/fisica-per-medicina.pdf',403,[]),('GET','/api/health',200,['application/json']),('GET','/js/diario.js',200,['application/javascript','text/javascript'])]
rows=[];started=dt.datetime.now(ZoneInfo('Europe/Rome')).isoformat()
for method,url,status,mimes in jobs:
 with tempfile.TemporaryDirectory(prefix='cric416-http-') as tmp:
  header=Path(tmp)/'headers';body=Path(tmp)/'body'
  flags=['--silent','--show-error','--max-time','35','--dump-header',str(header),'--output',str(body),'--write-out','%{http_code}','--header','Accept: application/json' if url.endswith('.json') else 'Accept: */*']
  if method=='HEAD':flags.append('--head')
  if a.public:cmd=['/usr/bin/curl',deployment+url]+flags
  else:cmd=['/opt/homebrew/opt/node@24/bin/node','/Users/andreamarro/.npm-global/lib/node_modules/vercel/dist/vc.js','curl',url,'--deployment',deployment,'--']+flags
  result=subprocess.run(cmd,cwd=stage['stageRoot'],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=60)
  http=int(result.stdout.strip()[-3:]) if result.stdout.strip()[-3:].isdigit() else None
  heads={}
  if header.exists():
   for line in header.read_text(errors='replace').splitlines():
    if ':' in line:
     key,value=line.split(':',1);heads[key.lower().strip()]=value.strip()
  payload=body.read_bytes() if body.exists() else b''
  record={'method':method,'path':url,'exitCode':result.returncode,'status':http,'contentType':heads.get('content-type'),'cacheControl':heads.get('cache-control'),'nosniff':heads.get('x-content-type-options'),'bytes':len(payload) if method=='GET' else 0,'expectedStatus':status}
  record['pass']=result.returncode==0 and http==status and (not mimes or any(heads.get('content-type','').startswith(m) for m in mimes))
  if method=='GET' and url in ['/manuale/copertina.webp','/js/diario.js']:
   record['sha256']=hashlib.sha256(payload).hexdigest();record['expectedSHA256']=prep['public_files'][url[1:]]['sha256'];record['pass']=record['pass'] and record['sha256']==record['expectedSHA256']
  if url=='/api/health' and http==200:
   health=json.loads(payload);record['health']=health;record['pass']=record['pass'] and health.get('commit')==stage['sourceSHA']
  rows.append(record)
report={'schema':'cric.release416-http/v1','startedAt':started,'finishedAt':dt.datetime.now(ZoneInfo('Europe/Rome')).isoformat(),'deployment':deployment,'sourceSHA':stage['sourceSHA'],'authentication':'None' if a.public else 'Vercel CLI account access; application requests anonymous','methods':['GET','HEAD'],'applicationWrites':False,'credentialsPersisted':False,'checks':rows,'status':'PASS' if all(x['pass'] for x in rows) else 'FAIL','scope':'Eight scoped HTTP/source checks, not a full native user journey or live database inventory.'}
path=OUT/('public-http.json' if a.public else 'stage-http.json')
assert not path.exists(),'Preserve earlier attempt and use a reviewed successor filename instead of overwriting'
path.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report));raise SystemExit(0 if report['status']=='PASS' else 1)
