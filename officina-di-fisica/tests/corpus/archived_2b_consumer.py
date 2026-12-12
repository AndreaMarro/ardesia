"""Replay the dated H2B suite on its actual 11 December 2026 installation.

Only the fixture of DiaryEpoch20261211 is selected here. The assertions,
observer pins and original source bytes are retained.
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
COMMIT = 'bbcac2884df669871c2f19eaed1df1f004d672d0'
RUNTIME = '2b0a5b1a2693d60846174d8c99eb2f65fa01a7be5aa3ac9bc49248ce4a491462'
BATCHES = (
    'bench-mechanics-fluids-035', 'bench-fields-optics-036',
    'experiments-kinematics-039', 'experiments-accelerated-040',
    'experiments-force-work-corrected-048', 'experiments-energy-momentum-corrected-049',
    'experiments-foundations-revision-118', 'experiments-vectors-revision-119',
    'experiments-forces-revision-140',
)
H2B_MODULES = (
    'bench_mechanics_fluids_activity_diary20261211_verifier',
    'bench_fields_optics_activity_diary20261211_verifier',
    'experiments_kinematics_activity_diary20261211_verifier',
    'experiments_accelerated_activity_diary20261211_verifier',
    'experiments_force_work_corrected_048_diary20261211_verifier',
    'experiments_energy_momentum_corrected_049_diary20261211_verifier',
    'experiments_foundations_revision_diary20261211_verifier',
    'experiments_vectors_revision_diary20261211_verifier',
    'experiments_forces_revision_diary20261211_verifier',
    'experiments_revision_review_diary20261211',
    'observed_diary_epoch_20261211',
)
FROZEN = {
    'editorial/batches/registry.json',
    'editorial/acceptance/withdrawals-v1.json',
    'docs/evidence/diary-presentation-20261211/epoch-module-diff.json',
    'docs/evidence/diary-presentation-20261211/visual-observations.json',
} | {'editorial/reviews/' + name + '.json' for name in BATCHES}
DATED_SUITES = {'test_diary_epoch_20261211': ('DiaryEpoch20261211',)}


def historical_bytes(relative):
    return subprocess.check_output(
        ['git', 'show', COMMIT + ':officina-di-fisica/' + relative], cwd=APP.parent)


def verify_dated_sources():
    """A fixture adapter cannot silently redefine its historical tests or pins."""
    sources = ['tests/corpus/test_diary_epoch_20261211.py'] + [
        'tools/corpus_engineering/' + name + '.py' for name in H2B_MODULES
    ]
    for relative in sources:
        if (APP / relative).read_bytes() != historical_bytes(relative):
            raise ValueError('Historical H2B source changed: ' + relative)


@lru_cache(maxsize=1)
def archived_app():
    verify_dated_sources()
    return reconstruct_installation(COMMIT, RUNTIME, 536, FROZEN, 'archived-h2b-')


def reconstruct_installation(commit, runtime, file_count, frozen, prefix):
    work = APP / 'var'
    work.mkdir(exist_ok=True)
    scratch = TemporaryDirectory(prefix=prefix, dir=work)
    atexit.register(scratch.cleanup)
    dest = Path(scratch.name)
    paths = ('server', 'static', 'content', 'contracts', 'migrations', 'policies',
             'extensions', 'package.json', 'package-lock.json')
    present = subprocess.check_output(
        ['git', 'ls-tree', '--name-only', commit + ':officina-di-fisica'],
        cwd=APP.parent, text=True).splitlines()
    tracked = [name for name in paths if name in present]
    proc = subprocess.Popen(
        ['git', 'archive', commit + ':officina-di-fisica', '--', *tracked],
        cwd=APP.parent, stdout=subprocess.PIPE)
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
            raise ValueError('Could not reconstruct immutable historical installation')
    for name in ('tools', 'tests', 'node_modules'):
        (dest / name).symlink_to(APP / name, target_is_directory=True)

    def pinned_bytes(relative):
        return subprocess.check_output(['git', 'show', commit + ':officina-di-fisica/' + relative], cwd=APP.parent)

    # Reconstruct the dated selectors and saved reports from immutable Git.
    # Other evidence is shared: its original hashes remain checked by the suite.
    def link_tree(source, target, relative):
        if relative in frozen:
            target.write_bytes(pinned_bytes(relative))
        elif any(name.startswith(relative + '/') for name in frozen):
            target.mkdir()
            for child in source.iterdir():
                link_tree(child, target / child.name, relative + '/' + child.name)
        else:
            target.symlink_to(source, target_is_directory=source.is_dir())

    for name in ('editorial', 'docs'):
        link_tree(APP / name, dest / name, name)
    for relative in frozen:
        if (dest / relative).read_bytes() != pinned_bytes(relative):
            raise ValueError('Historical fixture differs: ' + relative)
    fingerprint = runtime_fingerprint(dest)
    if fingerprint['sha256'] != runtime or len(fingerprint['files']) != file_count:
        raise ValueError('Reconstructed historical installation does not match its original bytes')
    return dest


def bind_epoch(test_module, cls, installation=archived_app, modules=H2B_MODULES):
    prepare = cls.setUpClass

    @classmethod
    def start(case):
        scope = ExitStack()
        case.addClassCleanup(scope.close)
        fixture = installation()
        scope.enter_context(patch.object(test_module, 'APP', fixture))
        for name in modules:
            module = importlib.import_module('tools.corpus_engineering.' + name)
            relative = Path(module.__file__).relative_to(APP)
            if hasattr(module, 'APP'):
                scope.enter_context(patch.object(module, 'APP', fixture))
            scope.enter_context(patch.object(module, '__file__', str(fixture / relative)))
        prepare()

    cls.setUpClass = start


def bind_discovered_epochs(modules):
    for name, classes in DATED_SUITES.items():
        test_module = modules.get(name)
        if test_module is not None:
            for cls in classes:
                bind_epoch(test_module, getattr(test_module, cls))
