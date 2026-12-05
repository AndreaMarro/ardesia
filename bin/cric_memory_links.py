#!/usr/bin/env python3
"""Check CRIC memory destinations without turning availability into acceptance.

Default: local files, fragments and Git objects already present in the clone.
--remote adds bounded, cached HTTP GET checks. No implicit Git fetch is allowed.
The JSON receipt separates verified destinations, known errors and unavailable
checks. This is a practical Markdown link scanner, not a CommonMark renderer.
"""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import html
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urldefrag, urlsplit
from urllib.request import Request, urlopen


MAX_BODY = 2 * 1024 * 1024
BAD_STATUSES = frozenset({
    "INVALID_LINK", "LOCAL_MISSING", "LOCAL_READ_ERROR", "GIT_PATH_MISSING",
    "ANCHOR_MISSING", "HTTP_NOT_FOUND", "INPUT_ERROR",
})
VERIFIED_STATUSES = frozenset({"LOCAL_VERIFIED", "GIT_VERIFIED", "HTTP_VERIFIED"})
SKIPPED_SCHEMES = frozenset({"mailto", "tel", "data", "javascript", "app", "sandbox"})


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def without_fenced_code(content):
    result = []
    fence = None
    for line in content.splitlines(keepends=True):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = (token[0], len(token))
            elif token[0] == fence[0] and len(token) >= fence[1]:
                fence = None
            result.append("\n" if line.endswith("\n") else "")
        elif fence:
            result.append("\n" if line.endswith("\n") else "")
        else:
            result.append(line)
    return "".join(result)


