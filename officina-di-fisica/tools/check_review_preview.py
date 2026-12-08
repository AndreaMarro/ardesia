#!/usr/bin/env python3
"""Check the isolated launcher, its bounded asset route, and canonical bundle."""
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "tools/revision_preview.py"
RECEIPT = ROOT / "docs/evidence/revisione-didattica-20261204/r1-1/preview-launcher-receipt.json"
PINS = ROOT / "docs/evidence/revisione-didattica-20261204/r1-1/asset-pins.json"
R1 = "4679f883f55fded6e8dfa83a217f1f8c0444d7aa"
BASELINE = "77ce411db3b95afd45cb2a3ebe51588cbdded07c"
PRIOR_PREVIEW = "006160f923cd3867b452c975dbef90104362b18f"
sys.path.insert(0, str(ROOT))
from tools.revision_preview import PREVIEW_FILES, PREVIEW_ROOT
from tools.corpus_engineering.runtime_fingerprint import runtime_fingerprint


def canonical_bundle():
    """Compare bytes, without claiming missing local audit packages ran here."""
    proof = ROOT / "editorial/reviews/floating-fraction-085-browser.json"
    reviewed = json.loads(proof.read_text())["runtimeFingerprint"]
    current = runtime_fingerprint(ROOT)
    assert current["protocolSha256"] == reviewed["protocolSha256"]
    missing = set(reviewed["files"]) - set(current["files"])
    audit = {"node_modules/axe-core/axe.min.js", "node_modules/axe-core/package.json", "node_modules/playwright/package.json"}
    assert missing <= audit, missing
    assert current["files"] == {name: digest for name, digest in reviewed["files"].items() if name not in missing}
    installed_and_recorded = {**current["files"], **{name: reviewed["files"][name] for name in missing}}
    payload = {"protocolSha256": current["protocolSha256"], "files": installed_and_recorded}
    reconstructed = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    assert reconstructed == reviewed["sha256"]
    return {"scope": "canonical bundle only; excludes local preview launcher and proposal assets",
            "baseline_commit": BASELINE, "reviewed_sha256": reviewed["sha256"],
            "installed_source_files_equal_reviewed": True, "local_actual_sha256": current["sha256"],
            "recorded_audit_dependencies_absent_locally": sorted(missing),
            "reconstructed_sha256_with_recorded_audit_dependencies": reconstructed,
            "comparison_manifest": str(proof.relative_to(ROOT)),
            "limitation": "Hash comparison; no corpus execution or claim that missing audit dependencies ran locally."}


def preview_manifest():
    files = {name: hashlib.sha256((PREVIEW_ROOT / name).read_bytes()).hexdigest() for name in sorted(PREVIEW_FILES)}
    assert {file.name for file in PREVIEW_ROOT.iterdir()} == set(PREVIEW_FILES)
    pins = json.loads(PINS.read_text(encoding="utf-8"))
    assert pins["previousCommit"] == R1 and pins["priorPackagingCommit"] == PRIOR_PREVIEW
    changed = pins["changedGitBlobs"]
    assert set(changed) == {"app.js", "lesson.json", "index.html"}
    for name in files:
        prior = subprocess.check_output(["git", "show", f"{PRIOR_PREVIEW}:officina-di-fisica/static/revisione/{name}"], cwd=ROOT.parent)
        r1 = subprocess.check_output(["git", "show", f"{R1}:officina-di-fisica/preview/revisione/{name}"], cwd=ROOT.parent)
        assert prior == r1, (name, "historical packaging proof")
        if name in changed:
            actual = subprocess.check_output(["git", "hash-object", str(PREVIEW_ROOT / name)], cwd=ROOT.parent, text=True).strip()
            assert actual == changed[name], (name, "R1.1 asset pin")
            assert hashlib.sha256(r1).hexdigest() != files[name], name
        else:
            assert hashlib.sha256(r1).hexdigest() == files[name], name
    launcher_hash = hashlib.sha256(LAUNCHER.read_bytes()).hexdigest()
    payload = {"launcher_sha256": launcher_hash, "assets": files}
    return {"scope": "local preview wrapper and eight assets; Core identified separately",
            **payload,
            "sha256": hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
            "historical_packaging_equivalence": [PRIOR_PREVIEW, R1],
            "unchanged_assets_relative_to_r1": sorted(set(files) - set(changed)),
            "changed_assets_git_blobs": changed}


