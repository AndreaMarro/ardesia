"""Product feedback reuses Core identity without altering learning/publication state."""
import base64
import hashlib
import json
import sqlite3
import tempfile
import threading
import unittest
from contextlib import closing
from http.cookiejar import CookieJar
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib import error, request

from server import store
from server.adapters.migrations import migrate
from server.adapters.review_repository import SQLiteReviewRepository
from server.application.review import Review
from server.domain.errors import Problem
from multidiscipline.web import Handler


SCRIPTS = [p.read_text() for p in sorted((store.ROOT / 'migrations').glob('[0-9][0-9][0-9]_*.sql'))]


class ProductReview(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.row_factory = sqlite3.Row
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.execute('BEGIN IMMEDIATE')
        migrate(self.db, SCRIPTS)
        self.db.execute("INSERT INTO users VALUES('old-demo','old@prova.invalid','!','lettore',1)")
        self.db.execute("INSERT INTO users VALUES('owner','autore@localhost','!','autore',1)")
        self.db.execute("INSERT INTO reads VALUES('old-demo','C1-L01',1,12)")
        self.db.commit()
        self.db.execute('BEGIN IMMEDIATE')
        self.repo = SQLiteReviewRepository(self.db)
        self.joined = Review(self.repo, {'id': 'old-demo', 'role': 'lettore'}).join({'name': 'Alice', 'role': 'tutor'})
        self.user = {'id': self.joined['profile']['id'], 'role': 'lettore'}
        self.review = Review(self.repo, self.user)

    def command(self, key='draft:C1-L01', revision=0, request_id='request-1', text='La scala non si legge'):
        return {'key': key, 'baseRevision': revision, 'requestId': request_id,
                'value': {'type': 'feedback-draft', 'resourceId': 'C1-L01', 'sourceCommit': 'a' * 40,
                          'deviceId': 'device-one', 'text': text}}

    def test_existing_demo_core_identity_private_credential_and_old_schema_reopen(self):
        self.assertEqual(self.user['id'], 'old-demo')
        self.assertEqual(self.review.me(), self.joined['profile'])
        self.assertEqual(Review(self.repo, None).resume({'code': self.joined['resumeCode']})['profile'], self.joined['profile'])
        self.assertIsNone(Review(self.repo, None).me())
        self.assertEqual(self.db.execute('SELECT role FROM users WHERE id=?', (self.user['id'],)).fetchone()[0], 'lettore')
        self.assertNotIn(self.joined['resumeCode'], '\n'.join(self.db.iterdump()))
        self.db.commit()
        self.db.execute('BEGIN IMMEDIATE')
        migrate(self.db, SCRIPTS)
        self.assertEqual(self.db.execute('PRAGMA user_version').fetchone()[0], len(SCRIPTS))
        self.assertEqual(tuple(self.db.execute('SELECT * FROM reads').fetchone()), ('old-demo', 'C1-L01', 1, 12))
        self.assertEqual(self.review.me()['name'], 'Alice')

    def test_new_person_never_reuses_previous_profile_or_promotes_existing_account(self):
        bob = self.review.join({'name': 'Alice', 'role': 'studentessa'})
        self.assertNotEqual(bob['profile']['id'], self.user['id'])
        author = Review(self.repo, {'id': 'owner', 'role': 'autore'}).join({'name': 'Andrea', 'role': 'autore'})
        self.assertNotEqual(author['profile']['id'], 'owner')
        self.assertEqual(self.db.execute("SELECT role FROM users WHERE id='owner'").fetchone()[0], 'autore')
        self.assertEqual(self.db.execute('SELECT role FROM users WHERE id=?', (author['profile']['id'],)).fetchone()[0], 'lettore')
        with self.assertRaises(Problem):
            Review(self.repo, None).resume({'code': 'Alice'})

    def test_cas_idempotency_preserves_both_variants_and_isolates_accounts(self):
        first = self.review.save({'records': [self.command()]})
        self.assertEqual(first['results'][0]['record']['revision'], 1)
        self.assertEqual(self.review.save({'records': [self.command()]}), first)
        conflict = self.review.save({'records': [self.command(request_id='phone-1', text='Il bottone copre il grafico')]})['results'][0]
        self.assertEqual(conflict['outcome'], 'conflict')
        self.assertEqual(conflict['record']['value']['text'], 'La scala non si legge')
        self.assertEqual(conflict['variant']['value']['text'], 'Il bottone copre il grafico')
        self.assertEqual(conflict['variant']['value']['conflictOf'], 'draft:C1-L01')
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM product_review_events').fetchone()[0], 2)
        with self.assertRaises(Problem):
            self.review.save({'records': [self.command(text='Changed retry')]})
        second = self.review.join({'name': 'Bob', 'role': 'studente'})
        bob = Review(self.repo, {'id': second['profile']['id'], 'role': 'lettore'})
        self.assertEqual(bob.records({})['records'], [])
        self.assertEqual(len(self.review.records({})['records']), 2)

    def test_record_pages_and_invalid_batch_are_bounded(self):
        for i in range(15):
            self.review.save({'records': [self.command(key=f'progress:{i:02d}', request_id=f'request-{i}')]})
        first = self.review.records({})
        self.assertEqual(len(first['records']), 12)
        self.assertEqual(len(self.review.records({'cursor': first['nextCursor']})['records']), 3)
        for value in (float('nan'), 'x' * 300_000):
            cmd = self.command(request_id='invalid')
            cmd['value']['text'] = value
            with self.assertRaises(Problem):
                self.review.save({'records': [cmd]})
        with self.assertRaises(Problem):
            self.review.save({'records': [self.command(request_id=f'large-{i}') for i in range(9)]})

    def test_blobs_are_private_integrity_checked_and_retries_reopen(self):
        raw = b'\x89PNG\r\n\x1a\n' + b'image-fixture' * 20000
        sha = hashlib.sha256(raw).hexdigest()
        metadata = {'id': 'img-' + sha, 'sha256': sha, 'mime': 'image/png', 'size': len(raw)}
        opened = self.review.upload({'phase': 'open', **metadata})
        size = opened['partSize']
        for i in range((len(raw) + size - 1) // size):
            part = {'phase': 'part', 'id': metadata['id'], 'part': i,
                    'data': base64.b64encode(raw[i * size:(i + 1) * size]).decode()}
            self.review.upload(part)
            self.review.upload(part)
        result = self.review.upload({'phase': 'complete', 'id': metadata['id']})
        self.assertEqual(result['ref'], metadata)
        self.assertTrue(self.review.upload({'phase': 'open', **metadata})['complete'])
        fetched = b''.join(base64.b64decode(self.review.blob(metadata['id'], {'part': str(i)})['data'])
                           for i in range((len(raw) + size - 1) // size))
        self.assertEqual(fetched, raw)
        other = self.review.join({'name': 'Bob', 'role': 'tutor'})
        bob = Review(self.repo, {'id': other['profile']['id'], 'role': 'lettore'})
        with self.assertRaises(Problem) as failure:
            bob.blob(metadata['id'], {})
        self.assertEqual(failure.exception.status, 404)

    def test_bad_image_hash_and_changed_chunk_never_become_readable(self):
        raw = b'\x89PNG\r\n\x1a\nfixture'
        ref = {'id': 'img-' + '0' * 64, 'sha256': '0' * 64, 'mime': 'image/png', 'size': len(raw)}
        self.review.upload({'phase': 'open', **ref})
        self.review.upload({'phase': 'part', 'id': ref['id'], 'part': 0, 'data': base64.b64encode(raw).decode()})
        with self.assertRaises(Problem) as failure:
            self.review.upload({'phase': 'part', 'id': ref['id'], 'part': 0, 'data': base64.b64encode(b'x' * len(raw)).decode()})
        self.assertEqual(failure.exception.status, 409)
        with self.assertRaises(Problem) as failure:
            self.review.upload({'phase': 'complete', 'id': ref['id']})
        self.assertEqual(failure.exception.status, 409)
        with self.assertRaises(Problem) as failure:
            self.review.blob(ref['id'], {})
        self.assertEqual(failure.exception.status, 404)


class ProductReviewHTTP(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        location = patch.object(store, 'DATA', Path(self.tmp.name))
        location.start()
        self.addCleanup(location.stop)
        store.initialize()
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.base = 'http://127.0.0.1:' + str(self.server.server_port)
        self.browser = request.build_opener(request.HTTPCookieProcessor(CookieJar()))

    def api(self, route, data=None, scope=None, browser=None):
        headers = {'Content-Type': 'application/json', 'X-Astra-Request': '1'}
        if scope is not None:
            headers['X-Officina-Session'] = scope
        req = request.Request(self.base + route, data=json.dumps(data).encode() if data is not None else None, headers=headers)
        try:
            with (browser or self.browser).open(req) as response:
                return response.status, json.load(response)
        except error.HTTPError as failure:
            return failure.code, json.load(failure)

    def test_two_devices_resume_same_core_account_all_courses_and_session_change_guard(self):
        self.assertIsNone(self.api('/api/v1/review/me')[1]['profile'])
        status, joined = self.api('/api/v1/review/join', {'name': 'Alice', 'role': 'tutor'})
        self.assertEqual(status, 200)
        state = self.api('/api/state')[1]
        self.assertEqual(state['user']['id'], joined['profile']['id'])
        self.assertEqual(sum(bool(c['owned']) for c in state['courses']), 6)
        body = {'records': [{'key': 'progress:C1-L01', 'baseRevision': 0, 'requestId': 'progress-1',
                             'value': {'type': 'progress', 'resourceId': 'C1-L01', 'state': 'opened'}}]}
        self.assertEqual(self.api('/api/v1/review/records', body, joined['sessionScope'])[0], 200)
        phone = request.build_opener(request.HTTPCookieProcessor(CookieJar()))
        status, resumed = self.api('/api/v1/review/resume', {'code': joined['resumeCode']}, browser=phone)
        self.assertEqual(status, 200)
        self.assertEqual(resumed['profile']['id'], joined['profile']['id'])
        self.assertEqual(len(self.api('/api/v1/review/records', browser=phone)[1]['records']), 1)
        bob = self.api('/api/v1/review/join', {'name': 'Bob', 'role': 'studente'}, joined['sessionScope'])[1]
        self.assertNotEqual(bob['profile']['id'], joined['profile']['id'])
        self.assertEqual(self.api('/api/v1/review/records', body, joined['sessionScope'])[0], 409)
        self.assertEqual(self.api('/api/v1/review/records')[1]['records'], [])
        stale = request.Request(self.base + '/api/v1/review/records', headers={'X-Officina-Review': joined['profile']['id']})
        with self.assertRaises(error.HTTPError) as failure:
            self.browser.open(stale)
        self.assertEqual(failure.exception.code, 409)
        with store.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM reads').fetchone()[0], 0)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM attempts').fetchone()[0], 0)
        with store.connect() as db:
            db.execute("INSERT OR REPLACE INTO settings VALUES('commerce', ?)", (json.dumps({'mode': 'reale'}),))
        self.assertEqual(self.api('/api/v1/review/me')[0], 403)
        self.assertEqual(self.api('/api/v1/review/records', browser=phone)[0], 403)

    def test_rotation_revokes_previous_code_and_preserves_core_sessions(self):
        joined = self.api('/api/v1/review/join', {'name': 'Alice', 'role': 'tutor'})[1]
        phone = request.build_opener(request.HTTPCookieProcessor(CookieJar()))
        self.api('/api/v1/review/resume', {'code': joined['resumeCode']}, browser=phone)
        status, rotated = self.api('/api/v1/review/rotate-code', {}, joined['sessionScope'])
        self.assertEqual(status, 200)
        self.assertNotEqual(rotated['resumeCode'], joined['resumeCode'])
        self.assertEqual(self.api('/api/v1/review/me', browser=phone)[1]['profile']['id'], joined['profile']['id'])
        self.assertEqual(self.api('/api/v1/review/resume', {'code': joined['resumeCode']}, browser=phone)[0], 401)
        self.assertEqual(self.api('/api/v1/review/resume', {'code': rotated['resumeCode']}, browser=phone)[0], 200)


if __name__ == '__main__':
    unittest.main()
