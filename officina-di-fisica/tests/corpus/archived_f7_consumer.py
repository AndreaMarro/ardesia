"""Reproduce the dated f7a1 tests on their actual 10 December 2026 runtime.

No expected runtime hash, verifier constant or historical report is rebound.
Only the fixture root is selected; the immutable Git runtime is checked first.
"""
import atexit
from contextlib import ExitStack
from functools import lru_cache
import importlib
from pathlib import Path
import shutil
import subprocess
import tarfile
from tempfile import TemporaryDirectory
from unittest.mock import patch

from tools.corpus_engineering.runtime_fingerprint import runtime_fingerprint

APP = Path(__file__).resolve().parents[2]
COMMIT = 'b9e34a00a3c29579478288dffd38ece37608d207'
RUNTIME = 'f7a1de4d30197d184f0ea4cd1efd1266f7c02cdc1eb565d5edc6e4337eae9744'
BATCHES = (
    'bench-mechanics-fluids-035', 'bench-fields-optics-036',
    'experiments-kinematics-039', 'experiments-accelerated-040',
    'experiments-force-work-corrected-048', 'experiments-energy-momentum-corrected-049',
    'experiments-foundations-revision-118', 'experiments-vectors-revision-119',
    'experiments-forces-revision-140',
)
FROZEN = {'editorial/batches/registry.json', 'editorial/acceptance/withdrawals-v1.json'} | {
    'editorial/reviews/' + name + '.json' for name in BATCHES
}


def historical_bytes(relative):
    return subprocess.check_output(['git', 'show', COMMIT + ':officina-di-fisica/' + relative], cwd=APP.parent)


@lru_cache(maxsize=1)
def archived_app():
    work = APP / 'var'
    work.mkdir(exist_ok=True)
    scratch = TemporaryDirectory(prefix='archived-f7a1-', dir=work)
    atexit.register(scratch.cleanup)
    dest = Path(scratch.name)
    paths = ('server', 'static', 'content', 'contracts', 'migrations', 'policies',
             'extensions', 'package.json', 'package-lock.json')
    present = subprocess.check_output(['git', 'ls-tree', '--name-only', COMMIT + ':officina-di-fisica'], cwd=APP.parent, text=True).splitlines()
    tracked = [name for name in paths if name in present]
    proc = subprocess.Popen(['git', 'archive', COMMIT + ':officina-di-fisica', '--', *tracked], cwd=APP.parent, stdout=subprocess.PIPE)
    try:
        with tarfile.open(fileobj=proc.stdout, mode='r|') as archive:
            for member in archive:
                if member.isdir():
                    continue
                target = dest / member.name
                if not member.isfile() or not target.resolve().is_relative_to(dest):
                    raise ValueError('Unexpected historical entry: ' + member.name)
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as source, target.open('xb') as output:
                    shutil.copyfileobj(source, output)
    finally:
        proc.stdout.close()
        if proc.wait():
            raise ValueError('Could not reconstruct immutable f7a1 installation')
    for name in ('tools', 'tests', 'node_modules'):
        (dest / name).symlink_to(APP / name, target_is_directory=True)
    # Share unchanged proof trees, but materialize each now-current editorial
    # pointer/report from the actual original Git commit. Never shadow history
    # with a newly regenerated report or ledger.
    def link_tree(source, target, relative):
        if relative in FROZEN:
            target.write_bytes(historical_bytes(relative))
        elif any(name.startswith(relative + '/') for name in FROZEN):
            target.mkdir()
            for child in source.iterdir():
                link_tree(child, target / child.name, relative + '/' + child.name)
        else:
            target.symlink_to(source, target_is_directory=source.is_dir())
    link_tree(APP / 'editorial', dest / 'editorial', 'editorial')
    if runtime_fingerprint(dest)['sha256'] != RUNTIME:
        raise ValueError('Reconstructed f7a1 installation does not match its original bytes')
    return dest


DATED_SUITES = {
    'test_bench_mechanics_fluids_review': [('BenchMechanicsFluidsReview', ('m',))],
    'test_bench_mechanics_fluids_current_replay': [('Current035Replay', ('m',))],
    'test_bench_fields_optics_review': [('BenchFieldsOpticsReview', ('review',))],
    'test_experiments_kinematics_review': [('KinematicsExperimentsReview', ('review',))],
    'test_experiments_accelerated_review': [('AcceleratedExperimentsReview', ('review',))],
    'test_experiments_c1_corrected_048_049_review': [('CorrectedC1ConsumerReview', ('force', 'energy'))],
    'test_experiments_revisions_review': [('IndependentExperimentRevisions', ('contract',))],
    'test_examples_cross_domain_review': [('CrossDomainExamplesReview', ('review',)), ('CrossDomainRevisionReview', ('review',))],
    'test_normal_visibility_140_review': [('NormalVisibility140', ('review',))],
}


def bind_epoch(test_module, cls, aliases):
    prepare = cls.setUpClass

    @classmethod
    def start(case):
        scope = ExitStack()
        case.addClassCleanup(scope.close)
        fixture = archived_app()
        if hasattr(test_module, 'APP'):
            scope.enter_context(patch.object(test_module, 'APP', fixture))
        selected = [getattr(test_module, alias) for alias in aliases]
        if test_module.__name__ == 'test_bench_mechanics_fluids_current_replay':
            selected.append(test_module.m.historical)
        if test_module.__name__ == 'test_experiments_revisions_review':
            selected.extend(importlib.import_module('tools.corpus_engineering.experiments_' + family + '_revision_verifier') for family in ('foundations', 'vectors', 'forces'))
        for module in selected:
            original = Path(module.__file__).relative_to(APP)
            if hasattr(module, 'APP'):
                scope.enter_context(patch.object(module, 'APP', fixture))
            scope.enter_context(patch.object(module, '__file__', str(fixture / original)))
        prepare()

    cls.setUpClass = start


def bind_discovered_epochs(modules):
    for name, entries in DATED_SUITES.items():
        test_module = modules.get(name)
        if test_module is not None:
            for cls, aliases in entries:
                bind_epoch(test_module, getattr(test_module, cls), aliases)
