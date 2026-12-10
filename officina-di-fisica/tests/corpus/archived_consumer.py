"""Reproduce explicitly dated installed-code observations in their original runtime."""
import atexit
from contextlib import ExitStack
from functools import lru_cache
from pathlib import Path
import shutil
import subprocess
import tarfile
from tempfile import TemporaryDirectory
from unittest.mock import patch

from tools.corpus_engineering.runtime_fingerprint import runtime_fingerprint
from tools.corpus_engineering.release_oracles import verify_oracles

APP = Path(__file__).resolve().parents[2]
COMMIT = 'd5963c823bc063d060b67feb3fd9c380a35e6d83'
RUNTIME = '1a3502eb7459884e9278fd10c11211d5dfae3fa89c4fe489e4c3d116c72a8bba'


@lru_cache(maxsize=1)
def archived_app():
    verify_oracles()
    # Keep git ancestry available for the source checks in the dated verifiers.
    work = APP / 'var'
    work.mkdir(exist_ok=True)
    scratch = TemporaryDirectory(prefix='archived-consumer-', dir=work)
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
            raise ValueError('Could not reconstruct the immutable consumer ' + COMMIT)
    # The rerun checks every dated proof/collector digest itself. Sharing them
    # also exercises changes to current editorial files rather than hiding them.
    for name in ('editorial', 'tools', 'tests', 'node_modules'):
        (dest / name).symlink_to(APP / name, target_is_directory=True)
    if runtime_fingerprint(dest)['sha256'] != RUNTIME:
        raise ValueError('Historical installation or its dependency bytes changed')
    return dest


def dated_observations(*modules):
    """Use on the dated observation suites paired with the current release gate."""
    def decorate(cls):
        prepare = cls.setUpClass

        @classmethod
        def start(case):
            scope = ExitStack()
            case.addClassCleanup(scope.close)
            fixture = archived_app()
            for module in modules:
                if hasattr(module, 'APP'):
                    scope.enter_context(patch.object(module, 'APP', fixture))
                    name = Path(module.__file__).relative_to(APP)
                    scope.enter_context(patch.object(module, '__file__', str(fixture / name)))
            prepare()
        cls.setUpClass = start
        return cls
    return decorate
