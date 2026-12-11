#!/usr/bin/env python3
"""Exercise semantic gates even when a damaged copy has a freshly matching manifest."""
import json
from pathlib import Path
import shutil
import sys
import tempfile

import verify as gate
from build import hashes, ROOT


def counterproof(original, case, mutate, reason):
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        site = directory / "site"
        shutil.copytree(original, site)
        mutate(site)
        # Recompute the candidate manifest solely for this negative control.
        (directory / "manifest.json").write_text(json.dumps({"files": hashes(site)}))
        gate.ROOT = directory
        try:
            gate.verify(site)
        except ValueError as exc:
            if reason not in str(exc):
                raise
            return {"case": case, "rejected": True, "reason": str(exc)}
        finally:
            gate.ROOT = ROOT
        raise AssertionError(f"Gate unexpectedly accepted {case}")


def change_link(site, original, replacement):
    home = site / "index.html"
    text = home.read_text()
    if original not in text:
        raise ValueError(f"Control input missing: {original}")
    home.write_text(text.replace(original, replacement))


if __name__ == "__main__":
    candidate = Path(sys.argv[1]).resolve()
    gate.verify(candidate)
    cases = [
        ("extra-file", lambda site: (site / "sentinel.pdf").write_text("Synthetic test string"),
         "Unexpected public file membership"),
        ("wrong-diary", lambda site: change_link(site, gate.diary.TARGET,
         "https://quaderni-ardesia-cric.vercel.app/studente.html#quaderno"), "Non-demo Quaderni URL"),
        ("broken-exercise-anchor", lambda site: change_link(site, "/prove/c2/#esercizio",
         "/prove/c2/#inesistente"), "Missing fragment"),
    ]
    results = [counterproof(candidate, name, mutate, reason) for name, mutate, reason in cases]
    print(json.dumps(results, ensure_ascii=False, indent=2))
