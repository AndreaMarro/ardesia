"""Measure two real archived installations with the unchanged native fingerprint.

This performs no corpus rendering and changes no saved scientific evidence.
The archive roots and 64 MiB bound are the original collector's identity recipe.
"""
import datetime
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
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

repository, deps, output = map(Path, sys.argv[1:4])
output.mkdir(parents=True, exist_ok=True)
base = 'a5863eda94381b11ddfb1f9ac002904c17cb6dff'
candidate = 'b9261d992b8cdeff60d10a99e8d8dbfbcdf7fcb6'
expected = json.loads((Path(__file__).with_name('expected-runtime-manifest.json')).read_text())
git = ['git', '-c', 'gc.auto=0', '-C', str(repository)]
source_path = 'officina-di-fisica/tools/corpus_engineering/runtime_fingerprint.py'
raw = subprocess.check_output([*git, 'show', base + ':' + source_path])
assert hashlib.sha256(raw).hexdigest() == expected['protocolSha256']
assert subprocess.check_output([*git, 'show', candidate + ':' + source_path]) == raw
helper = output / 'runtime_fingerprint.py'
assert not helper.exists(), 'Do not overwrite a prior measurement'
helper.write_bytes(raw)
spec = importlib.util.spec_from_file_location('original_runtime_fingerprint', helper)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
roots = ['server', 'static', 'content', 'contracts', 'migrations', 'policies', 'extensions',
         'package.json', 'package-lock.json', 'tools/corpus_engineering/draft_import.py']
dependency_files = ['axe-core/axe.min.js', 'axe-core/package.json', 'playwright/package.json']
measured = {}
sizes = {}
for label, ref in [('base', base), ('candidate', candidate)]:
    present = subprocess.check_output([*git, 'ls-tree', '--name-only', ref + ':officina-di-fisica'], text=True).splitlines()
    selected = [name for name in roots if name.split('/')[0] in present]
    archive_bytes = subprocess.check_output([*git, 'archive', ref + ':officina-di-fisica', '--', *selected])
    with TemporaryDirectory(prefix='diary-runtime-', dir=output) as temporary:
        dest = Path(temporary)
        with tarfile.open(fileobj=io.BytesIO(archive_bytes)) as archive:
            size = sum(member.size for member in archive.getmembers())
            assert size <= 64 * 1024 * 1024, 'Preserve the original collector size bound'
            archive.extractall(dest, filter='data')
        sizes[label] = size
        for name in dependency_files:
            target = dest / 'node_modules' / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(deps / name, target)
            assert hashlib.sha256(target.read_bytes()).hexdigest() == expected['files']['node_modules/' + name]
        configured = os.environ.get('ASTRA_EXTENSIONS')
        try:
            os.environ['ASTRA_EXTENSIONS'] = str(dest / 'extensions')
            measured[label] = module.runtime_fingerprint(dest)
        finally:
            if configured is None:
                os.environ.pop('ASTRA_EXTENSIONS', None)
            else:
                os.environ['ASTRA_EXTENSIONS'] = configured
        (output / (label + '-runtime.json')).write_text(json.dumps(measured[label], ensure_ascii=False, indent=2) + '\n')
assert measured['base'] == expected, 'Archived base must reproduce all original runtime bytes'
before, after = measured['base']['files'], measured['candidate']['files']
assert set(before) == set(after)
delta = [{'path': name, 'before': before[name], 'after': after[name]} for name in sorted(before) if before[name] != after[name]]
assert [row['path'] for row in delta] == ['static/js/diario.js'], delta
assert measured['base']['sha256'] != measured['candidate']['sha256']
result = {'recordedAt': datetime.datetime.now(ZoneInfo('Europe/Rome')).isoformat(timespec='seconds'),
          'baseCommit': base, 'candidateCommit': candidate,
          'method': 'Original runtime_fingerprint() over real git archives and the three byte-verified audit dependencies',
          'helperSHA256': expected['protocolSha256'], 'baseRuntime': measured['base']['sha256'],
          'candidateRuntime': measured['candidate']['sha256'], 'runtimeFiles': len(before),
          'runtimeChanges': delta, 'archiveBytes': sizes, 'providerRequests': 0,
          'corpusBrowserRuns': 0, 'savedEvidenceChanged': False}
(output / 'impact-measurement.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(result, ensure_ascii=False))
