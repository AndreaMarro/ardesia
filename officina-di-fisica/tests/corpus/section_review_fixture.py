"""Select the exact independent-review input, never a rebound report.

The canonical validator still verifies the current candidate, reconciliation,
import and private browser evidence. These tests reproduce the independent
historical scientific report and its original Git identity. A current package
with a section certificate is accepted here only after verifying that
certificate against both historical and current bytes and source context.
"""
import json
from pathlib import Path
from tools.corpus_engineering.pipeline import digest, sha
from tools.corpus_engineering.section_reconciliation import (
    pinned_history, reconciliation_folder, build_certificate,
)

def historical_candidate_bytes(app, candidate, batch, suffix):
    if suffix not in ('.json', '-bindings.json'):
        raise ValueError('Unexpected independent fixture suffix')
    app, candidate = Path(app), Path(candidate)
    current = candidate/'editorial/batches'/(batch+suffix)
    if candidate.resolve() != app.resolve():
        return current.read_bytes()
    registry = json.loads((app/'editorial/batches/registry.json').read_bytes())
    spec = next(row for row in registry['batches'] if row['id'] == batch)
    if 'sectionReconciliationSha256' not in spec:
        return current.read_bytes()
    folder = reconciliation_folder(app, batch)
    certificate = (folder/'certificate.json').read_bytes()
    if sha(certificate) != spec['sectionReconciliationSha256']:
        raise ValueError('Independent fixture reconciliation pin differs: '+batch)
    old_package, old_bindings, old_pins = pinned_history(app, batch)
    package = app/'editorial/batches'/(batch+'.json')
    bindings = app/'editorial/batches'/(batch+'-bindings.json')
    expected = build_certificate(app, batch, old_package, old_bindings,
                                 old_pins, app/'editorial/reviews'/(batch+'.json'),
                                 package, bindings)
    if digest(json.loads(certificate)) != digest(expected):
        raise ValueError('Current candidate differs from the section-only certificate: '+batch)
    file = folder/('original-package.json' if suffix == '.json' else 'original-bindings.json')
    return file.read_bytes()
