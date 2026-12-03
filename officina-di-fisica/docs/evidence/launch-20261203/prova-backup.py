"""Rehearse SQLite backup and point-in-time recovery using only a disposable synthetic installation."""
from contextlib import contextmanager, closing
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import secrets
import sqlite3
import subprocess
import sys
import tempfile

import requests

old, new, output = sys.argv[1:]
boot = """from http.server import ThreadingHTTPServer
from server import store
from MODULE import Handler
import hashlib, secrets
store.initialize()
with store.connect() as db:
 ticket=secrets.token_urlsafe(24)
 db.execute("INSERT INTO tickets VALUES(?,?)",(hashlib.sha256(ticket.encode()).hexdigest(),store.NOW()+180))
s=ThreadingHTTPServer(("127.0.0.1",0),Handler)
print(s.server_port,ticket,flush=True)
s.serve_forever()
"""

@contextmanager
def app(root, data, module):
    env = dict(os.environ, ASTRA_HOSTED="0", ASTRA_DATA=str(data), PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.Popen([sys.executable, "-uc", boot.replace("MODULE", module)], cwd=root, env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    try:
        port, ticket = proc.stdout.readline().strip().split()
        yield "http://127.0.0.1:" + port, ticket
    finally:
        proc.terminate()
        proc.wait(timeout=10)

def api(client, base, route, data=None, expected=200):
    res = client.request("GET" if data is None else "POST", base + "/api/" + route, json=data,
                         headers={"X-Astra-Request": "1"}, timeout=25)
    assert res.status_code == expected, (route.split("/")[0], res.status_code)
    return res.json()

def backup(source, dest):
    with closing(sqlite3.connect(source)) as src, closing(sqlite3.connect(dest)) as dst:
        src.backup(dst)
        assert dst.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert not dst.execute("PRAGMA foreign_key_check").fetchall()

def snapshot(client, base, rid):
    state = api(client, base, "state")
    q = api(client, base, "run/" + rid)["items"][0]
    orders = api(client, base, "studio")["orders"]
    return (state["user"]["id"], state["draftSession"], q["id"], q["version"], q["sent"], q["answer"],
            sorted((o["id"], o["state"], o["cents"], o["snapshot"]["terms"]) for o in orders))

student = requests.Session()
with tempfile.TemporaryDirectory() as temporary:
    directory = Path(temporary)
    initial, recovered = directory / "original", directory / "recovered"
    initial.mkdir()
    recovered.mkdir()
    with app(old, initial, "server.web") as (base, ticket):
        owner = requests.Session()
        api(owner, base, "owner", {"ticket": ticket})
        api(student, base, "register", {"email": "recovery@example.invalid", "password": secrets.token_hex(18)})
        order = api(student, base, "orders", {"course":"C2", "offer":"combinata", "accepted":True})
        api(owner, base, "order/" + order["id"], {"action":"confirm","amount":"1","verified":True})
        start = api(student, base, "runs", {"course":"C2","mode":"practice","item":"C2-Q071","requestId":"backup-before"})
        api(student, base, "run/" + start["id"], {"action":"answer","idx":0,"value":"5.0625"})
        saved = snapshot(student, base, start["id"])
        assert saved[2:6] == ("C2-Q071", 1, True, "5.0625") and len(saved[-1]) == 1
        backup(initial / "officina.sqlite3", directory / "point.sqlite3")
    with app(new, initial, "multidiscipline.web") as (base, _):
        assert snapshot(student, base, start["id"]) == saved
        api(student, base, "item/C2-L008")
        mutation = api(student, base, "orders", {"course":"C3","offer":"incontri","accepted":True})
        assert len(snapshot(student, base, start["id"])[-1]) == 2
    with app(old, initial, "server.web") as (base, _):
        assert len(snapshot(student, base, start["id"])[-1]) == 2
        api(student, base, "item/C2-L008")
    backup(directory / "point.sqlite3", recovered / "officina.sqlite3")
    with app(old, recovered, "server.web") as (base, _):
        assert snapshot(student, base, start["id"]) == saved
        api(student, base, "item/C2-L008")
        api(student, base, "order/" + mutation["id"], {"action":"cancel"}, expected=404)
        api(student, base, "item/C3-L02", expected=403)
        api(student, base, "logout", {})
        assert api(student, base, "state")["user"] is None

Path(output).write_text(json.dumps({"status":"PASS","utc":datetime.now(timezone.utc).isoformat(),
    "fixture":"disposable local SQLite, synthetic identities and verification order",
    "backup":"SQLite online backup, integrity_check ok, foreign_key_check empty",
    "checks":["saved session and C2-Q071 v1 answer survive code update",
              "unchanged database retains both earlier and later orders after reverting code",
              "restoring backup into a separate directory retains the original order, entitlement and session",
              "later C3 order absent at restored instant, unrelated material inaccessible, logout confirmed"]},indent=2)+"\n")
