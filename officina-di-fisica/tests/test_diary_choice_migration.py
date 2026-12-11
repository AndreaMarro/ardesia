"""Upgrade existing v5 data using the schema migrator alone, without catalog initialization."""
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path

from server.adapters.migrations import migrate

SCRIPTS = [p.read_text() for p in sorted((Path(__file__).resolve().parents[1] / "migrations").glob("[0-9][0-9][0-9]_*.sql"))]


class DiaryChoiceMigration(unittest.TestCase):
    def test_upgrade_rollback_and_retry_preserve_editions_and_attempts(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("BEGIN IMMEDIATE")
            migrate(db, SCRIPTS[:5])
            db.execute("INSERT INTO users VALUES('student','student@example.test','!','studente',7)")
            db.execute("INSERT INTO heads VALUES('C2-Q044',1,NULL)")
            db.execute("INSERT INTO versions VALUES('C2-Q044',1,'{\"original\":true}','author',8)")
            db.execute("INSERT INTO attempts VALUES('historic',0,'student','C2-Q044',1,'C2-L01','old',0,1,9)")
            db.execute("INSERT INTO reads VALUES('student','C2-L01',1,99)")
            db.commit()
            def snapshot():
                return {table: db.execute("SELECT * FROM " + table).fetchall()
                        for table in ("users", "heads", "versions", "attempts", "reads")}
            before = snapshot()
            db.execute("BEGIN IMMEDIATE")
            migrate(db, SCRIPTS)
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 6)
            self.assertEqual(snapshot(), before)
            db.rollback()
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 5)
            self.assertIsNone(db.execute("SELECT name FROM sqlite_master WHERE name='diary_recovery_choices'").fetchone())
            db.execute("BEGIN IMMEDIATE")
            migrate(db, SCRIPTS)
            db.execute("INSERT INTO diary_recovery_choices VALUES('student','historic',0,'deferred',100)")
            db.commit()
            db.execute("BEGIN IMMEDIATE")
            migrate(db, SCRIPTS)
            db.commit()
            self.assertEqual(snapshot(), before)
            self.assertEqual(db.execute("SELECT status FROM diary_recovery_choices").fetchone()[0], "deferred")
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO diary_recovery_choices VALUES('student','missing',0,'deferred',100)")
