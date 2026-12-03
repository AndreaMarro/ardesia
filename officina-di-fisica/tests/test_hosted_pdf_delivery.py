"""Exercise the composed download, including the hosted PDF lookup on disposable storage."""

from copy import deepcopy
from hashlib import sha256
from http.server import ThreadingHTTPServer
from pathlib import Path
import os
import secrets
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from multidiscipline import web
from server import printing, store
from server.adapters import hosted
from tests.test_workflows import Client


class HostedPdfDelivery(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory(prefix="cric-hosted-pdf-"))
        self.data = Path(directory)
        self.enterContext(patch.dict(os.environ, {"ASTRA_HOSTED": "0"}))
        self.enterContext(patch.object(store, "DATA", self.data))
        self.enterContext(patch.object(printing, "DATA", self.data))
        hosted_lookup = SimpleNamespace(enabled=lambda: True, load_bytes=hosted.load_bytes)
        # Reuse the production blob codec and HTTP handler locally. No libSQL
        # service or writable deployment archive is involved in this fixture.
        self.enterContext(patch.object(printing, "hosted", hosted_lookup))
        self.enterContext(patch.object(web, "hosted", hosted_lookup))
        store.initialize()
        with store.connect() as db:
            db.execute(hosted.FILES_SCHEMA)
            ticket = secrets.token_urlsafe(24)
            db.execute("INSERT INTO tickets VALUES(?,?)", (store.digest(ticket), store.NOW() + 180))
        server = ThreadingHTTPServer(("127.0.0.1", 0), web.Handler)
        self.addCleanup(server.server_close)
        Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        self.base = f"http://127.0.0.1:{server.server_port}"
        self.owner = Client(self.base)
        self.owner.fetch("/api/owner", {"ticket": ticket})
        self.student = Client(self.base).register()
        self.uid = self.student.fetch("/api/state")["user"]["id"]
        with store.connect() as db:
            db.execute("INSERT INTO access VALUES(?, 'C6', 'verifica')", (self.uid,))

    def fingerprint(self):
        with store.connect() as db:
            return printing.fingerprint(store.published(db), "C6", "dispensa")

    def editions(self):
        with store.connect() as db:
            return [tuple(row) for row in db.execute(
                "SELECT name,part,data FROM hosted_file_parts ORDER BY name,part"
            )]

    def download(self, course="C6", book="dispensa"):
        with self.student.http.open(f"{self.base}/download/{course}/{book}", timeout=15) as result:
            self.assertEqual(result.status, 200)
            self.assertEqual(result.headers.get_content_type(), "application/pdf")
            self.assertEqual(result.headers["Content-Disposition"], f'attachment; filename="{course}-{book}.pdf"')
            self.assertEqual(result.headers["Cache-Control"], "no-store")
            return sha256(result.read()).hexdigest()

    def test_signed_matching_handout_overrides_hosted_and_warm_pdf_without_writing(self):
        bundle = store.ROOT / "materials" / "C6-dispensa.pdf"
        stamp = self.fingerprint()
        self.assertEqual(bundle.with_suffix(".stamp").read_text().strip(), stamp)
        expected = sha256(bundle.read_bytes()).hexdigest()
        other_pdf = (store.ROOT / "materials" / "C6-esercizi.pdf").read_bytes()
        with store.connect() as db:
            hosted.save_bytes(db, "pdf/" + stamp, other_pdf)
        saved = self.editions()

        self.assertEqual(self.download(), expected, "The canonical bundle must win over the hosted blob")
        cached = self.data / "pdf" / (stamp + ".pdf")
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.write_bytes(other_pdf)
        self.assertEqual(self.download(), expected, "The canonical bundle must win over an existing cache entry")
        self.assertEqual(self.editions(), saved)
        with store.connect() as db:
            db.execute("DELETE FROM access WHERE user=? AND course='C6'", (self.uid,))
        self.student.fetch("/download/C6/dispensa", expected=403)
        Client(self.base).fetch("/download/C6/dispensa", expected=403)
        self.assertEqual(self.editions(), saved)

    def test_all_thirteen_packaged_books_return_release_bytes(self):
        materials = store.ROOT / "materials"
        alternate = (materials / "C6-dispensa.pdf").read_bytes()
        second_alternate = (materials / "C6-esercizi.pdf").read_bytes()
        books = {}
        with store.connect() as db:
            rows = store.published(db)
            for course in (f"C{index}" for index in range(1, 7)):
                for book in printing.titles(course):
                    pdf = materials / f"{course}-{book}.pdf"
                    stamp = printing.fingerprint(rows, course, book)
                    self.assertEqual(pdf.with_suffix(".stamp").read_text().strip(), stamp)
                    books[course, book] = sha256(pdf.read_bytes()).hexdigest()
                    competitor = second_alternate if (course, book) == ("C6", "dispensa") else alternate
                    hosted.save_bytes(db, "pdf/" + stamp, competitor)
        self.assertEqual(len(books), 13)
        for (course, book), digest in books.items():
            with self.subTest(course=course, book=book):
                self.assertEqual(self.download(course, book), digest)

    def test_new_published_edition_uses_its_durable_pdf_instead_of_the_package(self):
        canonical = self.fingerprint()
        base = self.owner.fetch("/api/author/item/C6-L01")
        revised = deepcopy(base["record"])
        marker = "Aggiunta al fascicolo personalizzato di collaudo."
        revised["blocks"].append({"type": "text", "text": marker})
        saved = self.owner.fetch("/api/author/save", {"base": base["base"], "record": revised})
        self.owner.fetch("/api/author/publish", {"targets": {"C6-L01": saved["v"]}})
        custom = self.fingerprint()
        self.assertNotEqual(canonical, custom)
        self.student.fetch("/download/C6/dispensa", expected=409)

        # Generate the actual custom content with native local Chromium and
        # store it in the same immutable parts format used by hosted workers.
        with TemporaryDirectory() as output:
            with store.connect() as db:
                rows = store.published(db)
            with patch.object(printing, "hosted", SimpleNamespace(enabled=lambda: False)):
                self.assertEqual(printing.generate(rows, "C6", "dispensa", Path(output)), custom)
            generated = (Path(output) / "C6-dispensa.pdf").read_bytes()
        self.assertTrue(generated.startswith(b"%PDF-"))
        if shutil.which("pdftotext"):
            text = subprocess.run(
                ["pdftotext", "-", "-"], input=generated, capture_output=True, check=True
            ).stdout.decode()
            self.assertIn(marker, " ".join(text.split()))
        with store.connect() as db:
            hosted.save_bytes(db, "pdf/" + custom, generated)
        saved = self.editions()
        self.assertEqual(self.download(), sha256(generated).hexdigest())
        self.assertEqual(self.editions(), saved)


if __name__ == "__main__":
    unittest.main()
