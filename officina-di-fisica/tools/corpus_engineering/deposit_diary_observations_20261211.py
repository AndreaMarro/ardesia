"""Deposit fixed producer artifacts as data on one explicitly authorized branch.

Downloaded scripts are preserved as base64 data and never executed. The only
executable code is this reviewed checkout. A concurrent branch change aborts the
ordinary push; this command has no force, merge, deploy or publication operation.
"""
from __future__ import annotations

import base64
from datetime import datetime, timezone
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import urllib.error
import urllib.parse
import urllib.request
import zipfile

APP = Path(__file__).resolve().parents[2]
REPO = APP.parent
OWNER_REPO = "AndreaMarro/ardesia"
BRANCH = "fix/diary-evidence-20261211"
ACTIVATION = "officina-di-fisica/docs/evidence/diary-presentation-20261211/deposit-activation.json"
DESTINATION = "editorial/reviews/current/2b0a5b1a2693d60846174d8c99eb2f65fa01a7be5aa3ac9bc49248ce4a491462/observations"
RUNTIME = "2b0a5b1a2693d60846174d8c99eb2f65fa01a7be5aa3ac9bc49248ce4a491462"
FORBIDDEN_KEYS = re.compile(r"^(cookie|cookies|authorization|access_token|refresh_token|password|secret|ticket|session|sessionid|session_id|storageState|storage_state|csrf)$", re.I)
FORBIDDEN_VALUES = (b"sk-proj-", b"github_pat_", b"ghp_", b"session=", b"Bearer ")
ALLOWED_SUFFIXES = {".json", ".jsonl", ".log", ".mjs", ".png", ".svg"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def run_git(*args, env=None):
    return subprocess.check_output(["git", *args], cwd=REPO, env=env, text=True).strip()


def safe_name(name):
    path = PurePosixPath(name)
    if path.is_absolute() or any(p in ("", ".", "..") for p in path.parts) or str(path) != name or "\\" in name:
        raise ValueError("Invalid artifact member path")
    if path.suffix not in ALLOWED_SUFFIXES:
        raise ValueError("Unapproved artifact data type: " + path.suffix)
    if re.search(r"(^|[/_.-])(cookie|cookies|storageState|storage_state|credentials|session|sqlite|database|\.env)([/_.-]|$)", name, re.I):
        raise ValueError("Identity/session/database file is not evidence")
    return path


def check_json(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if FORBIDDEN_KEYS.fullmatch(key):
                raise ValueError("Private session or credential field in artifact")
            if key.lower() in {"email", "userid", "user_id", "user", "account"}:
                raise ValueError("Account identity is unnecessary for this evidence deposit")
            check_json(item)
    elif isinstance(value, list):
        for item in value:
            check_json(item)


def inspect_member(name, raw):
    path = safe_name(name)
    if len(raw) > 16 * 1024 * 1024:
        raise ValueError("Producer member exceeds the explicit size bound")
    if path.suffix == ".png":
        if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("Invalid PNG evidence")
        return
    raw.decode("utf-8")
    # Protocol source contains names of temporary sessions, never their values.
    # It is checked against the producer manifest and stored as inert base64.
    if path.suffix == ".mjs":
        return
    if any(token in raw for token in FORBIDDEN_VALUES):
        raise ValueError("Credential-like value in observation data")
    if re.search(rb"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", raw, re.I):
        raise ValueError("Email identity is unnecessary for this evidence deposit")
    if path.suffix == ".json":
        check_json(json.loads(raw))
    elif path.suffix == ".jsonl":
        for line in raw.splitlines():
            if line:
                check_json(json.loads(line))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def github_json(path, token):
    if not path.startswith("/repos/" + OWNER_REPO + "/"):
        raise ValueError("Unexpected GitHub API resource")
    req = urllib.request.Request("https://api.github.com" + path,
        headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.load(response)


def download(spec, token):
    prefix = "/repos/" + OWNER_REPO + "/actions/artifacts/" + str(spec["artifactId"])
    metadata = github_json(prefix, token)
    if (metadata.get("expired") or metadata["workflow_run"]["id"] != spec["runId"]
            or metadata["workflow_run"]["head_sha"] != spec["producerCommit"]
            or metadata["size_in_bytes"] != spec["archiveBytes"]):
        raise ValueError("Artifact metadata differs from the explicit activation")
    req = urllib.request.Request("https://api.github.com" + prefix + "/zip",
        headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json"})
    try:
        urllib.request.build_opener(NoRedirect).open(req, timeout=60)
        raise ValueError("Artifact endpoint did not return its documented redirect")
    except urllib.error.HTTPError as error:
        if error.code not in (301, 302, 303, 307, 308):
            raise ValueError("Artifact download failed with HTTP " + str(error.code)) from None
        location = error.headers["Location"]
    if urllib.parse.urlparse(location).scheme != "https":
        raise ValueError("Artifact redirect must use HTTPS")
    # A fresh unauthenticated request prevents forwarding the GitHub token.
    with urllib.request.urlopen(location, timeout=60) as response:
        raw = response.read(spec["archiveBytes"] + 1)
    if len(raw) != spec["archiveBytes"] or sha(raw) != spec["archiveSha256"]:
        raise ValueError("Artifact archive differs from the independently downloaded bytes")
    files = {}
    with zipfile.ZipFile(BytesIO(raw)) as archive:
        if sum(x.file_size for x in archive.infolist()) > 256 * 1024 * 1024:
            raise ValueError("Uncompressed producer artifact exceeds its bound")
        for member in archive.infolist():
            if member.is_dir():
                continue
            safe_name(member.filename)
            mode = (member.external_attr >> 16) & 0xFFFF
            if stat.S_ISLNK(mode) or member.filename in files:
                raise ValueError("Duplicate or linked artifact member")
            value = archive.read(member)
            inspect_member(member.filename, value)
            files[member.filename] = value
    return files


def validate_collection(spec, files):
    if sha(files["collection.json"]) != spec["collectionSha256"]:
        raise ValueError("Collection receipt changed")
    collection = json.loads(files["collection.json"])
    if (collection["status"] != "COLLECTED" or collection["checkoutCommit"] != spec["producerCommit"]
            or collection["runtimeSha256"] != RUNTIME or collection["scientificApproval"] is not False
            or collection["humanApproval"] != "NOT_RUN" or collection["publicationAction"] != "NONE"):
        raise ValueError("Collection is not a completed scoped observation")
    before = json.loads(files["runtime-before.json"])
    if before != json.loads(files["runtime-after.json"]) or before["sha256"] != RUNTIME:
        raise ValueError("Collection runtime changed")
    expected = {"collection.json", "request.json", "runtime-before.json", "runtime-after.json"}
    if spec["kind"] == "protocols":
        expected |= {"historical-base-runtime.json", "release-physics.json"}
        if len(collection["protocols"]) != 9 or sum(x["caseCount"] for x in collection["protocols"]) != 632:
            raise ValueError("Incomplete nine-protocol matrix")
        for protocol in collection["protocols"]:
            if protocol["exitCode"] != 0:
                raise ValueError("Failed producer")
            for name, pin in protocol["files"].items():
                relative = protocol["id"] + "/" + name
                if sha(files[relative]) != pin:
                    raise ValueError("Producer data hash mismatch")
                expected.add(relative)
    elif spec["kind"] == "layout":
        if {x["id"] for x in collection["groups"]} != {"grouped", "normal"}:
            raise ValueError("Incomplete additional visibility matrices")
        for group in collection["groups"]:
            manifest_name = group["id"] + "/collection-manifest.json"
            if sha(files[manifest_name]) != group["manifestSha256"]:
                raise ValueError("Visibility manifest mismatch")
            expected.add(manifest_name)
            manifest = json.loads(files[manifest_name])
            if manifest["runtimeProfileSha256"] != RUNTIME or any(x["exitCode"] != 0 for x in manifest["protocols"]):
                raise ValueError("Visibility producer did not complete on the fixed runtime")
            for name, pin in manifest["files"].items():
                relative = group["id"] + "/" + name
                if sha(files[relative]) != pin:
                    raise ValueError("Visibility data hash mismatch")
                expected.add(relative)
    else:
        raise ValueError("Unapproved producer kind")
    if set(files) != expected:
        raise ValueError("Artifact includes unlisted or missing producer files")


def main():
    token = os.environ["GH_TOKEN"]
    current = run_git("rev-parse", "HEAD")
    request = json.loads((REPO / ACTIVATION).read_bytes())
    if (os.environ.get("GITHUB_REPOSITORY") != OWNER_REPO
            or os.environ.get("GITHUB_REF") != "refs/heads/" + BRANCH
            or os.environ.get("GITHUB_SHA") != current
            or os.environ.get("ACTIVATION_PARENT") != request["preparedParent"]
            or run_git("rev-parse", "HEAD^") != request["preparedParent"]
            or run_git("diff", "--name-only", "HEAD^", "HEAD") != ACTIVATION):
        raise ValueError("Deposit must be explicitly activated on the exact prepared head")
    if request["runtimeSha256"] != RUNTIME or request["destination"] != DESTINATION:
        raise ValueError("Unapproved destination or runtime")
    for path, pin in request["approvedCodeSha256"].items():
        if path not in {".github/workflows/cric-diary-deposit-observations-20261211.yml", "officina-di-fisica/tools/corpus_engineering/deposit_diary_observations_20261211.py"} or sha((REPO / path).read_bytes()) != pin:
            raise ValueError("Deposit code differs from explicit activation")
    if (len(request["approvedCodeSha256"]) != 2 or len(request["artifacts"]) != 2
            or {x["kind"] for x in request["artifacts"]} != {"protocols", "layout"}):
        raise ValueError("Incomplete explicit activation")
    env = dict(os.environ)
    git_auth = base64.b64encode(("x-access-token:" + token).encode()).decode()
    env.update({"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.https://github.com/.extraheader",
                "GIT_CONFIG_VALUE_0": "AUTHORIZATION: basic " + git_auth})
    remote = run_git("ls-remote", "origin", "refs/heads/" + BRANCH, env=env).split()[0]
    if remote != current:
        raise ValueError("Concurrent branch writer: stop before deposition")
    target = APP / DESTINATION
    if target.exists():
        raise ValueError("Observed bytes already have a durable location")
    all_files = []
    for spec in request["artifacts"]:
        if spec["kind"] not in {"protocols", "layout"}:
            raise ValueError("Unapproved artifact kind")
        files = download(spec, token)
        validate_collection(spec, files)
        folder = target / spec["kind"]
        for name, raw in sorted(files.items()):
            stored = name + ".b64" if name.endswith(".mjs") else name
            payload = base64.b64encode(raw) + b"\n" if name.endswith(".mjs") else raw
            path = folder / stored
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
            all_files.append({"path": spec["kind"] + "/" + stored, "sourceName": name,
                              "encoding": "base64" if name.endswith(".mjs") else "raw",
                              "rawSha256": sha(raw), "storedSha256": sha(payload), "bytes": len(payload)})
    receipt = {"observedAt": datetime.now(timezone.utc).isoformat(), "activationCommit": current,
               "runtimeSha256": RUNTIME, "files": all_files, "storedBytes": sum(x["bytes"] for x in all_files),
               "artifacts": request["artifacts"], "accountIdentityFields": 0,
               "cookiesSessionsCredentialsDatabases": "EXCLUDED_AND_REJECTED", "downloadedCodeExecuted": False,
               "scientificApproval": False, "humanApproval": "NOT_RUN", "publicationAction": "NONE",
               "limits": "Synthetic disposable observations; public repository adds roughly60–100MB to this branch. Contains educational examples and collector source as verification evidence in a public repository; no complete manual, Notebook archive or real learner identity. No acceptance renewed by deposition."}
    (target / "deposit.json").write_text(canonical(receipt))
    # The repository ignores *.log; every already inspected manifest member
    # must be represented exactly in the index, including those genuine logs.
    run_git("add", "--force", "--", "officina-di-fisica/" + DESTINATION)
    expected_paths = {"officina-di-fisica/" + DESTINATION + "/" + row["path"] for row in all_files}
    expected_paths.add("officina-di-fisica/" + DESTINATION + "/deposit.json")
    staged = run_git("ls-files", "--stage", "--", "officina-di-fisica/" + DESTINATION).splitlines()
    observed_index = {}
    for entry in staged:
        metadata, name = entry.split("\t", 1)
        mode, oid, stage = metadata.split()
        if mode != "100644" or stage != "0" or name in observed_index:
            raise ValueError("Unexpected mode, conflict or duplicate in evidence index")
        raw = (REPO / name).read_bytes()
        expected_oid = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if oid != expected_oid:
            raise ValueError("Index differs from inspected evidence bytes: " + name)
        observed_index[name] = oid
    if set(observed_index) != expected_paths:
        raise ValueError("The complete evidence manifest is not represented in Git")
    run_git("diff", "--cached", "--check")
    if any(not p.startswith("officina-di-fisica/" + DESTINATION + "/") for p in run_git("diff", "--cached", "--name-only").splitlines()):
        raise ValueError("Unexpected path in evidence-only commit")
    if run_git("ls-remote", "origin", "refs/heads/" + BRANCH, env=env).split()[0] != current:
        raise ValueError("Concurrent branch writer: stop before ordinary push")
    run_git("-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
            "commit", "-m", "docs(cric): deposit exact current producer evidence as data\n\nExplicit Astra/state_and_ci activation; no scientific acceptance, merge or deployment.")
    commit = run_git("rev-parse", "HEAD")
    if run_git("rev-parse", "HEAD^") != current:
        raise ValueError("Evidence commit has an unexpected parent")
    run_git("push", "origin", "HEAD:refs/heads/" + BRANCH, env=env)
    print(canonical({"status": "DEPOSITED", "parent": current, "commit": commit,
                     "files": len(all_files), "storedBytes": receipt["storedBytes"]}), end="")


if __name__ == "__main__":
    main()
