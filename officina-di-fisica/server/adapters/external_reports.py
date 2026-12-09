"""Voluntary reports in the existing request transaction, never native attempts."""
from .. import store


class SQLiteExternalReports:
    def __init__(self, connection):
        self.db = connection

    def now(self):
        return store.NOW()

    def entitled(self, user, rows, course):
        return store.entitled(self.db, user, rows, course)

    def find(self, uid, event_id):
        return self.db.execute(
            "SELECT * FROM external_reports WHERE user=? AND id=?", (uid, event_id)
        ).fetchone()

    def insert(self, uid, report, created):
        self.db.execute(
            "INSERT INTO external_reports(user,id,course,content_hash,payload,created,withdrawn) "
            "VALUES(?,?,?,?,?,?,NULL)",
            (uid, report['eventId'], report['course'], report['contentHash'], store.encode(report), created),
        )
        store.audit(self.db, uid, 'external-report.created', report['eventId'])

    def page(self, uid, course, offset, limit):
        rows = self.db.execute(
            "SELECT * FROM external_reports WHERE user=? AND course=? AND withdrawn IS NULL "
            "ORDER BY created DESC,id LIMIT ? OFFSET ?", (uid, course, limit, offset)
        ).fetchall()
        total = self.db.execute(
            "SELECT count(*) FROM external_reports WHERE user=? AND course=? AND withdrawn IS NULL",
            (uid, course),
        ).fetchone()[0]
        return rows, total

    def withdraw(self, uid, event_id, stamp):
        changed = self.db.execute(
            "UPDATE external_reports SET payload=NULL,withdrawn=? "
            "WHERE user=? AND id=? AND withdrawn IS NULL", (stamp, uid, event_id)
        ).rowcount
        if changed:
            store.audit(self.db, uid, 'external-report.withdrawn', event_id)
