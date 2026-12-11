#!/usr/bin/env python3
"""Verify the assembled public surface independently of the manifest transport hash."""
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit

from build import ADDED, CHANGED, PREVIOUS, ROOT, hashes

PUBLIC_JOURNAL = {
    "assets/quaderno-esempio.js": "e79ebe32a57344c6f6853ba479f180b94f3389bf20cf22ec729c030110bb372a",
    "assets/quaderno-esempio.css": "0e3d38c6d9afcc0ebf2cb16b92e89b838b852102f8b0ff51672b0d6875f29473",
}
APP_HOST = "quaderni-ardesia-cric.vercel.app"
HOSTS = {"cric.studio", "wa.me", "www.superprof.it", "www.andreamarro.it", "pressbooks.bccampus.ca",
         "openstax.org"}
BLOCKED = {"base", "embed", "object", "iframe", "video", "audio", "form"}
EXPECTED_IDS = {"diario","ripasso","strumenti","laboratorio","esercizi","prova-esame","fonti-notebook",
                "letture","diretta","libro","programma","metodo","titolo-offerta"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.refs = []
        self.scripts = []
        self.headings = 0
        self.journal = 0
        self.feed(path.read_text())
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        require(tag not in BLOCKED, f"Unexpected active or embedding element: {tag}")
        require(not any(k.startswith("on") or k in {"srcdoc","srcset","action","formaction","ping"} for k in attrs),
                "Unexpected inline action, source set, or handler")
        if tag == "meta" and "http-equiv" in attrs:
            raise ValueError("Unexpected HTTP override")
        if tag == "script":
            require("src" in attrs, "Inline script")
            self.scripts.append(attrs["src"])
        key = attrs.get("id")
        if key:
            require(key not in self.ids, "Duplicate ID " + key)
            self.ids.add(key)
        self.refs.extend((tag, name, attrs[name]) for name in ("src","href") if name in attrs)
        self.headings += tag == "h1"
        self.journal += "data-quaderno" in attrs


def verify(site, manifest=None):
    original = json.loads((PREVIOUS / "manifest.json").read_text())["files"]
    actual = hashes(site)
    require(set(actual) == set(original) | ADDED, "Unexpected public file membership")
    require(not any(p.is_symlink() for p in site.rglob("*")), "Symbolic link in delivery")
    require({k for k in original if actual[k] != original[k]} == CHANGED, "Unexpected touched file")
    require(all(actual[k] == v for k,v in PUBLIC_JOURNAL.items()), "Original public diary module/style changed")
    for path in ADDED:
        require(actual[path] == hashlib.sha256((ROOT/"public"/path).read_bytes()).hexdigest(), "Local script or style differs")
    require(actual == (manifest or json.loads((ROOT / "manifest.json").read_text())["files"]), "Manifest SHA mismatch")
    require([k for k in actual if k.endswith(".pdf")] == ["estratto-fluidi.pdf"], "Unexpected PDF")
    pages = {name:Page(site/name) for name in actual if name.endswith(".html")}
    # Exact contact/scientific/review destinations from #429, excluding only the app.
    external = {name: sorted(ref for tag, attr, ref in page.refs
                             if tag == "a" and attr == "href" and urlsplit(ref).hostname)
                for name, page in pages.items()}
    encoded = json.dumps(external, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    require(hashlib.sha256(encoded).hexdigest() == "b1b7316e5b5a6b3a87518e813b3aca24ae04720381c6e4f1e4017f4477e1c177",
            "External action inventory differs from the verified public surface")
    require(EXPECTED_IDS | {f"prova-c{i}" for i in range(1,7)} <= pages["index.html"].ids, "Missing local experience")
    require(pages["index.html"].journal == 1, "Missing journal sample")
    for name,p in pages.items():
        route = "/" + name.removesuffix("index.html")
        require(p.headings == 1, "Expected one h1 in " + name)
        expected_scripts = ["/assets/anteprima.js", "/assets/offerta.js"]
        if name == "index.html":
            expected_scripts += ["/assets/vetrina.js"]
        require(p.scripts == expected_scripts, "Unexpected script in " + name)
        for tag,attr,ref in p.refs:
            u = urlsplit(urljoin(route,ref))
            if u.scheme or u.netloc:
                require(u.scheme == "https" and u.hostname in HOSTS and not u.username and not u.port,
                        "Non-approved origin or scheme: " + ref)
                require(tag == "a" or (tag == "link" and u.hostname == "cric.studio"),
                        "External resource loading: " + ref)
                continue
            target=site/unquote(u.path).lstrip("/")
            if target.is_dir(): target/= "index.html"
            require(target.is_relative_to(site) and target.is_file(), "Missing local asset: " + ref)
            if u.fragment and target.suffix == ".html":
                require(unquote(u.fragment) in pages[target.relative_to(site).as_posix()].ids,
                        "Unknown local fragment: " + ref)
    script=(site/"assets/vetrina.js").read_text()
    require(not re.search(r"\b(fetch|XMLHttpRequest|WebSocket|sendBeacon|localStorage|sessionStorage|document\.cookie)\b|https?://",script),
            "External or personal-state capability")
    require("from './quaderno-esempio.js'" in script, "Missing the original renderer")
    home=(site/"index.html").read_text()
    require(APP_HOST not in home and APP_HOST not in (site/"diario/index.html").read_text(), "App exposure")
    require("student" + "e.html" not in home and "/api/" not in home and "notebooklm.google.com" not in home, "Private route in home")
    for ref in ("/assets/estratto-1.png","/assets/estratto-2.png","/assets/estratto-3.png","/assets/copertina.webp"):
        require(ref in home,"Book material missing")
    print("PASS 31 public files, 25 originals unchanged, 9 pages and same-site targets, 0 app links")


if __name__ == "__main__":
    verify(Path(sys.argv[1]).resolve())
