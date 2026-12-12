"""Install the exact protected evidence into an ephemeral verification checkout."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys
import tarfile
from tempfile import TemporaryDirectory

APP = Path(__file__).resolve().parents[2]
SHA256 = re.compile(r'[a-f0-9]{64}\Z')
REPORT_PATH = re.compile(r'editorial/reviews/[a-z][a-z0-9-]{0,80}(?:\.json)\Z')
MAX_FILE_SIZE = 64 * 1024 * 1024
MAX_TOTAL_BYTES = 225 * 1024 * 1024


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_sha(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def paths_for(app, runtime):
    prefixes = (
        'docs/evidence/quaderni-20261212/',
        f'editorial/reviews/current/{runtime}/',
        f'editorial/reviews/runtime{runtime[:12]}-terminal-evidence/',
        'editorial/reviews/evidence/piano2d-composto-20261212/',
        'editorial/reviews/archive/runtime-1c590f56-before-quaderni-20261212/',
    )
    allowed = {'editorial/acceptance/withdrawals-v1.json', 'editorial/batches/registry.json'}

    def safe(name):
        path = PurePosixPath(name)
        if (path.is_absolute() or '..' in path.parts or path.as_posix() != name
                or not (name in allowed or REPORT_PATH.fullmatch(name) or name.startswith(prefixes))):
            raise ValueError('Unexpected protected evidence path')
        target = app.joinpath(*path.parts)
        if target.resolve() != target:
            raise ValueError('Protected evidence cannot replace a symlink')
        return target

    return safe


def hydrate(archive, app, configuration):
    first = archive.next()
    if first is None or first.name != 'manifest.json' or not first.isfile() or first.size > 2 * 1024 * 1024:
        raise ValueError('Protected evidence manifest missing')
    raw = archive.extractfile(first).read()
    if sha(raw) != configuration['contentManifestSha256']:
        raise ValueError('Protected evidence manifest differs')
    manifest = json.loads(raw)
    runtime = configuration['runtimeSha256']
    if manifest['runtimeSha256'] != runtime or not SHA256.fullmatch(runtime):
        raise ValueError('Protected evidence belongs to another runtime')
    paths = manifest['files']
    count = configuration['fileCount']
    if len(paths) != count or not 1 <= count <= 4800:
        raise ValueError('Protected evidence file count differs')
    safe = paths_for(app, runtime)
    total = sum(row['size'] for row in paths.values())
    if not 0 < total <= MAX_TOTAL_BYTES:
        raise ValueError('Protected evidence archive size is invalid')
    private = app / 'var'
    private.mkdir(exist_ok=True)
    seen = set()
    with TemporaryDirectory(prefix='protected-evidence-',dir=private) as temporary:
        staging = Path(temporary)
        while (item := archive.next()) is not None:
            if item.name not in paths or item.name in seen or not item.isfile():
                raise ValueError('Unexpected protected evidence member')
            target = safe(item.name)
            row = paths[item.name]
            if not 0 <= item.size <= MAX_FILE_SIZE or item.size != row['size']:
                raise ValueError('Protected evidence member length differs')
            actual = file_sha(target) if target.exists() else None
            if actual not in (row['previousSha256'], row['sha256']):
                raise ValueError('Checkout differs from the expected evidence baseline')
            temporary_file = staging / str(len(seen))
            digest = hashlib.sha256()
            with temporary_file.open('xb') as output, archive.extractfile(item) as source:
                while block := source.read(1024 * 1024):
                    digest.update(block)
                    output.write(block)
            if digest.hexdigest() != row['sha256']:
                raise ValueError('Protected evidence member digest differs')
            seen.add(item.name)
            row['staged'] = temporary_file
        if len(seen) != count:
            raise ValueError('Protected evidence capsule is incomplete')
        for name, row in paths.items():
            target = safe(name)
            target.parent.mkdir(parents=True,exist_ok=True)
            row['staged'].replace(target)
    return {'hydratedFiles':len(seen),'runtimeSha256':runtime}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('configuration',type=Path)
    args = parser.parse_args()
    configuration = json.loads(args.configuration.read_bytes())
    with tarfile.open(fileobj=sys.stdin.buffer,mode='r|gz') as archive:
        print(json.dumps(hydrate(archive, APP, configuration)))


if __name__ == '__main__':
    main()
