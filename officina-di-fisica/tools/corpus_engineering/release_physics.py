"""Exercise the installed apparatus against the independently derived corpus oracles."""
import argparse
import importlib
import json
from pathlib import Path
import subprocess

from .pipeline import canonical, sha
from .release_oracles import PROVENANCE, verify_oracles
from .runtime_fingerprint import runtime_fingerprint

APP = Path(__file__).resolve().parents[2]
# These historical files fix the identity, grids and actual collector. They are
# never used in place of observations produced by the installed application.
SOURCE = '5d1dc8dc7b601aef959d10d564c75462be74708d'
GROUPS = {
    'C2': ('hydraulics-buoyancy', 'flow-continuity', 'bernoulli', 'viscosity-poiseuille', 'networks', 'capillarity'),
    'C3': ('state', 'calorimetry', 'first-law', 'paths', 'entropy'),
    'C4': ('electrostatics', 'materials-current', 'capacitors', 'magnetism'),
    'C5': ('oscillation-waves', 'energy-sound', 'fields-photons', 'nuclear-optics'),
    'C6': ('cross-domain',),
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def blob(commit, relative):
    return subprocess.check_output(['git', 'show', commit + ':officina-di-fisica/' + relative], cwd=APP)


def records_for_group(course, group):
    special = (course, group) == ('C2', 'hydraulics-buoyancy')
    stem = 'experiments-C2-hydraulics-buoyancy' if special else f'{course}-{group}'
    archived = json.loads(blob(PROVENANCE, 'editorial/reviews/' + stem + '-installed-code-1a35-20261125.json'))
    path = 'tests/corpus/collect-' + ('C2-hydraulics-buoyancy' if special else course + '-bounded') + '-code-only.mjs'
    expected_source = blob(SOURCE, 'content/esperienze-' + course + '.json')
    require(sha(expected_source) == archived['sourceFileSha256'], 'Archived source identity changed: ' + stem)
    require((APP / ('content/esperienze-' + course + '.json')).read_bytes() == expected_source, 'Installed edition changed: ' + stem)
    require(sha((APP / path).read_bytes()) == archived['protocolSha256'] and (APP / path).read_bytes() == blob(PROVENANCE, path), 'Collector changed: ' + path)
    sources = {row['id']: row for row in json.loads(expected_source)}
    raw = subprocess.check_output(['node', path, *([] if special else [group])], cwd=APP, timeout=120)
    actual = json.loads(raw)
    for key in ('sourceRef', 'sourceFileSha256', 'sourcePath', 'sourceIds', 'protocolSha256', 'publicationAction', 'UI', 'humanApproval', 'phase'):
        require(actual[key] == archived[key], 'Collector identity changed: ' + key)
    require(actual['sourceRef'] == SOURCE and not actual['scientificApproval'], 'Unexpected edition or disposition')
    observed = {row['id']: row for row in actual['records']}
    require(len(observed) == len(actual['records']) == len(actual['sourceIds']) and set(observed) == set(actual['sourceIds']), 'Incomplete or duplicated installed observations')
    for row in archived['records']:
        candidate = observed[row['id']]
        if 'sourceRecord' in row:
            require(candidate['sourceRecord'] == sources[row['id']], 'Changed experiment: ' + row['id'])
        require([c['x'] for c in candidate['cases']] == [c['x'] for c in row['cases']], 'Control grid differs: ' + row['id'])
    if special:
        from . import experiments_hydraulics_buoyancy_code_verifier as hydraulics
        checks = hydraulics.exact_checks()
        rows = {key: (all(c['ok'] for c in checks[key]) and bool(checks[key]) and obs['ok']) for key, obs in hydraulics.compare_installed(actual).items()}
    elif course == 'C2':
        from . import experiments_C2_code_partial_review as flow_geometry
        from . import experiments_C2_flows_interfaces_code_verifier as interfaces
        from . import experiments_flow_continuity_code_verifier as continuity
        comparator = continuity if group == 'flow-continuity' else interfaces.for_group(group)
        checks = comparator.exact_checks()
        rows = {key: (bool(checks[key]) and all(c['ok'] for c in checks[key]) and obs['installedScalarTasksAndClocksOk'] and obs['geometryCodeOk']) for key, obs in flow_geometry.compare(comparator, actual, sources).items()}
    else:
        comparator = importlib.import_module('.experiments_' + course + '_code_partial_verifier', __package__)
        rows = {row['id']: (row['sourceMathAndActualTasksOk'] and row['consumerCodeGeometryOk']) for row in comparator.compare(group, actual, sources)}
    require(set(rows) == set(observed) and all(ok is True for ok in rows.values()), 'Independent numerical / geometry check failed: ' + ', '.join(key for key, ok in rows.items() if not ok))
    return {'course': course, 'group': group, 'ids': sorted(rows), 'controlStates': sum(len(row['cases']) for row in observed.values()), 'observationsSha256': sha(raw)}


def verify(expected_runtime):
    oracles = verify_oracles()
    before = runtime_fingerprint(APP)
    require(before['sha256'] == expected_runtime, 'Installed release runtime differs from its reviewed request')
    rows = [records_for_group(course, group) for course, groups in GROUPS.items() for group in groups]
    ids = [key for row in rows for key in row['ids']]
    require(len(ids) == len(set(ids)) == 129 and sum(r['controlStates'] for r in rows) == 2004, 'Incomplete installed science coverage')
    require(runtime_fingerprint(APP) == before, 'Installed release runtime changed during observation')
    return {'runtimeSha256': expected_runtime, 'sourceCommit': SOURCE, 'collectorProvenance': PROVENANCE, 'oracleSha256': oracles, 'groups': rows, 'publicationAction': 'NONE', 'activityCredit': 0}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--request', type=Path, default=APP.parent / '.github/cric-preview-request.json')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = verify(json.loads(args.request.read_text())['runtimeSha256'])
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_text(canonical(report) + '\n')
