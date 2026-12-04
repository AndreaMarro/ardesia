#!/usr/bin/env python3
"""Check that the review launcher cannot select inherited installation data."""
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "tools/revision_preview.py"
RECEIPT = ROOT / "docs/evidence/revisione-didattica-20261204/preview-launcher-receipt.json"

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
    with sqlite3.connect(fresh / "officina.sqlite3") as db:
        db.execute("UPDATE settings SET value=? WHERE key='commerce'", ('{"mode":"reale"}',))
    changed = subprocess.run(args, env=env, capture_output=True, text=True)
    assert changed.returncode == 2 and "modalità verifica" in changed.stderr
    with sqlite3.connect(fresh / "officina.sqlite3") as db:
        assert json.loads(db.execute("SELECT value FROM settings WHERE key='commerce'").fetchone()[0])["mode"] == "reale"
    receipt = {"status": "PASS", "launcher_sha256": hashlib.sha256(LAUNCHER.read_bytes()).hexdigest(),
               "proofs": ["inherited hosting and data values ignored", "fresh isolated SQLite in verification mode", "same marked directory can reopen", "unknown nonempty directory refused before database creation", "marked directory outside verification mode refused without reactivating it"],
               "limits": ["launcher isolation checks, no browser or deployment test", "synthetic temporary directories only"]}
    RECEIPT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
