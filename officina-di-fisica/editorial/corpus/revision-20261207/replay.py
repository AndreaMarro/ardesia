#!/usr/bin/env python3
"""Reproduce a read-only DRAFT catalogue from pinned editorial bytes.

This does not register, approve or publish a batch. Existing acceptance, science
and browser gates remain unchanged. Core import is exercised in disposable data.
"""
import argparse
import base64
from collections import Counter
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
APP = HERE.parents[2]
OUT = APP / "preview/corpus"
SOURCE = "4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa"
BASE = "8bee65dd82c0e6921ccaf4a10f791f04967d4e25"


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(canonical(value).encode())


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(canonical(value) + "\n")


def bounded(root, name):
    relative = PurePosixPath(name)
    if relative.is_absolute() or any(p in ("..", ".") for p in relative.parts):
        raise ValueError("Invalid source path")
    path = (root / relative).resolve(strict=True)
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError("Source escaped its pinned root")
    return path


class Sources:
    def __init__(self):
        self.manifest_raw = (HERE / "inputs.json").read_bytes()
        self.index = json.loads(self.manifest_raw)
        if self.index["sourceCommit"] != SOURCE or self.index["baseCommit"] != BASE:
            raise ValueError("Source commit changed")
        self.cache = {}

    def path(self, name):
        spec = self.index["files"][name]
        return bounded(HERE if spec["storage"].startswith("sources/") else APP, spec["storage"])

    def raw(self, name):
        raw = self.path(name).read_bytes()
        spec = self.index["files"][name]
        git = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if sha(raw) != spec["sha256"] or git != spec["gitBlob"]:
            raise ValueError("Pinned source changed: " + name)
        return raw

    def get(self, name):
        if name not in self.cache:
            self.cache[name] = json.loads(self.raw(name))
        return self.cache[name]

    def verify_all(self):
        if (HERE / "inputs.json").read_bytes() != self.manifest_raw:
            raise ValueError("Source manifest changed during verification")
        for name in self.index["files"]:
            self.raw(name)


