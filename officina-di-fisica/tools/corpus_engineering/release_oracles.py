"""Check the scientific oracle sources before using them on either runtime."""
import hashlib
from pathlib import Path
import subprocess

APP = Path(__file__).resolve().parents[2]
PROVENANCE = '1351da1aab8c2a557db37dcc406c89f52f7bf475'
ENGINE = Path('tools/corpus_engineering')
ORACLES = (
    'experiments_C2_code_partial_review',
    'experiments_C2_flows_interfaces_code_verifier',
    'experiments_flow_continuity_code_verifier',
    'experiments_hydraulics_buoyancy_code_verifier',
    'experiments_C3_code_partial_verifier',
    'experiments_C4_code_partial_verifier',
    'experiments_C5_code_partial_verifier',
    'experiments_C6_code_partial_verifier',
    'pipeline',
    'runtime_fingerprint',
)
HYDRO = 'experiments_pressure_hydrostatics_047_verifier.py'
ARCHIVED_HYDRO = 'experiments_pressure_hydrostatics_047_1a35_verifier.py'
# This version adds the explicitly stated gravity in the delivered transfer task.
# Its previous release review is recoverable from 558183d0f8d449ad8da20791e6eff3660c3da246.
GRADED_HYDRO_SHA256 = '0f75b233d5737b423db0d3e9e3649cd9637b46d480226a32d39c0464b87b3de0'


def verify_oracles(app=APP):
    names = {name + '.py': name + '.py' for name in ORACLES}
    names[ARCHIVED_HYDRO] = HYDRO
    observed = {}
    for filename, historical_name in names.items():
        relative = ENGINE / filename
        source = f'{PROVENANCE}:officina-di-fisica/{ENGINE}/{historical_name}'
        expected = subprocess.check_output(['git', 'show', source], cwd=APP)
        actual = (app / relative).read_bytes()
        if actual != expected:
            raise ValueError(f'Unreviewed scientific oracle: {relative}')
        observed[str(relative)] = hashlib.sha256(actual).hexdigest()
    graded = ENGINE / HYDRO
    actual_sha = hashlib.sha256((app / graded).read_bytes()).hexdigest()
    if actual_sha != GRADED_HYDRO_SHA256:
        raise ValueError(f'Unreviewed scientific oracle: {graded}')
    observed[str(graded)] = actual_sha
    return observed


if __name__ == '__main__':
    for name, value in verify_oracles().items():
        print(value, name)