class HTMLIdentifiers(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.identifiers = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if value and (key.lower() == "id" or (tag.lower() == "a" and key.lower() == "name")):
                self.identifiers.add(value)


def html_anchors(content):
    parser = HTMLIdentifiers()
    parser.feed(content)
    return parser.identifiers


def markdown_anchors(content):
    content = without_fenced_code(content)
    anchors = html_anchors(content)
    used = set()
    previous = ""
    for line in content.splitlines():
        match = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        heading = match.group(1) if match else None
        if heading is None and previous.strip() and re.fullmatch(r" {0,3}(?:=+|-+)\s*", line):
            heading = previous.strip()
        if heading is not None:
            heading = re.sub(r"!?\[([^]]*)\]\([^)]*\)", r"\1", heading)
            heading = re.sub(r"<[^>]*>", "", heading)
            heading = html.unescape(heading).lower()
            slug = re.sub(r"[^\w\- ]", "", heading, flags=re.UNICODE).replace(" ", "-")
            candidate, suffix = slug, 0
            while candidate in used:
                suffix += 1
                candidate = f"{slug}-{suffix}"
            used.add(candidate)
            anchors.add(candidate)
        previous = line
    return anchors


def fragment_result(body, path, fragment, *, content_type="", truncated=False):
    """Return (status, explanation). None means the complete target was checked."""
    if not fragment:
        return None, "destination exists; no fragment requested"
    fragment = unquote(fragment)
    if truncated:
        return "FRAGMENT_UNVERIFIED", "response exceeded the body or time limit"
    try:
        content = body.decode("utf-8-sig") if isinstance(body, bytes) else body
    except UnicodeError:
        return "FRAGMENT_UNVERIFIED", "fragment on a non-UTF-8 resource"
    line = re.fullmatch(r"L([1-9]\d*)(?:-L?([1-9]\d*))?", fragment)
    if line and "html" not in content_type:
        first, last = int(line.group(1)), int(line.group(2) or line.group(1))
        if first <= last <= len(content.splitlines()):
            return None, "requested source line range exists"
        return "ANCHOR_MISSING", "requested source line range is outside the file"
    extension = Path(urlsplit(path).path).suffix.lower()
    if "html" in content_type or extension in {".html", ".htm"}:
        anchors = html_anchors(content)
        # GitHub rendered Markdown namespaces heading IDs with user-content-.
        if fragment in anchors or f"user-content-{fragment}" in anchors:
            return None, "HTML fragment exists"
        return "ANCHOR_MISSING", "HTML fragment absent from the complete response"
    if extension in {".md", ".markdown"}:
        if fragment in markdown_anchors(content):
            return None, "Markdown heading or explicit HTML anchor exists"
        return "ANCHOR_MISSING", "Markdown fragment absent"
    return "FRAGMENT_UNVERIFIED", "fragment semantics not supported for this format"


def _destination(text, start):
    """Read an inline link destination, including balanced parentheses."""
    while start < len(text) and text[start].isspace():
        start += 1
    if start >= len(text):
        return None, start
    if text[start] == "<":
        end = text.find(">", start + 1)
        return (text[start + 1:end], end + 1) if end >= 0 else (None, start)
    result, depth, index = [], 0, start
    while index < len(text):
        character = text[index]
        if character == "\\" and index + 1 < len(text):
            result.append(text[index + 1])
            index += 2
            continue
        if character == "(":
            depth += 1
        elif character == ")":
            if not depth:
                break
            depth -= 1
        elif character.isspace() and depth == 0:
            break
        result.append(character)
        index += 1
    return "".join(result), index


def markdown_links(content):
    """Yield (destination, line). Scans links/images, references and HTML attrs.

    Fenced and inline code examples are intentionally not treated as links.
    Raw bare URLs are included because GitHub renders them as autolinks.
    """
    content = without_fenced_code(content)
    content = re.sub(r"(`+)(?!`)([\s\S]*?)(?<!`)\1(?!`)",
                     lambda match: "\n" * match.group(0).count("\n"), content)
    definitions = {}
    definition_lines = set()
    for number, line in enumerate(content.splitlines(), 1):
        match = re.match(r"^ {0,3}\[([^]]+)\]:\s*(.*)$", line)
        if match:
            target, _ = _destination(match.group(2), 0)
            if target is not None:
                definitions[" ".join(match.group(1).lower().split())] = target
                definition_lines.add(number)
    seen = set()
    for number, line in enumerate(content.splitlines(), 1):
        if number in definition_lines:
            # Unused reference definitions are not rendered navigable links.
            continue
        inline_spans = []
        candidates = []
        for match in re.finditer(r"!?\[[^]\n]*\]\(", line):
            target, end = _destination(line, match.end())
            if target is not None:
                candidates.append(target)
                inline_spans.append((match.start(), end + 1))
        remaining = list(line)
        for start, end in inline_spans:
            remaining[start:end] = " " * (end - start)
        visible = "".join(remaining)
        for match in re.finditer(r"!?\[([^]\n]+)\](?:\[([^]\n]*)\])?", visible):
            label = match.group(2) if match.group(2) else match.group(1)
            target = definitions.get(" ".join(label.lower().split()))
            if target is not None:
                candidates.append(target)
        for match in re.finditer(r"\b(?:href|src)\s*=\s*([\"'])(.*?)\1", visible,
                                 flags=re.IGNORECASE):
            candidates.append(html.unescape(match.group(2)))
        for match in re.finditer(r"<?https?://[^\s<>\"']+", visible):
            target = match.group(0).lstrip("<").rstrip(".,;!")
            while target.endswith(")") and target.count(")") > target.count("("):
                target = target[:-1]
            candidates.append(target)
        for target in candidates:
            target = html.unescape(target)
            key = (target, number)
            if key not in seen:
                seen.add(key)
                yield target, number


@dataclass(frozen=True)
class Link:
    target: str
    origin: str
    base: str = ""
    revision: str = ""
    local_source: bool = False


def read_links(root, markdown_paths=(), *, scan_markdown=True):
    links, errors, inputs, input_hashes = [], [], [], {}
    records = root / "docs/cric-memory/records"
    for path in sorted(records.glob("*.json")):
        relative = path.relative_to(root).as_posix()
        inputs.append(relative)
        try:
            raw = path.read_bytes()
            input_hashes[relative] = hashlib.sha256(raw).hexdigest()
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict) or not isinstance(data.get("nodes"), list):
                raise ValueError("record must contain a nodes array")
            for node in data["nodes"]:
                for index, source in enumerate(node.get("sources", [])):
                    origin = f"{relative}:{node.get('id', '?')}:sources[{index}]"
                    if not isinstance(source, dict) or ("path" in source) == ("url" in source):
                        raise ValueError(f"{origin}: expected exactly one path or url")
                    key = "path" if "path" in source else "url"
                    if not isinstance(source[key], str) or not source[key].strip():
                        raise ValueError(f"{origin}: empty or non-string destination")
                    if key == "url" and urlsplit(source[key]).scheme not in {"http", "https"}:
                        raise ValueError(f"{origin}: source.url must use HTTP or HTTPS")
                    if "revision" in source and (not isinstance(source["revision"], str) or not source["revision"].strip()):
                        raise ValueError(f"{origin}: revision must be a nonempty string")
                    links.append(Link(source[key], origin, revision=source.get("revision", ""),
                                      local_source=(key == "path")))
        except (ValueError, TypeError, AttributeError, OSError) as error:
            errors.append(f"{relative}: {error}")
    if scan_markdown:
        locations = [root / "docs/cric-memory"]
        locations.extend(root / path for path in markdown_paths)
        paths = set()
        for location in locations:
            try:
                location.resolve().relative_to(root)
            except ValueError:
                errors.append(f"Markdown input outside repository: {location}")
                continue
            if location.is_dir():
                paths.update(location.rglob("*.md"))
            elif location.is_file():
                paths.add(location)
            else:
                errors.append(f"Markdown input missing: {location}")
        for path in sorted(paths):
            relative = path.relative_to(root).as_posix()
            inputs.append(relative)
            try:
                raw = path.read_bytes()
                input_hashes[relative] = hashlib.sha256(raw).hexdigest()
                content = raw.decode("utf-8")
            except (OSError, UnicodeError) as error:
                errors.append(f"{relative}: {error}")
                continue
            for target, line in markdown_links(content):
                links.append(Link(target, f"{relative}:{line}", base=relative))
    if not inputs:
        errors.append("No record or Markdown inputs found in the selected scope")
    return links, errors, sorted(set(inputs)), input_hashes