def check_http_server(directory, env):
    process = subprocess.Popen([sys.executable, str(LAUNCHER), "--port", "0", "--data-dir", str(directory)],
                               env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        line = process.stdout.readline()
        match = re.search(r"http://127\.0\.0\.1:(\d+)/revisione/index\.html", line)
        assert match, line
        port = int(match.group(1))

        def request(path, method="GET", headers=None, body=None):
            connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            try:
                connection.request(method, path, body=body, headers=headers or {})
                response = connection.getresponse()
                return response.status, dict(response.getheaders()), response.read()
            finally:
                connection.close()

        status, original_headers, original = request("/")
        assert status == 200 and b"html" in original
        csp = original_headers["Content-Security-Policy"]
        assert "frame-ancestors 'none'" in csp
        for name, mime in PREVIEW_FILES.items():
            status, headers, body = request("/revisione/" + name)
            assert status == 200 and body == (PREVIEW_ROOT / name).read_bytes(), name
            assert headers["Content-Type"] == mime
            assert headers["Content-Security-Policy"] == csp
            assert headers["X-Content-Type-Options"] == "nosniff" and headers["Cache-Control"] == "no-store"
        assert request("/revisione/index.html?vista=affiancata")[0] == 200
        forbidden = ["/revisione", "/revisione/", "/revisione/unknown.js", "/revisione/../index.html",
                     "/revisione/%2e%2e/index.html", "/revisione/%2e%2e%2fserver/web.py",
                     "/revisione/%252e%252e%252fserver/web.py", "/revisione/..%5cindex.html",
                     "/revisione/app.js%00", "/revisione/app.js/extra", "/revisione/APP.JS"]
        for path in forbidden:
            assert request(path)[0] == 404, path
        assert request("/revisione/app.js", "POST")[0] == 405
        status, _, body = request("/api/state")
        assert status == 200 and json.loads(body)["mode"] == "verifica"
        assert request("/api/demo", "POST", {"Content-Type": "application/json", "X-Astra-Request": "1", "Origin": "https://unrelated.example"}, "{}")[0] == 403
        # A plain Core process has no mount for the proposal assets.
        assert not (ROOT / "static/revisione").exists()
        return {"allowed_assets": len(PREVIEW_FILES), "rejected_url_cases": len(forbidden),
                "unchanged_csp": csp, "native_root_and_state": "PASS", "native_origin_check": "PASS"}
    finally:
        process.terminate()
        process.communicate(timeout=10)

with tempfile.TemporaryDirectory(prefix="cric-launcher-check-") as temporary:
    fresh = Path(temporary) / "preview"
    env = {**os.environ, "ASTRA_HOSTED": "1", "ASTRA_DATA": str(Path(temporary) / "must-not-be-read"), "ASTRA_HTTPS": "1"}
    args = [sys.executable, str(LAUNCHER), "--check", "--data-dir", str(fresh)]
    first = subprocess.run(args, env=env, check=True, capture_output=True, text=True)
    observed = json.loads(first.stdout)
    assert observed["backend"] == "local-sqlite" and observed["mode"] == "verifica" and observed["production"] is False
    assert (fresh / "officina.sqlite3").is_file()
    assert not (Path(temporary) / "must-not-be-read").exists()
    subprocess.run(args, env=env, check=True, capture_output=True, text=True)
    unknown = Path(temporary) / "unknown-data"
    unknown.mkdir()
    (unknown / "preserve.txt").write_text("synthetic sentinel")
    refused = subprocess.run([sys.executable, str(LAUNCHER), "--check", "--data-dir", str(unknown)], env=env, capture_output=True, text=True)
    assert refused.returncode == 2 and (unknown / "preserve.txt").read_text() == "synthetic sentinel"
    assert not (unknown / "officina.sqlite3").exists()
    http = check_http_server(fresh, env)
    with sqlite3.connect(fresh / "officina.sqlite3") as db:
        db.execute("UPDATE settings SET value=? WHERE key='commerce'", ('{"mode":"reale"}',))
    changed = subprocess.run(args, env=env, capture_output=True, text=True)
    assert changed.returncode == 2 and "modalità verifica" in changed.stderr
    with sqlite3.connect(fresh / "officina.sqlite3") as db:
        assert json.loads(db.execute("SELECT value FROM settings WHERE key='commerce'").fetchone()[0])["mode"] == "reale"
    receipt = {"status": "PASS", "launcher_sha256": hashlib.sha256(LAUNCHER.read_bytes()).hexdigest(),
               "preview_manifest": preview_manifest(), "canonical_bundle": canonical_bundle(), "http_route": http,
               "proofs": ["inherited hosting and data values ignored", "fresh isolated SQLite in verification mode", "same marked directory can reopen", "unknown nonempty directory refused before database creation", "marked directory outside verification mode refused without reactivating it", "eight exact R1.1 assets served only by local preview allowlist; R1 history and three new blob pins checked", "URL traversal, unknown assets and POST rejected", "original root, API and origin check still delegated to Core", "original CSP and no-store retained", "canonical source bundle unchanged; preview fingerprint separately identified"],
               "limits": ["HTTP and launcher isolation checks, no browser or deployment test", "synthetic temporary directories only", "canonical fingerprint reconstructed from locally read source plus recorded hashes for absent audit packages; no corpus rerun"]}
    RECEIPT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
