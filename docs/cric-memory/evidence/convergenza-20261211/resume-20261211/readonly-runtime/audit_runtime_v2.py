#!/usr/bin/env python3
"""Read-only deployment audit. Writes only this isolated evidence directory."""
import concurrent.futures,datetime,hashlib,json,ssl,subprocess,urllib.request,urllib.error
from pathlib import Path
from zoneinfo import ZoneInfo
BASE=Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210')
CAM=BASE/'lancio-20261211'
OUT=Path(__file__).parent
SHA='194d0710532b583b89c3da008639741953efa427'
APP=CAM/'quaderni-monorepo-194d'/'officina-di-fisica'
Q='https://quaderni-ardesia-cric.vercel.app'
L='https://cric.studio'
def now(): return datetime.datetime.now(ZoneInfo('Europe/Rome')).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()
def load(p): return json.loads(p.read_text())
report={'schema':'cric.readonly-runtime-audit/v1','started_at':now(),'reviewer':'/root/runtime_reconstruction','expected_commit':SHA,'status':'RUNNING','checks':[],'limitations':['Read-only anonymous GET/HEAD requests only; no demo account or enrollment created.','No authenticated student journey, no database export and no editorial publication.','PDF continuity and 991-head equality are historical native receipts at 04:50 CET; this audit verifies receipt and backup bytes, not a new live database transaction.','Vercel READY and commit metadata are joined to observed public bytes; metadata alone is not treated as application correctness.']}
manifest=load(CAM/'quaderni-source-3e80-receipt.json')
landing=load(CAM/'landing-release-418-0508/preparation-receipt.json')
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**kw): return None
import certifi
opener=urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=certifi.where())))
def get(url,accept='*/*',limit=None,range_header=None):
 headers={'Accept':accept,'User-Agent':'CRIC-ReadOnly-Audit/20261211'}
 if range_header: headers['Range']=range_header
 req=urllib.request.Request(url,headers=headers,method='GET')
 try:r=opener.open(req,timeout=25)
 except urllib.error.HTTPError as e:r=e
 with r:
  data=r.read() if limit is None else r.read(limit)
  row={'url':url,'status':r.status,'content_type':r.headers.get('Content-Type'),'cache_control':r.headers.get('Cache-Control'),'location':r.headers.get('Location'),'observed_bytes':len(data),'sha256':sha(data)}
 return row,data
def asset(args):
 origin,rel,expected=args
 try:
  row,data=get(origin+'/'+rel)
  row.update(kind='asset',path=rel,expected_sha256=expected,pass_=row['status']==200 and sha(data)==expected)
  row['pass']=row.pop('pass_')
  return row
 except Exception as e:return {'kind':'asset','path':rel,'url':origin+'/'+rel,'pass':False,'error':str(e)}