def assemble(sources):
    registry = sources.get("editorial/batches/registry.json")
    base = json.loads((HERE / "base-registry.json").read_bytes())
    if sha((HERE / "base-registry.json").read_bytes()) != sources.index["baseRegistrySha256"]:
        raise ValueError("Base registry changed")
    baseline_questions = {key for spec in base["batches"] for key in spec["questionIds"]}
    baseline_activities = {key for spec in base["activityBatches"] for key in spec["activityIds"]}
    ledger_ref = registry.get("acceptanceWithdrawals")
    withdrawals = {}
    if ledger_ref:
        if sha(sources.raw(ledger_ref["path"])) != ledger_ref["sha256"]:
            raise ValueError("Acceptance ledger changed")
        withdrawals = {r["recordId"]: r for r in sources.get(ledger_ref["path"])["withdrawals"]}
    content = {}
    for path in sources.index["files"]:
        if path.startswith("content/") and path.endswith(".json"):
            for record in sources.get(path):
                if record["id"] in content:
                    raise ValueError("Duplicate original content ID")
                content[record["id"]] = (record, path)
    entries, packages, assets, seen = [], {}, {}, set()

    def package(path):
        if path not in packages:
            value = sources.get(path)
            if value.get("schema") != "astra/1" or not 1 <= len(value.get("records", [])) <= 100:
                raise ValueError("Package is not a bounded Astra draft: " + path)
            ids = [r["id"] for r in value["records"]]
            if len(set(ids)) != len(ids):
                raise ValueError("Duplicate package ID")
            for item in value.get("assets", []):
                raw = base64.b64decode(item["data"], validate=True)
                if sha(raw) != item["id"]:
                    raise ValueError("Asset digest mismatch")
                if item["id"] in assets and assets[item["id"]] != item:
                    raise ValueError("Asset identity conflict")
                assets[item["id"]] = item
            packages[path] = value
        return packages[path]

    def append(record, path, batch, origin, report_path, source_kind):
        key = record["id"]
        if key in seen:
            raise ValueError("Duplicate catalogue identity: " + key)
        seen.add(key)
        report = sources.get(report_path) if report_path in sources.index["files"] else None
        historical = next((r for r in (report or {}).get("records", []) if r.get("id") == key), None)
        meta = {"commit": SOURCE, "path": path, "fileSha256": sources.index["files"][path]["sha256"],
                "recordSha256": digest(record), "batch": batch, "kind": source_kind,
                "url": "https://github.com/AndreaMarro/ardesia/blob/" + SOURCE + "/officina-di-fisica/" + path}
        if report is not None:
            meta.update(reviewPath=report_path, reviewSha256=sources.index["files"][report_path]["sha256"])
        catalogue_kind = record.get("kind", "course" if path == "content/catalog.json" else None)
        course = record.get("course", key if catalogue_kind == "course" else None)
        if not catalogue_kind or course not in {"C1", "C2", "C3", "C4", "C5", "C6"}:
            raise ValueError("Unclassified source record: " + key)
        entries.append({"record": record, "source": meta, "origin": origin, "kind": catalogue_kind, "course": course,
                        "status": "DRAFT", "humanApproval": "NOT_RUN", "candidateScientificApproval": "NOT_RUN",
                        "historicalReview": {"scope": "historical_receipt_only", "record": historical},
                        "acceptanceWithdrawal": withdrawals.get(key)})

    for spec in registry["batches"]:
        path = "editorial/batches/" + spec["id"] + ".json"
        rows = package(path)["records"]
        if {r["id"] for r in rows} != set(spec["questionIds"]):
            raise ValueError("Registry/package identity mismatch: " + spec["id"])
        for row in rows:
            if row.get("kind") != "question":
                raise ValueError("Non-question in question registry")
            append(row, path, spec["id"], "BASE" if row["id"] in baseline_questions else "RECOVERED",
                   "editorial/reviews/" + spec["id"] + ".json", "question_package")
    for spec in registry["activityBatches"]:
        revised, revision_path = {}, None
        if spec.get("revisionPackage"):
            revision_path = "editorial/batches/" + spec["revisionPackage"] + ".json"
            revised = {r["id"]: r for r in package(revision_path)["records"]}
            if not set(revised).issubset(set(spec["activityIds"])):
                raise ValueError("Activity revision exceeds its registered IDs")
        for key in spec["activityIds"]:
            row, path = (revised[key], revision_path) if key in revised else content[key]
            append(row, path, spec["id"], "BASE" if key in baseline_activities else "RECOVERED",
                   "editorial/reviews/" + spec["id"] + ".json", "activity_revision" if key in revised else "original_activity")
    for spec in registry.get("supplementalPractice", []):
        path = "editorial/supplemental/" + spec["id"] + "/package.json"
        review_path = "editorial/supplemental/" + spec["id"] + "/independent-review.json"
        if sha(sources.raw(path)) != spec["packageSha256"] or sha(sources.raw(review_path)) != spec["reviewSha256"]:
            raise ValueError("Supplemental package or independent review changed")
        review = sources.get(review_path)
        if review.get("humanApproval") != "NOT_RUN" or review.get("publicationAction") != "NONE":
            raise ValueError("Supplemental approval boundary changed")
        if review.get("author", "").strip().casefold() == review.get("independentReviewer", "").strip().casefold():
            raise ValueError("Supplemental review has no distinct author/reviewer")
        rows = package(path)["records"]
        if {r["id"] for r in rows} != set(spec["questionIds"]):
            raise ValueError("Supplemental IDs changed")
        for row in rows:
            if row.get("exam") is not None or row.get("kind") != "question":
                raise ValueError("Supplemental practice changed into an exam")
            historical = next(r for r in review["records"] if r["id"] == row["id"])
            if historical.get("candidateSha256") != digest(row) or historical.get("ok") is not True:
                raise ValueError("Supplemental individual identity changed")
            append(row, path, spec["id"], "SUPPLEMENTAL", review_path, "supplemental_practice")
    counts = {"sourceQuestions": sum(e["kind"] == "question" and e["origin"] != "SUPPLEMENTAL" for e in entries),
              "supplementalQuestions": sum(e["origin"] == "SUPPLEMENTAL" for e in entries),
              "activities": sum(e["kind"] != "question" for e in entries),
              "recoveredQuestions": sum(e["kind"] == "question" and e["origin"] == "RECOVERED" for e in entries),
              "recoveredActivities": sum(e["kind"] != "question" and e["origin"] == "RECOVERED" for e in entries)}
    if counts != {"sourceQuestions": 4606, "supplementalQuestions": 5, "activities": 302, "recoveredQuestions": 1294, "recoveredActivities": 56}:
        raise ValueError("Pinned catalogue inventory changed: " + str(counts))
    return entries, packages, assets, counts


