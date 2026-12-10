"""Explicit current-runtime replay of batch 035; no historical gate or credit mutation.

The selector is the reviewed AND-211 contribution (AND-216/217).
The surrounding current replay must be reviewed separately. The frozen
historical verifier, registry, reports and original images are untouched.
"""
import argparse
import json
from pathlib import Path
from . import bench_mechanics_fluids_activity_verifier as historical
from .batches import assert_activity_identity
from .pipeline import canonical, digest, sha
from .runtime_fingerprint import runtime_fingerprint

APP = historical.APP
READ_SOURCE_SHA256 = historical.READ_SOURCE_SHA256
HISTORICAL_SCIENCE_SHA = "58a852e94a591b06c30669845dce32bafbedacae514eb7970e07597dc48c27c4"
HISTORICAL_BROWSER_SHA = "0c4c2393a150f2be6e7d6c23af4c859b72b7811202465f08afe65fd1abe47b50"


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
    archived = APP / "editorial/reviews"
    frozen = (archived / (historical.BATCH + ".json")).read_bytes()
    originals = (archived / (historical.BATCH + "-originals.json")).read_bytes()
    if sha(frozen) != HISTORICAL_SCIENCE_SHA or json.loads(originals) != json.loads(frozen):
        raise ValueError("Historical scientific evidence changed")
    old = json.loads(frozen)
    if (old["browserReportSha256"] != HISTORICAL_BROWSER_SHA
            or sha((archived / (historical.BATCH + "-browser.json")).read_bytes()) != HISTORICAL_BROWSER_SHA
            or old["verifierSha256"] != sha(Path(historical.__file__).read_bytes())
            or old["contractSha256"] != sha(Path(__file__).with_name("review_contract.py").read_bytes())
            or old["dependencyVersions"] != {"sympy": historical.sp.__version__, "pint": historical.pint.__version__}):
        raise ValueError("Historical inputs or independent oracle changed")
    old_browser = json.loads((archived / (historical.BATCH + "-browser.json")).read_bytes())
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
    assert_activity_identity(records, set(READ_SOURCE_SHA256), selected)
    if records != old["records"] or sum(len(r["consumerChecks"]) for r in records) != 378:
        raise ValueError("Independent scientific evidence differs from frozen records")
    if runtime_fingerprint(APP) != before or ui["browserRuntimeFingerprint"] != before["sha256"]:
        raise ValueError("Runtime changed during current replay")
    return dict(schemaVersion="1.0.0", batch=historical.BATCH, **ui,
                historicalScienceSha256=HISTORICAL_SCIENCE_SHA,
                historicalBrowserSha256=HISTORICAL_BROWSER_SHA,
                scientificRecordsSha256=digest(records), acceptedCount=len(records),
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
