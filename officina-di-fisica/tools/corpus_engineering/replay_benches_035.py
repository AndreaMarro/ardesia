"""Explicit current-runtime replay of batch 035; no historical gate or credit mutation.

The selector is the reviewed AND-211 contribution (AND-216/217).
The surrounding current replay must be reviewed separately. The frozen
historical verifier, registry, reports and original images are untouched.
"""
import argparse
import json
import os
import stat
from pathlib import Path
from . import bench_mechanics_fluids_1a35_verifier as historical
from .batches import assert_activity_identity
from .pipeline import canonical, digest, sha
from .runtime_fingerprint import runtime_fingerprint

APP = historical.APP
READ_SOURCE_SHA256 = historical.READ_SOURCE_SHA256
HISTORICAL_SCIENCE_SHA = "58a852e94a591b06c30669845dce32bafbedacae514eb7970e07597dc48c27c4"
HISTORICAL_BROWSER_SHA = "0c4c2393a150f2be6e7d6c23af4c859b72b7811202465f08afe65fd1abe47b50"

HISTORICAL_ORIGINALS_SHA = HISTORICAL_SCIENCE_SHA
HISTORICAL_RUNTIME_SHA = "1a3502eb7459884e9278fd10c11211d5dfae3fa89c4fe489e4c3d116c72a8bba"
# Independently observed epochs. The release includes a reviewed rendering
# change to banco.js; archived 035 did not read those bytes.
CAPTURE_SOURCE_COMMIT = "c3b6a47ca14f3dec91f54a7f7e9d780386bdd10c"
CAPTURE_RUNTIME_SHA = "b9fa19b68afb957a16c10ac27bef8a5e2e0498ee6e75b0d646dd741b1e5409ee"
CAPTURE_MANIFEST_SHA = "f2b731ca7cf590f5a5402bca08ac6c06986a1d020e05e56b456e790d11c395a5"
CAPTURE_REPORT_SHA = "82a76660fddfd9631f28289a7b730f213f0db269e056bb7b0781b957aad74235"
CAPTURE_READ_CHANGES = {
    "static/js/banchi/banco.js": "d76d1baf964e819b717394221478edae57e0877ffb70c87db4a4d5c75b38efb3",
}



def _stat_identity(st):
    return st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ctime_ns


def _evidence_snapshot(paths):
    """Stable byte/identity observations; reject symlinks and mixed reads.

    This is a conservative before/after check, not a filesystem sandbox.
    """
    result = {}
    for path in paths:
        path = Path(path)
        try:
            before = path.lstat()
            if not stat.S_ISREG(before.st_mode):
                raise ValueError("Evidence must be a regular file")
            with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
                opened = os.fstat(stream.fileno())
                raw = stream.read()
                after = os.fstat(stream.fileno())
            current = path.lstat()
        except OSError as exc:
            raise ValueError("Evidence file missing or unreadable") from exc
        identity = _stat_identity(before)
        if any(_stat_identity(x) != identity for x in (opened, after, current)):
            raise ValueError("Evidence changed during replay")
        result[str(path)] = (identity, sha(raw))
    return result


def _historical_science(archive):
    frozen = (archive / (historical.BATCH + ".json")).read_bytes()
    originals = (archive / (historical.BATCH + "-originals.json")).read_bytes()
    if (sha(frozen) != HISTORICAL_SCIENCE_SHA
            or sha(originals) != HISTORICAL_ORIGINALS_SHA
            or originals != frozen):
        raise ValueError("Historical scientific evidence changed")
    return json.loads(frozen)


def _capture_receipt(file, images, expected_sha, observed, old_browser):
    if file.name != "report.json" or file.parent.resolve() != images.resolve():
        raise ValueError("Current report and capture directory differ")
    raw = (images / "capture.json").read_bytes()
    if sha(raw) != CAPTURE_MANIFEST_SHA:
        raise ValueError("Capture receipt digest mismatch")
    capture = json.loads(raw)
    # The observations were made on the candidate BASE. The later editorial
    # wrapper commit did not exist then; it may reuse them only if every
    # fingerprinted runtime byte is unchanged. The historical epoch is separate.
    changed = sorted(name for name, value in observed["imageSha256ByName"].items()
                     if value != old_browser["imageSha256ByName"][name])
    if (set(capture) != {"status", "commit", "runtime", "cases", "changedImages",
                        "reportSha256", "publicationAuthorized"}
            or capture["status"] != "CAPTURED_035_ONLY"
            or capture["commit"] != CAPTURE_SOURCE_COMMIT
            or capture["runtime"] != CAPTURE_RUNTIME_SHA
            or observed["runtimeFingerprint"]["sha256"] != CAPTURE_RUNTIME_SHA
            or type(capture["cases"]) is not int or capture["cases"] != 10
            or capture["reportSha256"] != CAPTURE_REPORT_SHA
            or expected_sha != CAPTURE_REPORT_SHA
            or capture["changedImages"] != changed
            or capture["publicationAuthorized"] is not False):
        raise ValueError("Capture receipt/report provenance mismatch")
    return capture