class GitObjects:
    def __init__(self, root):
        self.root = root
        self.environment = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
        self.cache = {}
        self.refs = {}
        result = self.run("for-each-ref", "--format=%(refname) %(objectname)",
                          "refs/heads", "refs/remotes", "refs/tags")
        if result is not None:
            for line in result.decode("utf-8", "replace").splitlines():
                ref, _, sha = line.partition(" ")
                self.refs[ref] = sha
                for prefix in ("refs/heads/", "refs/tags/", "refs/remotes/origin/"):
                    if ref.startswith(prefix):
                        self.refs.setdefault(ref[len(prefix):], sha)
        head = self.run("rev-parse", "--verify", "HEAD^{commit}")
        self.head = head.decode().strip() if head else None
        if self.head:
            self.refs["HEAD"] = self.head

    def run(self, *args):
        key = tuple(args)
        if key not in self.cache:
            try:
                result = subprocess.run(["git", "-c", "core.quotePath=false", *args],
                                        cwd=self.root, env=self.environment, check=False,
                                        capture_output=True, timeout=5)
                self.cache[key] = result.stdout if result.returncode == 0 else None
            except (OSError, subprocess.TimeoutExpired):
                self.cache[key] = None
        return self.cache[key]

    def commit(self, revision):
        if revision in self.refs:
            revision = self.refs[revision]
        elif not re.fullmatch(r"[0-9a-fA-F]{7,40}", revision):
            return None
        result = self.run("rev-parse", "--verify", f"{revision}^{{commit}}")
        return result.decode().strip() if result else None

    def split_revision(self, rest):
        candidates = [ref for ref in self.refs if rest == ref or rest.startswith(ref + "/")]
        first = rest.partition("/")[0]
        if re.fullmatch(r"[0-9a-fA-F]{7,40}", first):
            candidates.append(first)
        for revision in sorted(set(candidates), key=lambda value: (-len(value), value)):
            commit = self.commit(revision)
            if commit:
                return revision, commit, rest[len(revision):].lstrip("/")
        return None

    def omitted_by_sparse_checkout(self, path):
        listed = self.run("ls-files", "-t", "-z", "--", path)
        entries = [entry for entry in (listed or b"").split(b"\0") if entry]
        return bool(entries) and all(entry.startswith(b"S ") for entry in entries)

    def target(self, commit, path, fragment):
        path = path.rstrip("/")
        if not path:
            return {"status": "GIT_VERIFIED", "detail": "commit exists locally", "commit": commit}
        if any(part == ".." for part in path.split("/")) or path.startswith("/") or "\0" in path:
            return {"status": "INVALID_LINK", "detail": "unsafe Git path"}
        spec = f"{commit}:{path}"
        # ls-tree proves whether a path exists even when its blob was not fetched.
        listed = self.run("ls-tree", "-z", commit, "--", path)
        if listed is None:
            return {"status": "GIT_UNAVAILABLE", "detail": "tree not present; no implicit fetch"}
        entries = []
        for entry in listed.split(b"\0"):
            if b"\t" in entry:
                meta, name = entry.split(b"\t", 1)
                if name.decode("utf-8", "replace") == path:
                    entries.append(meta.decode().split())
        if not entries:
            return {"status": "GIT_PATH_MISSING", "detail": "path absent in available commit tree", "commit": commit, "path": path}
        object_type = entries[0][1]
        result = {"status": "GIT_VERIFIED", "detail": f"{object_type} exists in commit tree", "commit": commit, "path": path}
        if fragment:
            if object_type != "blob":
                return dict(result, status="FRAGMENT_UNVERIFIED", detail="fragment on a Git tree")
            body = self.run("cat-file", "blob", spec)
            if body is None:
                return dict(result, status="GIT_UNAVAILABLE", detail="blob needed for fragment is not present; no implicit fetch")
            status, detail = fragment_result(body, path, fragment)
            result.update(status=status or "GIT_VERIFIED", detail=detail)
        return result


