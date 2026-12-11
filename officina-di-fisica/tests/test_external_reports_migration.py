"""The fifth migration is additive and transaction-safe on an actual v4 archive."""
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path

from server.adapters.migrations import migrate

SCRIPTS = [p.read_text() for p in sorted((Path(__file__).resolve().parents[1] / "migrations").glob("[0-9][0-9][0-9]_*.sql"))][:5]


class ExternalReportsMigration(unittest.TestCase):
    def test_v4_upgrade_rollback_and_retry_preserve_legacy_rows(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("BEGIN IMMEDIATE")
            migrate(db, SCRIPTS[:4])
            db.execute("INSERT INTO users VALUES('student','student@example.test','!','studente',7)")
            db.execute("INSERT INTO reads VALUES('student','C1-L01',1,99)")
            db.execute("INSERT INTO attempts VALUES('historic',0,'student','C1-Q01',1,'C1-L01','old',1,0,9)")
            db.commit()
            def snapshot():
                return [list(db.execute("SELECT * FROM " + table)) for table in ("users", "reads", "attempts")]
            historical = snapshot()
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 4)
            self.assertIsNone(db.execute("SELECT name FROM sqlite_master WHERE name='external_reports'").fetchone())
            db.execute("BEGIN IMMEDIATE")
            migrate(db, SCRIPTS)
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 5)
            self.assertEqual(snapshot(), historical)
            db.rollback()
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 4)
            self.assertIsNone(db.execute("SELECT name FROM sqlite_master WHERE name='external_reports'").fetchone())
            self.assertEqual(snapshot(), historical)
            db.execute("BEGIN IMMEDIATE")
            migrate(db, SCRIPTS)
            db.execute("INSERT INTO external_reports VALUES('student','report','C2','hash','{}',10,NULL)")
            db.commit()
            db.execute("BEGIN IMMEDIATE")
            migrate(db, SCRIPTS)
            db.commit()
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 5)
            self.assertEqual(snapshot(), historical)
            self.assertEqual(db.execute("SELECT id, course FROM external_reports").fetchall(), [('report','C2')])
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