def browser_evidence(file=None, images=None, expected_sha=None):
    supplied = (file is not None, images is not None, expected_sha is not None)
    if any(supplied) and not all(supplied):
        raise ValueError('Provide file, images and expected_sha together')
    if not any(supplied):
        file = APP/'editorial/reviews/bench-mechanics-fluids-035-browser.json'
        images = APP/'editorial/assets/reviews/bench-mechanics-fluids-035'
    raw = file.read_bytes()
    report_sha = sha(raw)
    if expected_sha is not None and report_sha != expected_sha:
        raise ValueError('Bench UI report digest mismatch')
    r = json.loads(raw)
    instrument = APP/'tools/corpus_engineering/browser_benches_035.mjs'
    if r.get('instrumentSha256') != sha(instrument.read_bytes()) or r.get('runtimeFingerprint') != runtime_fingerprint(APP):
        raise ValueError('Bench UI evidence instrument/runtime stale')
    if r.get('database') != 'disposable_sqlite' or r.get('humanApproval') != 'NOT_RUN' or type(r.get('newPublications')) is not int or r['newPublications'] != 0:
        raise ValueError('Bench UI evidence safety requirements not met')
    expected = {(key, mode) for key in READ_SOURCE_SHA256 for mode in ['3D WebGL', '2D fallback']}
    if len(r['records']) != 10 or {(c['id'], c['mode']) for c in r['records']} != expected or r['pageErrors']:
        raise ValueError('Incomplete bench UI paths')
    answers = {'LAB3D-01': [8, 3], 'LAB3D-02': [1, 3.6, 1, 4], 'LAB3D-03': [5, 2], 'LAB3D-04': [2, 10, 12, 6], 'LAB3D-05': [180, 150, 80, 45]}
    for c in r['records']:
        if c['independentlySolvedAssessments'] != answers[c['id']] or c['wrongRejected'] != len(answers[c['id']]) or c['correctAccepted'] != len(answers[c['id']]) or not c['figureCaptured']:
            raise ValueError('Bench UI mathematics/integration incomplete')
    names = {key+'-'+mode+'.png' for key in READ_SOURCE_SHA256 for mode in ['3d', '2d']}
    if set(r['imageSha256ByName']) != names:
        raise ValueError('Missing inspected bench views')
    for name, value in r['imageSha256ByName'].items():
        if sha((images/name).read_bytes()) != value:
            raise ValueError('Inspected bench figure changed')
    return dict(
        browserReportSha256=report_sha,
        browserInstrumentSha256=r['instrumentSha256'],
        browserRuntimeFingerprint=r['runtimeFingerprint']['sha256'] if 'sha256' in r['runtimeFingerprint'] else digest(r['runtimeFingerprint']),
        actualBrowserCases=10)