class HTTPChecks:
    def __init__(self, *, timeout=6.0, max_requests=40, max_seconds=60.0,
                 cache_path=None, cache_ttl=3600.0, opener=None):
        self.timeout, self.max_requests, self.max_seconds = timeout, max_requests, max_seconds
        self.cache_path, self.cache_ttl = cache_path, cache_ttl
        self.opener = opener or urlopen
        self.started = time.monotonic()
        self.requests = self.cache_hits = 0
        self.cache = {}
        if cache_path and cache_path.exists():
            try:
                saved = json.loads(cache_path.read_text(encoding="utf-8"))
                if saved.get("schema_version") == 1:
                    self.cache = saved.get("responses", {})
            except (OSError, ValueError, AttributeError):
                self.cache = {}

    def _fresh(self, entry):
        try:
            moment = datetime.fromisoformat(entry["observed_at"])
            age = (datetime.now(timezone.utc) - moment).total_seconds()
            return 0 <= age < self.cache_ttl
        except (KeyError, TypeError, ValueError):
            return False

    def fetch(self, url):
        url, _ = urldefrag(url)
        cached = self.cache.get(url)
        if isinstance(cached, dict) and self._fresh(cached):
            self.cache_hits += 1
            return dict(cached, cached=True)
        remaining = self.max_seconds - (time.monotonic() - self.started)
        if self.requests >= self.max_requests or remaining <= 0:
            return {"status": "HTTP_NOT_CHECKED", "detail": "HTTP request or time budget exhausted", "observed_at": now()}
        self.requests += 1
        entry = {"observed_at": now(), "url": url, "cached": False}
        request = Request(url, headers={"User-Agent": "CRIC-memory-link-checker/1.0", "Accept": "text/html,text/plain,application/json,*/*;q=0.1"})
        try:
            with self.opener(request, timeout=min(self.timeout, remaining)) as response:
                final = response.geturl()
                code = response.status
                content_type = response.headers.get("Content-Type", "")
                body = bytearray()
                truncated = False
                while len(body) <= MAX_BODY:
                    if time.monotonic() - self.started >= self.max_seconds:
                        truncated = True
                        break
                    read = getattr(response, "read1", response.read)
                    chunk = read(min(65536, MAX_BODY + 1 - len(body)))
                    if not chunk:
                        break
                    body.extend(chunk)
                if len(body) > MAX_BODY:
                    truncated = True
                text = bytes(body[:MAX_BODY]).decode("utf-8", "replace")
                status = "HTTP_VERIFIED" if 200 <= code < 300 else "HTTP_UNAVAILABLE"
                if urlsplit(final).hostname == "github.com" and urlsplit(final).path.startswith(("/login", "/session", "/sessions")):
                    status = "HTTP_UNAVAILABLE"
                entry.update(status=status, http_status=code, final_url=final,
                             content_type=content_type, body=text, truncated=truncated,
                             body_sha256=hashlib.sha256(bytes(body[:MAX_BODY])).hexdigest(),
                             detail="HTTP GET response observed; no claim about content correctness")
        except HTTPError as error:
            # GitHub also returns 404 for inaccessible private material. Retain the
            # HTTP fact; do not infer deletion or public availability elsewhere.
            entry.update(status="HTTP_NOT_FOUND" if error.code in {404, 410} else "HTTP_UNAVAILABLE",
                         http_status=error.code, detail=f"HTTP {error.code}; no content verified")
        except (URLError, OSError, TimeoutError, ValueError) as error:
            entry.update(status="HTTP_UNAVAILABLE", detail=f"{type(error).__name__}: {error}")
        self.cache[url] = entry
        return entry

    def check(self, url):
        entry = self.fetch(url)
        result = {key: value for key, value in entry.items() if key != "body"}
        fragment = urlsplit(url).fragment
        if entry["status"] == "HTTP_VERIFIED" and fragment:
            status, detail = fragment_result(entry.get("body", ""), url, fragment,
                                            content_type=entry.get("content_type", ""),
                                            truncated=entry.get("truncated", False))
            if status == "ANCHOR_MISSING" and "html" in entry.get("content_type", ""):
                # A remote site may create IDs after JavaScript runs. Absence in
                # the fetched HTML alone cannot prove its fragment is broken.
                status = "FRAGMENT_UNVERIFIED"
                detail = "fragment absent in fetched HTML; no browser rendering performed"
            result.update(status=status or "HTTP_VERIFIED", detail=detail)
        return result

    def save(self):
        if self.cache_path:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            self.cache_path.write_text(json_text({"schema_version": 1, "responses": self.cache}), encoding="utf-8")


