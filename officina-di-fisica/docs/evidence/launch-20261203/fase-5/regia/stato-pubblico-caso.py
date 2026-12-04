"""Osservazione anonima sul dominio, senza invii o sessioni."""
import concurrent.futures,datetime,json,sys
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError

origin='https://officina-di-fisica.vercel.app'
def get(route):
    req=Request(origin+route,headers={'Accept':'application/json','Cache-Control':'no-cache','User-Agent':'CRIC-F5-verifica'})
    try:
        with urlopen(req,timeout=25) as resp:
            body=json.load(resp)
            if route.endswith('/health'):return {key:body.get(key) for key in ('commit','edition','product')}
            return {'status':resp.status,'id':body.get('id'),'version':body.get('version')}
    except HTTPError as exc:return {'status':exc.code}
routes=['/api/item/'+key for key in ('C2-E001','C2-E007','C3-E003','C2-Q071','SIM-C2-L004-03')]
before=get('/api/health')
with concurrent.futures.ThreadPoolExecutor(5) as pool: rows=dict(zip(routes,pool.map(get,routes)))
after=get('/api/health')
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'host':origin,'healthBefore':before,'guestGET':rows,'healthAfter':after}
assert before==after and rows['/api/item/C2-E001']['status']==200 and all(rows[route]['status']==403 for route in routes[1:])
Path(sys.argv[1]).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
