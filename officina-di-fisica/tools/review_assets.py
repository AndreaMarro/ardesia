"""Package the authorized review candidate beside the unchanged study routes.

Only this branch's reviewed static artifacts are mounted. No account data,
receipts, executable Python source or production credentials are copied.
The Vercel preview retains the project's deployment protection.
"""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
MOUNTS = {
    "daiana": ROOT / "preview/daiana",
    "revisione": ROOT / "preview/revisione",
    "materiali-revisione": ROOT / "preview/materiali",
    "corpus-revisione": ROOT / "preview/corpus",
}
EXTENSIONS = {".html", ".css", ".js", ".json", ".pdf", ".svg", ".png", ".jpg"}
SOURCE_ONLY = {"lesson-source.json", "c2-riprova-originale-20261206.html"}


def review_files():
    for mount, directory in MOUNTS.items():
        if not directory.is_dir():
            continue
        for path in sorted(directory.rglob("*")):
            if (not path.is_file() or path.is_symlink() or path.suffix not in EXTENSIONS
                    or path.name in SOURCE_ONLY or directory.resolve() not in path.resolve().parents):
                continue
            yield mount + "/" + path.relative_to(directory).as_posix(), path


def review_asset(path):
    path = path.lstrip("/")
    if path.rstrip("/") in MOUNTS:
        path = path.rstrip("/") + "/index.html"
    return dict(review_files()).get(path)


def publish_review_assets(destination):
    copied = []
    for relative, source in review_files():
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        copied.append(relative)
    manifest_path = destination / "daiana/manifest.json"
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text())
        commit = build_commit()
        manifest.update(codeCommit=commit, builtAt=datetime.now(timezone.utc).isoformat())
        manifest["backend"] = {**manifest.get("backend", {}), "commit": commit}
        if os.environ.get("VERCEL_URL"):
            manifest["deploymentUrl"] = "https://" + os.environ["VERCEL_URL"] + "/daiana/"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        # The API and static manifest consume one build receipt. An old project
        # environment variable must never label a new review deployment.
        (ROOT / "review-build.json").write_text(json.dumps({
            "codeCommit": commit, "builtAt": manifest["builtAt"],
            "version": manifest.get("version")
        }, indent=2) + "\n")
    return copied


def build_commit():
    value = os.environ.get("VERCEL_GIT_COMMIT_SHA", "")
    if re.fullmatch(r"[0-9a-f]{40}", value):
        return value
    # Source-file deployments have no .git directory. Their uploader supplies
    # this generated receipt from the committed, verified working tree.
    source = ROOT / "review-source.json"
    if source.is_file():
        value = json.loads(source.read_text()).get("codeCommit", "")
        if re.fullmatch(r"[0-9a-f]{40}", value):
            return value
        raise ValueError("Invalid review source commit")
    if os.environ.get("VERCEL") == "1":
        raise ValueError("Review deployment has no exact source commit")
    try:
        if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip():
            return None
        value = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return None
    return value if re.fullmatch(r"[0-9a-f]{40}", value) else None
