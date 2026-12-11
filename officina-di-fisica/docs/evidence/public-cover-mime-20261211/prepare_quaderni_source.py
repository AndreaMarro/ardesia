#!/usr/bin/env python3
"""Prepare exact Git source and run the existing static producer; no deployment."""
import argparse
import datetime as dt
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import tarfile
from zoneinfo import ZoneInfo

SELECT = (
    "api", "server", "multidiscipline", "content", "contracts", "policies",
    "migrations", "static", "materials", "tools/pubblica_statici.py",
    "tools/inventario.py", "vercel.json", ".vercelignore", "requirements.txt",
    ".python-version", "app.py", "package.json", "package-lock.json",
)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", required=True)
    p.add_argument("--sha", required=True)
    p.add_argument("--stage", required=True)
    p.add_argument("--receipt", required=True)
    a = p.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", a.sha):
        raise ValueError("Full lowercase Git SHA required")
    stage, receipt = Path(a.stage), Path(a.receipt)
    if stage.exists() or receipt.exists() or receipt.is_relative_to(stage):
        raise ValueError("New stage and an external, new receipt are required")

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=a.repo)

    if git("rev-parse", a.sha + "^{commit}").decode().strip() != a.sha:
        raise ValueError("Commit did not resolve exactly")
    tree = git("rev-parse", a.sha + ":officina-di-fisica").decode().strip()
    selected = {}
    for entry in git("ls-tree", "-rz", a.sha + ":officina-di-fisica", "--", *SELECT).split(b"\0"):
        if not entry:
            continue
        head, name = entry.split(b"\t", 1)
        mode, kind, blob = head.decode().split()
        if kind != "blob" or mode not in ("100644", "100755"):
            raise ValueError("Only regular Git blobs are accepted")
        selected[name.decode()] = blob
    archive = git("archive", "--format=tar", a.sha + ":officina-di-fisica", *SELECT)
    with tarfile.open(fileobj=io.BytesIO(archive)) as t:
        for m in t.getmembers():
            n = PurePosixPath(m.name)
            if n.is_absolute() or ".." in n.parts or not (m.isdir() or m.isfile()):
                raise ValueError("Unsafe archive member")
        stage.mkdir(parents=True)
        t.extractall(stage, filter="data")
    original = {}
    for f in sorted(stage.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(stage).as_posix()
        data = f.read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        if selected.get(rel) != blob:
            raise ValueError("Selected Git blob mismatch: " + rel)
        original[rel] = {"git_blob": blob, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
    if set(original) != set(selected):
        raise ValueError("Selected source file set mismatch")
    # The original publisher only needs Python and Git-controlled source files.
    # No inherited database or provider configuration is passed to its process.
    env = {"PATH": "/opt/homebrew/opt/node@24/bin:/usr/bin:/bin:/usr/sbin:/sbin", "PYTHONDONTWRITEBYTECODE": "1"}
    result = subprocess.run([os.sys.executable, "tools/pubblica_statici.py"], cwd=stage,
                            env=env, capture_output=True, text=True)
    public = stage / "public"
    outputs = {}
    if public.exists():
        for f in sorted(public.rglob("*")):
            if f.is_file():
                data = f.read_bytes()
                outputs[f.relative_to(public).as_posix()] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    public_manual = sorted(x for x in outputs if x.startswith("manuale/"))
    manual_ok = public_manual == ["manuale/copertina.webp", "manuale/indice.json", "manuale/lettura.css"]
    figures_absent = not any(x.split("/", 1)[0].rstrip(" .").casefold() == "figures" for x in outputs)
    unchanged = all(hashlib.sha256((stage / rel).read_bytes()).hexdigest() == value["sha256"] for rel, value in original.items())
    data = {"observed_at": dt.datetime.now(ZoneInfo("Europe/Rome")).isoformat(),
            "scope": "isolated_source_and_existing_static_producer_only", "source_sha": a.sha,
            "application_tree": tree, "selection": list(SELECT), "source_files": original,
            "source_file_count": len(original), "source_bytes": sum(x["bytes"] for x in original.values()),
            "public_files": outputs, "public_file_count": len(outputs), "public_manual_files": public_manual,
            "producer_exit_code": result.returncode, "producer_stdout": result.stdout, "producer_stderr": result.stderr,
            "source_unchanged": unchanged, "manual_allowlist_exact": manual_ok, "protected_figures_absent": figures_absent,
            "deployment_performed": False, "database_access_performed": False,
            "result": "PASS" if result.returncode == 0 and unchanged and manual_ok and figures_absent else "FAIL"}
    receipt.parent.mkdir(parents=True, exist_ok=True)
    receipt.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: data[k] for k in ("observed_at", "source_sha", "source_file_count", "source_bytes", "public_file_count", "producer_exit_code", "source_unchanged", "manual_allowlist_exact", "protected_figures_absent", "result")}, ensure_ascii=False))
    if data["result"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
