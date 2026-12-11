"""Collect only the two missing original visibility matrices on the fixed runtime.

No old evidence is edited. These outputs are observations, not acceptance or an
automatic visual review. The only browser changes are the explicit runtime target
and the native disposable learner grant already used by the nine protocols.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from .runtime_fingerprint import runtime_fingerprint
from .collect_current_20261211 import checked_run, sha, write_json, reviewed_observer_bytes

APP = Path(__file__).resolve().parents[2]
REQUEST = APP / "docs/evidence/content-quality-20261211/layout-observations/request.json"
OUT = APP / "var/current-layout-observations-20261211"


def input_file(name):
    file = APP / name
    if file.is_symlink() or not file.resolve().is_relative_to(APP) or not file.is_file():
        raise ValueError("Invalid bundled input: " + name)
    return file


def generate(raw, spec, helper, old, current):
    if raw.count(old) != spec["runtimeLiteralChanges"]:
        raise ValueError("Unexpected runtime-target count")
    generated = raw.replace(old, current)
    if spec.get("fixture"):
        marker = spec["fixture"]["after"]
        if generated.count(marker) != 1:
            raise ValueError("Nonunique disposable learner fixture marker")
        generated = generated.replace(marker, marker + "\n" + spec["fixture"]["call"], 1)
        generated += "\n" + helper
    return generated


def validate_matrix(group, folder, runtime):
    if group == "grouped":
        raw = json.loads((folder / "browser-raw.json").read_bytes())
        geometry = json.loads((folder / "geometry-raw.json").read_bytes())
        labels = json.loads((folder / "label-projection.json").read_bytes())
        viewport = json.loads((folder / "viewport.json").read_bytes())
        assert raw["terminalStatus"] == "COMPLETED" and not raw["errors"]
        assert raw["runtimeProfileBefore"] == raw["runtimeProfileAfter"] == runtime
        assert len(raw["cases"]) == 352
        assert geometry["runtimeBefore"] == geometry["runtimeAfter"] == runtime
        assert len(geometry["frames"]) == 1245
        assert labels["actualNativeCases"] == 176 and labels["candidates"] == []
        assert viewport["nativeCases"] == 176
        assert viewport["allCompleteGlyphMeshesInsideViewport"] is True
        return {"realBrowserCases": 352, "geometryStates": 1245, "projectedNativeCases": 176}
    raw = json.loads((folder / "diagnostic.json").read_bytes())
    geometry = json.loads((folder / "complete-glyph-geometry.json").read_bytes())
    assert raw["diagnosticStatus"] == "COMPLETED" and not raw["errors"]
    assert raw["runtimeFingerprint"]["sha256"] == runtime and len(raw["cases"]) == 128
    summary = geometry["summary"]
    assert summary["nativeConfigurations"] == 32 and summary["forceGlyphs"] == 64
    for key in ("allTipsUnoccluded", "allHeadVerticesUnoccluded", "allCenterlinesUnoccluded", "allEntireGlyphMeshesInsideViewport"):
        assert summary[key] is True
    assert summary["shaftRimOcclusions"] == []
    return {"realBrowserCases": 128, "nativeConfigurations": 32, "forceGlyphs": 64}


def main():
    request = json.loads(REQUEST.read_bytes())
    if OUT.exists():
        raise ValueError("Refuse to overwrite an observation")
    expected = json.loads(input_file(request["runtimeManifestPath"]).read_bytes())
    before = runtime_fingerprint(APP)
    if before != expected or before["sha256"] != request["runtimeSha256"]:
        raise ValueError("The runtime differs from the already observed combined tree")
    helper = reviewed_observer_bytes(request["helperPath"])
    if sha(helper) != request["helperSha256"]:
        raise ValueError("Disposable access fixture changed")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=APP, text=True).strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", request["sourceCommit"], head], cwd=APP, check=True)
    OUT.mkdir(parents=True)
    write_json(OUT / "runtime-before.json", before)
    shutil.copyfile(REQUEST, OUT / "request.json")
    result = {"observedAt": datetime.now(timezone.utc).isoformat(), "checkoutCommit": head,
              "runtimeSha256": before["sha256"], "requestSha256": sha(REQUEST.read_bytes()),
              "observerSourcePackaging": {
                  "transform": "one final LF removed; exact original fixture used in generated protocols",
                  "fixtureOriginalSha256": sha(helper),
                  "fixtureStoredSha256": sha(input_file(request["helperPath"]).read_bytes())},
              "groups": [], "historicalEvidenceModified": False, "scientificApproval": False,
              "humanApproval": "NOT_RUN", "publicationAction": "NONE"}
    try:
        for group in request["groups"]:
            native = APP / group["outputPath"]
            if native.exists() or not native.resolve().is_relative_to(APP / "editorial/reviews"):
                raise ValueError("Output must be a new isolated evidence folder")
            native.mkdir()
            original = native / "original-protocols"
            original.mkdir()
            runs = []
            for spec in group["protocols"]:
                source = input_file(spec["sourcePath"])
                raw = source.read_bytes()
                git_blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
                if sha(raw) != spec["sourceSha256"] or git_blob != spec["sourceGitBlob"]:
                    raise ValueError("Original collector bytes changed")
                generated = generate(raw.decode(), spec, helper.decode(), request["priorRuntimeSha256"], before["sha256"]).encode()
                if sha(generated) != spec["observedSha256"]:
                    raise ValueError("Generated collector differs from declared adaptation")
                (original / source.name).write_bytes(raw)
                protocol = native / source.name
                protocol.write_bytes(generated)
                env = dict(os.environ)
                env.update({"ASTRA_HOSTED": "0", "ASTRA_EXTENSIONS": str(APP / "extensions"),
                            "ASTRA_FIXTURE_RECEIPT": str(native / "explicit-access-fixtures.jsonl"),
                            "PYTHON": sys.executable, "PYTHONDONTWRITEBYTECODE": "1"})
                started = datetime.now(timezone.utc).isoformat()
                code = checked_run(["node", str(protocol)], native / (source.name + ".log"), env, spec["timeoutSeconds"])
                if sha(protocol.read_bytes()) != sha(generated) or source.read_bytes() != raw:
                    raise ValueError("Collector or original bytes changed during execution")
                if runtime_fingerprint(APP) != before:
                    raise ValueError("Product runtime changed during capture")
                runs.append({"path": source.name, "startedAt": started,
                             "completedAt": datetime.now(timezone.utc).isoformat(), "exitCode": code,
                             "originalSha256": sha(raw), "observedSha256": sha(generated)})
                print(json.dumps({"group": group["id"], "protocol": source.name, "exitCode": code}), flush=True)
                if code:
                    raise ValueError("Original visibility producer failed: " + source.name)
            matrix = validate_matrix(group["id"], native, before["sha256"])
            files = {p.relative_to(native).as_posix(): sha(p.read_bytes()) for p in sorted(native.rglob("*")) if p.is_file()}
            write_json(native / "collection-manifest.json", {"observedAt": datetime.now(timezone.utc).isoformat(),
                "runtimeProfileSha256": before["sha256"], "checkoutCommit": head,
                "files": files, "protocols": runs, "matrix": matrix,
                "visualReview": "NOT_YET_PERFORMED", "scientificApproval": False,
                "humanApproval": "NOT_RUN", "publicationAction": "NONE"})
            shutil.copytree(native, OUT / group["id"])
            result["groups"].append({"id": group["id"], "matrix": matrix,
                "manifestSha256": sha((native / "collection-manifest.json").read_bytes())})
            write_json(OUT / "collection.json", result)
        after = runtime_fingerprint(APP)
        if after != before:
            raise ValueError("Runtime changed during collection")
        write_json(OUT / "runtime-after.json", after)
        result["status"] = "COLLECTED"
    except Exception as error:
        result["status"] = "FAILED"
        result["error"] = type(error).__name__ + ": " + str(error)
        raise
    finally:
        result["completedAt"] = datetime.now(timezone.utc).isoformat()
        write_json(OUT / "collection.json", result)
        # Preserve partial captures after a real producer error, without a PASS.
        for group in request["groups"]:
            native = APP / group["outputPath"]
            if native.is_dir() and not (OUT / group["id"]).exists():
                shutil.copytree(native, OUT / group["id"])


if __name__ == "__main__":
    main()
