"""Ricostruisce tre profili scientifici dai blob Git e verifica la copia in uso."""
import ast
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile


app = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
base = '4f17d7b8b173e6649a93566d7e59a41a2d77c040'
precedente = '147ac4992f0f5735dcb37d395793bf329439870e'
dependencies = Path(os.environ.get('PACKAGE_PLAYWRIGHT', app))
signed_dirs = ('server', 'static', 'content', 'contracts', 'migrations', 'policies', 'extensions')
algorithm = 'tools/corpus_engineering/runtime_fingerprint.py'
reference_review = 'tools/corpus_engineering/experiments_hydraulics_buoyancy_code_verifier.py'
extras = ('package.json', 'package-lock.json', 'tools/corpus_engineering/draft_import.py', algorithm)
installed = ('node_modules/axe-core/axe.min.js', 'node_modules/axe-core/package.json',
             'node_modules/playwright/package.json')


def git(*args):
    return subprocess.check_output(['git', '-C', str(app), *args])


def checked_reference(content):
    for node in ast.parse(content).body:
        if isinstance(node, ast.Assign) and any(isinstance(v, ast.Name) and v.id == 'RUNTIME'
                                               for v in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError('Manca l’impronta del verificatore scientifico di idraulica.')


def fingerprint(work):
    spec = importlib.util.spec_from_file_location('verificatore_scientifico', work / algorithm)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.runtime_fingerprint(work)


def archive(ref, temp):
    # git archive, eseguito dal package della worktree separata, produce percorsi relativi.
    unpacked = temp / ref
    unpacked.mkdir()
    paths = git('ls-tree', '--name-only', ref, '--', *signed_dirs, *extras).decode().splitlines()
    data = git('archive', ref, '--', *paths)
    with tarfile.open(fileobj=io.BytesIO(data)) as archive_file:
        archive_file.extractall(unpacked, filter='data')
    assert (unpacked / algorithm).is_file()
    for name in installed:
        dest = unpacked / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(dependencies / name, dest)
    return fingerprint(unpacked)


def trees(ref, prefix):
    return {folder: git('rev-parse', ref + ':' + prefix + folder).decode().strip()
            for folder in ('server', 'static', 'content')}


def differences(old, new):
    return sorted(f for f in old.keys() | new.keys() if old.get(f) != new.get(f))


assert not git('status', '--porcelain', '--', '.').strip()
current = git('rev-parse', 'HEAD').decode().strip()
prefix = git('rev-parse', '--show-prefix').decode().strip()
expected = checked_reference(git('show', base + ':' + prefix + reference_review))
assert checked_reference((app / reference_review).read_bytes()) == expected

with tempfile.TemporaryDirectory(prefix='cric-revisore-impronta-') as temp:
    reference, previous, target = [archive(ref, Path(temp)) for ref in (base, precedente, current)]

assert reference['sha256'] == target['sha256'] == expected
assert len(target['files']) == 421
assert previous['sha256'] != expected
assert target['files'] == reference['files']
work = fingerprint(app)
assert {k: target['files'][k] for k in work['files']} == work['files']
assert set(target['files']) - set(work['files']) <= set(installed)
assert target['protocolSha256'] == work['protocolSha256'] == reference['protocolSha256']
old_trees, new_trees = trees(base, prefix), trees(current, prefix)
assert old_trees == new_trees
assert git('show', base + ':' + prefix + 'package-lock.json') == (app / 'package-lock.json').read_bytes()
info = {
    'sha': current, 'tree': git('rev-parse','HEAD^{tree}').decode().strip(), 'base': base,
    'riferimentoScientifico': reference_review, 'sha256Riveduta': expected,
    'baseFirmata': {'file': len(reference['files']), 'sha256': reference['sha256']},
    'precedenteRespinta': {'sha': precedente, 'file': len(previous['files']), 'sha256': previous['sha256'],
                          'fileDifferenti': differences(reference['files'], previous['files'])},
    'alberiGitBaseEHeadIdentici': old_trees,
    'profiloCorrente': {'file': len(target['files']), 'sha256': target['sha256'],
                       'protocolloSha256': target['protocolSha256'],
                       'fileDifferenti': differences(reference['files'], target['files'])},
    'fileDellaWorktreeRicontrollati': len(work['files']),
    'dipendenzeInstallate': {name: hashlib.sha256((dependencies / name).read_bytes()).hexdigest() for name in installed},
    'esito':'PASS',
}
out.mkdir(parents=True,exist_ok=True)
(out/'profilo-scientifico.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
print(current,info['precedenteRespinta']['file'],info['profiloCorrente']['file'],expected)
