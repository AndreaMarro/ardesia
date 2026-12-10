"""Verify this six-question editorial change against its exact product base.

This checks field preservation, the shipped author validator, grading and a
counterexample to a broad mastery claim. It does not certify the full corpus.
Run from any directory; --base-dir is only for a materialized read-only base.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime
from fractions import Fraction
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[3]
BASE = "b9e34a00a3c29579478288dffd38ece37608d207"
IDS = ("C1-Q009", "C2-Q051", "C3-Q051", "C4-Q051", "C5-Q051", "C6-Q053")
BLOBS = {
    "C1": "15da80a2f3a45e8b997f5b37aff97a04515f4cfe",
    "C2": "e9221db5dabf744a20d457fb9ee13249ec999565",
    "C3": "22d6b819c0329d35f5d42699e98287acee378432",
    "C4": "37a74b46479fc9d6d596ff7a9aa497dea1304efe",
    "C5": "b08c67dfc1758ae9eebf8167b341bdde1a9721ad",
    "C6": "b5b44c1c2619f0a09e13d8e24d9203621778c5ba",
}
sys.path.insert(0, str(ROOT))
from server.domain.authoring import ContentPolicy, validate_record
from server.domain.assessment import matches, trace
from server.domain.pathway import pathway
from server.adapters.exam_policies import exam_policy


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-dir", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    objects = {row["id"]: row for file in sorted((ROOT / "content").glob("*.json"))
               if file.name != "catalog.json" for row in json.loads(file.read_text())}
    # catalog.json is presentation data. The installation catalog_seed() gives
    # each entry kind=course; this fixture supplies that same reference type.
    for row in json.loads((ROOT / "content/catalog.json").read_text()):
        objects[row["id"]] = dict(row, kind="course")
    inspected = []
    for course, expected in BLOBS.items():
        path = f"officina-di-fisica/content/{course}.json"
        if args.base_dir:
            raw = (args.base_dir / f"{course}.json").read_bytes()
            # Connector materialization may add one final newline. Accept the
            # removal only if the resulting bytes match the known Git object.
            if blob(raw) != expected and raw.endswith(b"\n") and blob(raw[:-1]) == expected:
                raw = raw[:-1]
        else:
            raw = subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)
        assert blob(raw) == expected, f"Wrong base blob: {path}"
        new_raw = (ROOT / "content" / f"{course}.json").read_bytes()
        before, after = json.loads(raw), json.loads(new_raw)
        assert len(before) == len(after)
        modified = []
        for old, new in zip(before, after):
            assert old["id"] == new["id"], "IDs or order changed"
            if old == new:
                continue
            assert new["id"] in IDS, f"Unrelated record changed: {new['id']}"
            assert old.keys() == new.keys(), "Unexpected metadata field"
            fields = sorted(k for k in old if old[k] != new[k])
            assert set(fields) <= {"blocks", "prompt", "version"}
            assert new["version"] == old["version"] + 1
            modified.append({"id": new["id"], "fields": fields,
                             "old_version": old["version"], "new_version": new["version"]})
        assert [x["id"] for x in modified] == [x for x in IDS if x.startswith(course + "-")]
        inspected.append({"path": path, "base_git_blob": expected,
                          "candidate_git_blob": blob(new_raw),
                          "candidate_sha256": hashlib.sha256(new_raw).hexdigest(),
                          "modified": modified})

    def unsupported(_):
        raise AssertionError("Unexpected experiment in the six-question check")

    policy = ContentPolicy({}, {}, exam_policy, unsupported,
                           lambda src: isinstance(src, str) and
                           (ROOT / "static" / src.lstrip("/")).is_file())
    for key in IDS:
        question = objects[key]
        assert validate_record(question, objects, policy)
        assert matches(question["answer"], question["answer"]["value"])

    # Independent calculations are compared with the actual grading authority,
    # including representative wrong results (wrong factor, sign, topology).
    numerical = {
        "C1-Q009": (Fraction(125, 100) * Fraction(3600, 1000), [1.25, 0.3472, 4500]),
        "C3-Q051": (35 - 120 * Fraction(5, 10), [25, 60, 95]),
        "C4-Q051": (Fraction(9, 10 + Fraction(30 * 60, 30 + 60)), [.1, .45, .9]),
    }
    for key, (correct, wrong) in numerical.items():
        answer = objects[key]["answer"]
        assert matches(answer, str(float(correct)))
        assert all(not matches(answer, value) for value in wrong)
    assert Fraction(6, 30) + Fraction(6, 60) == numerical["C4-Q051"][0]
    focal = 1 / (Fraction(1, 32) + Fraction(1, 32))
    assert focal == 16 and matches(objects["C6-Q053"]["answer"], f"{focal} cm")
    for key in ("C2-Q051", "C5-Q051", "C6-Q053"):
        answer = objects[key]["answer"]
        assert sum(matches(answer, option) for option in answer["options"]) == 1
    # One physical countercheck for the qualitative Venturi result: narrowing
    # by two at fixed Q doubles v and makes p1-p2 positive at equal height.
    a1, a2, v1, rho = Fraction(2), Fraction(1), Fraction(1), Fraction(1000)
    v2 = a1 * v1 / a2
    delta_p = rho * (v2 * v2 - v1 * v1) / 2
    assert a1 * v1 == a2 * v2 and v2 > v1 and delta_p > 0

    # Real catalogue + unchanged algorithm: three easy definition items can
    # trigger the technical state. This remains a limitation of that state.
    stamps = [1000, 2000, 3000]
    selected = [objects[x] for x in ("C4-Q003", "C4-Q007", "C4-Q009")]
    history = [{"skill": q["skill"], "family": q["family"], "stamp": stamp,
                "correct": 1, "aided": 0} for q, stamp in zip(selected, stamps)]
    observations = trace(history)
    evidence = observations["C4-L01"]
    assert evidence["state"] == "risultati stabili" and evidence["good"] == 3
    assert all(q["difficulty"] == 1 for q in selected)
    path = pathway(list(objects.values()), observations)
    result = {
        "observed_at": datetime.now(ZoneInfo("Europe/Rome")).isoformat(),
        "base_commit": BASE,
        "status": "PASS_LOCAL_SAMPLE",
        "scope": "Six edited questions; unchanged unrelated fields and records",
        "denominators": {
            "primary_six_json_records": sum(len(json.loads((ROOT / "content" / (course + ".json")).read_text())) for course in BLOBS),
            "primary_six_json_questions": sum(row.get("kind") == "question" for course in BLOBS for row in json.loads((ROOT / "content" / (course + ".json")).read_text())),
            "full_current_catalog_records": len(objects),
            "full_current_catalog_questions": sum(row.get("kind") == "question" for row in objects.values()),
            "full_current_study_questions": sum(row.get("kind") == "question" and not row.get("exam") for row in objects.values()),
            "full_current_exam_questions": sum(row.get("kind") == "question" and bool(row.get("exam")) for row in objects.values()),
            "additional_question": {"id": "C6-AQ01", "source": "content/lotto-001.json"},
            "legacy_draft_scope": "Separate historical corpus, not audited here",
        },
        "files": inspected,
        "checks": {"author_validator": 6, "numerical_answers_and_wrong_results": 3,
                   "choice_keys": 3, "venturi_countercheck": True,
                   "unchanged_ids_answers_families_skills": True},
        "adaptivity_counterexample": {"questions": [q["id"] for q in selected],
                                      "evidence": evidence,
                                      "pathway_response": {"lessons": [r for r in path if r["id"] == "C4-L01"]}},
        "limits": ["No empirical validation of mastery thresholds",
                   "No scientific review of the remaining 599 questions in C1-C6 or the additional C6-AQ01",
                   "No human editorial approval or publication",
                   "The full database import and live HTTP workflow are separate checks"],
    }
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
    print(output)


if __name__ == "__main__":
    main()
