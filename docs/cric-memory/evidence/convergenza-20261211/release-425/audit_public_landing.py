from pathlib import Path
from zoneinfo import ZoneInfo
import certifi,ssl,urllib.request,urllib.error,hashlib,json,datetime,concurrent.futures
OUT=Path(__file__).parent
assert not (OUT/'public-byte-audit.json').exists(), 'Do not overwrite original public audit'
BASE=Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210')
MANIFEST=BASE/'lancio-20261211/mobile-journey-current/repo/docs/cric-memory/evidence/paperclip-20261210/vetrina-commerciale-20261210/anteprime-20261211/ripresa-libro-20261211/manifest.json'
PIN='f2e0ff80f6589b897e8183fb9a7e67f2420df37a6b865ef960953ff7dff82e6d'
URL='https://cric.studio'
sha=lambda b:hashlib.sha256(b).hexdigest()
now=lambda:datetime.datetime.now(ZoneInfo('Europe/Rome')).isoformat()
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**kw):return None
opener=urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=certifi.where())))
def get(path,pin=None,excluded=False):
 request=urllib.request.Request(URL+path,headers={'Accept':'*/*','Accept-Encoding':'identity','User-Agent':'CRIC-ReadOnly-Landing-Audit/20261211'},method='GET')
 try:r=opener.open(request,timeout=25)
 except urllib.error.HTTPError as error:r=error
 with r:
  data=r.read(256 if excluded else 8*1024*1024+1)
  if not excluded:assert len(data)<=8*1024*1024
  actual=sha(data)
  return {'path':path,'status':r.status,'contentType':r.headers.get('Content-Type'),'contentEncoding':r.headers.get('Content-Encoding'),'bytesRead':len(data),'sha256':actual,'expectedSHA256':pin,'kind':'exclusion' if excluded else 'published_file','pass':r.status==404 if excluded else r.status==200 and actual==pin}
raw=MANIFEST.read_bytes();assert sha(raw)==PIN
manifest=json.loads(raw);assert len(manifest['files'])==27
report={'schema':'cric.landing-public-byte-audit/v1','startedAt':now(),'sourceMerge':'b8dd41d8d1c19555565e5803d464a38cc6ccb47f','expectedDeployment':'dpl_3jNrSjzLC7qw7UxoXkxJrztxaYTR','url':URL,'manifestSHA256':PIN,'anonymous':True,'methods':['GET'],'serviceWrites':False,'checks':[],'limitations':['Checks observed public response bytes and eight explicit exclusions; no exhaustive arbitrary-path or assistive-technology audit.']}
try:
 jobs=[('/' if name=='index.html' else '/'+name,pin) for name,pin in manifest['files'].items()]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:report['checks'].extend(executor.map(lambda pair:get(*pair),jobs))
 excluded=['/manuale.pdf','/fisica-per-medicina.pdf','/manuale/fisica-per-medicina.pdf','/manuale/C1.json','/manuale/C6.json','/studente.html','/api/health','/api/state']
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:report['checks'].extend(executor.map(lambda path:get(path,excluded=True),excluded))
 report['status']='PASS' if all(row['pass'] for row in report['checks']) else 'FAIL'
except Exception as error:report.update(status='ERROR',error=type(error).__name__+': '+str(error))
report['finishedAt']=now();report['summary']={'passed':sum(row['pass'] for row in report['checks']),'failed':sum(not row['pass'] for row in report['checks']),'filesChecked':sum(row['kind']=='published_file' for row in report['checks']),'exclusionsChecked':sum(row['kind']=='exclusion' for row in report['checks'])}
path=OUT/'public-byte-audit.json';path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':report['status'],'summary':report['summary'],'receipt':str(path),'sha256':sha(path.read_bytes())}))
