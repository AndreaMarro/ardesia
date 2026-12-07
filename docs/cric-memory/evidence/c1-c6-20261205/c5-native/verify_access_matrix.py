"""Read-only downloads against the real HTTP handler + disposable local access state."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from unittest.mock import patch
from urllib.error import HTTPError

from server import printing, store
from server.adapters import hosted
from tests.test_hosted_pdf_delivery import HostedPdfDelivery
from tests.test_workflows import Client
from test_stamp import revision

PIN = "77ce411db3b95afd45cb2a3ebe51588cbdded07c"
C5 = ("C5", "dispensa")
ROLES = ("ospite", "senza-corso", "C1", "C2", "C3", "C4", "C5", "C6")


def main():
    candidate = Path(sys.argv[1])
    output = Path(sys.argv[2])
    artifacts = store.ROOT / "materials"
    target = HostedPdfDelivery()
    report = {"product": PIN, "environment": "loopback HTTP and disposable SQLite with actual hosted blob codec"}
    repeat = []
    try:
        target.setUp()
        orig = printing.fingerprint
        clients = {}
        ids = {}
        with store.connect() as db:
            rows = store.published(db)
        books = [(c,k) for c in ROLES[2:] for k in printing.titles(c)]
        assert len(books) == 13
        digests = {b: sha256((artifacts / ("-".join(b)+".pdf")).read_bytes()).hexdigest() for b in books}
        assert candidate.read_bytes().startswith(b"%PDF-")
        new = revision(orig(rows,*C5),*C5)
        fresh_digest = sha256(candidate.read_bytes()).hexdigest()
        assert fresh_digest != digests[C5]
        assert candidate.with_suffix(".stamp").read_text().strip() == new
        for role in ROLES:
            client = clients[role] = Client(target.base)
            if role == "ospite":
                continue
            client.register(f"{role.lower()}@access-fixture.example.test")
            ids[role] = client.fetch("/api/state")["user"]["id"]
            if role.startswith("C"):
                with store.connect() as db:
                    db.execute("INSERT INTO access VALUES(?, ?, 'verifica')", (ids[role], role))

        def get(client, book, expected_status, expected_digest=None):
            path = "/download/" + "/".join(book)
            try:
                response = client.http.open(target.base+path, timeout=15)
            except HTTPError as exc:
                response = exc
            with response:
                body = response.read()
                assert response.status == expected_status, (path, response.status, expected_status)
                if expected_status == 200:
                    assert response.headers.get_content_type() == "application/pdf"
                    assert response.headers["Cache-Control"] == "no-store"
                    assert response.headers["Content-Disposition"] == f'attachment; filename="{"-".join(book)}.pdf"'
                    assert sha256(body).hexdigest() == expected_digest
                else:
                    assert not body.startswith(b"%PDF-")
                return response.status

        def matrix(expected, label):
            return {role: {"-".join(book): get(client,book,
                    (409 if label=="candidate-without-blob" and book==C5 else 200) if role in {book[0],"C6"} else 403,
                    expected[book]) for book in books} for role,client in clients.items()}

        report["baseline"] = matrix(digests, "baseline")
        with patch.object(printing,"fingerprint",side_effect=lambda r,c,k:revision(orig(r,c,k),c,k)):
            report["candidate_without_blob"] = matrix(digests,"candidate-without-blob")
            with store.connect() as db:
                hosted.save_bytes(db,"pdf/"+new,candidate.read_bytes())
            resolved = digests | {C5:fresh_digest}
            report["candidate"] = matrix(resolved,"candidate")
            saved = target.editions()
            with store.connect() as db:
                db.execute("DELETE FROM access WHERE user=? AND course='C5'",(ids["C5"],))
            for b in books:
                get(clients["C5"],b,403)
                get(clients["C6"],b,200,resolved[b])
            repeat.append("C5 revoked in the already-open same session: 13 denied; independent C6 unaffected")
            # In SQLite, simulate an existing direct grant overlapping the bundle.
            with store.connect() as db:
                db.execute("INSERT INTO access VALUES(?, 'C5', 'verifica')",(ids["C6"],))
                db.execute("DELETE FROM access WHERE user=? AND course='C6'",(ids["C6"],))
            for b in books:
                get(clients["C6"],b,200 if b[0]=="C5" else 403,resolved[b])
            repeat.append("C6 bundle revoked in the same session: both C5 books still allowed with direct C5; other 11 denied")
            with store.connect() as db:
                db.execute("DELETE FROM access WHERE user=? AND course='C5'",(ids["C6"],))
            for b in books:
                get(clients["C6"],b,403)
            repeat.append("last direct C5 grant revoked: all 13 denied")
            assert target.editions() == saved
        report.update({"checks_http": len(books)*len(ROLES)*3+len(books)*4,
                       "candidate_sha256": fresh_digest, "candidate_stamp": new,
                       "revocation_steps": repeat, "status": "PASS",
                       "limits":"Same-instance synthetic clients; grant changes in SQLite fixture, not payment/admin workflows or distributed cache/revocation. Already downloaded files cannot be recalled."})
        output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
        print(f"PASS {report['checks_http']} HTTP responses. {len(repeat)} revocation steps.")
    finally:
        target.doCleanups()


if __name__ == "__main__":
    main()
