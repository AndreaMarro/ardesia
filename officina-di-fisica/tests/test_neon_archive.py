"""Synthetic SQLite requests on a temporary, local-only TLS PostgreSQL cluster."""

import concurrent.futures
import importlib.util
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

from server.adapters import neon_archive as archive


def synthetic_image(directory, wal=False):
    path = directory / (uuid.uuid4().hex + ".sqlite3")
    db = sqlite3.connect(path)
    try:
        db.execute("PRAGMA page_size=1024")
        if wal:
            db.execute("PRAGMA journal_mode=WAL")
        db.execute("CREATE TABLE state (n INTEGER NOT NULL)")
        db.execute("INSERT INTO state VALUES (0)")
        db.execute("CREATE TABLE sessions (token TEXT PRIMARY KEY)")
        db.execute("INSERT INTO sessions VALUES ('synthetic')")
        db.execute("CREATE TABLE payload (data BLOB)")
        db.execute("INSERT INTO payload VALUES (zeroblob(131072))")
        db.execute("PRAGMA user_version=9")
        db.commit()
    finally:
        db.close()
    return path.read_bytes()


class NeonArchiveIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not importlib.util.find_spec("psycopg") or os.getuid() == 0:
            raise unittest.SkipTest("Requires psycopg 3 and a non-root PostgreSQL test user.")
        pg_config = shutil.which("pg_config")
        if not pg_config or not shutil.which("openssl"):
            raise unittest.SkipTest("Requires local PostgreSQL and OpenSSL.")
        pg_bin = Path(subprocess.check_output([pg_config, "--bindir"], text=True).strip())
        if not (pg_bin / "initdb").is_file():
            raise unittest.SkipTest("Requires PostgreSQL server binaries.")
        temp = tempfile.TemporaryDirectory(prefix="cric-neon-test-")
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        data = cls.root / "pg"
        def run(*args):
            subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        run(pg_bin / "initdb", "-D", data, "-U", "archive_test", "--encoding=UTF8",
            "--no-locale", "--auth=trust", "--no-sync")
        key = data / "test.key"
        run("openssl", "req", "-x509", "-nodes", "-newkey", "rsa:2048", "-days", "1",
            "-subj", "/CN=localhost", "-keyout", key, "-out", data / "test.crt")
        key.chmod(0o600)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        with (data / "postgresql.conf").open("a") as out:
            out.write(f"\nlisten_addresses='127.0.0.1'\nport={port}\nunix_socket_directories=''\n"
                      "ssl=on\nssl_cert_file='test.crt'\nssl_key_file='test.key'\n")
        run(pg_bin / "pg_ctl", "-D", data, "-l", cls.root/"pg.log", "start", "-w")
        cls.addClassCleanup(run, pg_bin / "pg_ctl", "-D", data, "stop", "-m", "immediate", "-w")
        cls.url = f"postgresql://archive_test@127.0.0.1:{port}/postgres"
        cls.original = synthetic_image(cls.root)

    def setUp(self):
        self.name = uuid.uuid4().hex
        env = patch.dict(os.environ, {"CRIC_NEON_DATABASE_URL": self.url, "CRIC_NEON_ARCHIVE": self.name})
        env.start()
        self.addCleanup(env.stop)

    def test_system_ca_override_and_explicit_tls_settings(self):
        from psycopg.conninfo import conninfo_to_dict
        import psycopg

        ca = str(self.root / "pg" / "test.crt")
        with patch.object(archive.ssl, "get_default_verify_paths", return_value=SimpleNamespace(cafile=ca)):
            with patch.object(psycopg, "connect") as pg:
                archive._open(self.url + "?sslrootcert=system&sslmode=verify-full&channel_binding=require")
                url, = pg.call_args.args
                self.assertEqual(conninfo_to_dict(url)["channel_binding"], "require")
                self.assertEqual(pg.call_args.kwargs["sslmode"], "verify-full")
                self.assertEqual(pg.call_args.kwargs["sslrootcert"], ca)
                archive._open(self.url + "?sslrootcert=/explicit/ca.pem&sslmode=verify-full")
                self.assertNotIn("sslrootcert", pg.call_args.kwargs)
                self.assertEqual(conninfo_to_dict(pg.call_args.args[0])["sslrootcert"], "/explicit/ca.pem")
            verified_url = self.url.replace("127.0.0.1", "localhost") + "?sslmode=verify-full&sslrootcert=system"
            with archive._open(verified_url) as pg:
                self.assertEqual(pg.execute("SELECT 1").fetchone()[0], 1)

    def test_exact_import_export_and_native_schema(self):
        self.assertTrue(archive.import_if_absent(self.original))
        self.assertFalse(archive.import_if_absent(synthetic_image(self.root, wal=True)))
        self.assertEqual(self.original, archive.export_archive())
        with archive.connect(readonly=True) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 9)
            with self.assertRaises(sqlite3.OperationalError) as caught:
                db.execute("UPDATE state SET n=1")
            self.assertEqual(caught.exception.sqlite_errorcode, sqlite3.SQLITE_READONLY)
        with archive._open(self.url) as pg:
            self.assertTrue(pg.execute("SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid()").fetchone()[0])

    def test_page_diff_commit_rollback_close_and_wal(self):
        image = synthetic_image(self.root, wal=True)
        archive.import_if_absent(image)
        def pages():
            with archive._open(self.url) as pg:
                return dict(pg.execute("SELECT ordinal, xmin::text FROM cric_sqlite_pages WHERE archive=%s",
                                       (self.name,)).fetchall())
        before = pages()
        with archive.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("UPDATE state SET n=3")
            db.commit()
            db.execute("PRAGMA user_version=10")
            db.rollback()
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 9)
            self.assertEqual(db.execute("SELECT n FROM state").fetchone()[0], 3)
        db = archive.connect()
        db.execute("UPDATE state SET n=7")
        db.close()
        exported = archive.export_archive()
        after = pages()
        different = {p for p in before if before[p] != after[p]}
        expected = {p for p in before if image[p*1024:(p+1)*1024] != exported[p*1024:(p+1)*1024]}
        self.assertEqual(different, expected)
        self.assertTrue(0 < len(different) < len(before))
        with archive.connect(readonly=True) as reader:
            self.assertEqual(reader.execute("SELECT n FROM state").fetchone()[0], 3)

    def test_serialized_increment_and_revocation(self):
        archive.import_if_absent(self.original)
        barrier = threading.Barrier(6)
        def increment(_):
            barrier.wait(timeout=15)
            with archive.connect(request_snapshot=True) as db:
                db.execute("BEGIN IMMEDIATE")
                old = db.execute("SELECT n FROM state").fetchone()[0]
                db.execute("UPDATE state SET n=?", (old + 1,))
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            list(pool.map(increment, range(6)))
        with archive.connect(readonly=True) as reader:
            reader.execute("BEGIN")
            self.assertEqual(reader.execute("SELECT n FROM state").fetchone()[0], 6)
            self.assertEqual(reader.execute("SELECT count(*) FROM sessions").fetchone()[0], 1)
            with archive.connect() as writer:
                writer.execute("DELETE FROM sessions")
            self.assertEqual(reader.execute("SELECT count(*) FROM sessions").fetchone()[0], 1)
            reader.commit()
            self.assertEqual(reader.execute("SELECT count(*) FROM sessions").fetchone()[0], 0)
        with archive.connect() as writer:
            self.assertEqual(writer.execute("SELECT count(*) FROM sessions").fetchone()[0], 0)

    def test_two_instances_fetch_only_changed_page_bytes_and_resize(self):
        archive.import_if_absent(self.original)

        def other_instance(sql):
            # A separate interpreter has its own cache and PostgreSQL connection.
            program = ("import sys; from server.adapters import neon_archive as a\n"
                       "with a.connect() as db:\n"
                       "    for statement in sys.argv[1:]: db.execute(statement)\n")
            subprocess.run([sys.executable, "-c", program, *sql], check=True)

        def measured_read():
            original_open = archive._open
            transferred = []
            class MeasuredConnection:
                def __init__(self, url):
                    self.inner = original_open(url)
                def execute(self, query, *args):
                    result = self.inner.execute(query, *args)
                    if query.startswith("SELECT ordinal, data "):
                        rows = result.fetchall()
                        transferred.extend((ordinal, len(page)) for ordinal, page in rows)
                        return rows
                    return result
                def close(self):
                    self.inner.close()
            with patch.object(archive, "_open", MeasuredConnection), archive.connect(readonly=True) as db:
                n = db.execute("SELECT n FROM state").fetchone()[0]
            return n, transferred

        other_instance(["UPDATE state SET n=42"])
        n, received = measured_read()
        self.assertEqual(n, 42)
        with archive._open(self.url) as pg:
            expected = pg.execute("SELECT ordinal, octet_length(data) FROM cric_sqlite_pages "
                                  "WHERE archive=%s AND changed_revision > 1 ORDER BY ordinal",
                                  (self.name,)).fetchall()
        self.assertEqual(received, expected)
        self.assertGreater(sum(nbytes for _, nbytes in received), 0)
        self.assertLess(sum(nbytes for _, nbytes in received), len(self.original) // 10)
        self.assertEqual(measured_read(), (42, []))

        other_instance(["DELETE FROM payload"])
        other_instance(["VACUUM"])
        small, received = measured_read()
        self.assertEqual(small, 42)
        self.assertLess(sum(nbytes for _, nbytes in received), len(self.original))
        small_image = archive.export_archive()
        self.assertLess(len(small_image), len(self.original))
        other_instance(["INSERT INTO payload VALUES (zeroblob(27000))", "UPDATE state SET n=43"])
        self.assertEqual(measured_read()[0], 43)
        self.assertGreater(len(archive.export_archive()), len(small_image))
        other_instance(["PRAGMA page_size=4096", "VACUUM"])
        self.assertEqual(measured_read()[0], 43)
        self.assertEqual(archive._page_size(archive.export_archive()), 4096)

    def test_missing_page_revision_falls_back_to_full_snapshot(self):
        archive.import_if_absent(self.original)
        key = archive._cache_key(self.url, self.name)
        previous = archive._CACHE[key]
        with archive.connect() as db:
            db.execute("UPDATE state SET n=8")
        with archive._open(self.url) as pg:
            pg.execute("UPDATE cric_sqlite_pages SET changed_revision=1 WHERE archive=%s", (self.name,))
        with patch.dict(archive._CACHE, {key: previous}):
            with archive.connect(readonly=True) as db:
                self.assertEqual(db.execute("SELECT n FROM state").fetchone()[0], 8)

    def test_competing_imports_once_and_export_detects_corrupt_storage(self):
        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            self.assertEqual(sorted(pool.map(archive.import_if_absent, [self.original]*3)), [False, False, True])
        with archive._open(self.url) as pg:
            pg.execute("DELETE FROM cric_sqlite_pages WHERE archive=%s AND ordinal=1", (self.name,))
        with self.assertRaisesRegex(ValueError, "incompleta"):
            archive.export_archive()