class Checker:
    def __init__(self, root, *, repository="AndreaMarro/ardesia", remote=None):
        self.root = Path(root).resolve()
        self.repository = repository.lower()
        self.git = GitObjects(self.root)
        self.remote = remote

    def normalize(self, link):
        if not isinstance(link.target, str) or re.search(r"[\x00-\x1f]", link.target):
            raise ValueError("invalid destination")
        parsed = urlsplit(link.target)
        if parsed.scheme:
            if parsed.scheme.lower() in SKIPPED_SCHEMES:
                return "skip", link.target, parsed.fragment
            if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
                raise ValueError("expected HTTP/HTTPS URL without credentials")
            if re.search(r"[\s<>]", link.target):
                raise ValueError("URL contains unescaped whitespace or angle brackets")
            return "http", link.target, parsed.fragment
        if parsed.netloc:
            return self.normalize(Link("https:" + link.target, link.origin, revision=link.revision))
        raw_path = unquote(parsed.path)
        if "\\" in raw_path:
            raise ValueError("backslashes in repository path")
        if link.local_source and (raw_path.startswith("/") or ".." in Path(raw_path).parts):
            raise ValueError("record source.path must be relative to repository without traversal")
        base = self.root / link.base if link.base else self.root
        if raw_path:
            target = (self.root / raw_path.lstrip("/")) if raw_path.startswith("/") else ((base.parent if link.base else self.root) / raw_path)
        elif link.base:
            target = base
        else:
            raise ValueError("empty local source path")
        target = target.resolve()
        try:
            relative = target.relative_to(self.root).as_posix()
        except ValueError as error:
            raise ValueError("link escapes repository") from error
        return "local", relative, parsed.fragment

    def key(self, link):
        kind, target, fragment = self.normalize(link)
        # A URL already identifies the fetched destination. A source's optional
        # revision annotation is retained as provenance, not a second HTTP URL.
        return kind, target, fragment, link.revision if kind == "local" else ""

    def github(self, url):
        parsed = urlsplit(url)
        if parsed.hostname != "github.com":
            return None
        pieces = unquote(parsed.path).strip("/").split("/", 3)
        if len(pieces) < 3 or "/".join(pieces[:2]).lower() != self.repository:
            return None
        action, rest = pieces[2], pieces[3] if len(pieces) > 3 else ""
        if action == "commit":
            commit = self.git.commit(rest)
            if commit and not parsed.fragment:
                return self.git.target(commit, "", "")
        elif action in {"blob", "tree"}:
            resolved = self.git.split_revision(rest)
            if resolved:
                revision, commit, path = resolved
                if action == "blob" and not path:
                    return {"status": "INVALID_LINK", "detail": "GitHub blob URL has no file path"}
                return dict(self.git.target(commit, path, parsed.fragment), revision=revision)
        return None

    def check(self, link):
        try:
            kind, target, fragment = self.normalize(link)
        except ValueError as error:
            return {"status": "INVALID_LINK", "detail": str(error)}
        if kind == "skip":
            return {"status": "NOT_CHECKED", "detail": "non-document navigation scheme"}
        if kind == "http":
            result = self.github(target)
            if result and result["status"] != "GIT_UNAVAILABLE":
                return result
            if self.remote:
                return self.remote.check(target)
            return result or {"status": "REMOTE_NOT_CHECKED", "detail": "no local Git proof; HTTP requires --remote"}
        if link.revision:
            commit = self.git.commit(link.revision)
            if not commit:
                return {"status": "GIT_UNAVAILABLE", "detail": "source revision unavailable locally; no implicit fetch"}
            return self.git.target(commit, target, fragment)
        local = self.root / target
        if not local.exists():
            # Sparse checkouts can omit a tracked source while its Git tree is present.
            if self.git.head and self.git.omitted_by_sparse_checkout(target):
                result = self.git.target(self.git.head, target, fragment)
                if result["status"] != "GIT_PATH_MISSING":
                    return dict(result, sparse_checkout=True)
            return {"status": "LOCAL_MISSING", "detail": "local destination absent", "path": target}
        result = {"status": "LOCAL_VERIFIED", "detail": "destination exists in working tree", "path": target}
        if fragment:
            if not local.is_file():
                return dict(result, status="FRAGMENT_UNVERIFIED", detail="fragment on a directory")
            try:
                body = local.read_bytes()
            except OSError as error:
                return dict(result, status="LOCAL_READ_ERROR", detail=str(error))
            status, detail = fragment_result(body, target, fragment)
            result.update(status=status or "LOCAL_VERIFIED", detail=detail)
        return result


