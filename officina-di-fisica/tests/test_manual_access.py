"""Real loopback authorization and small, disposable static-build boundaries.

No live accounts, external service, provider request or full-corpus copy.
Public trial and review identities never substitute for explicit course access.
"""
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch

APP = Path(__file__).resolve().parents[1]


class ManualAccess(unittest.TestCase):
    def setUp(self):
        from multidiscipline import web
        from server import store
        from http.server import ThreadingHTTPServer
        from tests.test_workflows import Client

        self.store = store
        self.Client = Client
        self.data = Path(self.enterContext(TemporaryDirectory(prefix="cric-manual-access-")))
        self.enterContext(patch.dict(os.environ, {"ASTRA_HOSTED": "0", "ASTRA_HTTPS": "0"}))
        self.enterContext(patch.object(store, "DATA", self.data))
        store.initialize()
        server = ThreadingHTTPServer(("127.0.0.1", 0), web.Handler)
        self.addCleanup(server.server_close)
        Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        self.port = server.server_port
        self.base = f"http://127.0.0.1:{self.port}"
        self.guest = Client(self.base)
        self.student = Client(self.base).register()
        self.uid = self.student.fetch("/api/state")["user"]["id"]
        index = json.loads((APP / "static/manuale/indice.json").read_text())
        self.plates = {course: next(p["id"] for p in index if p["chapter"] == course
                       and (APP / "static/manuale/tavole" / (p["id"] + ".svg")).is_file())
                       for course in ("C1", "C2")}

    def grant(self, course):
        with self.store.connect() as db:
            db.execute("INSERT INTO access VALUES(?, ?, 'verifica')", (self.uid, course))

    def raw(self, path, client=None, accept="application/json"):
        headers = {"Accept": accept}
        if client:
            headers["Cookie"] = "; ".join(f"{c.name}={c.value}" for c in client.jar)
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        try:
            connection.request("GET", path, headers=headers)
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def test_guest_and_registered_unentitled_cannot_read_complete_material(self):
        paths = ["/manuale/fisica-per-medicina.pdf", "/manuale/base.json",
                 "/manuale/apertura.json", "/manuale/bibliografia.json"]
        paths += [f"/manuale/C{n}.json" for n in range(1, 7)]
        paths.append("/manuale/tavole/" + self.plates["C1"] + ".svg")
        for client in (self.guest, self.student):
            for path in paths:
                with self.subTest(path=path, registered=client is self.student):
                    status, headers, body = self.raw(path, client)
                    self.assertEqual(status, 403)
                    self.assertEqual(headers["Cache-Control"], "no-store")
                    self.assertIn("anteprime", json.loads(body)["error"])

    def test_public_presentation_and_existing_sample_remain_readable_without_database(self):
        from server import web
        paths = ["/manuale/indice.json", "/manuale/copertina.webp", "/manuale/lettura.css", "/manuale.html"]
        with patch.object(web, "connect", side_effect=AssertionError("Public presentation must not open the database")):
            for path in paths:
                with self.subTest(path=path):
                    self.assertEqual(self.raw(path)[0], 200)
        course = self.guest.fetch("/api/course/C1")
        self.assertTrue(course["preview"])
        self.guest.fetch("/api/item/" + course["preview"][0])

    def test_course_grant_is_specific_and_revocation_applies_on_next_read(self):
        self.grant("C1")
        for path in ["/manuale/C1.json", "/manuale/base.json", "/manuale/tavole/" + self.plates["C1"] + ".svg"]:
            self.assertEqual(self.raw(path, self.student)[0], 200, path)
        for path in ["/manuale/C2.json", "/manuale/tavole/" + self.plates["C2"] + ".svg", "/manuale/fisica-per-medicina.pdf"]:
            self.assertEqual(self.raw(path, self.student)[0], 403, path)
        with self.store.connect() as db:
            db.execute("DELETE FROM access WHERE user=?", (self.uid,))
        self.assertEqual(self.raw("/manuale/C1.json", self.student)[0], 403)

    def test_c6_inclusions_authorize_chapters_and_exact_complete_pdf(self):
        self.grant("C6")
        for course in (f"C{n}" for n in range(1, 7)):
            self.assertEqual(self.raw("/manuale/" + course + ".json", self.student)[0], 200)
        status, headers, body = self.raw("/manuale/fisica-per-medicina.pdf", self.student)
        self.assertEqual(status, 200)
        self.assertEqual(headers["Content-Type"], "application/pdf")
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(hashlib.sha256(body).hexdigest(), hashlib.sha256((APP / "static/manuale/fisica-per-medicina.pdf").read_bytes()).hexdigest())

    def test_author_keeps_full_access_through_existing_session(self):
        ticket = secrets.token_urlsafe(24)
        with self.store.connect() as db:
            db.execute("INSERT INTO tickets VALUES(?,?)", (self.store.digest(ticket), self.store.NOW() + 180))
        owner = self.Client(self.base)
        owner.fetch("/api/owner", {"ticket": ticket})
        self.assertEqual(self.raw("/manuale/fisica-per-medicina.pdf", owner)[0], 200)

    def test_encoding_dot_segments_and_case_do_not_bypass_authorization(self):
        aliases = ["/manuale/C1.json", "/%2e/manuale/C1.json", "/%2fmanuale/C1.json",
                   "/unused/%2e%2e/manuale/C1.json", "/MANUALE/C1.json", "/Manuale/%43%31.json"]
        for path in aliases:
            self.assertEqual(self.raw(path)[0], 403, path)
        self.grant("C1")
        bodies = [self.raw(path, self.student) for path in aliases]
        self.assertTrue(all(status == 200 for status, _, _ in bodies))
        self.assertEqual(len({body for _, _, body in bodies}), 1)
        for path in ["/manuale./C1.json", "/manuale%20/C1.json", "/manuale/%252e%252e/C1.json"]:
            self.assertIn(self.raw(path)[0], (400, 403, 404), path)
        for path in ["/manuale%5cC1.json", "/C%3a/manuale/C1.json"]:
            self.assertEqual(self.raw(path)[0], 400, path)

    def test_direct_navigation_has_useful_403_without_private_bytes(self):
        status, headers, body = self.raw("/manuale/fisica-per-medicina.pdf", accept="text/html")
        self.assertEqual(status, 403)
        self.assertTrue(headers["Content-Type"].startswith("text/html"))
        for target in [b"/studente.html#accedi/entra/oggi", b"https://cric.studio/materiali/", b"/manuale.html#indice"]:
            self.assertIn(target, body)
        self.assertNotIn(b"%PDF-", body)

    def test_public_demo_keeps_notebook_and_samples_without_complete_access(self):
        demo = self.Client(self.base)
        demo.fetch("/api/demo", {})
        state = demo.fetch("/api/state")
        self.assertEqual(state["user"]["role"], "lettore")
        self.assertFalse(any(c["owned"] for c in state["courses"]))
        for path in ["/manuale/fisica-per-medicina.pdf", "/manuale/C1.json", "/download/C1/manuale", "/api/item/C5-L02"]:
            self.assertEqual(self.raw(path, demo)[0], 403, path)
        sample = demo.fetch("/api/course/C1")["preview"][0]
        demo.fetch("/api/item/" + sample)
        demo.fetch("/api/read", {"id": sample})
        self.assertIn(sample, [r["id"] for r in demo.fetch("/api/studio")["reads"]])

    def test_review_join_resume_and_existing_sessions_are_identity_not_entitlement(self):
        reviewer = self.Client(self.base)
        joined = reviewer.fetch("/api/v1/review/join", {"name": "Revisione locale sintetica", "role": "revisore"})
        uid = joined["profile"]["id"]
        self.assertEqual(self.raw("/manuale/fisica-per-medicina.pdf", reviewer)[0], 403)
        reviewer.fetch("/api/v1/review/records", {"records": [{"key": "manual-access-fixture", "requestId": "test-local-1", "baseRevision": 0,
                       "value": {"type": "note", "text": "Riscontro sintetico da conservare"}}]},
                       headers={"X-Officina-Session": joined["sessionScope"], "X-Officina-Review": uid})
        resumed = self.Client(self.base)
        self.assertEqual(resumed.fetch("/api/v1/review/resume", {"code": joined["resumeCode"]})["profile"]["id"], uid)
        self.assertEqual(self.raw("/manuale/fisica-per-medicina.pdf", resumed)[0], 403)
        with self.store.connect() as db:
            db.execute("INSERT INTO access VALUES(?, 'C1', 'verifica')", (uid,))
        self.assertEqual(self.raw("/manuale/C1.json", resumed)[0], 200)
        self.assertEqual(self.raw("/manuale/C2.json", resumed)[0], 403)
        with self.store.connect() as db:
            db.execute("INSERT INTO access VALUES(?, 'C6', 'verifica')", (uid,))
        self.assertEqual(self.raw("/manuale/fisica-per-medicina.pdf", resumed)[0], 200)
        with self.store.connect() as db:
            db.execute("DELETE FROM access WHERE user=?", (uid,))
        self.assertEqual(self.raw("/manuale/fisica-per-medicina.pdf", resumed)[0], 403)
        self.assertEqual(resumed.fetch("/api/v1/review/records")["records"][0]["value"]["text"], "Riscontro sintetico da conservare")
        self.assertEqual(resumed.fetch("/api/state")["user"]["id"], uid)

    def test_real_mode_explicit_access_survives_and_new_demo_is_closed(self):
        with self.store.connect() as db:
            config = self.store.config(db)
            config["mode"] = "reale"
            db.execute("UPDATE settings SET value=? WHERE key='commerce'", (json.dumps(config),))
            db.execute("INSERT INTO access VALUES(?, 'C6', 'reale')", (self.uid,))
        self.assertEqual(self.raw("/manuale/fisica-per-medicina.pdf", self.student)[0], 200)
        self.Client(self.base).fetch("/api/demo", {}, expected=403)

    def test_published_discipline_uses_explicit_grants_for_public_readers(self):
        from multidiscipline.editions import can_study, order_key
        pack = {"id": "synthetic-discipline", "status": "published"}
        reader = {"id": "synthetic-reader", "role": "lettore"}
        self.assertFalse(can_study(pack, "C1", reader, "verifica", set(), False))
        self.assertTrue(can_study(pack, "C1", reader, "verifica", {order_key(pack["id"], "C1")}, False))
        self.assertFalse(can_study(pack, "C2", reader, "verifica", {order_key(pack["id"], "C1")}, False))
        self.assertTrue(can_study(pack, "C1", {"id": "owner", "role": "autore"}, "verifica", set(), False))


