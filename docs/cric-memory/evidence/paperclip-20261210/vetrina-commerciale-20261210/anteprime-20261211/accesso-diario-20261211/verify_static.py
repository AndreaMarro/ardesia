#!/usr/bin/env python3
"""Validate the two explicit synthetic-diary links and the unchanged public perimeter."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse, urljoin, unquote
from collections import Counter
from datetime import datetime
from zoneinfo import ZoneInfo
import argparse
import ast
import hashlib
import json

ROOT = Path(__file__).resolve().parent
TARGET = "https://quaderni-ardesia-cric.vercel.app/studente.html#quaderno/esempio"
APP_HOST = "quaderni-ardesia-cric.vercel.app"
ENTRY_FILES = {"index.html", "diario/index.html"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def permitted_example_reference(name, tag, key, raw):
    return name in ENTRY_FILES and tag == "a" and key == "href" and raw == TARGET

class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tags, self.references, self.ids, self.duplicates = [], [], set(), []
        self.stack, self.original_text, self.new_entries, self.new_notes = [], [], [], []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if attrs.get("id"):
            if attrs["id"] in self.ids:
                self.duplicates.append(attrs["id"])
            self.ids.add(attrs["id"])
        for key in ("href", "src", "srcset"):
            if key in attrs:
                self.references.append((tag, key, attrs[key]))
        capture = None
        added = "data-diary-entry" in attrs or attrs.get("id") == "diary-interactive-note"
        if "data-diary-entry" in attrs:
            capture = {"attrs": attrs, "text": ""}
            self.new_entries.append(capture)
        elif attrs.get("id") == "diary-interactive-note":
            capture = {"attrs": attrs, "text": ""}
            self.new_notes.append(capture)
        inherited = self.stack[-1][1] if self.stack else False
        if tag not in VOID:
            self.stack.append((tag, inherited or added or tag in ("script", "style"), capture))

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        if not self.stack or not self.stack[-1][1]:
            self.original_text.append(data)
        for _, _, capture in self.stack:
            if capture is not None:
                capture["text"] += data

    def preserved_text(self):
        return " ".join(" ".join(self.original_text).split())

def legacy_host_predicate(source):
    """Replay the exact historical host test; do not rewrite its source or call it PASS."""
    tree = ast.parse(source)
    candidates = [node.test for node in ast.walk(tree) if isinstance(node, ast.If)
                  and ast.unparse(node.test) == "url.netloc == 'quaderni-ardesia-cric.vercel.app'"]
    if len(candidates) != 1:
        raise ValueError("The historical host policy changed; review its provenance")
    return compile(ast.Expression(candidates[0]), "<historical-409-host-policy>", "eval")

def validate(baseline, site, manifest):
    errors, external, local, legacy_failures = [], [], [], []
    previous_path = ROOT.parent / "ripresa-libro-20261211" / "manifest.json"
    previous = json.loads(previous_path.read_text())
    legacy_path = ROOT.parent / "offerta-20261211" / "verify_static.py"
    legacy_test = legacy_host_predicate(legacy_path.read_text())
    def error(code, *detail):
        errors.append({"code": code, "detail": list(detail)})
    if sha(previous_path) != manifest["baseManifestSHA256"]:
        error("baseline-manifest-changed")
    expected = previous["files"]
    actual = {p.relative_to(site).as_posix(): sha(p) for p in site.rglob("*") if p.is_file()}
    before = {p.relative_to(baseline).as_posix(): sha(p) for p in baseline.rglob("*") if p.is_file()}
    if before != expected:
        error("baseline-bytes-differ")
    if len(actual) != 27 or set(actual) != set(expected):
        error("public-membership", len(actual))
    if actual != manifest["files"]:
        error("manifest-bytes-differ")
    changed = {name for name in actual if actual.get(name) != expected.get(name)}
    if changed != ENTRY_FILES or set(manifest["changedFiles"]) != ENTRY_FILES:
        error("change-perimeter", sorted(changed))
    if any(p.is_symlink() for p in site.rglob("*")):
        error("symlink-in-public-output")
    pages = {p.relative_to(site).as_posix(): Page(p.read_text()) for p in site.rglob("*.html")}
    counts = Counter()
    for name, page in pages.items():
        route = "/" + name.removesuffix("index.html")
        original = Page((baseline / name).read_text())
        if page.duplicates:
            error("duplicate-ids", name, page.duplicates)
        if sum(tag == "h1" for tag, _ in page.tags) != 1:
            error("heading-count", name)
        canonical = [attrs.get("href") for tag, attrs in page.tags
                     if tag == "link" and attrs.get("rel") == "canonical"]
        if canonical != ["https://cric.studio" + route]:
            error("canonical-origin", name, canonical)
        if any(tag in ("iframe", "video", "audio", "form") for tag, _ in page.tags):
            error("unexpected-embedded-or-write-surface", name)
        if page.preserved_text() != original.preserved_text():
            error("existing-text-changed", name)
        retained = [ref for ref in page.references
                    if not permitted_example_reference(name, *ref)]
        if Counter(retained) != Counter(original.references):
            error("unrelated-reference-changed", name)
        for tag, key, raw in page.references:
            url = urlparse(raw)
            if url.scheme or url.netloc:
                external.append({"from": name, "tag": tag, "key": key, "to": raw})
                if eval(legacy_test, {"__builtins__": {}}, {"url": url}):
                    legacy_failures.append({"from": name, "to": raw, "reason": "full student-app link"})
                if url.hostname == APP_HOST:
                    if not permitted_example_reference(name, tag, key, raw):
                        error("student-app-reference-disallowed", name, tag, key, raw)
                    else:
                        counts[name] += 1
                continue
            for item in raw.split(",") if key == "srcset" else [raw]:
                reference = item.strip().split()[0] if key == "srcset" else item
                resolved = urlparse(urljoin(route, reference))
                target = site / unquote(resolved.path).lstrip("/")
                if target.is_dir():
                    target /= "index.html"
                if not target.is_file():
                    error("missing-local-file", name, reference)
                elif resolved.fragment and target.suffix == ".html":
                    target_name = target.relative_to(site).as_posix()
                    if unquote(resolved.fragment) not in pages[target_name].ids:
                        error("missing-fragment", name, reference)
                local.append({"from": name, "to": reference})
        if name in ENTRY_FILES:
            if counts[name] != 1 or len(page.new_entries) != 1 or len(page.new_notes) != 1:
                error("expected-one-diary-entry-and-note", name)
            else:
                entry, note = page.new_entries[0], page.new_notes[0]
                if entry["attrs"].get("aria-describedby") != "diary-interactive-note":
                    error("diary-description-binding", name)
                if "Sfoglia il diario a due pagine" not in entry["text"]:
                    error("diary-entry-label", name)
                if not all(term in note["text"] for term in ("dati inventati", "senza account", "freccia del tempo")):
                    error("synthetic-example-disclosure", name)
        elif page.new_entries or page.new_notes:
            error("diary-entry-on-third-page", name)
    if sorted(name for name in actual if name.endswith(".pdf")) != ["estratto-fluidi.pdf"]:
        error("private-or-unexpected-pdf")
    return {
        "observedAt": datetime.now(ZoneInfo("Europe/Rome")).isoformat(),
        "status": "FAIL" if errors else "PASS",
        "scope": "Static candidate validation; not authenticated use or public deployment",
        "files": len(actual), "htmlPages": len(pages), "changedFiles": sorted(changed),
        "unchangedFiles": len(set(actual) - changed), "entries": dict(counts),
        "existingTextPreserved": not any(e["code"] == "existing-text-changed" for e in errors),
        "legacy409PolicyReplay": {
            "source": "../offerta-20261211/verify_static.py", "sourceSHA256": sha(legacy_path),
            "scope": "Exact original host predicate; full historical 39-file verification not reexecuted",
            "statusOnCandidate": "FAIL" if legacy_failures else "PASS",
            "failures": legacy_failures,
            "requirementChange": "The confirmed two-page synthetic diary is now explicitly reachable only through the exact public example URL in two existing pages."
        },
        "localReferences": local, "externalReferences": external, "errors": errors
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("site", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = validate(args.baseline.resolve(), args.site.resolve(),
                      json.loads((ROOT / "manifest.json").read_text()))
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "files", "htmlPages", "changedFiles", "unchangedFiles", "entries", "errors")}, ensure_ascii=False))
    raise SystemExit(report["status"] != "PASS")
