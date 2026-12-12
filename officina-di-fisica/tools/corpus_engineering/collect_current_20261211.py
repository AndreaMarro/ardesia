"""Collect fresh observations with the original bounded protocols on a pinned runtime.

This command does not renew acceptance, change scientific oracles, or publish.
Only each protocol's target-runtime literal and disposable access fixture change
in the CI checkout; both exact versions and their diff provenance are retained.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tarfile
from io import BytesIO
from tempfile import TemporaryDirectory

from .runtime_fingerprint import runtime_fingerprint
from .observed_epoch_20261211 import observed_bytes

APP = Path(__file__).resolve().parents[2]
INPUT = APP / "docs/evidence/content-quality-20261211/runtime-observations/request.json"
OUT = APP / "var/current-observations-20261211"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n")


def checked_inside(name):
    path = APP / name
    if not path.resolve().is_relative_to(APP) or path.is_symlink():
        raise ValueError("Observation input must be a regular bundled file: "+name)
    return path


def reviewed_observer_bytes(name):
    """Recover only two pinned originals; the executable source loses one final LF."""
    archives = {
        "tools/corpus_engineering/explicit_course_fixture_20261211.mjs":
            "docs/evidence/content-quality-20261211/observer-source-packaging-20261211/explicit_course_fixture_20261211.mjs.b64",
        "tools/corpus_engineering/observation_protocol_20261211.py":
            "docs/evidence/content-quality-20261211/observer-source-packaging-20261211/observation_protocol_20261211.py.b64",
    }
    if name not in archives:
        raise ValueError("Unlisted observer source representation")
    original = observed_bytes(checked_inside(archives[name]))
    current = checked_inside(name).read_bytes()
    if not original.endswith(b"\n\n") or current != original[:-1]:
        raise ValueError("Observer source differs beyond the single final LF")
    return original


def checked_run(command, log, env, timeout):
    with log.open("w") as stream:
        process = subprocess.Popen(command, cwd=APP, env=env, stdout=stream,
                                   stderr=subprocess.STDOUT, start_new_session=True)
        try:
            return process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
            return 124


def observed_historical_manifest(commit, expected_sha):
    """Measure an actual archived installation; never relabel the current tree."""
    roots = ["server", "static", "content", "contracts", "migrations", "policies", "extensions",
             "package.json", "package-lock.json", "tools/corpus_engineering/draft_import.py"]
    present = set(subprocess.check_output(["git", "ls-tree", "--name-only", commit + ":officina-di-fisica"],
                                          cwd=APP.parent, text=True).splitlines())
    roots = [name for name in roots if name.split("/")[0] in present]
    raw = subprocess.check_output(["git", "archive", commit + ":officina-di-fisica", "--", *roots], cwd=APP.parent)
    with TemporaryDirectory(prefix="baseline-runtime-", dir=APP / "var") as tmp:
        dest = Path(tmp)
        with tarfile.open(fileobj=BytesIO(raw)) as archive:
            if sum(member.size for member in archive.getmembers()) > 64 * 1024 * 1024:
                raise ValueError("Historical runtime exceeds the existing fixture size bound")
            archive.extractall(dest, filter="data")
        for name in ("node_modules/axe-core/axe.min.js", "node_modules/axe-core/package.json", "node_modules/playwright/package.json"):
            target = dest / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(APP / name, target)
        configured = os.environ.get("ASTRA_EXTENSIONS")
        try:
            os.environ["ASTRA_EXTENSIONS"] = str(dest / "extensions")
            result = runtime_fingerprint(dest)
        finally:
            if configured is None:
                os.environ.pop("ASTRA_EXTENSIONS", None)
            else:
                os.environ["ASTRA_EXTENSIONS"] = configured
        if result["sha256"] != expected_sha:
            raise ValueError("The historical base does not reproduce the recorded runtime")
        return result


def main(*, pin_independent_runtime=None):
    request = json.loads(INPUT.read_bytes())
    assert request["schemaVersion"] == "1.1.0"
    if OUT.exists():
        raise ValueError("An observation receipt already exists; do not overwrite it")
    expected = json.loads(checked_inside(request["runtimeManifestPath"]).read_bytes())
    if expected["sha256"] != request["expectedRuntimeSha256"]:
        raise ValueError("Runtime request and full manifest differ")
    helper = reviewed_observer_bytes(request["fixtureHelperPath"])
    if sha(helper) != request["fixtureHelperSha256"]:
        raise ValueError("Disposable fixture helper differs from reviewed bytes")
    adapter_name = "tools/corpus_engineering/observation_protocol_20261211.py"
    adapter_original = reviewed_observer_bytes(adapter_name)
    if sha(adapter_original) != request["adapterSha256"]:
        raise ValueError("Observation adapter differs from reviewed bytes")
    # Import the stored module only after its exact one-LF relation is verified.
    from .observation_protocol_20261211 import adapt_protocol
    before = runtime_fingerprint(APP)
    if before != expected:
        raise ValueError("Actual checkout differs from the exact reviewed runtime manifest")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=APP, text=True).strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", request["sourceBaseCommit"], head], cwd=APP, check=True)
    OUT.mkdir(parents=True)
    write_json(OUT / "runtime-before.json", before)
    shutil.copyfile(INPUT, OUT / "request.json")
    result = {"observedAt": datetime.now(timezone.utc).isoformat(), "checkoutCommit": head,
        "sourceBaseCommit": request["sourceBaseCommit"], "runtimeSha256": before["sha256"],
        "requestSha256": sha(INPUT.read_bytes()), "protocols": [],
        "observerSourcePackaging": {
            "transform": "one final LF removed; exact original fixture used in generated protocols",
            "fixtureOriginalSha256": sha(helper),
            "fixtureStoredSha256": sha(checked_inside(request["fixtureHelperPath"]).read_bytes()),
            "adapterOriginalSha256": sha(adapter_original),
            "adapterExecutedSourceSha256": sha(checked_inside(adapter_name).read_bytes())},
        "historicalVerifiersModified": False, "acceptanceModified": False,
        "scientificApproval": False, "humanApproval": "NOT_RUN", "publicationAction": "NONE"}
    try:
        baseline = observed_historical_manifest(request["historicalBaseCommit"], request["historicalRuntimeSha256"])
        write_json(OUT / "historical-base-runtime.json", baseline)
        result["historicalBaseObservation"] = {"commit": request["historicalBaseCommit"],
            "runtimeSha256": baseline["sha256"], "fileCount": len(baseline["files"]),
            "purpose": "IDENTITY_CONTROL_ONLY_NOT_A_NEW_SCIENTIFIC_APPROVAL"}
        for spec in request["collectors"]:
            source = checked_inside(spec["sourcePath"])
            raw = source.read_bytes()
            if sha(raw) != spec["sourceSha256"]:
                raise ValueError("Original collector bytes changed: "+spec["id"])
            git_blob = hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
            if git_blob != spec["sourceGitBlob"]:
                raise ValueError("Original collector Git identity changed: "+spec["id"])
            old = request["historicalRuntimeSha256"]
            if raw.decode().count(old) != spec["expectedProfileLiteralChanges"]:
                raise ValueError("Unexpected collector profile-literal count")
            generated = adapt_protocol(raw.decode(), spec, old, before["sha256"], helper.decode())
            if pin_independent_runtime is not None:
                generated = pin_independent_runtime(generated, spec, before["files"])
            generated = generated.encode()
            if sha(generated) != spec["observedProtocolSha256"]:
                raise ValueError("Observed collector differs from the declared target and access-fixture changes")
            folder = OUT / spec["id"]
            folder.mkdir()
            (folder / "protocol-original.mjs").write_bytes(raw)
            (folder / "protocol-observed.mjs").write_bytes(generated)
            # 047 derives APP three levels above its own directory and writes
            # there. Give it a new sibling directory, preserving old captures.
            if spec["id"] == "047":
                native_output = APP / "editorial/reviews/observed-047-20261211"
                if native_output.exists():
                    raise ValueError("New 047 observation directory already exists")
                native_output.mkdir()
                protocol = native_output / "browser-047.mjs"
            else:
                native_output = folder
                protocol = source
            env = dict(os.environ)
            env.update({"ASTRA_HOSTED": "0", "ASTRA_RESULTS": str(native_output),
                        "ASTRA_SHOTS": str(native_output), "ASTRA_EXTENSIONS": str(APP / "extensions"),
                        "ASTRA_FIXTURE_RECEIPT": str(folder / "explicit-access-fixtures.jsonl"),
                        "PYTHON": sys.executable, "PYTHONDONTWRITEBYTECODE": "1"})
            protocol.write_bytes(generated)
            start = datetime.now(timezone.utc).isoformat()
            try:
                code = checked_run(["node", str(protocol)], folder / "process.log", env, spec["timeoutSeconds"])
                if sha(protocol.read_bytes()) != sha(generated):
                    raise ValueError("Collector changed during execution")
            finally:
                if protocol == source:
                    source.write_bytes(raw)
            if spec["id"] == "047":
                for path in native_output.iterdir():
                    if path.is_file():
                        shutil.copyfile(path, folder / path.name)
            report_file = folder / spec["reportName"]
            report = json.loads(report_file.read_bytes()) if report_file.exists() else None
            count = len(report.get("cases", report.get("records", []))) if report else 0
            if code == 0 and spec["expectedCaseCount"] is not None and count != spec["expectedCaseCount"]:
                raise ValueError("Collector returned the wrong case count: "+spec["id"])
            if runtime_fingerprint(APP) != before:
                raise ValueError("Runtime changed during collection")
            entry = {"id": spec["id"], "startedAt": start,
                "completedAt": datetime.now(timezone.utc).isoformat(), "exitCode": code,
                "caseCount": count, "sourceSha256": sha(raw), "protocolSha256": sha(generated),
                "files": {p.name: sha(p.read_bytes()) for p in sorted(folder.iterdir()) if p.is_file()}}
            result["protocols"].append(entry)
            write_json(OUT / "collection.json", result)
            print(json.dumps({"id": spec["id"], "exitCode": code, "caseCount": count}), flush=True)

        # Original release producer and immutable oracle check, with an explicit
        # current target. Its output is a fresh observation, not a copied report.
        from .release_physics import verify
        fresh = verify(before["sha256"])
        write_json(OUT / "release-physics.json", fresh)
        result["releasePhysics"] = {"sha256": sha((OUT / "release-physics.json").read_bytes()),
            "groups": len(fresh["groups"]), "activities": sum(len(x["ids"]) for x in fresh["groups"]),
            "controlStates": sum(x["controlStates"] for x in fresh["groups"])}
        after = runtime_fingerprint(APP)
        if after != before:
            raise ValueError("Runtime changed during independent science observation")
        write_json(OUT / "runtime-after.json", after)
        result["completedAt"] = datetime.now(timezone.utc).isoformat()
        result["status"] = "COLLECTED" if all(x["exitCode"] == 0 for x in result["protocols"]) else "FAILED_COLLECTOR"
    except Exception as error:
        result["status"] = "FAILED"
        result["error"] = type(error).__name__+": "+str(error)
        result["completedAt"] = datetime.now(timezone.utc).isoformat()
        raise
    finally:
        write_json(OUT / "collection.json", result)
    return 0 if result["status"] == "COLLECTED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
