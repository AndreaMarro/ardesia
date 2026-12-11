"""Collect new recovery runtime evidence through unchanged original producers.

One fresh output per explicit kind, strict full runtime before/after, no remote
write, acceptance renewal, publication, credential input or historical overwrite.
"""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

from .runtime_fingerprint import runtime_fingerprint

APP = Path(__file__).resolve().parents[2]
REQUESTS = APP / 'docs/evidence/diary-choice-20261211/current-observations'
RUNTIME = 'fd7a3e6aee0ccf14e8e2ce4c67a913473be9bd1a9fdf86b83b696fb408c86639'


def encoded(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'


def main(kind):
    if kind not in ('protocols', 'layout'):
        raise ValueError('Explicit protocols or layout collection required')
    expected = json.loads((REQUESTS / 'expected-runtime-manifest.json').read_bytes())
    before = runtime_fingerprint(APP)
    if before != expected or before['sha256'] != RUNTIME:
        raise ValueError('Checkout differs from exact independently reviewed recovery runtime')
    out = APP / ('var/recovery-' + kind + '-fd7a-20261211')
    if out.exists():
        raise ValueError('Fresh output required; existing observations are never overwritten')
    chrome = Path('/opt/google/chrome/chrome')
    if not chrome.is_file():
        raise ValueError('Original channel protocols require actual installed Google Chrome')
    version = subprocess.check_output([str(chrome), '--version'], text=True).strip()
    if not version.startswith('Google Chrome '):
        raise ValueError('Unexpected browser identity for unchanged channel protocols')
    preflight = {'observedAt': datetime.now(timezone.utc).isoformat(),
                 'checkoutCommit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=APP, text=True).strip(),
                 'runtimeSha256': RUNTIME, 'kind': kind, 'browserVersion': version,
                 'originalCollectorsUnchanged': True, 'humanApproval': 'NOT_RUN',
                 'scientificApproval': False, 'publicationAction': 'NONE'}
    var = APP / 'var'
    var.mkdir(exist_ok=True)
    pre = var / ('recovery-' + kind + '-fd7a-preflight-20261211.json')
    if pre.exists():
        raise ValueError('Preflight already exists; preserve the previous attempt')
    pre.write_text(encoded(preflight))
    if kind == 'protocols':
        from . import collect_current_20261211 as collector
        collector.INPUT = REQUESTS / 'protocols-request.json'
    else:
        from . import collect_layout_20261211 as collector
        collector.REQUEST = REQUESTS / 'layout-request.json'
    collector.OUT = out
    try:
        code = collector.main()
        return 0 if code is None else code
    finally:
        after = runtime_fingerprint(APP)
        if out.is_dir():
            (out / 'wrapper-runtime-after.json').write_text(encoded(after))
            (out / 'wrapper-browser-identity.json').write_text(encoded(preflight))
        if after != before:
            raise ValueError('Runtime changed during actual original evidence collection')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise ValueError('Usage: python -m tools.corpus_engineering.collect_recovery_20261211 protocols|layout')
    raise SystemExit(main(sys.argv[1]))
