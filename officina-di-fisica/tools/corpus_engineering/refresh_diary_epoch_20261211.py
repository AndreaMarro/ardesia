"""Prepare current scientific reports from fresh fixed observations, locally only.

This command writes a reviewable candidate tree and an output artifact. It never
pushes, merges, deploys or publishes. Every old report is preserved byte for byte.
Only positive independent reports can renew the six matching acceptance records.
"""
from __future__ import annotations

import base64
from copy import deepcopy
from datetime import datetime, timezone
import importlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from .pipeline import canonical, digest, sha
from .runtime_fingerprint import runtime_fingerprint
from .batches import assert_activity_identity, load_registry
from .acceptance_withdrawals import acceptance_audit, load_ledger

APP = Path(__file__).resolve().parents[2]
REPO = APP.parent
RUNTIME = '2b0a5b1a2693d60846174d8c99eb2f65fa01a7be5aa3ac9bc49248ce4a491462'
HISTORICAL = 'f7a1de4d30197d184f0ea4cd1efd1266f7c02cdc1eb565d5edc6e4337eae9744'
CURRENT = 'editorial/reviews/current/' + RUNTIME
OBSERVED = CURRENT + '/observations'
OUTPUT = APP / 'var/diary-epoch-output-20261211'
ARCHIVE = 'editorial/reviews/archive/runtime-37f7-before-diary-20261211'
MODULES = (
    'bench_mechanics_fluids_activity_20261211_verifier',
    'bench_fields_optics_activity_20261211_verifier',
    'experiments_kinematics_activity_20261211_verifier',
    'experiments_accelerated_activity_20261211_verifier',
    'experiments_force_work_corrected_048_20261211_verifier',
    'experiments_energy_momentum_corrected_049_20261211_verifier',
    'experiments_foundations_revision_20261211_verifier',
    'experiments_vectors_revision_20261211_verifier',
    'experiments_forces_revision_20261211_verifier',
)

WRITTEN = {}


def encoded(value):
    return (canonical(value) + '\n').encode()


def save(relative, raw, *, repo_root=False):
    root = REPO if repo_root else APP
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(raw)
    name = relative if repo_root else 'officina-di-fisica/' + relative
    copy = OUTPUT / name
    copy.parent.mkdir(parents=True, exist_ok=True)
    copy.write_bytes(raw)
    WRITTEN[name] = sha(raw)


def preserve(relative, name):
    raw = (APP / relative).read_bytes()
    target = ARCHIVE + '/' + name
    if (APP / target).exists() and (APP / target).read_bytes() != raw:
        raise ValueError('Historical preservation target already contains other bytes')
    save(target, raw)
    return {'path': target, 'sha256': sha(raw)}


def require_runtime():
    actual = runtime_fingerprint(APP)
    if actual['sha256'] != RUNTIME:
        raise ValueError('Current epoch must use exactly the captured runtime')
    return actual


