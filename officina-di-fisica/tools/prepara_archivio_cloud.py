"""Provision the dedicated hosted archive from the bundled edition without replacing user data."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from server.adapters import hosted, hosted_transfer
from server import store


def fingerprint():
    paths = sorted(store.BASE.glob("*.json")) + sorted((ROOT / "migrations").glob("*"))
    return hashlib.sha256(b"".join(path.name.encode() + path.read_bytes() for path in paths)).hexdigest()


def apply_script(script):
    # Hrana sequence executes each statement on one primary connection and reports any failure.
    url, token = hosted.credentials()
    request = urllib.request.Request("https://" + url.split("://", 1)[1] + "/v2/pipeline",
        data=json.dumps({"requests": [{"type": "sequence", "sql": script}, {"type": "close"}]}).encode(),
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            results = json.load(response)["results"]
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"Risposta HTTP {exc.code}: {exc.read(240).decode(errors='replace')}") from None
    if any(result["type"] != "ok" for result in results):
        raise RuntimeError("Migrazione interrotta: " + str(results[0].get("error", {}).get("message", ""))[:180])


def provision_neon(signature):
    from server.adapters import neon_archive

    # Only an absent archive gets an empty initial image. Existing quaderni remain authoritative.
    with tempfile.TemporaryDirectory() as work:
        path = Path(work) / "empty.sqlite3"
        with contextlib.closing(sqlite3.connect(path)) as seed:
            seed.execute("VACUUM")
        created = neon_archive.import_if_absent(path.read_bytes())
    saved = None
    if not created:
        with store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            has_settings = db.execute("SELECT 1 FROM sqlite_master WHERE name='settings'").fetchone()
            if has_settings:
                saved = db.execute("SELECT value FROM settings WHERE key='hosted_seed_sha'").fetchone()
                source = db.execute("SELECT value FROM settings WHERE key='hosted_schema'").fetchone()
                native = db.execute("PRAGMA user_version").fetchone()[0]
                if source:
                    level = int(source[0])
                    newest = len(list((ROOT / "migrations").glob("[0-9][0-9][0-9]_*.sql")))
                    if not 0 < level <= newest or native not in (0, level):
                        raise RuntimeError("Versioni dello schema di origine e destinazione incompatibili.")
                    if not native:
                        db.execute(f"PRAGMA user_version={level}")
    if created or not saved or saved[0] != signature:
        store.initialize()
    with store.connect() as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(hosted.FILES_SCHEMA)
        db.execute(hosted_transfer.SCHEMA)
        db.execute("INSERT OR REPLACE INTO settings VALUES('hosted_seed_sha',?)", (signature,))
        version = db.execute("PRAGMA user_version").fetchone()[0]
        db.execute("INSERT OR REPLACE INTO settings VALUES('hosted_schema',?)", (str(version),))
        count = db.execute("SELECT count(*) FROM heads WHERE live IS NOT NULL").fetchone()[0]
    return {"live": count, "schema": version, "seed": signature, "created": created}


def provision():
    signature = fingerprint()
    if os.environ.get("CRIC_NEON_ARCHIVE") or os.environ.get("CRIC_NEON_DATABASE_URL"):
        return provision_neon(signature)
    with hosted.Primary() as db:
        existing = db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='heads'").fetchone()
        if not existing:
            # The dump comes only from a new local archive built from the same committed sources.
            with tempfile.TemporaryDirectory() as work:
                env = dict(os.environ, ASTRA_HOSTED="0", ASTRA_DATA=work)
                subprocess.run([sys.executable, "-c", "from server.store import initialize;initialize()"],
                               cwd=ROOT, env=env, check=True)
                with sqlite3.connect(Path(work) / "officina.sqlite3") as seed:
                    script = list(seed.iterdump())
                    schema = seed.execute("PRAGMA user_version").fetchone()[0]
            script.insert(-1, f"INSERT INTO settings VALUES('hosted_schema','{schema}');")
            apply_script("\n".join(script))
        db.execute(hosted.FILES_SCHEMA)
        db.execute(hosted_transfer.SCHEMA)
        saved = db.execute("SELECT value FROM settings WHERE key='hosted_seed_sha'").fetchone()
    if existing and (not saved or saved[0] != signature):
        # Canonical migrations preserve changed/draft editions and editions referenced by attempts.
        store.initialize()
    with hosted.Primary() as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("INSERT OR REPLACE INTO settings VALUES('hosted_seed_sha',?)", (signature,))
        count = db.execute("SELECT count(*) FROM heads WHERE live IS NOT NULL").fetchone()[0]
        version = db.execute("PRAGMA user_version").fetchone()[0]
    return {"live": count, "schema": version, "seed": signature}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provision", action="store_true", required=True)
    parser.parse_args()
    os.environ["ASTRA_HOSTED"] = "1"
    print(json.dumps(provision()))
