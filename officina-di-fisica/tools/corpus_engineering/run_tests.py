"""Run standard corpus discovery with the configured immutable historical fixtures."""
from pathlib import Path
import sys
import unittest


def main():
    directory = Path(__file__).resolve().parents[2] / 'tests/corpus'
    sys.path.insert(0, str(directory))
    from archived_consumer import DATED_SUITES, bind_discovered_epochs
    from archived_f7_consumer import DATED_SUITES as F7_SUITES, bind_discovered_epochs as bind_f7_epochs
    from archived_37_consumer import DATED_SUITES as H37_SUITES, bind_discovered_epochs as bind_h37_epochs
    from archived_2b_consumer import DATED_SUITES as H2B_SUITES, bind_discovered_epochs as bind_h2b_epochs

    from archived_recovery_consumer import DATED_SUITES as RECOVERY_SUITES, bind_discovered_epochs as bind_recovery_epochs

    loader = unittest.defaultTestLoader
    # Named modules are supported for developer counterprobes. Both CI gates
    # use standard discovery without a module filter.
    if sys.argv[1:]:
        tests = loader.loadTestsFromNames(sys.argv[1:])
    else:
        tests = loader.discover(str(directory))
        missing = (DATED_SUITES.keys() | F7_SUITES.keys() | H37_SUITES.keys() | H2B_SUITES.keys() | RECOVERY_SUITES.keys()) - sys.modules.keys()
        if missing:
            raise RuntimeError('Missing historical suites: ' + ', '.join(sorted(missing)))
    bind_discovered_epochs(sys.modules)
    bind_f7_epochs(sys.modules)
    bind_h37_epochs(sys.modules)
    bind_h2b_epochs(sys.modules)
    bind_recovery_epochs(sys.modules)
    return 0 if unittest.TextTestRunner(verbosity=2).run(tests).wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(main())
