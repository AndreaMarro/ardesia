"""Route fresh diary observations through unchanged, bounded original collectors.

Only paths to the new request and receipt directories are selected here. The
original runtime, source identity, fixture and matrix checks remain active.
"""
from pathlib import Path
import sys

APP = Path(__file__).resolve().parents[2]
REQUESTS = APP / "docs/evidence/diary-presentation-20261211/current-observations"


def main(kind):
    if kind == "protocols":
        from . import collect_current_20261211 as collector
        collector.INPUT = REQUESTS / "protocols-request.json"
        collector.OUT = APP / "var/diary-protocols-2b0a-20261211"
    elif kind == "layout":
        from . import collect_layout_20261211 as collector
        collector.REQUEST = REQUESTS / "layout-request.json"
        collector.OUT = APP / "var/diary-layout-2b0a-20261211"
    else:
        raise ValueError("Explicit protocols or layout collection required")
    return collector.main()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
