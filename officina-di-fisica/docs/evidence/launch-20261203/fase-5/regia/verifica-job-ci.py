"""Verifica i check-run associati ai run push, alla SHA e ai job effettivi del prodotto."""
import argparse,datetime,json,re,subprocess,time
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('registrazione',type=Path);p.add_argument('uscita',type=Path);args=p.parse_args()
repository='AndreaMarro/ardesia'
def api(path):
    for i in range(4):
        try:return json.loads(subprocess.check_output(['gh','api','repos/'+repository+'/'+path],stderr=subprocess.PIPE))
        except subprocess.CalledProcessError:
            if i==3:raise
            time.sleep(2**i)
record=json.loads(args.registrazione.read_text());sha=record['sha']
assert re.fullmatch('[a-f0-9]{40}',sha)
checks=api(f'commits/{sha}/check-runs?per_page=100')
assert checks['total_count']==len(checks['check_runs'])>0
by_id={check['id']:check for check in checks['check_runs']}
names={r['name'] for r in record['workflows']}
assert names >= {'Cric corpus engineering','Officina di Fisica'}
verified=[]
for saved in record['workflows']:
    run_id=saved['databaseId'];r=api('actions/runs/'+str(run_id))
    assert (r['event'],r['head_sha'],r['head_branch'],r['name'],r['status'],r['conclusion'],r['run_attempt'])==('push',sha,'officina-di-fisica',saved['name'],'completed','success',saved['attempt'])
    expected={job['databaseId'] for job in saved['jobs']}
    actual={c['id'] for c in by_id.values() if f'/actions/runs/{run_id}/job/' in c['details_url']}
    assert expected==actual and len(actual)>0, (saved['name'],actual,expected)
    result=[]
    for job in saved['jobs']:
        c=by_id[job['databaseId']]
        assert (c['head_sha'],c['name'],c['status'],c['conclusion'],c['app']['slug'])==(sha,job['name'],'completed','success','github-actions')
        assert c['details_url']==job['url'] and c['started_at'] and c['completed_at']
        result.append({'name':c['name'],'status':c['status'],'conclusion':c['conclusion'],'url':c['details_url'],
                       'startedAt':c['started_at'],'completedAt':c['completed_at'],'databaseId':c['id']})
    verified.append({**saved,'status':r['status'],'conclusion':r['conclusion'],'createdAt':r['created_at'],'updatedAt':r['updated_at'],'jobs':result})
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha':sha,'workflows':verified,
         'metodo':'Run autenticati con evento push sul ramo di prodotto e check-run GitHub Actions della stessa SHA. Corrispondenza esatta per run, identificativi, nomi, link e stato terminale dei job.'}
args.uscita.parent.mkdir(parents=True,exist_ok=True)
tmp=args.uscita.with_suffix('.tmp');tmp.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');tmp.replace(args.uscita)
print(f"{sum(len(r['jobs']) for r in verified)} job riusciti su {sha}")
