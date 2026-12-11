#!/usr/bin/env python3
"""Check file membership, local destinations, external destinations and the commercial case."""
from collections import Counter
import importlib.util
import json
from pathlib import Path
import sys
from urllib.parse import urljoin, urlsplit, unquote

from build import hashes, IMAGE, MODIFIED, PREVIOUS, ROOT

# Reuse the #428 HTML parser and its exact allowlist for the public diary link.
spec = importlib.util.spec_from_file_location("diary_entry_policy", PREVIOUS / "verify_static.py")
diary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(diary)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify(site):
    files = hashes(site)
    expected = json.loads((ROOT / "manifest.json").read_text())["files"]
    base = json.loads((PREVIOUS / "manifest.json").read_text())["files"]
    check(files == expected, "Candidate SHA-256 manifest mismatch")
    check(set(files) == set(base) | {IMAGE}, "Unexpected public file membership")
    check({key for key in base if files[key] != base[key]} == MODIFIED, "Unexpected changed files")
    check(not any(p.is_symlink() for p in site.rglob("*")), "Symlink in public files")
    pages = {name: diary.Page((site / name).read_text()) for name in files if name.endswith(".html")}
    entries = Counter()
    for name, page in pages.items():
        route = "/" + name.removesuffix("index.html")
        check(not page.duplicates, f"Duplicate IDs in {name}")
        check(sum(tag == "h1" for tag, _ in page.tags) == 1, f"Expected one h1 in {name}")
        for tag, attrs in page.tags:
            check(tag not in {"iframe", "video", "audio", "form"}, f"Unexpected embedded surface: {tag}")
        for tag, key, raw in page.references:
            for ref in raw.split(",") if key == "srcset" else [raw]:
                ref = ref.strip().split()[0] if key == "srcset" else ref
                url = urlsplit(urljoin(route, ref))
                if url.hostname == diary.APP_HOST:
                    check(diary.permitted_example_reference(name, tag, key, ref), "Non-demo Quaderni URL")
                    entries[name] += 1
                if url.netloc or url.scheme:
                    continue
                target = site / unquote(url.path).lstrip("/")
                if target.is_dir():
                    target /= "index.html"
                check(target.is_file(), f"Missing target {name}: {ref}")
                if target.suffix == ".html" and url.fragment:
                    check(unquote(url.fragment) in pages[target.relative_to(site).as_posix()].ids,
                          f"Missing fragment {name}: {ref}")
        if name in diary.ENTRY_FILES:
            check(len(page.new_entries) == len(page.new_notes) == 1, f"Diary entry/description count in {name}")
            check(page.new_entries[0]["attrs"].get("aria-describedby") == "diary-interactive-note", "Diary description")
            check(all(t in page.new_notes[0]["text"] for t in ("dati inventati", "senza account", "freccia del tempo")),
                  "Diary disclosure missing")
    check(entries == {name: 1 for name in diary.ENTRY_FILES}, "Demo URL expected only in home and diary")
    home = pages["index.html"]
    previous_home = diary.Page((PREVIOUS / "overlay/index.html").read_text())
    def external(page):
        return Counter(ref for ref in page.references if urlsplit(ref[2]).netloc)
    check(external(home) == external(previous_home), "External destinations changed")
    check(set(name for name in files if name.endswith(".pdf")) == {"estratto-fluidi.pdf"}, "Unexpected PDF")
    check(all(f"c{number}" in home.ids for number in range(1, 7)), "Missing course")
    check(("a", "href", "/prove/c2/#esercizio") in home.references, "Missing direct exercise")
    print("PASS: 28 public files, 24 existing files byte-identical; 9 pages and local fragments checked")


if __name__ == "__main__":
    verify(Path(sys.argv[1]).resolve())
