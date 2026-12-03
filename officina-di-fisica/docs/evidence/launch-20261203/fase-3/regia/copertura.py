"""Conta le edizioni del catalogo pubblicato in un archivio sintetico nuovo."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

args = argparse.ArgumentParser(description=__doc__)
args.add_argument("product", type=Path)
args.add_argument("output", type=Path)
opts = args.parse_args()
app = opts.product.resolve()
sys.path.insert(0, str(app))
with tempfile.TemporaryDirectory(prefix="cric-f3-catalogo-") as archive:
    os.environ.update(ASTRA_DATA=archive, ASTRA_HOSTED="0")
    from server.store import connect, initialize, published
    initialize()
    with connect(readonly=True) as db:
        records = published(db)

by_course = {}
for course in [f"C{i}" for i in range(1, 7)]:
    items = [r for r in records if r.get("course") == course]
    questions = [r for r in items if r["kind"] == "question"]
    ordinary = [r for r in questions if not r.get("exam")]
    exams = Counter(str(r["exam"]) for r in questions if r.get("exam"))
    by_course[course] = {
        "ownRecordsByKind": dict(sorted(Counter(r["kind"] for r in items).items())),
        "ownOrdinaryQuestions": len(ordinary),
        "ownOrdinaryBySkill": dict(sorted(Counter(r["skill"] for r in ordinary).items())),
        "ownOrdinaryFamilies": len({(r["skill"], r["family"]) for r in ordinary}),
        "ownExamPerPaper": dict(sorted(exams.items())),
    }
assert len(records) == len({r["id"] for r in records}) == 991
assert [course["ownOrdinaryQuestions"] for course in by_course.values()] == [100, 100, 100, 100, 100, 13]
assert list(by_course["C6"]["ownOrdinaryBySkill"].values()) == [3, 2, 2, 2, 2, 2]
assert list(by_course["C6"]["ownExamPerPaper"].values()) == [31, 31, 31]
report = {"product": subprocess.check_output(["git","-C",str(app),"rev-parse","HEAD"],text=True).strip(),
          "uniquePublished": len(records), "courses": by_course}
opts.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
print(len(records),"edizioni,",sum(c["ownOrdinaryQuestions"] for c in by_course.values()),"quesiti ordinari, tre fascicoli da 31.")
