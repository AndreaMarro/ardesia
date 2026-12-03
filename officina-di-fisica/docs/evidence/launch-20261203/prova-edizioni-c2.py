"""Verify the published lesson and example bodies that a C2 tutor can open on the preview."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import secrets
import sys
from urllib.parse import urlsplit

import requests

content, base, expected, statefile, output = sys.argv[1:]
state = json.loads(Path(statefile).read_bytes())
hostname = urlsplit(base).hostname
assert base.startswith("https://officina-di-fisica-") and hostname.endswith("-andreas-projects-6d4e9791.vercel.app")
assert requests.get(base + "/api/health", allow_redirects=False, timeout=30).is_redirect
assert not state["origins"] and len(state["cookies"]) == 1
cookie = state["cookies"][0]
assert cookie["name"] == "_vercel_jwt" and cookie["domain"].lstrip(".") == hostname
http = requests.Session()
http.cookies.set(cookie["name"], cookie["value"], domain=hostname, secure=True)
http.headers.update({"X-Astra-Request": "1", "Origin": base})

def api(route, data=None):
    res = http.request("GET" if data is None else "POST", base + "/api/" + route, json=data,
                       allow_redirects=False, timeout=35)
    if res.status_code != 200:
        raise RuntimeError(f"Unexpected HTTP {res.status_code} on {route.split('/')[0]}")
    return res.json()

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

records = {}
for file in sorted(Path(content).glob("*.json")):
    data = json.loads(file.read_bytes())
    for row in data if isinstance(data, list) else data.get("records", []):
        if row.get("course") == "C2" and row.get("kind") in ("lesson", "example", "question"):
            records[row["id"]] = row
assert api("health")["commit"] == expected
guest = api("state")
assert guest["mode"] == "verifica" and guest["user"] is None
api("demo", {})
try:
    checks = []
    for key, row in sorted(records.items()):
        if row["kind"] not in ("lesson", "example"):
            continue
        live = api("item/" + key)
        assert live["id"] == key and live["kind"] == row["kind"]
        fields = ["title", "blocks"] + (["prompt"] if row["kind"] == "example" else [])
        assert all(live[field] == row[field] for field in fields), key
        checks.append({"id": key, "version": live["version"], "fields": fields,
                       "matchedSHA256": digest({field: live[field] for field in fields})})
    row = records["C2-Q071"]
    run = api("runs", {"course": "C6", "item": row["id"], "mode": "practice", "requestId": "c2-body-" + secrets.token_hex(7)})
    api("run/" + run["id"], {"idx": 0, "action": "answer", "value": "5.0625"})
    question = api("run/" + run["id"])["items"][0]
    assert question["id"] == row["id"] and question["correct"] and question["solution"] == row["blocks"]
    assert len(checks) == 31 and question["version"] == 1
    after = api("health")["commit"]
    assert after == expected
    record = {"status": "PASS", "timeUTC": datetime.now(timezone.utc).isoformat(), "base": base,
              "commitBeforeAndAfter": expected, "lessonsAndExamples": checks, "syntheticC6Run": {
                  "item": row["id"], "version": question["version"], "correct": True,
                  "solutionBlocksMatch": len(row["blocks"]), "solutionSHA256": digest(row["blocks"])}}
finally:
    api("logout", {})
assert api("state")["user"] is None
Path(output).write_text(json.dumps(record, indent=2) + "\n")
