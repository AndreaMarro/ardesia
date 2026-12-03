"""Export only the Git blobs used by the hosted app, then attest their bytes."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile

p = argparse.ArgumentParser()
p.add_argument('repository', type=Path)
p.add_argument('revision')
p.add_argument('target', type=Path)
p.add_argument('receipt', type=Path)
a = p.parse_args()

def git(*args):
    return subprocess.check_output(['git', '-C', a.repository, *args], text=True).strip()

sha = git('rev-parse', a.revision + '^{commit}')
tree = git('rev-parse', sha + ':officina-di-fisica')
paths = set(git('ls-tree', '--name-only', tree).splitlines()) & {
    '.python-version', '.vercelignore', 'api', 'app.py', 'content', 'contracts', 'extensions',
    'materials', 'migrations', 'multidiscipline', 'package.json', 'package-lock.json',
    'policies', 'requirements.txt', 'server', 'static', 'vercel.json',
}
paths.update(('tools/inventario.py', 'tools/pubblica_statici.py'))
a.target.mkdir(exist_ok=False)
with subprocess.Popen(['git', '-C', a.repository, 'archive', tree, '--', *sorted(paths)], stdout=subprocess.PIPE) as archive:
    with tarfile.open(fileobj=archive.stdout, mode='r|') as tar:
        for member in tar:
            if member.isfile() and not member.name.startswith('content/analisi1/'):
                tar.extract(member, a.target, filter='data')
    if archive.wait():
        raise SystemExit('git archive failed')
records = {}
for path in sorted(a.target.rglob('*')):
    if path.is_file():
        records[path.relative_to(a.target).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
assert 'api/index.py' in records and 'static/index.html' in records
assert not any(f.startswith(('editorial/', 'docs/', 'tests/', 'examples/', 'content/analisi1/', '.env', 'var/')) for f in records)
a.receipt.write_text(json.dumps({'commit':sha, 'appTree':tree, 'files':records}, indent=2)+'\n')
print(sha, len(records), 'source files')
