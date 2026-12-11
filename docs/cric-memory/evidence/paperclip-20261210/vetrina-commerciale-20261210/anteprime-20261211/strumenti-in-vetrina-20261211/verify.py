"""Check the exact static delivery and each visitor destination, including deliberately rehashed negatives."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit

from build import ADDED, BASE, CHANGED, ROOT, hashes


# Use the same HTML parser that rejected active content and ambiguous URLs in the diary.
def base_parser():
    current = sys.modules.pop("build")
    sys.path.insert(0, str(BASE))
    try:
        spec = importlib.util.spec_from_file_location("original_gate", BASE/"verify.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
        sys.modules["build"] = current
    return module


base = base_parser()
require = base.require


def verify(site, manifest=None):
    original = json.loads((BASE/"manifest.json").read_text())["files"]
    actual = hashes(site)
    require(set(actual) == set(original) | ADDED, "Unexpected public file")
    require(not any(p.is_symlink() for p in site.rglob("*")), "Symlink")
    require({k for k in original if actual[k] != original[k]} == CHANGED, "Unexpected changed files")
    require(all(actual[k] == hashlib.sha256((ROOT/"public"/k).read_bytes()).hexdigest() for k in ADDED),
            "One of the two approved scene crops was replaced")
    require(actual == (manifest or json.loads((ROOT/"manifest.json").read_text())["files"]), "Manifest SHA mismatch")
    pages = {name:base.Page(site/name) for name in actual if name.endswith(".html")}
    actions = {}
    for name,p in pages.items():
        actions[name] = sorted(ref for tag,attr,ref in p.refs if tag == "a" and attr == "href" and urlsplit(ref).hostname)
        route = "/" + name.removesuffix("index.html")
        require(p.headings == 1, "Missing or duplicate h1")
        expected = ["/assets/anteprima.js", "/assets/offerta.js"]
        if name == "index.html":
            expected.append("/assets/vetrina.js")
        require(p.scripts == expected, "Script inventory")
        for tag,attr,ref in p.refs:
            u = urlsplit(urljoin(route,ref))
            if u.scheme or u.netloc:
                require(u.scheme == "https" and u.hostname in base.HOSTS and not u.username and not u.port,
                        "External origin or scheme is not permitted")
                require(tag == "a" or (tag == "link" and u.hostname == "cric.studio"), "External load")
                continue
            target = site/unquote(u.path).lstrip("/")
            if target.is_dir():
                target /= "index.html"
            require(target.is_relative_to(site) and target.is_file(), "Missing or out-of-scope target")
            if u.fragment and target.suffix == ".html":
                require(unquote(u.fragment) in pages[target.relative_to(site).as_posix()].ids, "Missing local fragment")
    blob = json.dumps(actions, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    require(hashlib.sha256(blob).hexdigest() == "b1b7316e5b5a6b3a87518e813b3aca24ae04720381c6e4f1e4017f4477e1c177",
            "External action inventory")
    home = (site/"index.html").read_text()
    required = base.EXPECTED_IDS | {f"prova-c{i}" for i in range(1,7)} | {"onde-3d","formule-grafici","lettura-guidata"}
    require(required <= pages["index.html"].ids and pages["index.html"].journal == 1, "Missing local demonstration")
    require("Quattro tentativi datati" not in home and 'href="/materiali/">Guarda' not in home, "Old call to action")
    require(not any(s in home for s in ("studente.html","notebooklm.google.com","/api/",base.APP_HOST)), "Private route")
    js = (site/"assets/vetrina.js").read_text()
    require(not re.search(r"\b(fetch|XMLHttpRequest|WebSocket|sendBeacon|localStorage|sessionStorage|document\.cookie)\b|https?://",js), "Unexpected network or data capability")
    require('voice.localService === true' in js and 'phrase.voice = voice;' in js and 'if (!voice || !stop.hidden) return;' in js,
            "Missing local-only voice constraint")
    print("PASS 33 public files, 28 identical to previous diary build, exact external action inventory, 0 app links")


if __name__ == "__main__":
    verify(Path(sys.argv[1]).resolve())
