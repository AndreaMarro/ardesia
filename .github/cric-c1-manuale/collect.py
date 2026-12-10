"""Re-observe existing scientific protocols after a storage/runtime change."""
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

app = Path.cwd()
old = 'f7a1de4d30197d184f0ea4cd1efd1266f7c02cdc1eb565d5edc6e4337eae9744'
runtime = '54af7802a27827213231b980ed81021a52c325c060485c3ee5b46c69b89d1c28'
release = '25965bf8da689883f7a1a4ac28bbf629ae65b52a'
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
        proc=subprocess.run(['node', str(script)], cwd=app, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=1200)
    if proc.returncode:
        print((folder/(script.stem+'.log')).read_text()[-2400:], flush=True)
        raise ValueError(f'{script.name} failed: {proc.returncode}')


def protocol(source, target, require_pin=True):
    original=source.read_text()
    if require_pin and old not in original:
        raise ValueError(f'Missing prior runtime pin: {source}')
    target.write_text(original.replace(old,runtime).replace('9be7ce68847af3d901374e98c7511921d6177d939c547e9b03f2c07a0ebd857d','66f9fe5a7a531bf7ee448271dbdd1c0ee1a17939db6c01da2756beff779ddc69'))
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
    old_folder=app/'editorial/reviews'/(name+'-f7a1-20261210')
    folder=old_folder.with_name(name+'-54af-20261210')
    folder.mkdir()
    scripts=(['census.mjs','browser-canary.mjs','check-viewport.mjs','check-label-projection.mjs']
             if name.startswith('c1-grouped') else ['browser-normal-visibility.mjs','check-complete-glyphs.mjs'])
    for filename in scripts:
        script=folder/filename
        protocol(old_folder/filename,script,require_pin=False)
        run(script,folder)
    if name.startswith('c1-grouped'):
        prior = read(old_folder/'geometry-raw.json')['frames']
        actual = read(folder/'geometry-raw.json')['frames']
        assert len(prior)==len(actual)==1245
        changes=[]
        for a,b in zip(prior,actual):
            if a==b:continue
            assert a['id']==b['id']=='SIM-C1-L008-01'
            labels=[e for e in a['elements'] if e['kind']=='label']
            first=next(e for e in a['elements'] if e['kind']=='ball')
            assert len(labels)==1 and labels[0]['p']==[0,1.12,0] and labels[0]['text']=='Due estremi alla stessa quota'
            expected=[0,1.2,first['p'][2]]
            labels[0]['p']=expected
            assert a==b
            changes.append({'id':b['id'],'x':b['input'],'posizione_attesa':expected})
        assert len(changes)==9 and len({row['x'] for row in changes})==9
        save(folder/'confronto-cartiglio.json',{'pose':len(prior),'pose_identiche':len(prior)-len(changes),'differenze_previste':changes})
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
if before['sha256']!=runtime:
    raise ValueError('Wrong installed runtime: '+before['sha256'])
save(raw/'fingerprint.json',before)
previous = read(Path(__file__).with_name('fingerprint-5f74.json'))
assert previous['sha256']=='5f74a678c57878aad183ff9773e857099ba8478d16e6cec0281e355315b01859'
assert set(previous['files'])==set(before['files']) and previous['protocolSha256']==before['protocolSha256']
assert [name for name in previous['files'] if previous['files'][name]!=before['files'][name]]==['static/manuale/fisica-per-medicina.pdf']
assert before['files']['static/manuale/fisica-per-medicina.pdf']=='a22be7e263fd68876513b7741323f7a20e56ceb65f77f39bcb2b20dde424da41'

if sys.argv[1]=='benches':
    bench()
    group=['bench-fields-optics','experiments-kinematics','experiments-accelerated']
elif sys.argv[1]=='mechanics':
    group=['experiments-force-work-corrected-048','experiments-energy-momentum-corrected-049',
           'experiments-collision-clock-049-supplement','experiment-revisions-independent']
else:
    visibility(sys.argv[1])
    group=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=1 if sys.argv[1]=='benches' else 2) as pool:
    list(pool.map(family, group))
if runtime_fingerprint(app)!=before:
    raise ValueError('Runtime changed during real capture')
