#!/usr/bin/env python3
"""Bounded routing review; this models config, not Vercel execution."""
import argparse
import copy
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import subprocess
from zoneinfo import ZoneInfo

BASE = "010fb4a12284b849f28da57fc3ef9e0ea4084539"
CONFIG = "officina-di-fisica/vercel.json"
COVER = "/manuale/copertina.webp"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def terminal_route(config, path, method):
    """Only the explicit regex routes used here; no edge URL normalization."""
    for route in config["routes"]:
        if "src" not in route:
            continue
        if not re.fullmatch(route["src"], path):
            continue
        if "methods" in route and method not in route["methods"]:
            continue
        if not route.get("continue", False):
            return route
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    old_bytes = subprocess.check_output(
        ["git", "show", BASE + ":" + CONFIG], cwd=args.repo)
    new_bytes = (args.config or args.repo / CONFIG).read_bytes()
    old, new = json.loads(old_bytes), json.loads(new_bytes)
    results = []

    def check(name, passed, **details):
        results.append({"check": name, "pass": bool(passed), **details})

    routes = new.get("routes", [])
    candidate = routes[1] if len(routes) > 1 else {}
    expected = {
        "src": r"^/manuale/copertina\.webp$",
        "methods": ["GET", "HEAD"],
        "dest": COVER,
        "headers": {"Content-Type": "image/webp", "Cache-Control": "no-store"},
    }
    check("one exact terminal GET/HEAD cover rule", candidate == expected)
    rest = copy.deepcopy(new)
    if len(rest.get("routes", [])) > 1:
        del rest["routes"][1]
    check("all original config and route order preserved", rest == old)
    check("baseline cover reaches the Python function",
          terminal_route(old, COVER, "GET") == {"src": old["routes"][1]["src"],
                                                 "dest": "/api/index.py"})
    for method in ("GET", "HEAD"):
        actual = terminal_route(new, COVER, method)
        check("public cover " + method, actual == expected,
              path=COVER, method=method, selected=actual)

    paths = [
        "/manuale/C1.json", "/manuale/C6.json", "/manuale/fisica-per-medicina.pdf",
        "/manuale/indice.json", "/manuale/lettura.css", "/manuale/copertinaXwebp",
        "/manuale/copertina.webp.pdf", "/manuale/copertina.webp/",
        "/manuale/copertina.webp/extra", "/manuale/Copertina.webp",
        "/MANUALE/copertina.webp", "/manuale/copertina.WEBP",
        "/manuale/../manuale/C1.json", "/manuale/%2e%2e/manuale/C1.json",
        "/manuale/copertina%2ewebp", "/manuale/copertina.webp%00",
        "/figures/C1/example.svg", "/download/manuale.pdf", "/asset/manuale/C1.json",
        "/api/state",
    ]
    for path in paths:
        for method in ("GET", "HEAD"):
            before, after = terminal_route(old, path, method), terminal_route(new, path, method)
            check("existing protected route unchanged", after == before and after is not None
                  and after.get("dest") == "/api/index.py", path=path, method=method)
    for method in ("POST", "PUT", "PATCH", "DELETE", "OPTIONS"):
        check("non-read cover method still reaches original function",
              terminal_route(new, COVER, method) == terminal_route(old, COVER, method),
              path=COVER, method=method)
    check("global security headers remain before the terminal route",
          routes[0] == old["routes"][0] and routes[0].get("continue") is True)
    status = "PASS" if all(row["pass"] for row in results) else "FAIL"
    report = {
        "schema": "cric.public-cover-routing-config-review/v1",
        "recordedAt": dt.datetime.now(ZoneInfo("Europe/Rome")).isoformat(),
        "baseCommit": BASE, "baseConfigSHA256": sha(old_bytes),
        "candidateConfigSHA256": sha(new_bytes), "status": status,
        "checks": results,
        "limitations": [
            "Regex selection model only. Vercel deployment compilation and actual HTTP behavior require a separate provider test.",
            "Paths are literal normalized-path candidates. Percent encoding, dot-segment and query normalization at the edge are not simulated.",
            "This check does not create sessions, read a production database, deploy or publish content.",
        ],
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": status, "checks": len(results),
                      "passed": sum(row["pass"] for row in results),
                      "reportSHA256": sha(args.report.read_bytes())}))
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