class PublicationBoundary(unittest.TestCase):
    def test_stale_private_output_is_removed_and_only_presentation_is_copied(self):
        with TemporaryDirectory(prefix="cric-manual-build-") as temp:
            root = Path(temp)
            files = {
                "static/index.html": b"public shell", "static/js/app.js": b"public js",
                "static/manuale/C1.json": b"private chapter", "static/manuale/fisica-per-medicina.pdf": b"%PDF-private",
                "static/manuale/tavole/u1t1.svg": b"private plate", "static/figures/private.svg": b"private figure",
                "static/manuale/copertina.webp": b"public cover", "static/manuale/indice.json": b"[]",
                "static/manuale/lettura.css": b"body{}", "public/manuale/stale-secret.json": b"old content",
                "public/figures/stale.svg": b"old figure", "public/unrelated.txt": b"keep unrelated output",
                "multidiscipline/__init__.py": b"", "server/__init__.py": b"",
                "multidiscipline/frontend.py": b"PUBLIC_ASSETS=('index.html',)\nPHYSICS_HOST_ASSETS=()\ndef public_asset(name):return b'composed public shell'\ndef physics_host_asset(name):raise AssertionError(name)\n",
            }
            for name, value in files.items():
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(value)
            (root / "tools").mkdir()
            shutil.copyfile(APP / "tools/pubblica_statici.py", root / "tools/pubblica_statici.py")
            helper = APP / "server/manual_assets.py"
            if helper.exists():
                shutil.copyfile(helper, root / "server/manual_assets.py")
            run = subprocess.run([sys.executable, "tools/pubblica_statici.py"], cwd=root, capture_output=True, text=True, timeout=15)
            self.assertEqual(run.returncode, 0, run.stderr)
            output = {str(f.relative_to(root / "public")) for f in (root / "public").rglob("*") if f.is_file()}
            self.assertEqual(output, {"index.html", "js/app.js", "manuale/copertina.webp", "manuale/indice.json", "manuale/lettura.css", "multidiscipline/index.html", "unrelated.txt"})
            for name, value in files.items():
                if name.startswith("static/"):
                    self.assertEqual((root / name).read_bytes(), value, "The build must preserve source material")

    def test_manual_requests_reach_the_function_before_static_fallback(self):
        config = json.loads((APP / "vercel.json").read_text())
        routes = config["routes"]
        gate = next(i for i, rule in enumerate(routes) if rule.get("dest") == "/api/index.py")
        filesystem = next(i for i, rule in enumerate(routes) if rule.get("handle") == "filesystem")
        self.assertLess(gate, filesystem)
        for path in ["/manuale/C1.json", "/manuale/fisica-per-medicina.pdf", "/MANUALE/C1.json"]:
            self.assertIsNotNone(re.fullmatch(routes[gate]["src"], path), path)
        self.assertIn("static/**", config["functions"]["api/index.py"]["includeFiles"])


if __name__ == "__main__":
    unittest.main()
