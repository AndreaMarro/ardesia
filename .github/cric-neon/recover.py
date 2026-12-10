"""Re-observe existing scientific protocols after a storage/runtime change."""
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import shutil
import tempfile
import zipfile
import stat

app = Path.cwd()
old = 'b9fa19b68afb957a16c10ac27bef8a5e2e0498ee6e75b0d646dd741b1e5409ee'
runtime = 'f7a1de4d30197d184f0ea4cd1efd1266f7c02cdc1eb565d5edc6e4337eae9744'
release = '4df42bd41c7cbd5b8c294ddb9f0d6dd335de716f'
raw = app / 'var/neon-observations'
raw.mkdir(parents=True, exist_ok=True)
sys.path.insert(0,str(app))
from tools.corpus_engineering.runtime_fingerprint import runtime_fingerprint


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n')


def run(script, folder, extra=None):
    env = dict(os.environ, PYTHON=sys.executable, ASTRA_SHOTS=str(folder), ASTRA_RESULTS=str(folder),
               PYTHONDONTWRITEBYTECODE='1')
    env.update(extra or {})
    env['PATH']=str(Path(sys.executable).parent)+os.pathsep+env['PATH']
    with (folder/(script.stem+'.log')).open('wb') as log:
        proc=subprocess.run(['node', str(script)], cwd=app, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=780)
    if proc.returncode:
        print((folder/(script.stem+'.log')).read_text()[-2400:], flush=True)
        raise ValueError(f'{script.name} failed: {proc.returncode}')


def protocol(source, target, require_pin=True):
    original=source.read_text()
    if require_pin and old not in original:
        raise ValueError(f'Missing prior runtime pin: {source}')
    target.write_text(original.replace(old,runtime))
    return dict(originalSha256=digest(source), observedSha256=digest(target))


def family(name):
    cases = {'bench-fields-optics':22, 'experiments-kinematics':66, 'experiments-accelerated':52,
             'experiments-force-work-corrected-048':68, 'experiments-energy-momentum-corrected-049':104,
             'experiments-collision-clock-049-supplement':24, 'experiment-revisions-independent':58}
    folder=raw/name
    folder.mkdir()
    source=app/'tests/corpus'/('browser-'+name+'.mjs')
    script=source.with_name('.observed-'+source.name)
    pins=protocol(source,script)
    run(script,folder)
    proof=folder/('report.json' if name=='experiment-revisions-independent' else 'consumer.json')
    observed=read(proof)
    if observed['terminalStatus']!='PASS' or observed['errors'] or len(observed['cases'])!=cases[name] or observed['protocolSha256']!=pins['observedSha256']:
        raise ValueError('Incomplete real browser cases: '+name)
    if observed.get('runtimeProfileSha256',observed.get('runtimeFingerprint',{}).get('sha256')) != runtime:
        raise ValueError('Browser observed different runtime: '+name)
    (folder/source.name).write_bytes(script.read_bytes())
    save(folder/'provenance.json',{'sourceCommit':release,'runtime':runtime,'originalProtocolSha256':pins['originalSha256'],
         'actualProtocolSha256':pins['observedSha256'],'exitCode':0,'actualCases':cases[name],'actualReportSha256':digest(proof)})
    print(name,cases[name],digest(proof),flush=True)


def visibility(name):
    old_folder=app/'editorial/reviews'/(name+'-b9fa-20261210')
    folder=old_folder.with_name(name+'-f7a1-20261210')
    folder.mkdir()
    scripts=(['census.mjs','browser-canary.mjs','check-viewport.mjs','check-label-projection.mjs']
             if name.startswith('c1-grouped') else ['browser-normal-visibility.mjs','check-complete-glyphs.mjs'])
    for filename in scripts:
        script=folder/filename
        protocol(old_folder/filename,script,require_pin=False)
        run(script,folder)
    old_manifest=read(old_folder/'manifest.json')
    compared={k:{'prior':v,'observed':digest(folder/k)} for k,v in old_manifest['files'].items()
              if k.endswith('.png') and (folder/k).is_file()}
    if not compared:
        raise ValueError('No matching frames')
    save(folder/'frame-comparison.json',compared)
    folder.rename(raw/name)
    print(name,len(compared),sum(r['prior']==r['observed'] for r in compared.values()),flush=True)