def prepare_hydrostatics():
    """Use the original numerical collector and the two original geometry tools.

    Source is the immutable repository checkout, never an artifact payload.
    The only census source delta is the explicit metadata epoch literal.
    """
    from . import experiments_pressure_hydrostatics_047_verifier as science
    from .observed_diary_epoch_20261211 import observed_bytes
    before = require_runtime()
    rows = json.loads((APP / 'content/esperienze-C2.json').read_bytes())
    sources = {r['id']: r for r in rows if r['id'] in science.SPECS}
    if {key: digest(row) for key, row in sources.items()} != science.READ_SOURCE_SHA256:
        raise ValueError('Actual 047 source changed')
    actual = science.runtime_values(sources)
    comparisons = science.compare_runtime(actual, grade_delivered_question=True)
    if len(comparisons) != 10 or sum(r['caseCount'] for r in comparisons.values()) != 140 or not all(r['ok'] and r['requestedTaskAgreement'] for r in comparisons.values()):
        raise ValueError('Fresh 047 scientific comparison failed')
    folder = APP / OBSERVED / 'protocols/047'
    observed = json.loads((folder / 'browser-raw.json').read_bytes())
    if observed['runtimeProfileBefore'] != RUNTIME or observed['runtimeProfileAfter'] != RUNTIME or observed['terminalStatus'] != 'COMPLETED' or observed['errors']:
        raise ValueError('Actual 047 browser observations are incomplete')
    if observed['protocolSha256'] != sha(observed_bytes(folder / 'protocol-observed.mjs.b64')):
        raise ValueError('Actual 047 observer changed')
    original = APP / 'editorial/reviews/experiments-pressure-hydrostatics-047-f7a1-20261210'
    tool_names = ('census-047.mjs', 'check-label-projection-047.mjs')
    tool_sources = {name: (original / name).read_bytes() for name in tool_names}
    # Pin original repository source, not a string supplied in an artifact.
    expected = {'census-047.mjs': '95453f279168333a4593efb3316670a1913cfb93',
                'check-label-projection-047.mjs': 'f7132f2df5d56c4b5dedb586e5eb02870b1165b4'}
    import hashlib
    for name, raw in tool_sources.items():
        if hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() != expected[name]:
            raise ValueError('Original 047 processor source changed')
    prefix = OBSERVED + '/protocols/047/'
    with TemporaryDirectory(prefix='.current-047-', dir=APP / 'editorial/reviews') as temp:
        work = Path(temp)
        (work / 'actual-runtime.json').write_bytes(encoded(actual))
        (work / 'browser-raw.json').write_bytes((folder / 'browser-raw.json').read_bytes())
        for name, original_raw in tool_sources.items():
            raw = original_raw
            if name == 'census-047.mjs':
                if raw.count(HISTORICAL.encode()) != 1:
                    raise ValueError('Expected one census metadata epoch')
                raw = raw.replace(HISTORICAL.encode(), RUNTIME.encode())
            (work / name).write_bytes(raw)
            result = subprocess.run(['node', str(work / name)], cwd=APP, capture_output=True, timeout=120, check=True)
            save(prefix + name + '.b64', base64.b64encode(raw) + b'\n')
            save(prefix + name + '.log', result.stdout + result.stderr)
        for name in ('actual-runtime.json', 'opaque-census.json', 'label-projection.json'):
            save(prefix + name, (work / name).read_bytes())
    census = json.loads((folder / 'opaque-census.json').read_bytes())
    projected = json.loads((folder / 'label-projection.json').read_bytes())
    if census['frames'] != 140 or census['failedFrames'] or projected['actualNativeCases'] != 94 or projected['candidates']:
        raise ValueError('Fresh 047 geometric counterprobe failed')
    if require_runtime() != before:
        raise ValueError('Runtime changed during 047 observation')
    files = {p.name: sha(p.read_bytes()) for p in sorted(folder.iterdir()) if p.is_file() and p.name != 'review.json'}
    review = {'observedAt': datetime.now(timezone.utc).isoformat(), 'runtimeProfileSha256': RUNTIME,
              'files': files, 'freshScientificComparisons': comparisons, 'browserCases': len(observed['cases']),
              'scientificApproval': False, 'humanApproval': 'NOT_RUN', 'publicationAction': 'NONE',
              'scope': 'Actual fixed 047 browser observations plus fresh original140-state numerical/opaque-box comparisons and94 native label projections. Bounded geometry, not an inspection of every screenshot or arbitrary camera.'}
    save(prefix + 'review.json', encoded(review))


