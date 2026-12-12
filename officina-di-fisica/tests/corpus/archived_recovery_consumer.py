"""Replay the unchanged 11 December recovery suite on Quaderni's released tree."""

from functools import lru_cache
from pathlib import Path
import subprocess

from archived_2b_consumer import BATCHES, bind_epoch, reconstruct_installation

APP = Path(__file__).resolve().parents[2]
COMMIT = '1c590f56c4977ca36c82d6da89afbb5a7c1e362d'
RUNTIME = 'fd7a3e6aee0ccf14e8e2ce4c67a913473be9bd1a9fdf86b83b696fb408c86639'
MODULES = (
    'bench_mechanics_fluids_activity_recovery20261211_verifier',
    'bench_fields_optics_activity_recovery20261211_verifier',
    'experiments_kinematics_activity_recovery20261211_verifier',
    'experiments_accelerated_activity_recovery20261211_verifier',
    'experiments_force_work_corrected_048_recovery20261211_verifier',
    'experiments_energy_momentum_corrected_049_recovery20261211_verifier',
    'experiments_foundations_revision_recovery20261211_verifier',
    'experiments_vectors_revision_recovery20261211_verifier',
    'experiments_forces_revision_recovery20261211_verifier',
    'experiments_revision_review_recovery20261211',
    'observed_recovery_epoch_20261211',
)
FROZEN = {
    'editorial/batches/registry.json',
    'editorial/acceptance/withdrawals-v1.json',
    'docs/evidence/diary-choice-20261211/epoch-module-diff.json',
} | {'editorial/reviews/' + name + '.json' for name in BATCHES}
DATED_SUITES = {'test_recovery_epoch_20261211': ('RecoveryEpoch20261211',)}


@lru_cache(maxsize=1)
def archived_app():
    sources = ['tests/corpus/test_recovery_epoch_20261211.py'] + [
        'tools/corpus_engineering/' + name + '.py' for name in MODULES
    ]
    for relative in sources:
        original = subprocess.check_output(['git', 'show', COMMIT + ':officina-di-fisica/' + relative], cwd=APP)
        if (APP / relative).read_bytes() != original:
            raise ValueError('Historical recovery verifier changed: ' + relative)
    return reconstruct_installation(COMMIT, RUNTIME, 538, FROZEN, 'archived-fd7a-')


def bind_discovered_epochs(modules):
    for name, classes in DATED_SUITES.items():
        module = modules.get(name)
        if module is not None:
            for cls in classes:
                bind_epoch(module, getattr(module, cls), archived_app, MODULES)
