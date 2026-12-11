#!/usr/bin/env python3
"""One focused counterexample: a generic app URL must still be rejected."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("diary_static", root / "verify_static.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("baseline", type=Path)
parser.add_argument("candidate", type=Path)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
manifest = json.loads((root / "manifest.json").read_text())
with tempfile.TemporaryDirectory(prefix="diary-policy-counterexample-") as temporary:
    mutant = Path(temporary) / "site"
    shutil.copytree(args.candidate, mutant)
    page = mutant / "index.html"
    original = page.read_text()
    assert original.count(gate.TARGET) == 1
    generic = gate.TARGET.split("#")[0]
    page.write_text(original.replace(gate.TARGET, generic, 1))
    result = gate.validate(args.baseline.resolve(), mutant, manifest)
    rejected = [error for error in result["errors"]
                if error["code"] == "student-app-reference-disallowed"]
    assert len(rejected) == 1 and rejected[0]["detail"] == [
        "index.html", "a", "href", generic
    ], result["errors"]
report = {"status": "PASS", "mutation": "Replace the exact public-example URL with the generic student-app URL",
          "rejectedBySpecificPolicy": rejected, "allObservedErrors": result["errors"],
          "observedAt": result["observedAt"], "scope": "Temporary local copy; no network or runtime execution"}
args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(report, ensure_ascii=False))