def bench():
    name='bench035'
    folder=raw/name
    folder.mkdir()
    run(app/'tools/corpus_engineering/browser_benches_035.mjs',folder)
    result=read(folder/'report.json')
    prior=read(app/'editorial/reviews/bench-mechanics-fluids-035-browser.json')
    expected={f'LAB3D-{i:02d}-{mode}.png' for i in range(1,6) for mode in ('2d','3d')}
    if not (result['runtimeFingerprint']['sha256']==runtime and result['instrumentSha256']==prior['instrumentSha256']
            and result['records']==prior['records'] and len(result['records'])==10 and not result['pageErrors']
            and result['humanApproval']=='NOT_RUN' and result['newPublications']==0 and result['database']=='disposable_sqlite'
            and set(result['imageSha256ByName'])==expected):
        raise ValueError('Current 035 observations failed')
    for key,hash_value in result['imageSha256ByName'].items():
        if digest(folder/key)!=hash_value:
            raise ValueError('035 frame mismatch: '+key)
    save(folder/'capture.json',dict(status='CAPTURED_035_ONLY',commit=release,runtime=runtime,cases=10,
         changedImages=sorted(n for n in expected if result['imageSha256ByName'][n]!=prior['imageSha256ByName'].get(n)),
         reportSha256=digest(folder/'report.json'),publicationAuthorized=False))
    print(name,10,digest(folder/'report.json'),flush=True)



before=runtime_fingerprint(app)
assert before['sha256']==runtime
origin=16416674686
expected='cc1b99d3ebde630f9d6c2f85722e5300e03244ce78462cd918e9e011d73b35c9'
def api(path):
    return json.loads(subprocess.check_output(['gh','api','repos/AndreaMarro/ardesia/'+path]))
meta=api('actions/artifacts/'+str(origin))
failed_job=api('actions/jobs/149234074395')
assert failed_job['run_id']==48569714210 and failed_job['conclusion']=='failure' and failed_job['name']=='measure (benches)'
assert meta['name']=='cric-neon-observations-benches-c2894719d1395c7a3ebc6462fc7fab5f930b166c' and meta['digest']=='sha256:'+expected
with tempfile.TemporaryDirectory() as temp:
    archive=Path(temp)/'source.zip'
    with archive.open('xb') as out:
        subprocess.run(['gh','api','repos/AndreaMarro/ardesia/actions/artifacts/'+str(origin)+'/zip'],stdout=out,check=True)
    assert archive.stat().st_size==meta['size_in_bytes'] and digest(archive)==expected
    with zipfile.ZipFile(archive) as z:
        for i in z.infolist():
            dst=(raw/i.filename).resolve()
            assert raw.resolve() in dst.parents and not stat.S_ISLNK(i.external_attr>>16)
            if i.is_dir():
                dst.mkdir(parents=True,exist_ok=True)
            else:
                dst.parent.mkdir(parents=True,exist_ok=True)
                with z.open(i) as fr,dst.open('xb') as to:shutil.copyfileobj(fr,to)
assert read(raw/'fingerprint.json')==before
previous_report=raw/'bench035/report.json';capture=read(raw/'bench035/capture.json');observed=read(previous_report)
assert capture['status']=='CAPTURED_035_ONLY' and capture['runtime']==runtime and capture['cases']==10 and capture['commit']==release
assert capture['reportSha256']==digest(previous_report)=='26a6521c7d5cbe6659cc4c98c1dd1620a2fed6693bcd28f87dccbb3bc03491d5'
assert observed['runtimeFingerprint']==before and len(observed['records'])==10 and not observed['pageErrors'] and not observed['newPublications']
assert all(digest(raw/'bench035'/name)==value for name,value in observed['imageSha256ByName'].items())
receipt={'previousRun':48569714210,'previousJob':149234074395,'previousArtifact':origin,'previousArtifactSha256':expected,
         'admittedIndividualReceipts':{'bench035':digest(previous_report)},'newIndividualRuns':[]}
for name,count in {'bench-fields-optics':22,'experiments-kinematics':66,'experiments-accelerated':52}.items():
    folder=raw/name;receipt_file=folder/'provenance.json'
    if receipt_file.is_file():
        p=read(receipt_file);proof=read(folder/'consumer.json');source=app/'tests/corpus'/('browser-'+name+'.mjs')
        assert p['sourceCommit']==release and p['exitCode']==0 and p['runtime']==runtime and p['actualCases']==count
        assert p['actualReportSha256']==digest(folder/'consumer.json') and p['originalProtocolSha256']==digest(source)
        assert p['actualProtocolSha256']==digest(folder/source.name)==proof['protocolSha256']
        assert proof['terminalStatus']=='PASS' and not proof['errors'] and len(proof['cases'])==count and proof['runtimeProfileSha256']==runtime
        receipt['admittedIndividualReceipts'][name]=p['actualReportSha256']
        print('Reused terminal receipt',name,p['actualReportSha256'],flush=True)
    else:
        if folder.is_dir():
            print('Incomplete prior files',name,sorted(p.name for p in folder.iterdir())[:50],flush=True)
            shutil.rmtree(folder)
        print('Reobserving incomplete family without competing browsers', name,flush=True)
        family(name)
        receipt['newIndividualRuns'].append(name)
assert runtime_fingerprint(app)==before
save(raw/'bench-recovery.json',receipt)
