"""Receive only the named successful specialist jobs and verify GitHub's ZIP digests."""
import hashlib
import json
import shutil
import stat
import sys
import subprocess
import tempfile
import zipfile
from pathlib import Path


def api(path):
    return json.loads(subprocess.check_output(['gh','api','repos/AndreaMarro/ardesia/'+path]))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


spec=json.loads(Path('../.github/cric-assemble/inputs.json').read_text())
raw=Path('var/neon-observations')
raw.mkdir(parents=True,exist_ok=True)
verified=[]
selected=json.loads(Path('../.github/cric-assemble/visual-groups.json').read_text()) if '--visual' in sys.argv else list(spec['groups'])
for name in selected:
    source=spec['groups'][name]
    run_id=source['run']
    head=source['head']
    job_name=source.get('job','measure ('+name+')')
    run=api(f'actions/runs/{run_id}')
    assert run['head_sha']==head and run['head_branch']=='ops/cric-science-estremi-20261210' and run['path']==source['workflow']
    jobs=api(f'actions/runs/{run_id}/attempts/{run["run_attempt"]}/jobs')['jobs']
    matched=[j for j in jobs if j['name']==job_name and j['status']=='completed' and j['conclusion']=='success']
    assert len(matched)==1,(name,'no successful single job')
    expected=f'cric-c1-observations-{name}-{head}'
    a,=[item for item in api(f'actions/runs/{run_id}/artifacts')['artifacts'] if item['name']==expected and not item['expired']]
    assert source['artifact']==a['id'] and source['digest']==a['digest'] and source['bytes']==a['size_in_bytes']
    assert source['attempt']==run['run_attempt'] and source['jobId']==matched[0]['id']
    with tempfile.TemporaryDirectory() as directory:
        root=Path(directory)
        z=root/'archive.zip'
        with z.open('xb') as out:
            subprocess.run(['gh','api','repos/AndreaMarro/ardesia/actions/artifacts/'+str(a['id'])+'/zip'],stdout=out,check=True)
        assert z.stat().st_size==a['size_in_bytes'] and 'sha256:'+sha(z)==a['digest']
        with zipfile.ZipFile(z) as pack:
            for info in pack.infolist():
                assert not stat.S_ISLNK(info.external_attr>>16)
                target=(raw/info.filename).resolve()
                assert raw.resolve() in target.parents
                if info.is_dir():
                    target.mkdir(parents=True,exist_ok=True)
                    continue
                target.parent.mkdir(parents=True,exist_ok=True)
                if target.exists():
                    assert target==raw.resolve()/'fingerprint.json' and target.read_bytes()==pack.read(info)
                    continue
                with pack.open(info) as inp,target.open('xb') as out:
                    shutil.copyfileobj(inp,out)
    verified.append({'group':name,'run':run_id,'head':head,'attempt':run['run_attempt'],'job':matched[0]['id'],
                     'artifact':a['id'],'bytes':a['size_in_bytes'],'digest':a['digest']})
(raw/'receipts.json').write_text(json.dumps(verified,indent=2)+'\n')
