#!/usr/bin/env python3
"""Run the repository's 035 collector once on a trusted SHA, outside the product tree."""
import argparse, json, os, shutil, signal, subprocess, sys, tarfile, tempfile
from pathlib import Path
from reconcile import APP, DIRS, EXTRA, INSTRUMENT, PROOF, PROTOCOL, inspect, sha

def collect(a):
    if len(a.ref)!=40 or any(c not in '0123456789abcdef' for c in a.ref):
        raise ValueError('Supply the exact 40-character commit of the trusted code')
    report=inspect(a)
    if report['commit']!=a.ref or not report['computed'] or not report['instrumentMatches']:
        raise ValueError('Commit, dependencies or collector inconsistent')
    if sys.platform=='darwin' and not Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome').is_file():
        raise ValueError('The repository collector needs Google Chrome')
    git=['git','--no-replace-objects','-C',str(a.repo.resolve())]
    source=json.loads(subprocess.check_output(git+['show',a.ref+':'+APP+PROOF]))
    path=a.out.resolve()
    if path.exists():raise ValueError('Use a new output directory')
    with tempfile.TemporaryDirectory(prefix='cric-035-') as tmp:
        root=Path(tmp).resolve()
        app=root/APP
        source_paths=set(DIRS+EXTRA+(PROTOCOL,INSTRUMENT,'multidiscipline','tools/__init__.py',
            'tools/corpus_engineering/__init__.py'))
        listing=subprocess.check_output(git+['ls-tree','-rz','--name-only',a.ref,'--',APP]).decode().split('\0')
        names={name[len(APP):] for name in listing if name.startswith(APP)}
        targets=[APP+p for p in sorted(source_paths) if p in names or any(n.startswith(p+'/') for n in names)]
        with subprocess.Popen(git+['archive','--format=tar',a.ref,'--',*targets],stdout=subprocess.PIPE) as proc:
            with tarfile.open(fileobj=proc.stdout,mode='r|') as archive:
                for entry in archive:
                    if entry.isdir():continue
                    dest=root/entry.name
                    if not entry.isfile() or root not in dest.resolve().parents:
                        raise ValueError('Unsupported entry '+entry.name)
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    with archive.extractfile(entry) as src,dest.open('xb') as dst:shutil.copyfileobj(src,dst)
            proc.stdout.close()
            if proc.wait():raise RuntimeError('Git archive failed')
        if sha((app/INSTRUMENT).read_bytes())!=source['instrumentSha256']:
            raise ValueError('Instrument differs in exported tree')
        (app/'node_modules').symlink_to(a.modules.resolve(),target_is_directory=True)
        env={k:v for k,v in os.environ.items() if k in ('PATH','HOME','LANG','TMPDIR','LC_ALL','USER','LOGNAME','SYSTEMROOT')}
        env.update(ASTRA_RESULTS=str(path),PYTHONDONTWRITEBYTECODE='1',PYTHONNOUSERSITE='1')
        actual=json.loads(subprocess.check_output(['python3','-m','tools.corpus_engineering.runtime_fingerprint'],cwd=app,env=env))
        if actual['sha256']!=report['computed']:raise ValueError('Export differs from Git or dependency bytes')
        path.mkdir(parents=True)
        with (path/'collector.log').open('xb') as log:
            proc=subprocess.Popen(['node',INSTRUMENT],env=env,cwd=app,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            try:
                if proc.wait(timeout=240):raise RuntimeError('Collector failed, inspect collector.log')
            finally:
                try:os.killpg(proc.pid,signal.SIGTERM)
                except ProcessLookupError:pass
                proc.wait(timeout=10)
        result=json.loads((path/'report.json').read_text())
        expected={f'LAB3D-{i:02d}-{mode}.png' for i in range(1,6) for mode in ('2d','3d')}
        if not (result['runtimeFingerprint']==actual and result['instrumentSha256']==source['instrumentSha256']
            and result['records']==source['records'] and len(result['records'])==10 and not result['pageErrors']
            and result['humanApproval']=='NOT_RUN' and result['newPublications']==0
            and result['database']=='disposable_sqlite' and set(result['imageSha256ByName'])==expected):
            raise ValueError('New observations require review')
        for name,hexdigest in result['imageSha256ByName'].items():
            if sha((path/name).read_bytes())!=hexdigest:raise ValueError('Image digest mismatch')
        summary=dict(status='CAPTURED_035_ONLY',commit=a.ref,runtime=actual['sha256'],cases=10,
            changedImages=sorted(n for n in expected if result['imageSha256ByName'][n]!=source['imageSha256ByName'].get(n)),
            reportSha256=sha((path/'report.json').read_bytes()),publicationAuthorized=False)
        (path/'capture.json').write_text(json.dumps(summary,indent=2)+'\n')
        print(json.dumps(summary))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=Path,required=True)
    p.add_argument('--modules',type=Path,required=True)
    p.add_argument('--ref',required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    args.log=None
    try:collect(args)
    except Exception as e:
        print(json.dumps(dict(status='CAPTURE_BLOCKED',reason=str(e)[:320],publicationAuthorized=False)))
        sys.exit(1)
