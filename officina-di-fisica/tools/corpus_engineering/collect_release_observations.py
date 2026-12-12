"""Run the existing evidence producers against an explicitly pinned release runtime."""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import sys

from .runtime_fingerprint import runtime_fingerprint

APP = Path(__file__).resolve().parents[2]
INDEPENDENT_RUNTIME = re.compile(r'^const reviewedRuntime=(\{[^\n]+\});$', re.MULTILINE)


def pin_independent_runtime(source, spec, runtime_files):
    """Set expected file digests without changing how the observer reads or tests them."""
    matches = list(INDEPENDENT_RUNTIME.finditer(source))
    expected = spec.get('independentFilePins', {})
    if not matches and not expected:
        return source
    if len(matches) != 1:
        raise ValueError('Independent file pin assignment is missing or ambiguous: ' + spec['id'])
    literal = matches[0]
    original = json.loads(literal[1])
    observed = {path:runtime_files[path] for path in original}
    changes = {path:{'before':digest, 'after':observed[path]} for path, digest in original.items()
               if digest != observed[path]}
    if changes != expected:
        raise ValueError('Unexpected independent file pins: ' + spec['id'])
    return source[:literal.start(1)] + json.dumps(observed, separators=(',', ':')) + source[literal.end(1):]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=('protocols', 'layout', 'preview'))
    parser.add_argument('requests', type=Path)
    args = parser.parse_args()
    root = args.requests.resolve(strict=True)
    if not root.is_relative_to(APP / 'docs/evidence'):
        raise ValueError('Observation requests must be inside docs/evidence')
    before = runtime_fingerprint(APP)
    expected = json.loads((root / 'expected-runtime-manifest.json').read_bytes())
    if before != expected:
        raise ValueError('Actual installed runtime differs from the frozen source manifest')
    out = APP / 'var' / ('release-observations-' + args.kind)
    if out.exists():
        raise ValueError('Refusing to overwrite an earlier observation')
    chrome = Path('/opt/google/chrome/chrome')
    version = subprocess.check_output([chrome, '--version'], text=True).strip()
    if not version.startswith('Google Chrome '):
        raise ValueError('Original browser protocols require installed Google Chrome')
    observed = {'at':datetime.now(timezone.utc).isoformat(), 'kind':args.kind, 'chrome':version,
                'runtimeSha256':before['sha256'], 'humanApproval':'NOT_RUN', 'publicationAction':'NONE'}
    (APP / 'var').mkdir(exist_ok=True)
    (APP / 'var' / ('release-preflight-' + args.kind + '.json')).write_text(json.dumps(observed, indent=2) + '\n')
    try:
        if args.kind == 'protocols':
            from . import collect_current_20261211 as collector
            collector.INPUT = root / 'protocols-request.json'
            collector.OUT = out
            return collector.main(pin_independent_runtime=pin_independent_runtime)
        if args.kind == 'layout':
            from . import collect_layout_20261211 as collector
            collector.REQUEST = root / 'layout-request.json'
            collector.OUT = out
            return collector.main()
        import os
        request_file = root / 'preview-request.json'
        request = json.loads(request_file.read_bytes())
        source = request['sourceCommit']
        subprocess.run(['git', 'merge-base', '--is-ancestor', source, 'HEAD'], cwd=APP, check=True)
        if request['runtimeSha256'] != before['sha256']:
            raise ValueError('Preview request belongs to a different runtime')
        pins = {'editorial/batches/registry.json':request['registrySha256'], **request['protocolFiles']}
        for relative, expected_hash in pins.items():
            if hashlib.sha256((APP / relative).read_bytes()).hexdigest() != expected_hash:
                raise ValueError('Preview source changed: ' + relative)
        out.mkdir()
        (out / 'request.json').write_bytes(request_file.read_bytes())
        (out / 'runtime-before.json').write_text(json.dumps(before, indent=2) + '\n')
        env = dict(os.environ, ASTRA_RESULTS=str(out), ASTRA_BROWSER_WORKERS=str(request['workers']))
        subprocess.run(['node', 'tests/corpus/browser-batches.mjs'], cwd=APP, env=env, check=True)
        return 0
    finally:
        after = runtime_fingerprint(APP)
        if out.is_dir():
            (out / 'wrapper-runtime-after.json').write_text(json.dumps(after, indent=2) + '\n')
        if after != before:
            raise ValueError('Runtime bytes changed during the observation')


if __name__ == '__main__':
    sys.exit(main())