try:
 initial,data=get(Q+'/api/health','application/json')
 health=json.loads(data);initial.update(kind='health',commit=health.get('commit'),pass_=initial['status']==200 and health.get('commit')==SHA);initial['pass']=initial.pop('pass_');report['checks'].append(initial)
 raw=subprocess.check_output(['git','-C',str(BASE/'memory'),'ls-tree','-rz',SHA+':officina-di-fisica','--',*manifest['selection']])
 gitfiles={}
 for entry in raw.split(b'\0'):
  if not entry:continue
  head,name=entry.split(b'\t',1);mode,kind,blob=head.decode().split();gitfiles[name.decode()]=blob
 errors=[]
 for rel,v in manifest['source_files'].items():
  b=(APP/rel).read_bytes();blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
  if sha(b)!=v['sha256'] or blob!=gitfiles.get(rel) or blob!=v['git_blob']:errors.append(rel)
 source={'kind':'local_source','selected_count':len(gitfiles),'expected_count':607,'manifest_file_count':len(manifest['source_files']),'exact_git_file_set':set(gitfiles)==set(manifest['source_files']),'mismatches':errors,'pass':len(gitfiles)==607 and set(gitfiles)==set(manifest['source_files']) and not errors};report['checks'].append(source)
 public_actual={p.relative_to(APP/'public').as_posix():sha(p.read_bytes()) for p in (APP/'public').rglob('*') if p.is_file()}
 public_expected={p:v['sha256'] for p,v in manifest['public_files'].items()}
 report['checks'].append({'kind':'public_bundle','file_count':len(public_actual),'expected_count':232,'exact_file_set_and_hashes':public_actual==public_expected,'manual_paths':sorted(p for p in public_actual if p.startswith('manuale/')),'protected_figures_absent':not any(p.startswith('figures/') for p in public_actual),'pass':public_actual==public_expected and len(public_actual)==232 and sorted(p for p in public_actual if p.startswith('manuale/'))==['manuale/copertina.webp','manuale/indice.json','manuale/lettura.css'] and not any(p.startswith('figures/') for p in public_actual)})
 tasks=[(Q,p,h) for p,h in public_expected.items()]+[(L,p,h) for p,h in landing['publicFiles'].items()]
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
  report['checks'].extend(pool.map(asset,tasks))
 for path,rel in [('/', 'multidiscipline/index.html'),('/studente.html','studente.html'),('/manuale.html','manuale.html')]:
  row,data=get(Q+path);row.update(kind='deep_link_entry',path=path,expected_sha256=public_expected[rel],pass_=row['status']==200 and sha(data)==public_expected[rel]);row['pass']=row.pop('pass_');report['checks'].append(row)
 for path in ['/manuale/fisica-per-medicina.pdf','/manuale/C1.json','/manuale/C6.json','/download/C1/dispensa','/download/C6/simulazioni']:
  for accept in ['application/json','text/html']:
   row,data=get(Q+path,accept,limit=256,range_header='bytes=0-127')
   row.update(kind='anonymous_boundary',path=path,accept=accept,body_sample_saved=False,is_pdf_prefix=data.startswith(b'%PDF-'),pass_=row['status']==403 and not data.startswith(b'%PDF-'))
   row['pass']=row.pop('pass_');report['checks'].append(row)
 row,data=get(Q+'/api/state','application/json');state=json.loads(data);row.update(kind='anonymous_state',user_is_null=state.get('user') is None,mode=state.get('mode'),pass_=row['status']==200 and state.get('user') is None);row['pass']=row.pop('pass_');report['checks'].append(row)
 for path in ['/manuale.pdf','/manuale/fisica-per-medicina.pdf','/studente.html','/api/health']:
  row,data=get(L+path,limit=256);row.update(kind='landing_exclusion',path=path,pass_=row['status']==404);row['pass']=row.pop('pass_');report['checks'].append(row)
 ev=BASE/'memory/docs/cric-memory/evidence/convergenza-20261211/release-417'
 before=load(ev/'backup-before-receipt.json');after=load(ev/'pdf-preservation-receipt.json')
 backup=CAM/'quaderni-archive-prepare-0435/pdf-preservation-0449/production-after.sqlite3'
 actual_backup=sha(backup.read_bytes())
 report['checks'].append({'kind':'historical_native_pdf_continuity','observed_at':after['recorded_at'],'receipt_sha256':sha((ev/'pdf-preservation-receipt.json').read_bytes()),'source_commit':after['source_commit'],'heads_count':after['heads_count'],'versions_count':after['versions_count'],'heads_equal':before['heads_sha256']==after['heads_sha256'],'versions_equal':before['versions_sha256']==after['versions_sha256'],'durable_pdf_count':after['durable_pdf_count'],'all_thirteen_readbacks':len(after['pdfs'])==13 and all(x['durable_read_back'] for x in after['pdfs']),'after_backup_bytes':backup.stat().st_size,'after_backup_sha256':actual_backup,'matches_receipt_backup':actual_backup==after['after_backup']['sha256'],'new_live_database_read':False,'pass':after['heads_and_versions_unchanged'] and before['heads_sha256']==after['heads_sha256'] and before['versions_sha256']==after['versions_sha256'] and len(after['pdfs'])==13 and all(x['durable_read_back'] for x in after['pdfs']) and actual_backup==after['after_backup']['sha256']})
 final,data=get(Q+'/api/health','application/json');health=json.loads(data);final.update(kind='health_final',commit=health.get('commit'),pass_=final['status']==200 and health.get('commit')==SHA);final['pass']=final.pop('pass_');report['checks'].append(final)
 report['status']='PASS' if all(c['pass'] for c in report['checks']) else 'FAIL'
except Exception as e:
 report['status']='FAIL';report['error']=repr(e)
finally:
 report['preparation_correction']='Initial attempt stopped before any completed checks because Python had no default CA file. This attempt uses installed certifi CA roots with full certificate verification; original FAIL is retained.';report['finished_at']=now();report['summary']={'checks':len(report['checks']),'passed':sum(c.get('pass',False) for c in report['checks']),'failed':[{'kind':c.get('kind'),'path':c.get('path'),'url':c.get('url'),'error':c.get('error'),'status':c.get('status')} for c in report['checks'] if not c.get('pass',False)]}
 p=OUT/'runtime-audit-v2.json'
 if p.exists(): raise SystemExit('Existing receipt; refusing overwrite')
 p.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ['status','started_at','finished_at','summary']},ensure_ascii=False))