def audit(root, *, markdown_paths=(), scan_markdown=True, repository="AndreaMarro/ardesia", remote=None):
    root = Path(root).resolve()
    checker = Checker(root, repository=repository, remote=remote)
    links, errors, inputs, input_hashes = read_links(root, markdown_paths, scan_markdown=scan_markdown)
    groups = {}
    for link in links:
        try:
            key = checker.key(link)
        except ValueError:
            key = ("invalid", link.target, link.revision)
        group = groups.setdefault(key, {"link": link, "origins": set(), "revisions": set(), "references": 0})
        group["origins"].add(link.origin)
        if link.revision:
            group["revisions"].add(link.revision)
        group["references"] += 1
    results = []
    for key in sorted(groups):
        group = groups[key]
        link = group["link"]
        results.append({"target": link.target, "revision": link.revision or None,
                        "source_revisions": sorted(group["revisions"]),
                        "origins": sorted(group["origins"]), "reference_count": group["references"],
                        **checker.check(link)})
    input_changes = []
    for path, digest in sorted(input_hashes.items()):
        try:
            after = hashlib.sha256((root / path).read_bytes()).hexdigest()
        except OSError:
            after = None
        if after != digest:
            input_changes.append({"path": path, "before_sha256": digest, "after_sha256": after})
    counts = dict(sorted(Counter(result["status"] for result in results).items()))
    broken = sum(counts.get(status, 0) for status in BAD_STATUSES) + len(errors) + len(input_changes)
    verified = sum(counts.get(status, 0) for status in VERIFIED_STATUSES)
    receipt = {"schema_version": 1, "observed_at": now(), "repository": repository,
               "git_head": checker.git.head,
               "scope": {"inputs": inputs, "input_hashes": input_hashes,
                         "stable_inputs": not input_changes, "remote_enabled": remote is not None,
                         "git_network_fetch": False,
                         "limits": ["Destination and fragment validation, not scientific truth or human acceptance.",
                                    "Practical Markdown scanner; no full CommonMark rendering or browser execution.",
                                    "HTTP unavailability is kept separate from known missing destinations."]},
               "summary": {"references": len(links), "unique_destinations": len(results),
                           "verified": verified, "known_errors": broken,
                           "unverified": len(results) - verified - sum(counts.get(status, 0) for status in BAD_STATUSES),
                           "statuses": counts, "http_requests": remote.requests if remote else 0,
                           "http_cache_hits": remote.cache_hits if remote else 0},
               "input_errors": errors, "input_changes": input_changes, "links": results}
    if remote:
        receipt["scope"]["http_limits"] = {"timeout_seconds": remote.timeout,
                                           "max_requests": remote.max_requests,
                                           "max_seconds": remote.max_seconds,
                                           "max_body_bytes": MAX_BODY,
                                           "cache_ttl_seconds": remote.cache_ttl}
        remote.save()
    return receipt


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--repository", default="AndreaMarro/ardesia")
    parser.add_argument("--markdown", action="append", default=[], metavar="PATH",
                        help="extra Markdown file/directory, in addition to docs/cric-memory")
    parser.add_argument("--no-markdown", action="store_true", help="check graph record sources only")
    parser.add_argument("--remote", action="store_true", help="allow bounded HTTP GET requests")
    parser.add_argument("--timeout", type=float, default=6.0)
    parser.add_argument("--max-requests", type=int, default=40)
    parser.add_argument("--max-seconds", type=float, default=60.0)
    parser.add_argument("--cache", type=Path, help="optional HTTP cache; preserve observation times")
    parser.add_argument("--cache-ttl", type=float, default=3600.0)
    parser.add_argument("--output", type=Path, help="write complete JSON receipt")
    parser.add_argument("--json", action="store_true", help="print complete JSON receipt")
    parser.add_argument("--strict-unverified", action="store_true", help="also fail if a destination could not be verified")
    args = parser.parse_args(argv)
    if (args.timeout <= 0 or args.max_requests < 0 or args.max_seconds <= 0 or args.cache_ttl <= 0):
        parser.error("timeouts and cache TTL must be positive; max-requests must be nonnegative")
    remote = HTTPChecks(timeout=args.timeout, max_requests=args.max_requests,
                        max_seconds=args.max_seconds, cache_path=args.cache,
                        cache_ttl=args.cache_ttl) if args.remote else None
    receipt = audit(args.root, markdown_paths=args.markdown, scan_markdown=not args.no_markdown,
                    repository=args.repository, remote=remote)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json_text(receipt), encoding="utf-8")
    if args.json:
        print(json_text(receipt), end="")
    else:
        summary = receipt["summary"]
        print(f"CRIC links: {summary['unique_destinations']} destinations, "
              f"{summary['verified']} verified, {summary['known_errors']} known errors, "
              f"{summary['unverified']} unverified; {summary['http_requests']} HTTP requests.")
        for item in receipt["links"]:
            if item["status"] in BAD_STATUSES:
                print(f"{item['status']}: {item['target']} — {item['detail']}")
        for error in receipt["input_errors"]:
            print(f"INPUT_ERROR: {error}")
        for change in receipt["input_changes"]:
            print(f"INPUT_CHANGED: {change['path']} — rerun against stable inputs")
        if args.output:
            print(f"Receipt: {args.output}")
    return int(bool(receipt["summary"]["known_errors"] or
                    (args.strict_unverified and receipt["summary"]["unverified"])))


if __name__ == "__main__":
    sys.exit(main())