def regenerate_science_and_closures():
    before = require_runtime()
    registry_path = 'editorial/batches/registry.json'
    registry = json.loads((APP / registry_path).read_bytes())
    preserve(registry_path, 'registry.json')
    prior = preserve('editorial/acceptance/withdrawals-v1.json', 'withdrawals-v1.json')
    ledger = json.loads((APP / 'editorial/acceptance/withdrawals-v1.json').read_bytes())
    prior_ledger = deepcopy(ledger)
    selected = [spec for spec in registry['activityBatches'] if spec['verifier'] in MODULES]
    if len(selected) != 9:
        raise ValueError('Expected the nine explicitly reviewed activity families')
    reports = {}
    for spec in selected:
        name = spec['verifier'].removesuffix('_20261211_verifier') + '_diary20261211_verifier'
        module = importlib.import_module('.' + name, __package__)
        raw = subprocess.check_output(['git', 'show', module.SOURCE_REF + ':' + module.SOURCE_PATH], cwd=REPO)
        rows = {r['id']: r for r in json.loads(raw)}
        sources = {key: rows[key] for key in spec['activityIds']}
        candidates, bindings = {}, {}
        if spec.get('revisionPackage'):
            stem = APP / 'editorial/batches' / spec['revisionPackage']
            package = json.loads(stem.with_suffix('.json').read_bytes())
            binding_rows = json.loads(stem.with_name(stem.name + '-bindings.json').read_bytes())
            candidates = {r['id']: r for r in package['records']}
            bindings = {r['id']: r for r in binding_rows}
            report = module.report(sources, package, binding_rows)
        else:
            report = module.report(sources)
        try:
            assert_activity_identity(report['records'], set(spec['activityIds']), sources, candidates, bindings)
        except ValueError:
            # Keep the refused report as a failed diagnostic, never as its
            # canonical scientific report or a reason to close a withdrawal.
            save(CURRENT + '/failed-diagnostics/' + spec['id'] + '.json', encoded(report))
            print(canonical({'refusedBatch': spec['id'], 'records': [
                {'id': r['id'], 'ok': r.get('ok'), 'errors': r.get('errors')}
                for r in report['records']]}), flush=True)
            raise
        if any(r['ok'] is not True for r in report['records']):
            raise ValueError('A current independent scientific report is not positive: ' + spec['id'])
        if report['verifierSha256'] != sha(Path(module.__file__).read_bytes()) or require_runtime() != before:
            raise ValueError('Verifier or runtime changed during scientific execution')
        report_path = 'editorial/reviews/' + spec['id'] + '.json'
        preserve(report_path, spec['id'] + '.json')
        save(report_path, encoded(report))
        reports[spec['id']] = report
        spec['verifier'] = name
        print('Fresh scientific report:', spec['id'], report['acceptedCount'], flush=True)
    closures = []
    closed_at = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
    for row, prior_row in zip(ledger['withdrawals'], prior_ledger['withdrawals']):
        report = reports[row['batchId']]
        matching = [r for r in report['records'] if r['id'] == row['recordId']]
        if len(matching) != 1 or matching[0]['ok'] is not True:
            raise ValueError('An exact acceptance record has no fresh positive report')
        path = 'editorial/reviews/' + row['batchId'] + '.json'
        closure = {**row['closure'], 'closedAt': closed_at, 'runtimeSha256': RUNTIME,
                   'reviewer': 'Astra / state_and_ci: fresh execution of retained independent oracles and fixed current observations',
                   'reason': 'Renewed only this exact ID after its positive current independent report; historical withdrawals and previous closures remain archived. Human approval and publication remain NOT_RUN/NONE.',
                   'scientificReport': {'path': path, 'sha256': sha((APP / path).read_bytes())}}
        row['closure'] = closure
        if {k: v for k, v in row.items() if k != 'closure'} != {k: v for k, v in prior_row.items() if k != 'closure'}:
            raise ValueError('An original withdrawal changed')
        closures.append({'recordId': row['recordId'], 'oldClosureSha256': digest(prior_row['closure']), 'currentClosureSha256': digest(closure)})
    if len(closures) != 6 or len({r['recordId'] for r in closures}) != 6:
        raise ValueError('Only the six exact existing closures can be renewed')
    save('editorial/acceptance/withdrawals-v1.json', encoded(ledger))
    registry['acceptanceWithdrawals'] = {'path': 'editorial/acceptance/withdrawals-v1.json', 'sha256': sha((APP / 'editorial/acceptance/withdrawals-v1.json').read_bytes())}
    save(registry_path, encoded(registry))
    load_registry(APP / registry_path)
    loaded = load_ledger(APP)
    for row in ledger['withdrawals']:
        acceptance_audit({'id': row['batchId']}, {row['recordId']}, APP)
    save(CURRENT + '/six-acceptance-closures.json', encoded({'observedAt': closed_at, 'runtimeSha256': RUNTIME,
        'priorLedgerPath': prior['path'], 'priorLedger': prior, 'currentLedger': loaded['ledger'], 'closures': closures,
        'humanApproval': 'NOT_RUN', 'publicationAction': 'NONE'}))
    request_path = REPO / '.github/cric-preview-request.json'
    old_request = request_path.read_bytes()
    save(ARCHIVE + '/cric-preview-request.json', old_request)
    request = json.loads(old_request)
    request['runtimeSha256'] = RUNTIME
    request['registrySha256'] = sha((APP / registry_path).read_bytes())
    for path in request['protocolFiles']:
        request['protocolFiles'][path] = sha((APP / path).read_bytes())
    save('.github/cric-preview-request.json', encoded(request), repo_root=True)
    return registry


def regenerate_integrations(registry):
    from .integration import exercise, exercise_registry
    names = [x['id'] for x in registry['batches']] + [x['revisionPackage'] for x in registry['activityBatches'] if x.get('revisionPackage')]
    if len(names) != 219 or len(set(names)) != 219:
        raise ValueError('Expected the actual219 registered package identities')
    for index, name in enumerate(names, 1):
        # Published content digests changed with the six explanations; replay
        # the original disposable import rather than substituting those digests.
        preserve('editorial/reviews/' + name + '-integration.json', name + '-integration.json')
        result = exercise(name)
        save('editorial/reviews/' + name + '-integration.json', encoded(result))
        if index % 20 == 0:
            print('Original disposable integrations:', index, '/', len(names), flush=True)
    preserve('editorial/reviews/registry-coexistence.json', 'registry-coexistence.json')
    save('editorial/reviews/registry-coexistence.json', encoded(exercise_registry()))


def main():
    if OUTPUT.exists():
        raise ValueError('Fresh output directory required; previous observations must remain intact')
    OUTPUT.mkdir(parents=True)
    started = datetime.now(timezone.utc).isoformat()
    before = require_runtime()
    prepare_hydrostatics()
    registry = regenerate_science_and_closures()
    regenerate_integrations(registry)
    if require_runtime() != before:
        raise ValueError('Runtime changed during candidate generation')
    receipt = {'startedAt': started, 'completedAt': datetime.now(timezone.utc).isoformat(), 'runtimeSha256': RUNTIME,
               'checkoutCommit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip(),
               'files': WRITTEN, 'status': 'CANDIDATE_GENERATED', 'humanApproval': 'NOT_RUN', 'publicationAction': 'NONE',
               'limits': 'Local candidate only. Still requires current browser report identity, full native corpus tests and checkpoint reproduction. No automatic remote write.'}
    (OUTPUT / 'generation.json').write_bytes(encoded(receipt))
    print(canonical({'status': receipt['status'], 'files': len(WRITTEN), 'runtimeSha256': RUNTIME}), flush=True)


if __name__ == '__main__':
    main()
