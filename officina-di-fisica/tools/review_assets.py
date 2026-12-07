"""Package the authorized review candidate beside the unchanged study routes.

Only this branch's reviewed static artifacts are mounted. No account data,
receipts, executable Python source or production credentials are copied.
The Vercel preview retains the project's deployment protection.
"""
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
MOUNTS = {
    "daiana": ROOT / "preview/daiana",
    "revisione": ROOT / "preview/revisione",
    "materiali-revisione": ROOT / "preview/materiali",
    "corpus-revisione": ROOT / "preview/corpus",
}
EXTENSIONS = {".html", ".css", ".js", ".json", ".pdf", ".svg", ".png", ".jpg"}
SOURCE_ONLY = {"lesson-source.json", "c2-riprova-originale-20261206.html"}
REVIEW_PAGE_MOUNTS = {"revisione", "materiali-revisione", "corpus-revisione"}
REVIEW_BOOTSTRAP = "/daiana/pagina.js"
REVIEW_SCRIPT = b'<script type="module" src="/daiana/pagina.js"></script>'


def is_review_page(path):
    """Only native readers and the three explicit review collections opt in."""
    parts = urlsplit(path)
    if parts.scheme or parts.netloc:
        return False
    path = "/" + unquote(parts.path).lstrip("/")
    if any(part in {".", ".."} for part in path.split("/")):
        return False
    if path in {"/", "/index.html", "/multidiscipline/index.html"}:
        return True
    mount, _, name = path.lstrip("/").partition("/")
    return mount in REVIEW_PAGE_MOUNTS and (not name or name.endswith(".html"))


def augment_review_html(body: bytes) -> bytes:
    """Add one external, inert-until-opted-in module without reserializing HTML.

    Latin-1 is used only as a byte-preserving parser view. The original encoding
    and every source byte remain intact; comments cannot impersonate a script.
    """
    class Document(HTMLParser):
        def __init__(self):
            super().__init__()
            self.document = False
            self.installed = False
            self.end_body = None
            self.end_html = None
            # HTMLParser counts LF, not every Unicode/Latin-1 line separator.
            self.lines = body.split(b"\n")

        def handle_starttag(self, tag, attrs):
            self.document |= tag in {"html", "body"}
            if tag == "script" and dict(attrs).get("src") == REVIEW_BOOTSTRAP:
                self.installed = True

        def handle_endtag(self, tag):
            if tag in {"body", "html"}:
                line, column = self.getpos()
                position = sum(len(value) + 1 for value in self.lines[:line - 1]) + column
                if tag == "body":
                    self.end_body = position
                else:
                    self.end_html = position

    document = Document()
    document.feed(body.decode("latin-1"))
    document.close()
    if not document.document or document.installed:
        return body
    position = document.end_body if document.end_body is not None else document.end_html
    if position is None:
        position = len(body)
    return body[:position] + b"\n" + REVIEW_SCRIPT + b"\n" + body[position:]


def review_transformation(source, served):
    return {
        "source_sha256": hashlib.sha256(source).hexdigest(), "source_bytes": len(source),
        "served_sha256": hashlib.sha256(served).hexdigest(), "served_bytes": len(served),
        "sha256": hashlib.sha256(served).hexdigest(), "bytes": len(served),
        "transformation": {"kind": "external-review-bootstrap/1", "script": REVIEW_BOOTSTRAP,
                           "source_unchanged": True},
    }


def augment_material_manifest(body, transformations):
    """Describe served copies while retaining the historical source records."""
    manifest = json.loads(body)
    for relative, provenance in transformations.items():
        manifest.setdefault("files", {}).setdefault(relative, {}).update(provenance)
    for entry in manifest.get("entries", []):
        if entry.get("path") in transformations:
            entry.update(transformations[entry["path"]])
    return (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()


def preview_material_manifest(body):
    """Generate local-preview provenance without writing source artifacts."""
    transformations = {}
    for relative, source in review_files():
        if relative.startswith("materiali-revisione/") and is_review_page(relative):
            original = source.read_bytes()
            served = augment_review_html(original)
            if served != original:
                transformations[relative.split("/", 1)[1]] = review_transformation(original, served)
    return augment_material_manifest(body, transformations)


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
    transformations = {}
    for relative, source in review_files():
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if is_review_page(relative):
            original = source.read_bytes()
            served = augment_review_html(original)
            target.write_bytes(served)
            if served != original and relative.startswith("materiali-revisione/"):
                transformations[relative.split("/", 1)[1]] = review_transformation(original, served)
        else:
            shutil.copyfile(source, target)
        copied.append(relative)
    # These are generated by pubblica_statici before this function runs. The
    # signed native sources and their composition checks remain untouched.
    for relative in ("index.html", "multidiscipline/index.html"):
        target = destination / relative
        if target.is_file():
            target.write_bytes(augment_review_html(target.read_bytes()))
    materials_manifest = destination / "materiali-revisione/manifest.json"
    if materials_manifest.is_file():
        materials_manifest.write_bytes(augment_material_manifest(materials_manifest.read_bytes(), transformations))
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
