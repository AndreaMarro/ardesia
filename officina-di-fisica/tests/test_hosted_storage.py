import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from server.adapters import hosted
from server.domain.errors import Problem


class HostedStorage(unittest.TestCase):
    def test_replica_failure_is_not_client_input_and_never_reads_stale_data(self):
        driver = Mock()
        replica = driver.connect.return_value
        replica.sync.side_effect = [ValueError("403 Forbidden: private endpoint"), None]
        with (
            patch.dict(sys.modules, libsql=driver),
            patch.object(hosted, "_replica", replica),
            patch.object(hosted, "_replica_path", Path("replica.db").resolve()),
            patch.object(sqlite3, "connect") as local,
        ):
            with self.assertRaises(Problem) as failure:
                hosted.reader(sqlite3.Connection)
            self.assertEqual(failure.exception.status, 503)
            self.assertNotIn("private endpoint", str(failure.exception))
            local.assert_not_called()
            replica.sync.assert_called_once_with()
            self.assertIs(hosted.reader(sqlite3.Connection), local.return_value)
            self.assertEqual(replica.sync.call_count, 2)
            local.assert_called_once()

    def test_initial_replica_connection_error_is_sanitized(self):
        driver = Mock()
        driver.connect.side_effect = ValueError("private endpoint")
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.dict(sys.modules, libsql=driver),
            patch.object(hosted, "_replica", None),
            patch.object(hosted, "_replica_path", None),
            patch.object(hosted, "credentials", return_value=("libsql://example.invalid", "test")),
            patch.object(tempfile, "mkdtemp", return_value=directory),
        ):
            with self.assertRaises(Problem) as failure:
                hosted.reader(sqlite3.Connection)
            self.assertEqual(failure.exception.status, 503)
            self.assertNotIn("private endpoint", str(failure.exception))
            self.assertIsNone(hosted._replica)

    def test_named_rows_remain_positional_and_convert_to_dict(self):
        db = sqlite3.connect(":memory:")
        with db:
            cursor = hosted.Cursor(db.execute("SELECT 12 AS posizione,-2 AS ritorno"))
            row = cursor.fetchone()
            self.assertEqual(tuple(row), (12, -2))
            self.assertEqual(dict(row), {"posizione": 12, "ritorno": -2})
            self.assertEqual(row["ritorno"], row[1])
            self.assertIsNone(cursor.fetchone())
        db.close()

    def test_private_files_are_atomic_ordered_and_immutable(self):
        db = sqlite3.connect(":memory:")
        db.execute(hosted.FILES_SCHEMA)
        raw = bytes(range(256)) * 1800
        with self.assertRaises(RuntimeError), db:
            hosted.save_bytes(db, "asset/test", raw)
            raise RuntimeError("interruzione")
        self.assertEqual(hosted.load_bytes(db, "asset/test"), b"")
        with db:
            hosted.save_bytes(db, "asset/test", raw)
            hosted.save_bytes(db, "asset/test", b"duplicato")
        self.assertEqual(hosted.load_bytes(db, "asset/test"), raw)
        self.assertGreater(db.execute("SELECT count(*) FROM hosted_file_parts").fetchone()[0], 1)
        db.close()


class EditorialTransfer(unittest.TestCase):
    def test_partial_retry_and_scope(self):
        import base64
        import hashlib
        import json
        from server.adapters import hosted_transfer as transport
        from server.domain.errors import Problem
        db = sqlite3.connect(":memory:")
        db.row_factory = sqlite3.Row
        db.execute(hosted.FILES_SCHEMA)
        db.execute(transport.SCHEMA)
        raw = json.dumps({"testo": "à" * 145000}, ensure_ascii=False).encode()
        applied = []
        def receive(action, payload):
            applied.append(action)
            return {"length": len(payload["testo"])}
        def send(data, scope="sessione-a"):
            with db:
                return transport.upload(db, scope, data, receive)
        key = send({"phase": "open", "size": len(raw), "sha": hashlib.sha256(raw).hexdigest(), "action": "import"})["id"]
        finish = {"phase": "complete", "id": key}
        with self.assertRaises(Problem):
            send(finish)
        with self.assertRaises(Problem):
            send(finish, "sessione-b")
        for part in (1, 0, 0):
            chunk = raw[part * transport.PART:(part + 1) * transport.PART]
            send({"phase":"part", "id":key, "part":part, "data":base64.b64encode(chunk).decode()})
        self.assertEqual(send(finish), {"length": 145000})
        self.assertEqual(send(finish), {"length": 145000})
        self.assertEqual(applied, ["import"])
        transport.discard(db, "sessione-a")
        with self.assertRaises(Problem):
            send(finish)
        db.close()
