"""Bounded anonymous reads of the exact native Quaderni inventory; no bypass."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import hashlib
import json
from pathlib import Path
import ssl
import sys
from urllib import error, parse, request
from zoneinfo import ZoneInfo
import certifi

source=Path(sys.argv[1]);out=Path(sys.argv[2]); data=json.loads(source.read_text())
assert data['project_id']=='prj_v5IpwtGmelu98vQVQzInfnbvQ0YJ'
hosts=sorted({d['url'] for d in data['deployments']}|{a['alias'] for a in data['aliases']})
assert len(hosts)<=30 and all(h.startswith('quaderni-ardesia-cric') and h.endswith('.vercel.app') for h in hosts)
class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):return None
def probe(pair):
    host,path=pair
    opener=request.build_opener(request.ProxyHandler({}),NoRedirect,request.HTTPSHandler(context=ssl.create_default_context(cafile=certifi.where())))
    result={'host':host,'path':path,'authenticated':False,'bypassUsed':False}
    try:
        req=request.Request('https://'+host+path,headers={'Range':'bytes=0-127','Accept':'*/*','User-Agent':'CRIC-manual-access-check/20261211'})
        try:response=opener.open(req,timeout=12)
        except error.HTTPError as e:response=e
        with response:
            prefix=response.read(128); location=response.headers.get('Location',''); loc=parse.urlsplit(location)
            result.update(status=response.status,contentType=response.headers.get('Content-Type'),contentLength=response.headers.get('Content-Length'),
                          cacheControl=response.headers.get('Cache-Control'),requestId=response.headers.get('X-Vercel-Id'),
                          locationOriginPath=(loc.scheme+'://'+loc.netloc+loc.path) if loc.netloc else loc.path,
                          prefixBytes=len(prefix),prefixSha256=hashlib.sha256(prefix).hexdigest(),pdfSignature=prefix.startswith(b'%PDF-'),
                          jsonPrefix=prefix.lstrip().startswith((b'{',b'[')))
    except Exception as e:result.update(errorType=type(e).__name__,status=None)
    return result
pairs=[(h,p) for h in hosts for p in ['/manuale/fisica-per-medicina.pdf','/manuale/C1.json','/manuale/indice.json']]
with ThreadPoolExecutor(max_workers=4) as pool: rows=list(pool.map(probe,pairs))
receipt={'observedAt':datetime.now(ZoneInfo('Europe/Rome')).isoformat(timespec='seconds'),'projectId':data['project_id'],
         'inventorySha256':hashlib.sha256(source.read_bytes()).hexdigest(),'hosts':len(hosts),'requests':len(rows),
         'credentialsOrCookiesSent':False,'redirectsFollowed':False,'maxResponseBytes':128,'mutations':0,'observations':rows}
out.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'receipt':str(out),'hosts':len(hosts),'requests':len(rows),'statuses':{str(s):sum(r.get('status')==s for r in rows) for s in {r.get('status') for r in rows}},'exposedPrivate':[{'host':r['host'],'path':r['path'],'status':r['status']} for r in rows if r.get('status') in (200,206) and r['path']!='/manuale/indice.json' and (r.get('pdfSignature') or r.get('jsonPrefix'))]},ensure_ascii=False))