def export(sources, entries, assets, counts):
    sys.path.insert(0, str(APP))
    from server.editor import asset_bytes
    images = {}
    for key, item in assets.items():
        actual, raw = asset_bytes(item)
        if actual != key or item["mime"] != "image/svg+xml":
            raise ValueError("Catalogue assets must be validated SVG figures")
        name = "assets/" + key + ".svg"
        target = OUT / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        images["/asset/" + key] = {"url": name, "sha256": key}
    for entry in entries:
        row = entry["record"]
        for block in [*row.get("blocks", []), *row.get("promptBlocks", [])]:
            if block.get("type") != "figure":
                continue
            src = block["src"]
            if src in images:
                continue
            if not re.fullmatch(r"/figures/[\w.-]+\.svg", src):
                raise ValueError("Unresolved figure: " + src)
            original = APP / "static" / src.lstrip("/")
            raw = original.read_bytes()
            name = "figures/" + original.name
            target = OUT / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
            images[src] = {"url": name, "sha256": sha(raw), "sourcePath": "static" + src}
    courses = []
    for course in sorted({e["course"] for e in entries}):
        selected = sorted((e for e in entries if e["course"] == course), key=lambda e: (e["record"].get("order", 0), e["record"]["id"]))
        path = OUT / "courses" / (course + ".json")
        write_json(path, {"schemaVersion": "1.0.0", "course": course, "status": "DRAFT", "records": selected})
        courses.append({"id": course, "path": "courses/" + course + ".json", "count": len(selected), "sha256": sha(path.read_bytes())})
    index = [{"id": e["record"]["id"], "title": e["record"].get("title", e["record"]["id"]),
              "course": e["course"], "kind": e["kind"], "origin": e["origin"],
              "skill": e["record"].get("skill"), "status": "DRAFT", "exam": bool(e["record"].get("exam"))} for e in entries]
    manifest = {"schemaVersion": "1.0.0", "title": "CRIC · Corpus in revisione", "status": "DRAFT", "counts": counts,
                "sourceCommit": SOURCE, "baseCommit": BASE, "sourceManifestSha256": sha((HERE / "inputs.json").read_bytes()),
                "humanApproval": "NOT_RUN", "candidateScientificApproval": "NOT_RUN", "publicationAction": "NONE",
                "scope": "Read-only editorial review; historical receipts are not current scientific acceptance. Original Core ledger is unchanged.",
                "courses": courses, "images": images, "records": index}
    write_json(OUT / "catalog.json", manifest)
    return manifest