def replay_current(file, images, expected_sha):
    """Check current observations AND the unchanged independent science.

    This returns a scoped observation, never approval or registry acceptance.
    """
    if not expected_sha:
        raise ValueError("Current report digest required")
    file, images = Path(file), Path(images)
    archived = APP / "editorial/reviews/archive" / historical.BATCH / "1a35"
    old_images = APP / "editorial/assets/reviews" / historical.BATCH
    names = {key + "-" + mode + ".png" for key in READ_SOURCE_SHA256
             for mode in ("2d", "3d")}
    tracked = [file, images / "capture.json",
               *(images / n for n in sorted(names)),
               *(old_images / n for n in sorted(names)),
               archived / (historical.BATCH + ".json"),
               archived / (historical.BATCH + "-originals.json"),
               archived / (historical.BATCH + "-browser.json"),
               APP / "content/banchi.json",
               APP / "tools/corpus_engineering/browser_benches_035.mjs",
               Path(historical.__file__), Path(__file__).with_name("review_contract.py")]
    evidence_before = _evidence_snapshot(tracked)
    before = runtime_fingerprint(APP)
    ui = browser_evidence(file=file, images=images, expected_sha=expected_sha)
    raw = file.read_bytes()
    if sha(raw) != expected_sha:
        raise ValueError("Bench UI report digest mismatch")
    observed = json.loads(raw)
    if (observed.get("schemaVersion") != "1.0.0"
            or observed.get("batch") != historical.BATCH
            or observed.get("purpose") != "read_only_current_consumers_not_completion_authority"
            or any(c.get("predictionChoice") != historical.EXPECTED_PREDICTIONS[c["id"]]
                   or c.get("figureCaptured") is not True for c in observed["records"])):
        raise ValueError("Current observation identity or prediction differs")
    old = _historical_science(archived)
    if (old["browserReportSha256"] != HISTORICAL_BROWSER_SHA
            or sha((archived / (historical.BATCH + "-browser.json")).read_bytes()) != HISTORICAL_BROWSER_SHA
            or old["verifierSha256"] != sha(Path(historical.__file__).read_bytes())
            or old["contractSha256"] != sha(Path(__file__).with_name("review_contract.py").read_bytes())
            or old["dependencyVersions"] != {"sympy": historical.sp.__version__, "pint": historical.pint.__version__}):
        raise ValueError("Historical inputs or independent oracle changed")
    old_browser = json.loads((archived / (historical.BATCH + "-browser.json")).read_bytes())
    if (old_browser["runtimeFingerprint"]["sha256"] != HISTORICAL_RUNTIME_SHA
            or old["browserRuntimeFingerprint"] != HISTORICAL_RUNTIME_SHA):
        raise ValueError("Historical runtime identity changed")
    capture = _capture_receipt(file, images, expected_sha, observed, old_browser)
    for name, value in old_browser["imageSha256ByName"].items():
        if sha((APP / "editorial/assets/reviews" / historical.BATCH / name).read_bytes()) != value:
            raise ValueError("Historical image changed")
    source = APP / "content/banchi.json"
    if sha(source.read_bytes()) != historical.SOURCE_FILE_SHA256:
        raise ValueError("Historical source file changed")
    selected = {row["id"]: row for row in json.loads(source.read_text())
                if row["id"] in READ_SOURCE_SHA256}
    historical.runtime_values.cache_clear()
    try:
        records = historical.verify(selected)
    finally:
        historical.runtime_values.cache_clear()
    # The historical reader explicitly rejects a different rendering file.
    # Require exactly that diagnostic, its measured digest, and equality of
    # every other field (including the independently recomputed source,
    # dimensional checks, legal-state grid, predictions and output values).
    # No result produced by the historical reader is rewritten or approved.
    old_records = old["records"]
    assert_activity_identity(old_records, set(READ_SOURCE_SHA256), selected)
    if len(records) != len(old_records):
        raise ValueError("Current observations have incomplete or duplicate IDs")
    for record, original in zip(records, old_records):
        known = dict(original["consumerSha256"], **CAPTURE_READ_CHANGES)
        expected = dict(original, consumerSha256=known, ok=False,
                        errors=["Consumer changed since scientific reading"])
        if (record != expected or not all(before["files"].get(name) == pin for name, pin in known.items())):
            raise ValueError("Independent scientific evidence differs from frozen records")
    if sum(len(r["consumerChecks"]) for r in records) != 378:
        raise ValueError("Independent scientific grid is incomplete")
    if (runtime_fingerprint(APP) != before
            or ui["browserRuntimeFingerprint"] != before["sha256"]
            or before["sha256"] != CAPTURE_RUNTIME_SHA):
        raise ValueError("Runtime changed during current replay")
    if _evidence_snapshot(tracked) != evidence_before:
        raise ValueError("Evidence changed during replay")
    return dict(schemaVersion="1.0.0", batch=historical.BATCH, **ui,
                historicalScienceSha256=HISTORICAL_SCIENCE_SHA,
                historicalOriginalsSha256=HISTORICAL_ORIGINALS_SHA,
                historicalBrowserSha256=HISTORICAL_BROWSER_SHA,
                historicalRuntimeSha256=HISTORICAL_RUNTIME_SHA,
                captureSourceCommit=capture["commit"], captureManifestSha256=CAPTURE_MANIFEST_SHA,
                scientificRecordsSha256=digest(records), verifiedScientificRecords=len(records),
                acceptedCount=0, activityCredit=0, overallComplete=False,
                runtimeCaseCount=378, historicalGateUnchanged=True,
                humanApproval="NOT_RUN", publicationAction="NONE", newlyPublished=0,
                scope="CURRENT_OBSERVATION_AND_UNCHANGED_SCIENCE_ONLY")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--images", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    args = parser.parse_args()
    print(canonical(replay_current(args.report, args.images, args.sha256)))
