"""Compare the files produced by tools/pubblica_statici.py with an authorized immutable preview."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
import threading
from urllib.parse import quote, urlsplit

import requests

public, url, deployment, sha, state_file, output = sys.argv[1:]
public = Path(public)
host = urlsplit(url).hostname
assert url.startswith("https://officina-di-fisica-") and host.endswith("-andreas-projects-6d4e9791.vercel.app")
assert requests.get(url + "/api/health", allow_redirects=False, timeout=30).is_redirect
state = json.loads(Path(state_file).read_bytes())
assert not state["origins"] and len(state["cookies"]) == 1
cookie = state["cookies"][0]
assert cookie["name"] == "_vercel_jwt" and cookie["domain"].lstrip(".") == host and cookie["secure"]
local = threading.local()

def fetch(path):
    if not hasattr(local, "client"):
        local.client = requests.Session()
        local.client.cookies.set(cookie["name"], cookie["value"], domain=host, path="/", secure=True)
    return local.client.get(url + path, allow_redirects=False, timeout=30)

class Trailer(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, sorted(attrs)))

    def handle_endtag(self, tag):
        self.tags.append(tag)

    def handle_data(self, data):
        if data.strip():
            self.tags.append(data)

def compare(pair):
    route, name = pair
    original = (public / name).read_bytes()
    expected = hashlib.sha256(original).hexdigest()
    result = fetch(quote(route))
    received = hashlib.sha256(result.content).hexdigest()
    trailer = False
    if name.endswith(".html") and result.status_code == 200 and result.content.startswith(original):
        extra = result.content[len(original):].decode()
        parser = Trailer()
        parser.feed(extra)
        expected_tag = sorted([("async", None), ("data-explicit-opt-in", "true"), ("data-deployment-id", deployment),
                               ("src", "https://vercel.live/_next-live/feedback/feedback.js")])
        trailer = extra.count("<") == 2 and parser.tags == [("script", expected_tag), "script"]
    return {"route": route, "file": name, "http": result.status_code, "expected": expected,
            "received": received, "byteIdentical": result.status_code == 200 and expected == received,
            "originalPlusVerifiedPreviewToolbar": trailer}

before = fetch("/api/health").json()["commit"]
assert before == sha
paths = sorted(p.relative_to(public).as_posix() for p in public.rglob("*") if p.is_file())
with ThreadPoolExecutor(max_workers=4) as pool:
    assets = list(pool.map(compare, [(f"/{p}", p) for p in paths] + [("/", "multidiscipline/index.html")]))
after = fetch("/api/health").json()["commit"]
passed = sha == before == after and all(a["byteIdentical"] or a["originalPlusVerifiedPreviewToolbar"] for a in assets)
report = {"status": "PASS" if passed else "FAIL", "observedUTC": datetime.now(timezone.utc).isoformat(),
          "url": url, "before": before, "after": after, "files": len(paths), "routes": assets}
Path(output).write_text(json.dumps(report, indent=2) + "\n")
print(report["status"], len(assets), "routes;", sum(a["byteIdentical"] for a in assets), "byte-identical;",
      sum(a["originalPlusVerifiedPreviewToolbar"] for a in assets), "original plus verified Vercel preview script")
sys.exit(0 if passed else 1)