def verify_export(sources, entries, assets, counts):
    manifest = json.loads((OUT / "catalog.json").read_bytes())
    if manifest["counts"] != counts or manifest["sourceManifestSha256"] != sha((HERE / "inputs.json").read_bytes()):
        raise ValueError("Export metadata changed")
    observed = {}
    for spec in manifest["courses"]:
        path = bounded(OUT, spec["path"])
        if sha(path.read_bytes()) != spec["sha256"]:
            raise ValueError("Course export changed")
        for entry in json.loads(path.read_bytes())["records"]:
            key = entry["record"]["id"]
            if key in observed:
                raise ValueError("Duplicate exported ID")
            observed[key] = entry
    expected = {e["record"]["id"]: e for e in entries}
    if observed != expected:
        raise ValueError("Export no longer preserves exact source records and metadata")
    for spec in manifest["images"].values():
        if sha(bounded(OUT, spec["url"]).read_bytes()) != spec["sha256"]:
            raise ValueError("Export figure changed")
    if len(manifest["records"]) != len(expected) or {r["id"] for r in manifest["records"]} != set(expected):
        raise ValueError("Search index is incomplete")
    return {"status": "PASS", "sourceFiles": len(sources.index["files"]), "records": len(expected), "counts": counts,
            "figures": len(manifest["images"]), "catalogSha256": sha((OUT / "catalog.json").read_bytes()),
            "sourceCommit": SOURCE, "baseCommit": BASE, "humanApproval": "NOT_RUN", "publicationAction": "NONE",
            "scope": "All pinned source bytes, exact record equality, completeness, image hashes and bounded paths. No scientific reapproval."}


def exercise_import(sources, packages, runtime_app):
    sys.path.insert(0, str(runtime_app))
    from tools.corpus_engineering.runtime_fingerprint import runtime_fingerprint
    from tools.corpus_engineering.integration import COHORT_CODE
    before = runtime_fingerprint(runtime_app)
    instrument_sha = sha(Path(__file__).read_bytes())
    core_sha = sha((runtime_app / "tools/corpus_engineering/integration.py").read_bytes())
    names = sorted(packages)
    paths = [str(sources.path(name)) for name in names]
    with tempfile.TemporaryDirectory(prefix="cric-candidate-corpus-") as data:
        run = subprocess.run([sys.executable, "-c", COHORT_CODE, json.dumps(paths)], cwd=runtime_app,
                             env={**os.environ, "ASTRA_DATA": data, "ASTRA_HOSTED": "0", "ASTRA_EXTENSIONS": str(runtime_app / "extensions")},
                             capture_output=True, text=True, timeout=max(180, 3 * len(paths)))
    sources.verify_all()
    after = runtime_fingerprint(runtime_app)
    if before != after:
        raise ValueError("Candidate runtime changed during import verification")
    if instrument_sha != sha(Path(__file__).read_bytes()) or core_sha != sha((runtime_app / "tools/corpus_engineering/integration.py").read_bytes()):
        raise ValueError("Import verification instrument changed during execution")
    receipt = {"sourceCommit": SOURCE, "sourceManifestSha256": sha((HERE / "inputs.json").read_bytes()),
               "runtimeFingerprint": before, "packageFileSha256": {name: sha(sources.raw(name)) for name in names},
               "instrumentSha256": instrument_sha, "coreInstrumentSha256": core_sha,
               "humanApproval": "NOT_RUN", "candidateScientificApproval": "NOT_RUN", "publicationAction": "NONE",
               "scope": "Fresh candidate Core DRAFT coexistence; not the historical scientific/browser gate."}
    if run.returncode:
        receipt.update(status="FAIL", exitCode=run.returncode, stdout=run.stdout, stderr=run.stderr)
    else:
        receipt.update(status="PASS", result=json.loads(run.stdout))
    write_json(HERE / "candidate-import.json", receipt)
    return receipt


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("action", choices=("build", "verify", "import"))
    parser.add_argument("--runtime-app", type=Path, default=APP)
    args = parser.parse_args()
    sources = Sources()
    sources.verify_all()
    entries, packages, assets, counts = assemble(sources)
    if args.action == "build":
        export(sources, entries, assets, counts)
    if args.action in ("build", "verify"):
        result = verify_export(sources, entries, assets, counts)
        write_json(HERE / "export-verification.json", result)
        print(canonical(result))
    else:
        result = exercise_import(sources, packages, args.runtime_app.resolve())
        print(canonical({k: v for k, v in result.items() if k not in ("runtimeFingerprint", "packageFileSha256", "result")}))
        if result["status"] != "PASS":
            raise SystemExit(1)


if __name__ == "__main__":
    main()
