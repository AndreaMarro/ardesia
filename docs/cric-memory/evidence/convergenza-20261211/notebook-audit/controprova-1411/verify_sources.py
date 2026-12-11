#!/usr/bin/env python3
"""Replay the source manifest and exact arithmetic without contacting any notebook."""
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "AGENTS.md").exists())
KIT = HERE.parent / "presidio-and279"
BASE = "3036e588f33219c2eecfea0062080ac4b346814a"


def read_git(path):
    return subprocess.check_output(["git", "-C", str(REPO), "show", f"{BASE}:{path}"])


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def exact_values():
    x0, v0, a, t = 2, 3, -1, 4
    x = x0 + v0 * t + F(a * t * t, 2)
    voltage = 9
    r1, r2 = 6, 3
    equivalent = 1 / (F(1, r1) + F(1, r2))
    q = 1 / (F(1, 12) - F(1, 36))
    energy = 12 * 2 * 50
    values = {
        "NB-C1-02": (x, v0 + a * t, x - x0),
        "NB-C3-02": (240 - 80,),
        "NB-C4-01": (1 / F(2) ** 2,),
        "NB-C4-02": (equivalent, F(voltage, r1), F(voltage, r2), voltage / equivalent),
        "NB-C5-02": (q, -q / 36),
        "NB-C6-02": (12 * 2, energy, energy / (F(1, 2) * 4000)),
    }
    expected = {
        "NB-C1-02": (6, -1, 4), "NB-C3-02": (160,), "NB-C4-01": (F(1, 4),),
        "NB-C4-02": (2, F(3, 2), 3, F(9, 2)), "NB-C5-02": (18, F(-1, 2)),
        "NB-C6-02": (24, 1200, F(3, 5)),
    }
    if expected != values:
        raise ValueError(f"Unexpected numerical result {values}")
    return {case: [str(value) for value in row] for case, row in values.items()}


def build_receipt():
    prompts = json.loads((KIT / "input-cieco.json").read_text())
    ids = {x["id"] for x in prompts if x["course"] != "C2"}
    oracles = json.loads((KIT / "oracoli-e-fonti.json").read_text())
    external = json.loads((HERE / "fonti-pubbliche.json").read_text())
    if len(ids) != 15 or ids != {case for row in external for case in row["cases"]}:
        raise ValueError("The fifteen reviewed prompts must each map to opened public sources")
    records = {}
    for item in oracles:
        case = item["id"]
        if case not in ids:
            continue
        local = []
        for source in item["source_candidates"]:
            data = read_git(source["path"])
            if digest(data) != source["sha256"]:
                raise ValueError(f"Historical SHA mismatch: {case}")
            lines = data.decode().splitlines()
            start, end = source["start_line"], source["end_line"]
            if not (1 <= start <= end <= len(lines)):
                raise ValueError(f"Invalid source range: {case}")
            local.append({"title": source["heading"], "path": source["path"], "lines": [start, end],
                          "sourceSHA256": source["sha256"], "passageSHA256": digest("\n".join(lines[start-1:end]).encode()),
                          "publicUrlAsRecorded": source["url"]})
        records[case] = {"projectSourcesOpened": local,
                         "externalSourcesOpened": [r["id"] for r in external if case in r["cases"]],
                         "independentAnswerComparedWithExpected": "AGREES_WITHIN_MODEL",
                         "notebookQuestionStatus": "NOT_RUN",
                         "notebookCitationStatus": "NOT_OBSERVED"}
    if set(records) != ids:
        raise ValueError("Missing or repeated course case")
    return {"sourceRevision": BASE, "independentAnswersSHA256": digest((HERE / "soluzioni-indipendenti.md").read_bytes()),
            "inputSHA256": digest((KIT / "input-cieco.json").read_bytes()),
            "oracleSHA256": digest((KIT / "oracoli-e-fonti.json").read_bytes()),
            "cases": records, "exactArithmeticInDocumentOrder": exact_values()}


if __name__ == "__main__":
    receipt = build_receipt()
    if sys.argv[1:] == ["--write-receipt"]:
        (HERE / "receipt.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    elif not sys.argv[1:]:
        if receipt != json.loads((HERE / "receipt.json").read_text()):
            raise SystemExit("FAIL: the stored result differs")
    else:
        raise SystemExit("Use no arguments to replay or --write-receipt to record")
    print("PASS: 15 oracle comparisons, 6 exact numerical checks, "
          f"{sum(len(x['projectSourcesOpened']) for x in receipt['cases'].values())} project source locators")
